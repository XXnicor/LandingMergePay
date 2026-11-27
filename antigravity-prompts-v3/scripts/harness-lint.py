#!/usr/bin/env python3
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve()
ROOT = HERE.parent.parent

required = [
    "README.md","USAGE.md","REFERENCES.md","AGENTS.md","00-operating-contract.md","routing.md",
    "workflows/session-start.md","workflows/discovery.md","workflows/planning.md",
    "workflows/implementation.md","workflows/bugfix.md","workflows/review.md",
    "workflows/architecture.md","workflows/codebase-audit.md","workflows/documentation.md","workflows/handoff.md",
    "policies/context.md","policies/verification.md","policies/security.md","policies/architecture.md",
    "specs/_template/task.md","specs/_template/spec.md","specs/_template/plan.md","specs/_template/progress.md",
    "specs/_template/decisions.md","skills/learning/SKILL.md",
    "skills/architectural-analyzer/SKILL.md","skills/component-deep-analyzer/SKILL.md",
    "evals/rubric.md","evals/run.schema.json",
    "scripts/generate-context.py","scripts/new-task.py","scripts/score-run.py","scripts/verify-harness.sh",
    "scripts/capability-guard.py","scripts/test-harness-guards.py","scripts/telemetry.py","scripts/sync-harness.sh",
    "scripts/archive-task.py","scripts/prune-skills.py","scripts/init-project.sh",
]

errors = []
warnings = []

for rel in required:
    if not (ROOT / rel).exists():
        errors.append(f"MISSING: {rel}")

text_files = [p for p in ROOT.rglob("*") if p.is_file() and p.suffix in {".md",".py",".json",".sh"}]

absolute_patterns = [
    re.compile(r"file:///home/"),
    re.compile(r"/home/[A-Za-z0-9_.-]+/"),
]
obsolete_states = ["TASK_COMPLETE","STEP_COMPLETE","PLAN_INVALIDATED","INSUFFICIENT_EVIDENCE: Base"]

for p in text_files:
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue
    rel = p.relative_to(ROOT)
    if rel.name in ("harness-lint.py", "capability-guard.py", "test-harness-guards.py"):
        continue
    if rel.parts and rel.parts[0] == "specs" and len(rel.parts) > 1 and rel.parts[1] != "_template":
        continue
    for pat in absolute_patterns:
        if pat.search(text):
            errors.append(f"ABSOLUTE_PATH: {rel}")
            break
    for token in obsolete_states:
        if token in text:
            warnings.append(f"LEGACY_TOKEN: {rel}: {token}")

# Ensure core stays reasonably small.
for rel, max_lines in [("AGENTS.md",140),("00-operating-contract.md",180),("routing.md",180)]:
    p = ROOT / rel
    if p.exists():
        lines = p.read_text(encoding="utf-8").count("\n") + 1
        if lines > max_lines:
            warnings.append(f"CORE_TOO_LARGE: {rel} has {lines} lines > {max_lines}")

# Make sure workflows do not duplicate hardcoded project counters.
counter_re = re.compile(r"\b\d+\s+(migrations?|tabelas?|suites?|suítes?|rotas?)\b", re.I)
for p in (ROOT/"workflows").glob("*.md") if (ROOT/"workflows").exists() else []:
    if counter_re.search(p.read_text(encoding="utf-8")):
        warnings.append(f"DERIVED_FACT_IN_WORKFLOW: {p.relative_to(ROOT)}")

# Guard against context bloat in specs/ (heavy files, non-markdown dumps, or unarchived backlog)
specs_dir = ROOT / "specs"
if specs_dir.exists():
    active_task_dirs = [d for d in specs_dir.iterdir() if d.is_dir() and not d.name.startswith("_")]
    if len(active_task_dirs) > 15:
        warnings.append(f"ACTIVE_SPECS_BLOAT: {len(active_task_dirs)} tasks in specs/ (> 15) — run python3 scripts/archive-task.py --all-completed --apply")
    for p in specs_dir.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(ROOT)
        size_kb = p.stat().st_size / 1024
        if p.suffix.lower() in {".pdf", ".html", ".zip", ".tar", ".gz", ".png", ".jpg", ".jpeg"}:
            warnings.append(f"HEAVY_ARTIFACT_IN_SPECS: {rel} ({size_kb:.0f}KB) — move raw fixtures/dumps out of specs/")
        elif size_kb > 150:
            warnings.append(f"SPEC_FILE_TOO_LARGE: {rel} ({size_kb:.0f}KB > 150KB) — risk of context window bloat")

# Host project Skill Budget & Duplication checks (when installed as antigravity-prompts-v3 inside a project)
if ROOT.name == "antigravity-prompts-v3":
    repo_root = ROOT.parent
    if not (repo_root / ".ai-memory.toml").exists():
        warnings.append("MISSING_AI_MEMORY_SCOPE: .ai-memory.toml missing at repository root")
    canonical_skills = repo_root / ".agents" / "skills"
    if canonical_skills.exists() and not canonical_skills.is_symlink():
        skill_count = sum(1 for d in canonical_skills.iterdir() if d.is_dir() and (d / "SKILL.md").exists())
        if skill_count > 12:
            warnings.append(f"SKILL_BUDGET_EXCEEDED: .agents/skills has {skill_count} skills (> 12) — run python3 scripts/prune-skills.py --apply")
    for dup_rel in ["skills", ".agent/skills", ".claude/skills", ".codex/skills"]:
        dup_path = repo_root / dup_rel
        if dup_path.exists() and not dup_path.is_symlink():
            has_skills = any(d.is_dir() and (d / "SKILL.md").exists() for d in dup_path.iterdir())
            if has_skills:
                warnings.append(f"DUPLICATE_SKILL_DIR: {dup_rel} is a physical copy instead of symlink to .agents/skills")

for item in warnings:
    print("WARN", item)

if errors:
    for item in errors:
        print("ERROR", item)
    print(f"HARNESS_LINT=FAIL errors={len(errors)} warnings={len(warnings)}")
    sys.exit(1)

print(f"HARNESS_LINT=PASS warnings={len(warnings)}")
