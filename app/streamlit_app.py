import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

import json
import pandas as pd
import streamlit as st

from src.sample_data import SAMPLE_DEAL_DATA, SAMPLE_EVIDENCE
from src.document_loader import read_uploaded_file
from src.memo_engine import generate_credit_memo, memo_to_text, to_json

st.set_page_config(page_title="CreditMemo AI", layout="wide")

st.markdown(
    '''
    <style>
    .block-container {padding-top: 1.2rem; max-width: 1350px;}
    .hero {
      padding: 1.45rem 1.65rem;
      border-radius: 28px;
      background: linear-gradient(135deg, rgba(15,23,42,0.98), rgba(88,28,135,0.86), rgba(37,99,235,0.82));
      border: 1px solid rgba(255,255,255,0.10);
      box-shadow: 0 24px 60px rgba(2,6,23,0.30);
      margin-bottom: 1rem;
    }
    .hero h1 {color: white; margin: 0 0 0.25rem 0; font-size: 2.55rem; letter-spacing: -0.03em;}
    .hero p {color: #e2e8f0; margin: 0; line-height: 1.7;}
    </style>
    ''',
    unsafe_allow_html=True
)

st.markdown(
    '''
    <div class="hero">
      <h1>CreditMemo AI</h1>
      <p>Controlled credit memo generation system for investment summaries, risk sections, covenant concerns, source citations, and human review workflows.</p>
    </div>
    ''',
    unsafe_allow_html=True
)

left, right = st.columns([0.95, 1.05])

with left:
    st.markdown("### Deal Data Input")
    use_sample = st.toggle("Use sample deal data", value=True)

    borrower = st.text_input("Borrower", value=SAMPLE_DEAL_DATA["borrower"] if use_sample else "")
    sponsor = st.text_input("Sponsor", value=SAMPLE_DEAL_DATA["sponsor"] if use_sample else "")
    industry = st.text_input("Industry", value=SAMPLE_DEAL_DATA["industry"] if use_sample else "")
    facility_size = st.text_input("Facility Size", value=SAMPLE_DEAL_DATA["facility_size"] if use_sample else "")
    transaction_type = st.text_input("Transaction Type", value=SAMPLE_DEAL_DATA["transaction_type"] if use_sample else "")
    use_of_proceeds = st.text_input("Use of Proceeds", value=SAMPLE_DEAL_DATA["use_of_proceeds"] if use_sample else "")
    revenue = st.text_input("Revenue", value=SAMPLE_DEAL_DATA["revenue"] if use_sample else "")
    ebitda = st.text_input("EBITDA", value=SAMPLE_DEAL_DATA["ebitda"] if use_sample else "")
    maturity = st.text_input("Maturity", value=SAMPLE_DEAL_DATA["maturity"] if use_sample else "")
    interest_rate = st.text_input("Interest Rate", value=SAMPLE_DEAL_DATA["interest_rate"] if use_sample else "")
    leverage = st.text_input("Leverage", value=SAMPLE_DEAL_DATA["leverage"] if use_sample else "")
    recommendation = st.selectbox("Recommendation", ["Approve with conditions", "Approve", "Reject", "Needs more diligence"])

with right:
    st.markdown("### Source Evidence")
    uploaded = st.file_uploader("Upload source document", type=["txt", "pdf", "docx"])
    evidence_text = st.text_area(
        "Source evidence / retrieved context",
        value=SAMPLE_EVIDENCE if use_sample else "",
        height=360,
        help="Paste retrieved deal context, underwriting excerpts, covenant summary, or diligence notes."
    )

    st.markdown("### Review Controls")
    reviewer = st.text_input("Reviewer", value="")
    approval_status = st.selectbox("Reviewer Approval Status", ["Pending Review", "In Review", "Approved with Conditions", "Approved", "Rejected / Needs Rework"])
    generate = st.button("Generate Controlled Credit Memo", use_container_width=True)

if generate:
    if uploaded is not None:
        uploaded_text = read_uploaded_file(uploaded)
        if uploaded_text.strip():
            evidence_text = uploaded_text

    deal_data = {
        "borrower": borrower,
        "sponsor": sponsor,
        "industry": industry,
        "facility_size": facility_size,
        "transaction_type": transaction_type,
        "use_of_proceeds": use_of_proceeds,
        "revenue": revenue,
        "ebitda": ebitda,
        "maturity": maturity,
        "interest_rate": interest_rate,
        "leverage": leverage,
        "recommendation": recommendation
    }

    memo = generate_credit_memo(deal_data, evidence_text)
    memo_text = memo_to_text(memo, reviewer=reviewer, approval_status=approval_status)
    memo_json = to_json(memo)

    st.markdown("---")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Confidence", f"{memo['confidence_score']}%")
    m2.metric("Risk Flags", len(memo["risk_flags"]))
    m3.metric("Missing Fields", len(memo["missing_required_fields"]))
    m4.metric("Review Required", "Yes" if memo["human_review_required"] else "No")

    if memo["human_review_required"]:
        st.error(memo["control_status"])
    else:
        st.success(memo["control_status"])

    tabs = st.tabs(["Memo Draft", "Credit Sections", "Risk Controls", "Source Citations", "JSON Output"])

    with tabs[0]:
        st.markdown("### Investment Committee Memo Draft")
        st.download_button(
            "Download Credit Memo",
            data=memo_text,
            file_name="creditmemo_ai_ic_memo.txt",
            mime="text/plain",
            use_container_width=True
        )
        st.code(memo_text[:3200], language="text")

    with tabs[1]:
        for key, section in memo["sections"].items():
            st.markdown(f"#### {section['title']}")
            st.write(section["body"])
            st.caption(f"Sources: {section['sources']}")

    with tabs[2]:
        st.markdown("### Risk Flags")
        if memo["risk_flags"]:
            st.dataframe(pd.DataFrame(memo["risk_flags"]), use_container_width=True, hide_index=True)
        else:
            st.write("No risk flags detected.")

        st.markdown("### Missing Required Fields")
        if memo["missing_required_fields"]:
            for field in memo["missing_required_fields"]:
                st.write(f"- {field}")
        else:
            st.write("No required fields missing.")

        st.markdown("### Guardrails")
        for guardrail in memo["guardrails"]:
            st.write(f"- {guardrail}")

    with tabs[3]:
        rows = []
        for key, section in memo["sections"].items():
            rows.append({
                "section": section["title"],
                "sources": section["sources"],
                "source_count": section["source_count"]
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with tabs[4]:
        st.download_button(
            "Download Structured JSON",
            data=memo_json,
            file_name="creditmemo_ai_output.json",
            mime="application/json",
            use_container_width=True
        )
        st.code(memo_json, language="json")
else:
    st.markdown("---")
    st.markdown("### What this prototype demonstrates")
    c1, c2, c3 = st.columns(3)
    c1.info("Source-grounded memo generation with structured sections.")
    c2.info("Risk flags, missing fields, confidence scores, and review controls.")
    c3.info("Downloadable IC memo and JSON output for controlled workflows.")
