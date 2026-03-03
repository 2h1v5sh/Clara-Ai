# Changelog: ACC-CD4AE90D

**Generated**: 2026-03-03T17:53:06.829719+00:00
**v1 Source**: demo_005_sentinel_hvac.txt
**v2 Source**: demo_005_sentinel_hvac.txt

## Summary of Changes

- [MEMO] 'emergency_definition' list updated: ['fire alarm', 'fire suppression', 'emergency', 'suppression system'] → ['fire alarm', 'fire suppression', 'smoke', 'emergency']
- [MEMO] 'emergency_routing_rules.emergency' list updated: ['602-444-7777', '602-444-7778'] → ['602-444-7777', '602-444-7778', '602-444-9999']
- [MEMO] 'notes' changed: 'Rule-based extraction from demo call.' → 'v2 merged from demo + onboarding: onboard_005_sentinel_hvac.txt'
- [MEMO] 'services_supported' list updated: ['fire suppression', 'alarm monitoring', 'HVAC', 'fire alarm', 'suppression system'] → ['fire suppression', 'HVAC', 'fire alarm']
- [SPEC] 'system_prompt' regenerated to reflect onboarding updates

## Memo Diff (v1 → v2)

```json
[
  {
    "path": "emergency_definition",
    "type": "list_changed",
    "old": [
      "fire alarm",
      "fire suppression",
      "emergency",
      "suppression system"
    ],
    "new": [
      "fire alarm",
      "fire suppression",
      "smoke",
      "emergency"
    ]
  },
  {
    "path": "emergency_routing_rules.emergency",
    "type": "list_changed",
    "old": [
      "602-444-7777",
      "602-444-7778"
    ],
    "new": [
      "602-444-7777",
      "602-444-7778",
      "602-444-9999"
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
    "new": "v2 merged from demo + onboarding: onboard_005_sentinel_hvac.txt"
  },
  {
    "path": "services_supported",
    "type": "list_changed",
    "old": [
      "fire suppression",
      "alarm monitoring",
      "HVAC",
      "fire alarm",
      "suppression system"
    ],
    "new": [
      "fire suppression",
      "HVAC",
      "fire alarm"
    ]
  }
]
```

## Agent Spec Diff (v1 → v2)

```json
[]
```

> **Note**: The agent system prompt was fully regenerated to reflect onboarding updates.