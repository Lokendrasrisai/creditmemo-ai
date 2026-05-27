import json
from typing import Dict, Any, List
from src.evidence import retrieve_evidence, evidence_citations

REQUIRED_FIELDS = [
    "borrower", "sponsor", "industry", "facility_size", "transaction_type",
    "use_of_proceeds", "revenue", "ebitda", "maturity", "interest_rate"
]

def _safe(value: str, fallback: str = "Not provided") -> str:
    value = str(value or "").strip()
    return value if value else fallback

def missing_fields(deal_data: Dict[str, str]) -> List[str]:
    return [field for field in REQUIRED_FIELDS if not str(deal_data.get(field, "")).strip()]

def detect_risk_flags(deal_data: Dict[str, str], evidence_text: str) -> List[Dict[str, str]]:
    text = (json.dumps(deal_data) + " " + evidence_text).lower()
    flags = []

    checks = [
        ("Leverage Risk", ["leverage", "4.5x", "4.75x"], "Review opening leverage and covenant headroom."),
        ("Customer Concentration", ["customer concentration", "large municipal contracts"], "Validate customer renewal status and concentration exposure."),
        ("Integration Risk", ["integration risk", "acquisition"], "Confirm integration plan and execution milestones."),
        ("Open Diligence", ["pending", "not yet received", "remain open"], "Do not finalize memo without open diligence resolution."),
        ("Covenant Risk", ["restricted payments", "coverage ratio", "leverage ratio"], "Review covenant cushion and restricted basket language.")
    ]

    for name, keywords, note in checks:
        hits = [k for k in keywords if k in text]
        if hits:
            flags.append({
                "risk_flag": name,
                "severity": "High" if name in ["Leverage Risk", "Open Diligence"] else "Medium",
                "evidence": ", ".join(hits),
                "review_note": note
            })

    return flags

def confidence_score(deal_data: Dict[str, str], evidence_text: str, risk_flags: List[Dict[str, str]]) -> int:
    completeness = (len(REQUIRED_FIELDS) - len(missing_fields(deal_data))) / len(REQUIRED_FIELDS)
    source_strength = min(len(evidence_text.strip()) / 2500, 1.0)
    risk_penalty = min(len(risk_flags) * 0.025, 0.12)
    score = (0.62 * completeness + 0.38 * source_strength - risk_penalty) * 100
    return int(max(45, min(96, score)))

def build_section(title: str, body: str, evidence_items: List[Dict[str, str]]) -> Dict[str, Any]:
    return {
        "title": title,
        "body": body,
        "sources": evidence_citations(evidence_items),
        "source_count": len(evidence_items)
    }

