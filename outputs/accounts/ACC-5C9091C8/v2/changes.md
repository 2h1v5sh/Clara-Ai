# Changelog: ACC-5C9091C8

**Generated**: 2026-03-03T17:53:06.822550+00:00
**v1 Source**: demo_004_integrity_fire.txt
**v2 Source**: demo_004_integrity_fire.txt

## Summary of Changes

- [MEMO] 'emergency_definition' list updated: ['sprinkler', 'fire alarm', 'emergency'] → ['sprinkler', 'fire alarm', 'smoke', 'emergency']
- [MEMO] 'emergency_routing_rules.emergency' list updated: ['214-900-3300', '214-900-3399'] → ['214-900-3300', '214-900-3399', '214-900-3310']
- [MEMO] 'integration_constraints' list updated: ['ServiceTrade mentioned: ...00-3399.\nSales Rep: Any integration systems?\nSandra: We use ServiceTrade. Sprinkler jobs are fine to log but we do not want alarm panel trouble tickets created automatically, those...'] → ['ServiceTrade constraint: do not create alarm panel trouble tickets automatically?\nSandra: Correct.']
- [MEMO] 'notes' changed: 'Rule-based extraction from demo call.' → 'v2 merged from demo + onboarding: onboard_004_integrity_fire.txt'
- [MEMO] 'services_supported' list updated: ['sprinkler', 'inspection', 'fire alarm'] → ['sprinkler', 'fire alarm']
- [SPEC] 'system_prompt' regenerated to reflect onboarding updates

## Memo Diff (v1 → v2)

```json
[
  {
    "path": "emergency_definition",
    "type": "list_changed",
    "old": [
      "sprinkler",
      "fire alarm",
      "emergency"
    ],
    "new": [
      "sprinkler",
      "fire alarm",
      "smoke",
      "emergency"
    ]
  },
  {
    "path": "emergency_routing_rules.emergency",
    "type": "list_changed",
    "old": [
      "214-900-3300",
      "214-900-3399"
    ],
    "new": [
      "214-900-3300",
      "214-900-3399",
      "214-900-3310"
    ]
  },
  {
    "path": "integration_constraints",
    "type": "list_changed",
    "old": [
      "ServiceTrade mentioned: ...00-3399.\nSales Rep: Any integration systems?\nSandra: We use ServiceTrade. Sprinkler jobs are fine to log but we do not want alarm panel trouble tickets created automatically, those..."
    ],
    "new": [
      "ServiceTrade constraint: do not create alarm panel trouble tickets automatically?\nSandra: Correct."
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
    "new": "v2 merged from demo + onboarding: onboard_004_integrity_fire.txt"
  },
  {
    "path": "services_supported",
    "type": "list_changed",
    "old": [
      "sprinkler",
      "inspection",
      "fire alarm"
    ],
    "new": [
      "sprinkler",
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