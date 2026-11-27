#!/usr/bin/env python3
from pathlib import Path
import argparse
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEMPLATE = ROOT / "specs" / "_template"

parser = argparse.ArgumentParser(description="Create a persistent task spec from the harness template.")
parser.add_argument("task_id", help="kebab-case task id, e.g. contract-termination")
parser.add_argument("--title", default="", help="human-readable task title")
parser.add_argument("--multi-file", action="store_true", help="Create multi-file structure (spec, plan, progress, decisions) instead of default unified task.md")
args = parser.parse_args()

task_id = args.task_id.strip()
if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", task_id):
    print("ERROR task_id must be kebab-case: lowercase letters/numbers separated by hyphens")
    sys.exit(2)

dst = ROOT / "specs" / task_id
if dst.exists():
    print(f"ERROR destination already exists: {dst}")
    sys.exit(1)

dst.mkdir(parents=True, exist_ok=True)
title = args.title.strip() or task_id.replace("-", " ").title()
replacements = {
    "<task-id>": task_id,
    "<title>": title,
}

if args.multi_file:
    # Copy all 4 legacy/multi files plus task.md
    for src_file in TEMPLATE.glob("*.md"):
        dst_file = dst / src_file.name
        text = src_file.read_text(encoding="utf-8")
        for old, new in replacements.items():
            text = text.replace(old, new)
        dst_file.write_text(text, encoding="utf-8")
    print(f"TASK_BOOTSTRAP=PASS mode=multi-file path={dst}")
else:
    # Default: low-ceremony unified task.md
    src_file = TEMPLATE / "task.md"
    dst_file = dst / "task.md"
    text = src_file.read_text(encoding="utf-8")
    for old, new in replacements.items():
        text = text.replace(old, new)
    dst_file.write_text(text, encoding="utf-8")
    print(f"TASK_BOOTSTRAP=PASS mode=unified path={dst}")
