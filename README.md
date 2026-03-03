# Clara Answers - Automation Pipeline

Converts demo and onboarding call transcripts into versioned Retell agent configurations. Zero cost. Fully reproducible.

## Architecture

Transcript (.txt or .json)
  -> extract_memo.py (LLM if API key set, else rule-based fallback)
  -> account_memo.json (v1 from demo, v2 from onboarding)
  -> generate_agent_spec.py
  -> agent_spec.json (Retell-ready prompt + config)
  -> changelog.py (Pipeline B only)
  -> changes.json + changes.md

Orchestration: n8n (Docker) or direct CLI
Storage: Local JSON files in outputs/accounts/<account_id>/v1 and v2
Task tracking: task.json per account

## Quick Start

```bash
# All demo calls -> v1
python3 scripts/pipeline.py --demo data/demo_calls/

# All onboarding calls -> v2
python3 scripts/pipeline.py --onboard data/onboarding_calls/

# Full batch (all 10 files)
python3 scripts/pipeline.py --all
```

## n8n Docker Setup

```bash
docker compose up -d
# Open http://localhost:5678
# Import: Settings -> Import from file -> workflows/clara_pipeline_n8n.json
# Batch: POST http://localhost:5678/webhook/run-all
```

## Environment Variables

ANTHROPIC_API_KEY (optional) - enables Claude LLM extraction.
Without it, rule-based regex extraction is used (zero cost).

## Plugging In Dataset Files

1. Place demo transcripts (.txt) into data/demo_calls/
2. Place onboarding transcripts (.txt) into data/onboarding_calls/
3. Run: python3 scripts/pipeline.py --all

Account IDs are deterministic MD5 hashes of company name.
Same company across demo and onboarding auto-merges.

## LLM Zero-Cost Strategy

Default: Rule-based extraction, zero cost, zero dependencies.
With Claude API: Free on Claude.ai free tier within usage limits.
Local option: Replace call_llm_extract() with Ollama (llama3) - fully free.

## Retell Manual Import

1. Log in at https://retell.ai
2. Create new agent
3. Paste system_prompt from agent_spec.json
4. Set greeting_message
5. Configure voice_style and transfer phone numbers
6. Enable agent

## Idempotency

Pipeline A: re-run overwrites v1 only.
Pipeline B: re-run overwrites v2 only, never touches v1.
account_id is deterministic across runs.

## Known Limitations

1. Rule-based extraction may miss fields in unusual transcript formats.
2. Company name must be consistent across demo and onboarding for auto-matching.
3. Audio transcription not included - use Whisper locally for audio files.
4. Task tracker writes task.json - real Asana requires API key.

## Production Improvements

- Supabase for structured queryable storage
- Retell API for programmatic agent create/update
- Asana API for real task management
- Whisper transcription for audio input
- Web dashboard for reviewing and approving outputs
- Confidence scores on extracted fields
- Conflict resolution UI for v2 overrides
- Slack/email notifications on completion
