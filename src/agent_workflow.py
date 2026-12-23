import json
import math
import sys
import time

from src.database import get_order_history
from src.decision_rules import decide_request
from src.policy_retriever import get_section, retrieve_policy_clauses
from src.risk_scorer import score_request


REPLIES = {
    "auto_approve": "Thank you. Your refund request has been approved.",
    "deny": (
        "Thank you for contacting us. We cannot approve this return "
        "under the applicable store policy."
    ),
    "manual_review": (
        "Thank you for reaching out. Your request is under review. "
        "We will update you within 24 hours."
    ),
}


def timed(trace, tool, function, *args):
    """Run one tool call and record it in the trace."""
    start = time.perf_counter()
    entry = {"tool": tool}
    trace.append(entry)
    try:
        return function(*args)
    except Exception as error:
        entry["error"] = f"{type(error).__name__}: {error}"
        raise
    finally:
        entry["latency_ms"] = round((time.perf_counter() - start) * 1000, 2)


def manual_review(reason):
    return {
        "decision": "manual_review",
        "policy_clause_cited": "Section 5",
        "reason": reason,
    }


def input_problem(request):
    """Return why the customer's input is unusable, or None."""
    if not isinstance(request, dict):
        return "The request must be a JSON object."

    for name in ("order_id", "return_reason"):
        value = request.get(name)
        if not isinstance(value, str) or not value.strip():
            return f"Missing or invalid field: {name}"

    amount = request.get("claim_amount")
    if (
        isinstance(amount, bool)
        or not isinstance(amount, (int, float))
        or not 0 < amount < 10_000_000
        or not math.isfinite(amount)
    ):
        return "Missing or invalid field: claim_amount"

    return None


def retrieval_query(order):
    """Describe the order's facts in words, for policy retrieval."""
    parts = [f"{order['item_category']} item return"]
    if order["item_category"] in ("hygiene", "digital"):
        parts.append("non-returnable products and goods")
    if order["is_holiday_sale"]:
        parts.append("holiday sale 45 calendar days after delivery")
    else:
        parts.append("standard window 30 calendar days after delivery")
    if order["claim_amount"] > 5000:
        parts.append("high-value refund over Rs. 5,000")
    if order["risk_score"] is not None:
        parts.append("abuse risk score review")
    return ". ".join(parts)


def process_request(request):
    start = time.perf_counter()
    trace = []
    risk_score = None
    history = []
    order = None
    retrieved = []

    problem = input_problem(request)
    if problem:
        decision = manual_review(problem)
    else:
        order_id = request["order_id"].strip()
        order, history = timed(
            trace, "get_order_history", get_order_history, order_id
        )
        trace[-1]["output"] = (
            "order not found" if order is None
            else f"order found, {len(history)} other returns, "
                 f"return ratio {order['return_ratio']}"
        )

        if order is None:
            decision = manual_review(f"Order {order_id} was not found.")
        else:
            # Order facts come from the database. The customer only
            # supplies the claim amount and reason.
            facts = {
                **order,
                "claim_amount": request["claim_amount"],
                "return_reason": request["return_reason"].strip(),
            }
            try:
                risk_score = timed(trace, "score_request", score_request, facts)
                trace[-1]["output"] = round(risk_score, 4)
            except Exception:
                decision = manual_review("The risk score is unavailable.")
            else:
                retrieved = timed(
                    trace, "retrieve_policy_clauses", retrieve_policy_clauses,
                    retrieval_query({**facts, "risk_score": risk_score}),
                )
                trace[-1]["output"] = [s["heading"] for s in retrieved]
                decision = timed(
                    trace, "decide_request", decide_request, facts, risk_score
                )
                trace[-1]["output"] = decision["decision"]

    # "Section 3 - High-value refunds" -> "3"
    number = decision["policy_clause_cited"].split()[1]
    section = get_section(number)
    cited = (
        f"Section {section['heading']} - {section['text']}"
        if section else decision["policy_clause_cited"]
    )
    order_id = request.get("order_id") if isinstance(request, dict) else None

    return {
        "order_id": order_id,
        "decision": decision["decision"],
        "risk_score": risk_score,
        "policy_clause_cited": cited,
        "reason": decision["reason"],
        "customer_reply": REPLIES[decision["decision"]],
        "customer_history_count": len(history) if order else None,
        "retrieval_matched": any(
            s["heading"].startswith(f"{number}.") for s in retrieved
        ) if retrieved else None,
        "trace": trace,
        "latency_ms": round((time.perf_counter() - start) * 1000, 2),
    }


if __name__ == "__main__":
    # Usage: python -m src.agent_workflow request.json
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as request_file:
            incoming = json.load(request_file)
    else:
        incoming = {
            "order_id": "ORD-0001",
            "claim_amount": 2000,
            "return_reason": "wrong_size",
        }

    print(json.dumps(process_request(incoming), indent=2))
