#!/usr/bin/env python3
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNTIME_DIR = ROOT / "runtime"
TELEMETRY_LOG = RUNTIME_DIR / "telemetry.jsonl"

def log_event(
    task_id: str,
    risk: str,
    workflow: str,
    files_changed: list,
    verification_commands: list,
    verification_result: str,
    human_gates: int = 0,
    retries: int = 0,
    outcome: str = "COMPLETE",
    elapsed_seconds: float = 0.0,
    model: str = "unknown"
):
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "task_id": task_id,
        "risk": risk.upper(),
        "workflow": workflow,
        "files_changed": files_changed,
        "verification_commands": verification_commands,
        "verification_result": verification_result.upper(),
        "human_gates": human_gates,
        "retries": retries,
        "outcome": outcome.upper(),
        "elapsed_seconds": round(elapsed_seconds, 2),
        "model": model,
    }
    with TELEMETRY_LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    return entry

def summarize():
    if not TELEMETRY_LOG.exists():
        print("TELEMETRY=EMPTY no records found in runtime/telemetry.jsonl")
        return

    records = []
    for line in TELEMETRY_LOG.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                records.append(json.loads(line))
            except Exception:
                pass

    if not records:
        print("TELEMETRY=EMPTY 0 valid records")
        return

    total = len(records)
    completed = sum(1 for r in records if r.get("outcome") == "COMPLETE")
    gates = sum(r.get("human_gates", 0) for r in records)
    total_time = sum(r.get("elapsed_seconds", 0) for r in records)
    verified = sum(1 for r in records if r.get("verification_result") == "PASS")

    print(f"=== HARNESS TELEMETRY SUMMARY ({total} tasks) ===")
    print(f"Completion rate:        {completed/total*100:.1f}% ({completed}/{total})")
    print(f"Verification pass rate: {verified/total*100:.1f}% ({verified}/{total})")
    print(f"Human gates triggered:  {gates} total ({gates/total:.2f}/task)")
    print(f"Average duration:       {total_time/total:.1f}s")

def main():
    parser = argparse.ArgumentParser(description="Harness Telemetry Logger & Summary")
    subparsers = parser.add_subparsers(dest="command")

    log_parser = subparsers.add_parser("log", help="Log a completed task execution")
    log_parser.add_argument("--task-id", required=True, help="Task identifier")
    log_parser.add_argument("--risk", default="LOW", choices=["LOW", "MEDIUM", "HIGH", "CRITICAL"])
    log_parser.add_argument("--workflow", default="implementation")
    log_parser.add_argument("--files", nargs="*", default=[], help="Files changed")
    log_parser.add_argument("--commands", nargs="*", default=[], help="Verification commands executed")
    log_parser.add_argument("--verify-result", default="PASS", help="Verification result (PASS/FAIL)")
    log_parser.add_argument("--human-gates", type=int, default=0, help="Number of human gates encountered")
    log_parser.add_argument("--retries", type=int, default=0, help="Number of verification retries")
    log_parser.add_argument("--outcome", default="COMPLETE", choices=["COMPLETE", "BLOCKED", "NEEDS_DECISION", "INVALIDATED"])
    log_parser.add_argument("--elapsed", type=float, default=0.0, help="Elapsed duration in seconds")
    log_parser.add_argument("--model", default="standard", help="Model name/id")

    subparsers.add_parser("summary", help="Show summary metrics")

    args = parser.parse_args()
    if args.command == "log":
        entry = log_event(
            task_id=args.task_id,
            risk=args.risk,
            workflow=args.workflow,
            files_changed=args.files,
            verification_commands=args.commands,
            verification_result=args.verify_result,
            human_gates=args.human_gates,
            retries=args.retries,
            outcome=args.outcome,
            elapsed_seconds=args.elapsed,
            model=args.model
        )
        print("TELEMETRY_LOG=PASS", entry["task_id"])
    elif args.command == "summary":
        summarize()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
