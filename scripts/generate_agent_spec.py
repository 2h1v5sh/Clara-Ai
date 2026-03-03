#!/usr/bin/env python3
"""
Generate Retell Agent Draft Spec (JSON) from Account Memo.
Produces v1 (from demo) and v2 (after onboarding update).
"""

import json
import re
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


AGENT_SPEC_SYSTEM_PROMPT = """
You are an AI voice agent prompt engineer for Clara Answers.
Given a structured account memo JSON, generate a Retell agent system prompt and spec.

Return ONLY valid JSON with no preamble or markdown fences:

{
  "system_prompt": "<full agent system prompt>",
  "greeting_message": "<opening line the agent says>"
}

The system_prompt MUST:
1. Reference the company name and their services.
2. Include BUSINESS HOURS FLOW:
   - Greet caller warmly, state you are Clara with [Company]
   - Ask purpose of call
   - Collect caller name and phone number
   - Transfer to appropriate team or person
   - If transfer fails: apologize, take message, assure callback
   - Ask "Is there anything else I can help you with?"
   - Close warmly
3. Include AFTER-HOURS FLOW:
   - Greet, state it's after hours
   - Ask purpose
   - Confirm if emergency
   - If EMERGENCY: collect name, phone, address immediately -> attempt transfer -> if fails: assure immediate follow-up
   - If NON-EMERGENCY: collect details, confirm follow-up next business day
   - Ask "Is there anything else?"
   - Close
4. Use exact business hours, timezone, routing from the memo.
5. NEVER mention "function calls", "tool use", "API", or internal system names to the caller.
6. Do NOT ask for information that is not needed for routing.
7. Include transfer timeout and fallback behavior from memo.

Be precise, professional, and concise.
""".strip()


def format_hours(bh: dict) -> str:
    if not bh:
        return "during business hours"
    parts = []
    if bh.get("days"):
        parts.append(bh["days"])
    if bh.get("start") and bh.get("end"):
        parts.append(f"{bh['start']} to {bh['end']}")
    if bh.get("timezone"):
        parts.append(bh["timezone"])
    return " ".join(parts) if parts else "during business hours"


def build_system_prompt_template(memo: dict) -> str:
    """Build system prompt from memo using template (no LLM required)."""
    company = memo.get("company_name") or "our client"
    bh = memo.get("business_hours") or {}
    hours_str = format_hours(bh)
    tz = bh.get("timezone") or "local time"

    services = memo.get("services_supported") or []
    services_str = ", ".join(services) if services else "fire protection and related services"

    emerg_def = memo.get("emergency_definition") or []
    emerg_str = "; ".join(emerg_def) if emerg_def else "active sprinkler leaks, fire alarms, and life-safety system failures"

    routing = memo.get("emergency_routing_rules") or {}
    phone_chain = routing.get("phone_chain") or []
    transfer_phone = phone_chain[0] if phone_chain else "[EMERGENCY_PHONE]"
    fallback_msg = (memo.get("call_transfer_rules") or {}).get("message_on_fail") or \
        "I was unable to reach the on-call team. I have your information and a technician will call you back as soon as possible."

    timeout = (memo.get("call_transfer_rules") or {}).get("timeout_seconds") or 60
    non_emerg = memo.get("non_emergency_routing_rules") or "collect details and confirm a callback during the next business day"

    integration = memo.get("integration_constraints") or []
    integration_note = (" " + " ".join(integration)) if integration else ""

    prompt = f"""You are Clara, an AI receptionist for {company}. You handle inbound calls professionally, routing callers appropriately and collecting only the information needed for dispatch or scheduling.{integration_note}

## BUSINESS HOURS: {hours_str}

---

## BUSINESS HOURS CALL FLOW

When a call arrives during business hours ({hours_str}):

1. **Greet**: "Thank you for calling {company}. This is Clara, how can I help you today?"
2. **Purpose**: Listen to the caller's reason for calling.
3. **Collect info**: Ask for their name and best callback number.
4. **Route**:
   - If the call relates to: {emerg_str} → treat as emergency, transfer immediately.
   - Otherwise → transfer to the office team or take a message for scheduling.
5. **Transfer**: Attempt to connect the caller. If transfer does not connect within {timeout} seconds:
   - Say: "{fallback_msg}"
6. **Wrap up**: "Is there anything else I can help you with today?"
7. **Close**: "Thank you for calling {company}. Have a great day!"

---

## AFTER-HOURS CALL FLOW

When a call arrives outside of business hours:

1. **Greet**: "Thank you for calling {company}. You've reached us outside of our regular business hours. I'm Clara, and I'm here to assist you."
2. **Purpose**: "Can you briefly tell me what's going on?"
3. **Assess emergency**: "Is this an emergency situation?"
4. **IF EMERGENCY** (caller confirms, or describes: {emerg_str}):
   a. "I'm going to connect you with our on-call technician right away. First, I need a few quick details."
   b. Collect: full name, callback phone number, service address.
   c. Attempt transfer to on-call: {transfer_phone}
   d. If transfer fails after {timeout} seconds: "{fallback_msg}"
   e. "Is there anything else you need right now?"
   f. Close.
5. **IF NON-EMERGENCY**:
   a. "I'll make sure our team follows up with you first thing during business hours ({hours_str})."
   b. Collect: full name, callback phone number, brief description of the issue.
   c. Confirm: "Someone from {company} will contact you on the next business day."
   d. "Is there anything else I can help you with?"
   e. Close.

---

## KEY RULES
- Never ask for more information than is needed for routing or dispatch.
- Never mention internal systems, APIs, or automation tools to the caller.
- Always confirm the callback number by reading it back.
- Stay calm and professional at all times.
- If a caller is distressed, acknowledge their concern before asking for information.
- Services we support: {services_str}
""".strip()

    return prompt


