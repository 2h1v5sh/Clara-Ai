#!/usr/bin/env python3
"""
Pipeline A: Demo Call Transcript -> Account Memo JSON + Retell Agent Draft Spec (v1)
Uses rule-based extraction + Anthropic Claude API (zero-cost via claude.ai free tier or local)
"""

import json
import re
import sys
import os
import hashlib
from datetime import datetime, timezone
from pathlib import Path

# ── Config ────────────────────────────────────────────────────────────────────
OUTPUTS_ROOT = Path(__file__).parent.parent / "outputs" / "accounts"
CHANGELOG_ROOT = Path(__file__).parent.parent / "changelog"

# ── Helpers ───────────────────────────────────────────────────────────────────

def generate_account_id(company_name: str, call_file: str) -> str:
    """Deterministic account ID from company name or filename."""
    seed = company_name.strip().lower() if company_name else Path(call_file).stem
    return "ACC-" + hashlib.md5(seed.encode()).hexdigest()[:8].upper()


def load_transcript(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def call_llm_extract(transcript: str, system_prompt: str) -> dict:
    """
    Call Claude API for extraction.
    Falls back to rule-based extraction if API unavailable.
    """
    try:
        import urllib.request
        import urllib.error

        payload = {
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 2000,
            "system": system_prompt,
            "messages": [{"role": "user", "content": transcript}]
        }

        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(payload).encode(),
            headers={
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01",
                # API key loaded from env
                "x-api-key": os.environ.get("ANTHROPIC_API_KEY", "")
            },
            method="POST"
        )

        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
            text = data["content"][0]["text"]
            # Strip markdown fences if present
            text = re.sub(r"```json|```", "", text).strip()
            return json.loads(text)

    except Exception as e:
        print(f"  [WARN] LLM call failed ({e}), falling back to rule-based extraction.", file=sys.stderr)
        return None


# ── Rule-based fallback extraction ────────────────────────────────────────────

def rule_extract_hours(text: str) -> dict:
    """Extract business hours using regex heuristics."""
    hours = {
        "days": None,
        "start": None,
        "end": None,
        "timezone": None
    }

    tz_match = re.search(
        r'\b(EST|CST|MST|PST|EDT|CDT|MDT|PDT|Eastern|Central|Mountain|Pacific'
        r'|ET|CT|MT|PT|UTC[+-]\d+)\b', text, re.I)
    if tz_match:
        hours["timezone"] = tz_match.group(0)

    # e.g. "7am to 5pm", "8:00 AM - 6:00 PM"
    time_range = re.search(
        r'(\d{1,2}(?::\d{2})?\s*(?:am|pm))\s*(?:to|-)\s*(\d{1,2}(?::\d{2})?\s*(?:am|pm))',
        text, re.I)
    if time_range:
        hours["start"] = time_range.group(1).strip()
        hours["end"] = time_range.group(2).strip()

    # Days
    day_patterns = [
        r'Monday\s*(?:through|to|-)\s*Friday',
        r'Mon\s*(?:through|to|-)\s*Fri',
        r'Monday\s*(?:through|to|-)\s*Saturday',
        r'Mon\s*(?:through|to|-)\s*Sat',
    ]
    for dp in day_patterns:
        m = re.search(dp, text, re.I)
        if m:
            hours["days"] = m.group(0)
            break

    return hours


