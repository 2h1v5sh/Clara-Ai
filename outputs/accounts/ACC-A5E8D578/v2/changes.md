# Changelog: ACC-A5E8D578

**Generated**: 2026-03-03T17:53:06.811306+00:00
**v1 Source**: None
**v2 Source**: onboard_002_guardian_alarm.txt

## Summary of Changes

- [MEMO] 'account_id' added: 'ACC-A5E8D578'
- [MEMO] 'after_hours_flow_summary' added: None
- [MEMO] 'business_hours' added: {'days': 'Monday through Friday', 'start': '8am', 'end': '6pm', 'timezone': 'Mountain'}
- [MEMO] 'call_transfer_rules' added: {'timeout_seconds': 60, 'retries': 1, 'message_on_fail': 'I was unable to reach our on-call team. Please stay on the line and I will make sure someone follows up with you immediately.'}
- [MEMO] 'company_name' added: "Denver's most trusted alarm company. Just add a professional tagline"
- [MEMO] 'emergency_definition' added: ['emergency']
- [MEMO] 'emergency_routing_rules' added: {'emergency': ['720-555-0101', '720-555-0102', '720-555-0103'], 'non_emergency': 'Collect details and schedule callback during business hours'}
- [MEMO] 'integration_constraints' added: []
- [MEMO] 'non_emergency_routing_rules' added: 'Collect details and schedule callback during business hours'
- [MEMO] 'notes' added: 'Rule-based extraction from onboarding call.'
- [MEMO] 'office_address' added: None
- [MEMO] 'office_hours_flow_summary' added: None
- [MEMO] 'questions_or_unknowns' added: ['Missing: services_supported']
- [MEMO] 'services_supported' added: []

## Memo Diff (v1 → v2)

```json
[
  {
    "path": "account_id",
    "type": "added",
    "old": null,
    "new": "ACC-A5E8D578"
  },
  {
    "path": "after_hours_flow_summary",
    "type": "added",
    "old": null,
    "new": null
  },
  {
    "path": "business_hours",
    "type": "added",
    "old": null,
    "new": {
      "days": "Monday through Friday",
      "start": "8am",
      "end": "6pm",
      "timezone": "Mountain"
    }
  },
  {
    "path": "call_transfer_rules",
    "type": "added",
    "old": null,
    "new": {
      "timeout_seconds": 60,
      "retries": 1,
      "message_on_fail": "I was unable to reach our on-call team. Please stay on the line and I will make sure someone follows up with you immediately."
    }
  },
  {
    "path": "company_name",
    "type": "added",
    "old": null,
    "new": "Denver's most trusted alarm company. Just add a professional tagline"
  },
  {
    "path": "emergency_definition",
    "type": "added",
    "old": null,
    "new": [
      "emergency"
    ]
  },
  {
    "path": "emergency_routing_rules",
    "type": "added",
    "old": null,
    "new": {
      "emergency": [
        "720-555-0101",
        "720-555-0102",
        "720-555-0103"
      ],
      "non_emergency": "Collect details and schedule callback during business hours"
    }
  },
  {
    "path": "integration_constraints",
    "type": "added",
    "old": null,
    "new": []
  },
  {
    "path": "non_emergency_routing_rules",
    "type": "added",
    "old": null,
    "new": "Collect details and schedule callback during business hours"
  },
  {
    "path": "notes",
    "type": "added",
    "old": null,
    "new": "Rule-based extraction from onboarding call."
  },
  {
    "path": "office_address",
    "type": "added",
    "old": null,
    "new": null
  },
  {
    "path": "office_hours_flow_summary",
    "type": "added",
    "old": null,
    "new": null
  },
  {
    "path": "questions_or_unknowns",
    "type": "added",
    "old": null,
    "new": [
      "Missing: services_supported"
    ]
  },
  {
    "path": "services_supported",
    "type": "added",
    "old": null,
    "new": []
  }
]
```

## Agent Spec Diff (v1 → v2)

```json
[
  {
    "path": "account_id",
    "type": "added",
    "old": null,
    "new": "ACC-A5E8D578"
  },
  {
    "path": "agent_name",
    "type": "added",
    "old": null,
    "new": "Clara - Denver's most trusted alarm company. Just add a professional tagline"
  },
  {
    "path": "call_transfer_protocol",
    "type": "added",
    "old": null,
    "new": {
      "method": "warm_transfer",
      "timeout_seconds": 60,
      "retries": 1,
      "announce_to_recipient": true,
      "announce_message": "Connecting you to a Denver's most trusted alarm company. Just add a professional tagline team member now. Please hold.",
      "phone_chain": []
    }
  },
  {
    "path": "fallback_protocol",
    "type": "added",
    "old": null,
    "new": {
      "trigger": "transfer_failure",
      "action": "take_message",
      "message": "I was unable to reach our on-call team. Please stay on the line and I will make sure someone follows up with you immediately.",
      "collect_fields": [
        "name",
        "phone",
        "address_if_emergency",
        "issue_description"
      ]
    }
  },
  {
    "path": "greeting_message",
    "type": "added",
    "old": null,
    "new": "Thank you for calling Denver's most trusted alarm company. Just add a professional tagline, this is Clara, how can I help you today?"
  },
  {
    "path": "key_variables",
    "type": "added",
    "old": null,
    "new": {
      "company_name": "Denver's most trusted alarm company. Just add a professional tagline",
      "timezone": "Mountain",
      "business_hours_start": "8am",
      "business_hours_end": "6pm",
      "business_hours_days": "Monday through Friday",
      "office_address": null,
      "emergency_phone_primary": null,
      "emergency_phone_secondary": null,
      "transfer_timeout_seconds": 60
    }
  },
  {
    "path": "retell_import_instructions",
    "type": "added",
    "old": null,
    "new": {
      "step1": "Log into Retell dashboard at https://retell.ai",
      "step2": "Create a new agent",
      "step3": "Paste the 'system_prompt' field into the Agent Prompt box",
      "step4": "Set the greeting message",
      "step5": "Configure voice settings from 'voice_style'",
      "step6": "Set up phone number transfer using 'call_transfer_protocol.phone_chain'",
      "step7": "Enable the agent"
    }
  },
  {
    "path": "tool_invocation_placeholders",
    "type": "added",
    "old": null,
    "new": [
      {
        "name": "transfer_call",
        "description": "Transfers caller to target phone number",
        "visible_to_caller": false
      },
      {
        "name": "create_ticket",
        "description": "Creates a service ticket in backend system",
        "visible_to_caller": false
      },
      {
        "name": "check_business_hours",
        "description": "Checks current time vs business hours",
        "visible_to_caller": false
      }
    ]
  },
  {
    "path": "voice_style",
    "type": "added",
    "old": null,
    "new": {
      "voice_id": "11labs-dorothy",
      "speed": 1.0,
      "responsiveness": 1.0,
      "interruption_sensitivity": 0.7,
      "ambient_sound": "off"
    }
  }
]
```

> **Note**: The agent system prompt was fully regenerated to reflect onboarding updates.