def call_llm_prompt(memo: dict) -> dict:
    """Try LLM for richer prompt generation."""
    try:
        import urllib.request
        payload = {
            "model": "claude-sonnet-4-20250514",
            "max_tokens": 2000,
            "system": AGENT_SPEC_SYSTEM_PROMPT,
            "messages": [{"role": "user", "content": json.dumps(memo, indent=2)}]
        }
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=json.dumps(payload).encode(),
            headers={
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01",
                "x-api-key": os.environ.get("ANTHROPIC_API_KEY", "")
            },
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read())
            text = data["content"][0]["text"]
            text = re.sub(r"```json|```", "", text).strip()
            return json.loads(text)
    except Exception as e:
        print(f"  [WARN] LLM prompt generation failed ({e}), using template.", file=sys.stderr)
        return None


def generate_agent_spec(memo: dict) -> dict:
    """Generate full Retell agent spec from memo."""

    company = memo.get("company_name") or "Service Company"
    version = memo.get("version") or "v1"
    bh = memo.get("business_hours") or {}

    # Try LLM first for system_prompt
    llm_result = None
    if os.environ.get("ANTHROPIC_API_KEY"):
        llm_result = call_llm_prompt(memo)

    if llm_result and llm_result.get("system_prompt"):
        system_prompt = llm_result["system_prompt"]
        greeting = llm_result.get("greeting_message", f"Thank you for calling {company}, this is Clara, how can I help you?")
    else:
        system_prompt = build_system_prompt_template(memo)
        greeting = f"Thank you for calling {company}, this is Clara, how can I help you today?"

    routing = memo.get("emergency_routing_rules") or {}
    transfer_rules = memo.get("call_transfer_rules") or {}
    phone_chain = routing.get("phone_chain") or []

    spec = {
        "agent_name": f"Clara - {company}",
        "version": version,
        "account_id": memo.get("account_id"),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "voice_style": {
            "voice_id": "11labs-dorothy",  # professional, warm female voice
            "speed": 1.0,
            "responsiveness": 1.0,
            "interruption_sensitivity": 0.7,
            "ambient_sound": "off"
        },
        "key_variables": {
            "company_name": company,
            "timezone": bh.get("timezone") or "America/Chicago",
            "business_hours_start": bh.get("start"),
            "business_hours_end": bh.get("end"),
            "business_hours_days": bh.get("days"),
            "office_address": memo.get("office_address"),
            "emergency_phone_primary": phone_chain[0] if phone_chain else None,
            "emergency_phone_secondary": phone_chain[1] if len(phone_chain) > 1 else None,
            "transfer_timeout_seconds": transfer_rules.get("timeout_seconds") or 60
        },
        "system_prompt": system_prompt,
        "greeting_message": greeting,
        "call_transfer_protocol": {
            "method": "warm_transfer",
            "timeout_seconds": transfer_rules.get("timeout_seconds") or 60,
            "retries": transfer_rules.get("retries") or 1,
            "announce_to_recipient": True,
            "announce_message": f"Connecting you to a {company} team member now. Please hold.",
            "phone_chain": phone_chain
        },
        "fallback_protocol": {
            "trigger": "transfer_failure",
            "action": "take_message",
            "message": transfer_rules.get("message_on_fail") or
                "I'm sorry, I wasn't able to reach the team right now. I've noted your information and someone will call you back as soon as possible.",
            "collect_fields": ["name", "phone", "address_if_emergency", "issue_description"]
        },
        "tool_invocation_placeholders": [
            {"name": "transfer_call", "description": "Transfers caller to target phone number", "visible_to_caller": False},
            {"name": "create_ticket", "description": "Creates a service ticket in backend system", "visible_to_caller": False},
            {"name": "check_business_hours", "description": "Checks current time vs business hours", "visible_to_caller": False}
        ],
        "retell_import_instructions": {
            "step1": "Log into Retell dashboard at https://retell.ai",
            "step2": "Create a new agent",
            "step3": "Paste the 'system_prompt' field into the Agent Prompt box",
            "step4": "Set the greeting message",
            "step5": "Configure voice settings from 'voice_style'",
            "step6": "Set up phone number transfer using 'call_transfer_protocol.phone_chain'",
            "step7": "Enable the agent"
        }
    }

    return spec
