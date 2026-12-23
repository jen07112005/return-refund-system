import streamlit as st
import re
import time

from src.agent_workflow import process_request


st.set_page_config(
    page_title="ReturnWise | Refund Review",
    page_icon="↩️",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background: linear-gradient(135deg, #0b1220 0%, #111c31 55%, #172b3a 100%);
        color: #f5f7fb;
    }
    .hero {
        padding: 2rem 2.2rem;
        border: 1px solid rgba(255,255,255,.12);
        border-radius: 22px;
        background: linear-gradient(110deg, rgba(30,64,175,.45), rgba(13,148,136,.28));
        margin-bottom: 1.5rem;
    }
    .hero h1 { margin: 0; color: #ffffff; font-size: 2.5rem; }
    .hero p { color: #cbd5e1; margin: .5rem 0 0; font-size: 1.05rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>ReturnWise <span style="color:#5eead4">↩</span></h1>
      <p>Clear, policy-aware return decisions—one request at a time.</p>
    </div>
    """,
    unsafe_allow_html=True,
)
feature_cols = st.columns(3)

with feature_cols[0]:
    st.info("🛡️ **Policy first**\n\nStore rules guide each decision.")

with feature_cols[1]:
    st.info("🧠 **ML risk signal**\n\nA model estimates possible abuse risk.")

with feature_cols[2]:
    st.info("👤 **Human review**\n\nUnclear or high-value cases go to a person.")
st.subheader("Review a return request")
st.caption("Enter the request details, then ask ReturnWise to review it.")

with st.form("return_request_form"):
    col1, col2 = st.columns(2)

    with col1:
        order_id = st.text_input("Order ID", value="ORD-0004")
        customer_email = st.text_input(
            "Customer email", placeholder="name@example.com"
        )
        claim_amount = st.number_input(
            "Refund amount (Rs.)", min_value=0, value=1000, step=100
        )

    with col2:
        return_reason = st.text_input("Return reason", value="wrong_size")
        st.caption(
            "Item category, delivery date and sale type are read from "
            "the order record."
        )

    submitted = st.form_submit_button("Review request", type="primary")

if submitted:
    order_id = order_id.strip()
    customer_email = customer_email.strip()
    return_reason = return_reason.strip()

    if not order_id:
        st.error("Please enter an order ID.")
        st.stop()

    if not customer_email:
        st.error("Please enter a customer email address.")
        st.stop()

    if not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", customer_email
    ):
        st.error("Please enter a valid email address.")
        st.stop()

    if not return_reason:
        st.error("Please enter a return reason.")
        st.stop()

    request = {
        "order_id": order_id,
        "customer_email": customer_email,
        "claim_amount": claim_amount,
        "return_reason": return_reason.strip(),
    }

    try:
        start_time = time.perf_counter()
        result = process_request(request)
        latency_ms = (time.perf_counter() - start_time) * 1000

        decision = result.get("decision", "manual_review")

        st.divider()
        st.subheader("Review result")

        if decision == "auto_approve":
            st.success("✅ Approved")
        elif decision == "deny":
            st.error("⛔ Denied")
        else:
            st.warning("🟠 Manual review")

        risk_score = result.get("risk_score")
        if risk_score is not None:
            risk_score = min(max(float(risk_score), 0.0), 1.0)
            st.metric("ML risk score", f"{risk_score:.1%}")
            st.progress(int(risk_score * 100))

        st.write("**Reason:**", result.get("reason", "No reason returned."))
        st.write(
            "**Policy reference:**",
            result.get("policy_clause_cited", "No policy clause returned."),
        )
        st.write(
            "**Customer reply:**",
            result.get("customer_reply", "No customer reply returned."),
        )
        st.write("**Contact email:**", customer_email or "No email provided.")
        st.caption(f"Processed in {latency_ms:.1f} ms")
        with st.expander("See decision steps"):
            st.json(result["trace"])

    except Exception as error:
        st.error("The request could not be reviewed.")
        st.exception(error)