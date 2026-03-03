# Changelog: ACC-E5431F80

**Generated**: 2026-03-03T17:53:06.806515+00:00
**v1 Source**: demo_001_peak_fire.txt
**v2 Source**: demo_001_peak_fire.txt

## Summary of Changes

- [MEMO] 'emergency_definition' list updated: ['sprinkler', 'leak', 'fire alarm', 'fire suppression', 'emergency', 'suppression system'] → ['sprinkler', 'fire alarm', 'fire suppression', 'emergency', 'suppression system', 'backflow']
- [MEMO] 'emergency_routing_rules.emergency' list updated: ['512-889-4401', '512-889-4402'] → ['512-889-4401', '512-889-4402', '512-889-4410']
- [MEMO] 'integration_constraints' list updated: ['never create sprinkler jobs in ServiceTrade'] → ['ServiceTrade constraint -- never create sprinkler jobs automatically?\nMike: Correct.']
- [MEMO] 'notes' changed: 'Rule-based extraction from demo call.' → 'v2 merged from demo + onboarding: onboard_001_peak_fire.txt'
- [MEMO] 'services_supported' list updated: ['fire protection', 'fire suppression', 'sprinkler', 'alarm monitoring', 'inspection', 'extinguisher', 'fire alarm', 'suppression system'] → ['fire protection', 'fire suppression', 'sprinkler', 'backflow', 'fire alarm', 'suppression system']
- [SPEC] 'system_prompt' regenerated to reflect onboarding updates

## Memo Diff (v1 → v2)

```json
[
  {
    "path": "emergency_definition",
    "type": "list_changed",
    "old": [
      "sprinkler",
      "leak",
      "fire alarm",
      "fire suppression",
      "emergency",
      "suppression system"
    ],
    "new": [
      "sprinkler",
      "fire alarm",
      "fire suppression",
      "emergency",
      "suppression system",
      "backflow"
    ]
  },
  {
    "path": "emergency_routing_rules.emergency",
    "type": "list_changed",
    "old": [
      "512-889-4401",
      "512-889-4402"
    ],
    "new": [
      "512-889-4401",
      "512-889-4402",
      "512-889-4410"
    ]
  },
  {
    "path": "integration_constraints",
    "type": "list_changed",
    "old": [
      "never create sprinkler jobs in ServiceTrade"
    ],
    "new": [
      "ServiceTrade constraint -- never create sprinkler jobs automatically?\nMike: Correct."
    ]
  },
  {
    "path": "notes",
    "type": "modified",
    "old": "Rule-based extraction from demo call.",
    "new": "v2 merged from demo + onboarding: onboard_001_peak_fire.txt"
  },
  {
    "path": "services_supported",
    "type": "list_changed",
    "old": [
      "fire protection",
      "fire suppression",
      "sprinkler",
      "alarm monitoring",
      "inspection",
      "extinguisher",
      "fire alarm",
      "suppression system"
    ],
    "new": [
      "fire protection",
      "fire suppression",
      "sprinkler",
      "backflow",
      "fire alarm",
      "suppression system"
    ]
  }
]
```

## Agent Spec Diff (v1 → v2)

```json
[]
```

> **Note**: The agent system prompt was fully regenerated to reflect onboarding updates.