import re
from typing import List, Dict

SECTION_KEYWORDS = {
    "investment_summary": ["business", "recurring", "customers", "infrastructure", "services"],
    "credit_strengths": ["recurring", "retention", "stable", "contracts", "margin"],
    "key_risks": ["risk", "leverage", "concentration", "integration", "delay"],
    "financial_highlights": ["revenue", "ebitda", "margin", "financial"],
    "covenant_concerns": ["covenant", "leverage ratio", "coverage ratio", "restricted payments"],
    "open_items": ["pending", "not yet received", "open", "remain"]
}

def split_sources(evidence_text: str) -> List[Dict[str, str]]:
    pattern = r"\[SOURCE\s*(\d+):\s*(.*?)\](.*?)(?=\[SOURCE\s*\d+:|\Z)"
    matches = re.findall(pattern, evidence_text, flags=re.IGNORECASE | re.DOTALL)

    sources = []
    if matches:
        for source_id, title, body in matches:
            sources.append({
                "source_id": f"SOURCE {source_id}",
                "title": title.strip(),
                "text": body.strip()
            })
    else:
        chunks = [c.strip() for c in evidence_text.split("\\n\\n") if c.strip()]
        for idx, chunk in enumerate(chunks, start=1):
            sources.append({
                "source_id": f"SOURCE {idx}",
                "title": "Uploaded Evidence",
                "text": chunk
            })

    return sources

def retrieve_evidence(evidence_text: str, section_name: str, top_k: int = 3) -> List[Dict[str, str]]:
    sources = split_sources(evidence_text)
    keywords = SECTION_KEYWORDS.get(section_name, [])

    scored = []
    for source in sources:
        text_lower = source["text"].lower()
        score = sum(1 for kw in keywords if kw.lower() in text_lower)
        scored.append((score, source))

    scored = sorted(scored, key=lambda x: x[0], reverse=True)
    return [s for score, s in scored[:top_k] if score > 0] or sources[:top_k]

def evidence_citations(evidence_items: List[Dict[str, str]]) -> str:
    return ", ".join([f"{e['source_id']} - {e['title']}" for e in evidence_items])
