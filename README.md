# CreditMemo AI

CreditMemo AI is an LLM-style investment memo generation system that converts structured deal data and retrieved document evidence into controlled, review-ready credit memo drafts.

## Problem
Investment analysts spend hours preparing:
- investment summaries
- credit memos
- IC proposal drafts
- risk sections
- covenant concerns
- financial highlights

Manual drafting is slow, inconsistent, and difficult to control.

## Solution
CreditMemo AI takes structured deal data plus source document evidence and generates a credit memo-style output with:
- source-grounded sections
- confidence scores
- risk flags
- reviewer approval workflow
- hallucination guardrails
- required human-review status
- downloadable memo and JSON outputs

## Core Features
- Structured deal input
- Source evidence input / upload
- Credit strengths generation
- Key risks generation
- Financial highlights
- Covenant concerns
- Recommendation draft
- Source citation mapping
- Confidence score calculation
- Reviewer approval controls
- Downloadable IC memo

## Run Locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

## Tech Stack
Python, Streamlit, Pandas, rule-based retrieval simulation, structured generation, human review controls.

## Portfolio Positioning
Developed CreditMemo AI, an LLM-enabled credit memo generation system that converts structured deal data and retrieved document evidence into investment summaries, risk sections, credit highlights, and IC proposal drafts with source-grounded outputs and review controls.
