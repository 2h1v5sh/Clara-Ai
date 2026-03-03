#!/usr/bin/env python3
"""
Clara Answers - Main Pipeline Runner

Pipeline A: Demo Transcript -> Account Memo v1 + Agent Spec v1
Pipeline B: Onboarding Transcript -> Account Memo v2 + Agent Spec v2 + Changelog

Usage:
  python pipeline.py --demo data/demo_calls/
  python pipeline.py --onboard data/onboarding_calls/
  python pipeline.py --all
"""

import argparse, json, sys, os, logging
from pathlib import Path
from datetime import datetime, timezone

sys.path.insert(0, str(Path(__file__).parent))
from extract_memo import extract_memo
from generate_agent_spec import generate_agent_spec
from changelog import generate_changelog, render_changelog_md

ROOT = Path(__file__).parent.parent
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout),
              logging.FileHandler(ROOT / "pipeline.log", mode="a")]
)
log = logging.getLogger("clara-pipeline")

OUTPUTS = ROOT / "outputs" / "accounts"
CHANGELOG_DIR = ROOT / "changelog"
OUTPUTS.mkdir(parents=True, exist_ok=True)
CHANGELOG_DIR.mkdir(parents=True, exist_ok=True)


def resolve_inputs(path_arg):
    p = Path(path_arg)
    if p.is_file(): return [p]
    if p.is_dir():
        files = sorted(p.glob("*.txt")) + sorted(p.glob("*.md")) + sorted(p.glob("*.json"))
        if not files: log.warning(f"No files found in {p}")
        return files
    log.error(f"Path not found: {path_arg}")
    return []


def load_file(path):
    if path.suffix == ".json":
        with open(path) as f: return json.dumps(json.load(f), indent=2)
    with open(path, encoding="utf-8") as f: return f.read()