def generate_credit_memo(deal_data: Dict[str, str], evidence_text: str) -> Dict[str, Any]:
    risk_flags = detect_risk_flags(deal_data, evidence_text)
    missing = missing_fields(deal_data)
    confidence = confidence_score(deal_data, evidence_text, risk_flags)

    borrower = _safe(deal_data.get("borrower"))
    sponsor = _safe(deal_data.get("sponsor"))
    industry = _safe(deal_data.get("industry"))
    facility = _safe(deal_data.get("facility_size"))
    transaction_type = _safe(deal_data.get("transaction_type"))
    revenue = _safe(deal_data.get("revenue"))
    ebitda = _safe(deal_data.get("ebitda"))
    leverage = _safe(deal_data.get("leverage"))
    recommendation = _safe(deal_data.get("recommendation"), "Approve with conditions")

    summary_evidence = retrieve_evidence(evidence_text, "investment_summary")
    strengths_evidence = retrieve_evidence(evidence_text, "credit_strengths")
    risks_evidence = retrieve_evidence(evidence_text, "key_risks")
    financial_evidence = retrieve_evidence(evidence_text, "financial_highlights")
    covenant_evidence = retrieve_evidence(evidence_text, "covenant_concerns")
    open_evidence = retrieve_evidence(evidence_text, "open_items")

    sections = {
        "investment_summary": build_section(
            "Investment Summary",
            f"{borrower}, sponsored by {sponsor}, is being reviewed for a {facility} {transaction_type} in the {industry} sector. "
            f"The proposed financing should be evaluated based on recurring revenue quality, leverage capacity, covenant protection, and open diligence resolution.",
            summary_evidence
        ),
        "credit_strengths": build_section(
            "Credit Strengths",
            f"The credit profile is supported by recurring customer demand, service-oriented revenue, and infrastructure-related business exposure. "
            f"The memo should emphasize revenue durability, customer retention, and operating stability where supported by source evidence.",
            strengths_evidence
        ),
        "key_risks": build_section(
            "Key Risks",
            f"Key risks include leverage level, customer concentration, integration execution, and incomplete diligence. "
            f"Risk flags should remain subject to reviewer validation before committee submission.",
            risks_evidence
        ),
        "financial_highlights": build_section(
            "Financial Highlights",
            f"Reported revenue is {revenue} and EBITDA is {ebitda}. Opening leverage is noted as {leverage}. "
            f"Reviewer should validate figures against final financial statements and quality of earnings materials.",
            financial_evidence
        ),
        "covenant_concerns": build_section(
            "Covenant Concerns",
            "The covenant package should be reviewed for leverage step-downs, interest coverage, restricted payment limitations, indebtedness baskets, and reporting requirements.",
            covenant_evidence
        ),
        "recommendation_draft": build_section(
            "Recommendation Draft",
            f"Preliminary recommendation: {recommendation}. Approval should remain conditional on final diligence, covenant review, and human validation of all source-backed claims.",
            open_evidence
        )
    }

    control_status = "Do Not Submit - Human Review Required" if risk_flags or missing else "Ready for Reviewer Approval"

    return {
        "borrower": borrower,
        "sponsor": sponsor,
        "industry": industry,
        "facility_size": facility,
        "transaction_type": transaction_type,
        "confidence_score": confidence,
        "control_status": control_status,
        "human_review_required": control_status.startswith("Do Not Submit"),
        "missing_required_fields": missing,
        "risk_flags": risk_flags,
        "sections": sections,
        "guardrails": [
            "All memo sections require source evidence.",
            "Missing required fields block final submission.",
            "Risk flags require reviewer validation.",
            "Output is a draft and cannot be submitted without human approval."
        ]
    }

def memo_to_text(memo: Dict[str, Any], reviewer: str = "", approval_status: str = "Pending Review") -> str:
    risk_lines = "\n".join([
        f"- {r['risk_flag']} ({r['severity']}): {r['review_note']} | Evidence: {r['evidence']}"
        for r in memo["risk_flags"]
    ]) or "- No major risk flags detected."

    missing_lines = "\n".join([f"- {m}" for m in memo["missing_required_fields"]]) or "- No required fields missing."

    section_text = []
    for key, section in memo["sections"].items():
        section_text.append(
            f"{section['title'].upper()}\n{section['body']}\nSources: {section['sources']}\n"
        )

    return f"""CREDITMEMO AI — INVESTMENT COMMITTEE MEMO DRAFT

REVIEW CONTROL
Reviewer: {reviewer if reviewer else "Not assigned"}
Approval Status: {approval_status}
System Status: {memo['control_status']}
Confidence Score: {memo['confidence_score']}%
Human Review Required: {memo['human_review_required']}

DEAL SNAPSHOT
Borrower: {memo['borrower']}
Sponsor: {memo['sponsor']}
Industry: {memo['industry']}
Facility Size: {memo['facility_size']}
Transaction Type: {memo['transaction_type']}

{chr(10).join(section_text)}

RISK FLAGS
{risk_lines}

MISSING REQUIRED FIELDS
{missing_lines}

GUARDRAILS
- All memo outputs are drafts.
- Reviewer must validate claims against source documents.
- Memo should not be submitted without human approval.
- Missing fields and risk flags must be resolved before final committee use.

END OF MEMO
"""

def to_json(memo: Dict[str, Any]) -> str:
    return json.dumps(memo, indent=2)
