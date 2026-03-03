# Changelog: ACC-6F45A94E

**Generated**: 2026-03-03T17:53:06.816346+00:00
**v1 Source**: demo_003_blaze_guard.txt
**v2 Source**: demo_003_blaze_guard.txt

## Summary of Changes

- [MEMO] 'business_hours.days' changed: 'Monday through Saturday' → 'Monday through Friday'
- [MEMO] 'emergency_definition' list updated: ['fire suppression', 'emergency', 'suppression system'] → ['fire suppression', 'emergency']
- [MEMO] 'emergency_routing_rules.emergency' list updated: ['312-777-8800', '312-777-8801'] → ['312-777-8800', '312-777-8801', '312-777-8899']
- [MEMO] 'notes' changed: 'Rule-based extraction from demo call.' → 'v2 merged from demo + onboarding: onboard_003_blaze_guard.txt'
- [MEMO] 'services_supported' list updated: ['fire suppression', 'inspection', 'extinguisher', 'suppression system', 'hood suppression'] → ['fire suppression', 'extinguisher']
- [SPEC] 'key_variables.business_hours_days' changed: 'Monday through Saturday' → 'Monday through Friday'
- [SPEC] 'system_prompt' regenerated to reflect onboarding updates

## Memo Diff (v1 → v2)

```json
[
  {
    "path": "business_hours.days",
    "type": "modified",
    "old": "Monday through Saturday",
    "new": "Monday through Friday"
  },
  {
    "path": "emergency_definition",
    "type": "list_changed",
    "old": [
      "fire suppression",
      "emergency",
      "suppression system"
    ],
    "new": [
      "fire suppression",
      "emergency"
    ]
  },
  {
    "path": "emergency_routing_rules.emergency",
    "type": "list_changed",
    "old": [
      "312-777-8800",
      "312-777-8801"
    ],
    "new": [
      "312-777-8800",
      "312-777-8801",
      "312-777-8899"
    ]
  },
  {
    "path": "non_emergency_routing_rules",
    "type": "type_change",
    "old": "None",
    "new": "'Collect details and schedule callback during business hours'"
  },
  {
    "path": "notes",
    "type": "modified",
    "old": "Rule-based extraction from demo call.",
    "new": "v2 merged from demo + onboarding: onboard_003_blaze_guard.txt"
  },
  {
    "path": "services_supported",
    "type": "list_changed",
    "old": [
      "fire suppression",
      "inspection",
      "extinguisher",
      "suppression system",
      "hood suppression"
    ],
    "new": [
      "fire suppression",
      "extinguisher"
    ]
  }
]
```

## Agent Spec Diff (v1 → v2)

```json
[
  {
    "path": "key_variables.business_hours_days",
    "type": "modified",
    "old": "Monday through Saturday",
    "new": "Monday through Friday"
  }
]
```

> **Note**: The agent system prompt was fully regenerated to reflect onboarding updates.