def save_json(data, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: json.dump(data, f, indent=2, ensure_ascii=False)
    log.info(f"  Saved: {path.relative_to(ROOT)}")


def load_json(path):
    with open(path, encoding="utf-8") as f: return json.load(f)


def acct_dir(account_id, version):
    return OUTPUTS / account_id / version


def merge_memos(v1, v2):
    if not v1: return v2
    merged = dict(v1)
    for key, v2v in v2.items():
        if key in ("account_id","version","source","source_file","extracted_at"): continue
        v1v = v1.get(key)
        if v2v is None or v2v == [] or v2v == {}: pass
        elif isinstance(v2v, dict):
            base = dict(v1v) if isinstance(v1v, dict) else {}
            for sk, sv in v2v.items():
                if sv is not None: base[sk] = sv
            merged[key] = base
        else:
            merged[key] = v2v
    # Reconcile unknowns
    all_u = list(dict.fromkeys((v1.get("questions_or_unknowns") or []) + (v2.get("questions_or_unknowns") or [])))
    still = [u for u in all_u if not merged.get(u.replace("Missing: ","").strip())]
    merged["questions_or_unknowns"] = still
    merged["notes"] = f"v2 merged from demo + onboarding: {v2.get('source_file','?')}"
    return merged


def run_pipeline_a(path):
    log.info(f"[A] {path.name}")
    memo = extract_memo(load_file(path), str(path), source="demo")
    aid = memo["account_id"]
    spec = generate_agent_spec(memo)
    d = acct_dir(aid, "v1")
    save_json(memo, d/"account_memo.json")
    save_json(spec, d/"agent_spec.json")
    task = {
        "task_id": f"TASK-{aid}", "account_id": aid,
        "company_name": memo.get("company_name") or "Unknown",
        "status": "Demo processed - awaiting onboarding",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "assigned_to": "onboarding_team",
        "open_questions": memo.get("questions_or_unknowns") or []
    }
    save_json(task, d/"task.json")
    log.info(f"[A] DONE {aid} ({memo.get('company_name')})")
    return {"account_id": aid, "memo": memo, "spec": spec}


def run_pipeline_b(path):
    log.info(f"[B] {path.name}")
    v2_raw = extract_memo(load_file(path), str(path), source="onboarding")
    v2_raw["version"] = "v2"
    aid = v2_raw["account_id"]
    d1 = acct_dir(aid, "v1")
    v1m = load_json(d1/"account_memo.json") if (d1/"account_memo.json").exists() else {}
    v1s = load_json(d1/"agent_spec.json") if (d1/"agent_spec.json").exists() else {}
    if not v1m: log.warning(f"  No v1 found for {aid}")
    merged = merge_memos(v1m, v2_raw)
    merged["version"] = "v2"
    merged["account_id"] = aid
    v2s = generate_agent_spec(merged)
    v2s["version"] = "v2"
    d2 = acct_dir(aid, "v2")
    save_json(merged, d2/"account_memo.json")
    save_json(v2s, d2/"agent_spec.json")
    cl = generate_changelog(v1m, merged, v1s, v2s, aid)
    save_json(cl, d2/"changes.json")
    (d2/"changes.md").write_text(render_changelog_md(cl), encoding="utf-8")
    save_json(cl, CHANGELOG_DIR/f"{aid}_changes.json")
    tp = d1/"task.json"
    task = load_json(tp) if tp.exists() else {"task_id": f"TASK-{aid}"}
    task["status"] = "Onboarding complete - agent v2 ready"
    task["onboarding_completed_at"] = datetime.now(timezone.utc).isoformat()
    if tp.exists(): save_json(task, tp)
    log.info(f"[B] DONE {aid} ({merged.get('company_name')})")
    return {"account_id": aid, "memo": merged, "spec": v2s, "changelog": cl}


def run_batch(demo_paths, onboard_paths):
    results = {"pipeline_a": [], "pipeline_b": [], "errors": []}
    for p in demo_paths:
        try:
            r = run_pipeline_a(p)
            results["pipeline_a"].append({"file": p.name, "account_id": r["account_id"], "status": "ok"})
        except Exception as e:
            log.error(f"[A] FAILED {p.name}: {e}", exc_info=True)
            results["errors"].append({"file": str(p), "pipeline": "A", "error": str(e)})
    for p in onboard_paths:
        try:
            r = run_pipeline_b(p)
            results["pipeline_b"].append({"file": p.name, "account_id": r["account_id"], "status": "ok"})
        except Exception as e:
            log.error(f"[B] FAILED {p.name}: {e}", exc_info=True)
            results["errors"].append({"file": str(p), "pipeline": "B", "error": str(e)})
    return results


def main():
    parser = argparse.ArgumentParser(description="Clara Answers Pipeline")
    parser.add_argument("--demo", help="Demo transcript file or directory")
    parser.add_argument("--onboard", help="Onboarding transcript file or directory")
    parser.add_argument("--all", action="store_true", help="Run both from data/ dirs")
    args = parser.parse_args()
    demo_paths, onboard_paths = [], []
    if args.all:
        demo_paths = resolve_inputs("data/demo_calls")
        onboard_paths = resolve_inputs("data/onboarding_calls")
    else:
        if args.demo: demo_paths = resolve_inputs(args.demo)
        if args.onboard: onboard_paths = resolve_inputs(args.onboard)
    if not demo_paths and not onboard_paths:
        parser.print_help(); sys.exit(1)
    results = run_batch(demo_paths, onboard_paths)
    sp = ROOT / "outputs" / "run_summary.json"
    save_json({"run_at": datetime.now(timezone.utc).isoformat(), **results}, sp)
    print(f"\n{'='*60}\nRUN SUMMARY\n{'='*60}")
    print(f"  Pipeline A: {len(results['pipeline_a'])} OK")
    print(f"  Pipeline B: {len(results['pipeline_b'])} OK")
    print(f"  Errors:     {len(results['errors'])}")
    for e in results["errors"]: print(f"  ERROR [{e['pipeline']}] {e['file']}: {e['error']}")
    print(f"\n  Outputs -> {OUTPUTS}\n{'='*60}")

if __name__ == "__main__":
    main()
