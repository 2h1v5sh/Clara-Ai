"""
Clara Answers Pipeline — Core Schema Definitions
"""
import uuid
import datetime

def new_account_id():
    return "acct_" + str(uuid.uuid4())[:8]

def timestamp():
    return datetime.datetime.utcnow().isoformat() + "Z"

def empty_account_memo(account_id=None):
    return {
        "account_id": account_id or new_account_id(),
        "company_name": None,
        "business_hours": {
            "days": None,
            "start": None,
            "end": None,
            "timezone": None
        },
        "office_address": None,
        "services_supported": [],
        "emergency_definition": [],
        "emergency_routing_rules": {
            "contacts": [],
            "fallback": None
        },
        "non_emergency_routing_rules": {
            "description": None,
            "contacts": []
        },
        "call_transfer_rules": {
            "timeout_seconds": None,
            "retries": None,
            "message_if_fails": None
        },
        "integration_constraints": [],
        "after_hours_flow_summary": None,
        "office_hours_flow_summary": None,
        "questions_or_unknowns": [],
        "notes": None,
        "_meta": {
            "version": "v1",
            "created_at": timestamp(),
            "updated_at": timestamp(),
            "source": "demo_call"
        }
    }

def empty_retell_agent_spec(account_id=None, version="v1"):
    return {
        "account_id": account_id,
        "agent_name": None,
        "version": version,
        "voice_style": {
            "gender": "female",
            "tone": "professional and empathetic",
            "pace": "moderate"
        },
        "key_variables": {
            "timezone": None,
            "business_hours_start": None,
            "business_hours_end": None,
            "business_days": None,
            "office_address": None,
            "company_name": None,
            "emergency_contacts": []
        },
        "system_prompt": None,
        "tool_invocation_placeholders": [
            "transfer_call",
            "check_business_hours",
            "create_service_ticket"
        ],
        "call_transfer_protocol": {
            "method": "warm_transfer",
            "timeout_seconds": None,
            "announcement": None
        },
        "fallback_protocol": {
            "if_transfer_fails": None,
            "message_to_caller": None
        },
        "_meta": {
            "version": version,
            "created_at": timestamp(),
            "updated_at": timestamp(),
            "source": "pipeline_generated"
        }
    }
