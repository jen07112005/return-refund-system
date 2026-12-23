RISK_REVIEW_THRESHOLD = 0.50
NON_RETURNABLE_CATEGORIES = {"hygiene", "digital"}


def decide_request(request, risk_score):
    required_fields = [
        "order_id",
        "item_category",
        "delivery_to_return_days",
        "claim_amount",
        "return_reason",
    ]

    missing_fields = [
        field for field in required_fields
        if field not in request or request[field] in (None, "")
    ]

    if missing_fields:
        return {
            "decision": "manual_review",
            "policy_clause_cited": "Section 5 — Return condition",
            "reason": f"Missing or invalid request fields: {missing_fields}",
        }

    try:
        days = int(request["delivery_to_return_days"])
        claim_amount = float(request["claim_amount"])
        risk_score = float(risk_score)
    except (TypeError, ValueError):
        return {
            "decision": "manual_review",
            "policy_clause_cited": "Section 5 — Return condition",
            "reason": "One or more request values are invalid.",
        }

    if days < 0 or claim_amount < 0 or not 0 <= risk_score <= 1:
        return {
            "decision": "manual_review",
            "policy_clause_cited": "Section 5 — Return condition",
            "reason": "One or more request values are outside the valid range.",
        }

    category = str(request["item_category"]).strip().lower()

    if category in NON_RETURNABLE_CATEGORIES:
        return {
            "decision": "deny",
            "policy_clause_cited": "Section 2 — Non-returnable items",
            "reason": f"Items in the {category} category are not returnable.",
        }

    holiday_sale = request.get("is_holiday_sale", False)
    return_window = 45 if holiday_sale else 30

    if days > return_window:
        if holiday_sale:
            clause = "Section 4 — Holiday return exception"
        else:
            clause = "Section 1 — Standard return window"

        return {
            "decision": "deny",
            "policy_clause_cited": clause,
            "reason": f"The request is outside the {return_window}-day return window.",
        }

    if claim_amount > 5000:
        return {
            "decision": "manual_review",
            "policy_clause_cited": "Section 3 — High-value refunds",
            "reason": "Refund requests over Rs. 5,000 require manual review.",
        }

    if risk_score >= RISK_REVIEW_THRESHOLD:
        return {
            "decision": "manual_review",
            "policy_clause_cited": "Section 6 — Risk-based review",
            "reason": (
                f"Risk score {risk_score:.2f} meets or exceeds the "
                f"{RISK_REVIEW_THRESHOLD:.2f} review threshold."
            ),
        }

    if days > 30:
        clause = "Section 4 — Holiday return exception"
    else:
        clause = "Section 1 — Standard return window"

    return {
        "decision": "auto_approve",
        "policy_clause_cited": clause,
        "reason": "The request is within policy and below the risk review threshold.",
    }