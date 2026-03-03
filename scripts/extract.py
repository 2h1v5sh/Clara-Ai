"""
extract.py — Clara Answers Pipeline
Extracts structured Account Memo JSON from a call transcript.
Zero-cost: uses Anthropic free-tier API key or local Ollama as fallback.
"""

import json, os, re, sys
from pathlib import Path
from datetime import datetime

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
MODEL = "claude-3-haiku-20240307"
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "mistral")
USE_LOCAL_LLM = os.environ.get("USE_LOCAL_LLM", "false").lower() == "true"

EXTRACTION_PROMPT = """You are a data extraction assistant for Clara Answers, an AI voice agent platform.

Given the following call transcript, extract a structured JSON object with EXACTLY these fields.
If a field cannot be determined from the transcript, set it to null or an empty list [].
NEVER invent or hallucinate information. Only extract what is explicitly stated.

Required JSON schema:
{
  "account_id": "<derived from company name, snake_case>",
  "company_name": "<string>",
  "contact_name": "<string or null>",
  "contact_email": "<string or null>",
  "contact_phone": "<string or null>",
  "business_hours": {
    "days": "<e.g. Monday-Friday or null>",
    "start": "<e.g. 8:00 AM or null>",
    "end": "<e.g. 5:00 PM or null>",
    "timezone": "<e.g. America/Chicago or null>"
  },
  "office_address": "<string or null>",
  "services_supported": ["<list of services mentioned>"],
  "emergency_definition": ["<list of what counts as an emergency>"],
  "emergency_routing_rules": {
    "primary_contact": "<name/role or null>",
    "primary_phone": "<phone or null>",
    "secondary_contact": "<name/role or null>",
    "secondary_phone": "<phone or null>",
    "order": "<description of call order or null>",
    "fallback": "<what happens if all fail or null>"
  },
  "non_emergency_routing_rules": {
    "action": "<e.g. collect message, schedule callback, etc. or null>",
    "details": "<any specifics or null>"
  },
  "call_transfer_rules": {
    "timeout_seconds": "<number or null>",
    "retries": "<number or null>",
    "transfer_fail_message": "<what agent says if transfer fails or null>"
  },
  "integration_constraints": ["<list of integration rules>"],
  "after_hours_flow_summary": "<brief description or null>",
  "office_hours_flow_summary": "<brief description or null>",
  "questions_or_unknowns": ["<list of unclear or missing items>"],
  "notes": "<any short notes>"
}

Return ONLY valid JSON. No markdown, no explanation.

TRANSCRIPT:
"""

def call_anthropic(transcript):
    import urllib.request
    payload = {
        "model": MODEL,
        "max_tokens": 2000,
        "messages": [{"role": "user", "content": EXTRACTION_PROMPT + transcript}]
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01"
        },
        method="POST"
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read())
    text = data["content"][0]["text"].strip()
    text = re.sub(r"```(?:json)?", "", text).strip().rstrip("`")
    return json.loads(text)

def call_ollama(transcript):
    import urllib.request
    payload = {"model": OLLAMA_MODEL, "prompt": EXTRACTION_PROMPT + transcript, "stream": False}
    req = urllib.request.Request(
        "http://localhost:11434/api/generate",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read())
    text = re.sub(r"```(?:json)?", "", data["response"].strip()).strip().rstrip("`")
    return json.loads(text)

def extract_memo(transcript):
    if USE_LOCAL_LLM:
        print("  [LLM] Local Ollama:", OLLAMA_MODEL)
        return call_ollama(transcript)
    elif ANTHROPIC_API_KEY:
        print("  [LLM] Anthropic API:", MODEL)
        return call_anthropic(transcript)
    else:
        raise RuntimeError("Set ANTHROPIC_API_KEY or USE_LOCAL_LLM=true")

def derive_account_id(memo):
    name = memo.get("company_name") or "unknown"
    slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
    return f"{slug}_{datetime.now().year}"

def extract_from_transcript(transcript_path, output_dir, version="v1"):
    transcript_path = Path(transcript_path)
    transcript = transcript_path.read_text(encoding="utf-8")
    print(f"\n[extract] Processing: {transcript_path.name}")
    memo = extract_memo(transcript)
    if not memo.get("account_id"):
        memo["account_id"] = derive_account_id(memo)
    memo["_version"] = version
    memo["_extracted_at"] = datetime.utcnow().isoformat() + "Z"
    memo["_source_file"] = transcript_path.name
    out = Path(output_dir) / memo["account_id"] / version
    out.mkdir(parents=True, exist_ok=True)
    memo_path = out / "account_memo.json"
    memo_path.write_text(json.dumps(memo, indent=2), encoding="utf-8")
    print(f"  [OK] Saved memo -> {memo_path}")
    return memo

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python extract.py <transcript_file> <output_dir> [version]")
        sys.exit(1)
    version = sys.argv[3] if len(sys.argv) > 3 else "v1"
    result = extract_from_transcript(sys.argv[1], sys.argv[2], version)
    print(json.dumps(result, indent=2))
