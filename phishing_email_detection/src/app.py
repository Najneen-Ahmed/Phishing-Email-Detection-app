"""Alternative Streamlit UI for phishing email detection and triage."""
from __future__ import annotations

import time
import pandas as pd
import streamlit as st

from database import fetch_recent_logs, init_db, insert_log
from indicators import detect_indicators
from model import predict_email, train_model
from risk import calculate_risk

st.set_page_config(
    page_title="Email Threat Triage Dashboard",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()

st.markdown(
    """
    <style>
    .main-title {font-size: 2.2rem; font-weight: 800; margin-bottom: 0.2rem;}
    .subtitle {font-size: 1.05rem; color: #6b7280; margin-bottom: 1.2rem;}
    .card {padding: 1rem; border-radius: 0.8rem; border: 1px solid #e5e7eb; background: rgba(250,250,250,0.04);}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="main-title">Email Threat Triage Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">Machine learning-assisted phishing classification with risk scoring, explanation indicators, and audit logging.</div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("System Workflow")
    st.caption("Integrated Unit 6 prototype")
    st.markdown(
        """
        1. Email input  
        2. Text preprocessing  
        3. TF-IDF feature extraction  
        4. Logistic Regression classification  
        5. Indicator-based risk scoring  
        6. SQLite audit logging  
        """
    )
    st.divider()
    if st.button("Train / Refresh Demo Model", use_container_width=True):
        _, metrics = train_model()
        st.success("Demo model trained successfully.")
        st.json(metrics)

left, right = st.columns([1.15, 0.85], gap="large")

with left:
    st.subheader("1. Submit Email for Analysis")
    preset = st.selectbox(
        "Choose a sample or enter your own message",
        ["Phishing sample", "Legitimate sample", "Custom"],
    )

    if preset == "Phishing sample":
        default_subject = "Action required: account verification needed"
        default_sender = "support@secure-alert-login.com"
        default_body = (
            "Dear user, unusual activity was detected on your account. "
            "Verify your password immediately using http://account-verify-alert.com to avoid suspension."
        )
    elif preset == "Legitimate sample":
        default_subject = "Project Meeting Reminder"
        default_sender = "manager@company.com"
        default_body = (
            "Hello team, this is a reminder that our weekly project meeting is scheduled for tomorrow at 3:00 PM. "
            "Please review the agenda and bring updates about your current tasks. Thank you."
        )
    else:
        default_subject = ""
        default_sender = ""
        default_body = ""

    subject = st.text_input("Subject", value=default_subject)
    sender = st.text_input("Sender", value=default_sender)
    body = st.text_area("Email Body", value=default_body, height=220)

    analyze = st.button("Run Threat Analysis", type="primary", use_container_width=True)

with right:
    st.subheader("2. Results Panel")
    st.info("Submit an email to view prediction, latency, risk score, and explanation indicators.")

if analyze:
    start = time.perf_counter()
    model_result = predict_email(subject, sender, body)
    indicator_result = detect_indicators(subject, sender, body)
    risk_result = calculate_risk(model_result["phishing_probability"], indicator_result["indicator_count"])
    latency_ms = round((time.perf_counter() - start) * 1000, 2)

    result = {
        "subject": subject,
        "sender": sender,
        **model_result,
        **risk_result,
        "indicators": indicator_result["indicators"],
        "matched_keywords": indicator_result["matched_keywords"],
        "latency_ms": latency_ms,
    }
    insert_log(result)

    st.divider()
    st.subheader("Analysis Output")
    metric_cols = st.columns(4)
    metric_cols[0].metric("Prediction", result["prediction"])
    metric_cols[1].metric("Risk Level", result["risk_level"])
    metric_cols[2].metric("Risk Score", f'{result["risk_score"]}/100')
    metric_cols[3].metric("Latency", f"{latency_ms} ms")

    st.progress(int(result["risk_score"]))
    st.markdown(f"**Recommended Action:** {result['recommended_action']}")

    explain_col, keyword_col = st.columns(2)
    with explain_col:
        st.markdown("### Explanation Indicators")
        if result["indicators"]:
            for item in result["indicators"]:
                st.warning(item)
        else:
            st.success("No major suspicious indicators detected.")
    with keyword_col:
        st.markdown("### Matched Keywords")
        st.write(", ".join(result["matched_keywords"]) or "None")

st.divider()
st.subheader("Recent Classification Logs")
logs = fetch_recent_logs(limit=10)
if logs:
    st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)
else:
    st.info("No classifications logged yet.")