def rule_extract_company(text: str) -> str:
    # Look for "I'm with X", "we are X", "company is X", etc.
    patterns = [
        r"(?:this is|I'm with|we are|company(?:\s+name)? is|called|my company)\s+([A-Z][A-Za-z &,.']+(?:LLC|Inc|Corp|Co|Services|Solutions|Protection|Fire|Alarm|HVAC|Electric)?)",
        r"([A-Z][A-Za-z &,.']+(?:LLC|Inc|Corp|Co\.?|Services|Solutions|Protection|Fire|Alarm|HVAC|Electric))",
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            return m.group(1).strip().rstrip(".,")
    return None


def rule_extract_emergency_keywords(text: str) -> list:
    kws = []
    triggers = ["sprinkler", "leak", "fire alarm", "fire suppression", "smoke", "flood",
                "gas leak", "carbon monoxide", "CO alarm", "emergency", "hazmat",
                "suppression system", "backflow", "water flowing"]
    for kw in triggers:
        if re.search(kw, text, re.I):
            kws.append(kw)
    return kws


def rule_extract_address(text: str) -> str:
    m = re.search(r'\d{1,5}\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,?\s*[A-Z]{2}\s+\d{5}', text)
    return m.group(0) if m else None


def rule_extract_services(text: str) -> list:
    service_kws = [
        "fire protection", "fire suppression", "sprinkler", "alarm monitoring",
        "alarm testing", "inspection", "extinguisher", "backflow", "HVAC",
        "electrical", "fire alarm", "suppression system", "emergency service",
        "annual inspection", "5-year inspection", "hood suppression"
    ]
    found = []
    for kw in service_kws:
        if re.search(kw, text, re.I):
            found.append(kw)
    return found


def rule_extract_integration(text: str) -> list:
    constraints = []
    st_patterns = [
        r'(?:never|don\'?t|do not|avoid)\s+(?:create|add|log|enter)\s+\w+\s+(?:jobs?|tickets?|work orders?)\s+in\s+ServiceTrade',
        r'ServiceTrade[^.]*(?:never|don\'?t|restriction|constraint|only)[^.]*\.',
    ]
    for p in st_patterns:
        m = re.search(p, text, re.I)
        if m:
            constraints.append(m.group(0).strip())
    if "ServiceTrade" in text and not constraints:
        # Generic mention
        idx = text.index("ServiceTrade")
        snippet = text[max(0,idx-60):idx+120]
        constraints.append(f"ServiceTrade mentioned: ...{snippet.strip()}...")
    return constraints


def rule_extract_routing(text: str) -> dict:
    routing = {"emergency": [], "non_emergency": None}

    # Phone numbers
    phones = re.findall(r'\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}', text)
    if phones:
        routing["emergency"] = phones[:3]  # first few as escalation chain

    # Non-emergency
    if re.search(r'voicemail|message|call back|schedule|next business day', text, re.I):
        routing["non_emergency"] = "Collect details and schedule callback during business hours"

    return routing


# ── Main extraction ────────────────────────────────────────────────────────────

EXTRACTION_SYSTEM_PROMPT = """
You are a data extraction assistant for Clara Answers, an AI voice agent platform.
You are given a call transcript (demo or onboarding) for a service trade business.

Extract the following fields and return ONLY valid JSON with no preamble or markdown fences:

{
  "company_name": "<string or null>",
  "business_hours": {
    "days": "<e.g. Monday-Friday or null>",
    "start": "<e.g. 8:00 AM or null>",
    "end": "<e.g. 5:00 PM or null>",
    "timezone": "<e.g. CST or null>"
  },
  "office_address": "<string or null>",
  "services_supported": ["<list of services mentioned>"],
  "emergency_definition": ["<list of emergency trigger scenarios mentioned>"],
  "emergency_routing_rules": {
    "primary_contact": "<name/role or null>",
    "phone_chain": ["<phone numbers in order>"],
    "fallback": "<what to do if all fail or null>"
  },
  "non_emergency_routing_rules": "<description or null>",
  "call_transfer_rules": {
    "timeout_seconds": "<number or null>",
    "retries": "<number or null>",
    "message_on_fail": "<string or null>"
  },
  "integration_constraints": ["<e.g. never create sprinkler jobs in ServiceTrade>"],
  "after_hours_flow_summary": "<brief description or null>",
  "office_hours_flow_summary": "<brief description or null>",
  "questions_or_unknowns": ["<genuinely missing critical fields>"],
  "notes": "<short observation about this account>"
}

Rules:
- Only extract what is EXPLICITLY stated. Do not invent or assume.
- If a field is not mentioned, set it to null or empty list.
- For questions_or_unknowns: only flag fields that are critically missing for agent configuration.
- Return ONLY the JSON object.
""".strip()


def extract_memo(transcript: str, call_file: str, source: str = "demo") -> dict:
    """Extract structured memo from transcript. Uses LLM if available, else rule-based."""

    print(f"  Extracting from: {Path(call_file).name} (source={source})")

    extracted = None

    if os.environ.get("ANTHROPIC_API_KEY"):
        extracted = call_llm_extract(transcript, EXTRACTION_SYSTEM_PROMPT)

    if extracted is None:
        print("  [INFO] Using rule-based extraction fallback.")
        company = rule_extract_company(transcript)
        extracted = {
            "company_name": company,
            "business_hours": rule_extract_hours(transcript),
            "office_address": rule_extract_address(transcript),
            "services_supported": rule_extract_services(transcript),
            "emergency_definition": rule_extract_emergency_keywords(transcript),
            "emergency_routing_rules": rule_extract_routing(transcript),
            "non_emergency_routing_rules": "Collect details and schedule callback during business hours" if re.search(r'non.emergency|routine|schedule', transcript, re.I) else None,
            "call_transfer_rules": {
                "timeout_seconds": 60,
                "retries": 1,
                "message_on_fail": "I was unable to reach our on-call team. Please stay on the line and I will make sure someone follows up with you immediately."
            },
            "integration_constraints": rule_extract_integration(transcript),
            "after_hours_flow_summary": None,
            "office_hours_flow_summary": None,
            "questions_or_unknowns": [],
            "notes": f"Rule-based extraction from {source} call."
        }

    account_id = generate_account_id(extracted.get("company_name") or "", call_file)

    memo = {
        "account_id": account_id,
        "source": source,
        "version": "v1" if source == "demo" else "v2",
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "source_file": Path(call_file).name,
        **extracted
    }

    # Ensure questions_or_unknowns is populated for genuinely missing fields
    missing = []
    critical_fields = ["business_hours", "emergency_routing_rules", "services_supported"]
    for field in critical_fields:
        val = memo.get(field)
        if val is None or val == [] or val == {}:
            missing.append(f"Missing: {field}")
        elif isinstance(val, dict):
            if all(v is None for v in val.values()):
                missing.append(f"Missing: {field}")
    if missing and not memo.get("questions_or_unknowns"):
        memo["questions_or_unknowns"] = missing

    return memo
