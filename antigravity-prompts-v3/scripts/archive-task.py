#!/usr/bin/env python3
"""
Archive completed task specs from specs/<task-id> into <repo>/docs/archive/specs/<task-id>
and consolidate their decisions, constraints, and observed facts into ai-memory (Semantic Wiki)
to keep active context lean while preserving full searchable long-term memory.
"""
from pathlib import Path
import argparse
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
HARNESS_ROOT = HERE.parent


def find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / ".git").exists():
            return p
    if HARNESS_ROOT.name in ("antigravity-prompts-v3", "antigravity-prompts-v2", "antigravity-prompts-v3-complete"):
        return HARNESS_ROOT.parent
    return HARNESS_ROOT


REPO_ROOT = find_repo_root(HARNESS_ROOT)
SPECS_DIR = HARNESS_ROOT / "specs"
ARCHIVE_DIR = REPO_ROOT / "docs" / "archive" / "specs"

STATE_RE = re.compile(r"(?:\*\*State:\*\*|State:|Status:)\s*`?([A-Z_]+)`?")
COMPLETED_STATES = {"COMPLETE", "COMPLETED", "DONE", "ARCHIVED", "COMPLETE_VERIFIED"}

KEEP_HEADINGS = (
    "intent", "desired outcome", "objetivo", "contexto",
    "acceptance criteria", "critérios de aceite",
    "constraints", "non-goals", "restrições",
    "decisions", "trade-offs", "decisões",
    "progress", "checkpoint", "fatos observados", "abordagens descartadas",
    "root cause", "causa raiz", "verification", "evidência"
)


def detect_state(task_dir: Path) -> str:
    raw_state = "UNKNOWN"
    for fname in ("task.md", "progress.md", "spec.md"):
        f = task_dir / fname
        if f.exists():
            head = f.read_text(encoding="utf-8", errors="ignore")[:1500]
            m = STATE_RE.search(head)
            if m:
                raw_state = m.group(1).upper()
                break
    if raw_state in COMPLETED_STATES:
        return raw_state
    # Detect tasks where Section 7 (Verification & Evidence) has all checkboxes [x] complete
    # and is not a multi-plan epic directory
    task_md = task_dir / "task.md"
    if raw_state == "IN_PROGRESS" and task_md.exists() and len(list(task_dir.glob("*-plan.md"))) <= 1:
        full_txt = task_md.read_text(encoding="utf-8", errors="ignore")
        if "## 7. Verification" in full_txt:
            ver_sec = full_txt.split("## 7. Verification", 1)[1]
            checked = len(re.findall(r"^\s*-\s*\[[xX]\]", ver_sec, re.M))
            unchecked = len(re.findall(r"^\s*-\s*\[\s\]", ver_sec, re.M))
            if checked >= 3 and unchecked == 0:
                return "COMPLETE_VERIFIED"
    return raw_state


def find_ai_memory_bin() -> str | None:
    which_bin = shutil.which("ai-memory")
    if which_bin:
        return which_bin
    local_bin = Path.home() / ".local" / "bin" / "ai-memory"
    if local_bin.exists():
        return str(local_bin)
    return None


def resolve_memory_scope() -> tuple[str, str]:
    workspace = "default"
    slug = re.sub(r"[^a-z0-9-]+", "-", REPO_ROOT.name.lower()).strip("-") or "default-project"
    project = slug
    marker = REPO_ROOT / ".ai-memory.toml"
    if marker.exists():
        txt = marker.read_text(encoding="utf-8", errors="ignore")
        m_ws = re.search(r'^\s*workspace\s*=\s*"([^"]+)"', txt, re.M)
        m_pr = re.search(r'^\s*project\s*=\s*"([^"]+)"', txt, re.M)
        if m_ws:
            workspace = m_ws.group(1).strip()
        if m_pr:
            project = m_pr.group(1).strip()
    return workspace, project


def extract_high_signal_markdown(task_dir: Path, state: str) -> str:
    task_id = task_dir.name
    title = f"Spec Summary — {task_id}"
    sections: list[str] = []

    primary_files = ["task.md", "spec.md", "decisions.md", "progress.md"]
    extra_md = sorted(
        p.name for p in task_dir.glob("*.md")
        if p.name not in primary_files and not p.name.startswith("_")
    )

    for fname in primary_files + extra_md[:4]:
        fpath = task_dir / fname
        if not fpath.exists() or not fpath.is_file():
            continue
        raw = fpath.read_text(encoding="utf-8", errors="ignore").strip()
        if not raw:
            continue

        lines = raw.splitlines()
        if lines and lines[0].startswith("# ") and title.startswith("Spec Summary"):
            title = lines[0][2:].strip()

        if fname == "decisions.md":
            sections.append(f"## Decisions ({fname})\n\n" + raw[:4000])
            continue

        # Parse H2 sections and keep high-signal ones
        current_h2 = None
        buf: list[str] = []
        meta_lines: list[str] = []
        for line in lines[1:]:
            if current_h2 is None and any(k in line for k in ("**State:**", "**Risk:**", "**Surface:**", "**Reversibility:**")):
                meta_lines.append(line.strip())
            if line.startswith("## "):
                if current_h2 and buf:
                    body_txt = "\n".join(buf).strip()
                    if body_txt:
                        sections.append(f"## {current_h2}\n\n{body_txt[:2500]}")
                h2_title = line[3:].strip()
                if any(k in h2_title.lower() for k in KEEP_HEADINGS):
                    current_h2 = h2_title
                else:
                    current_h2 = None
                buf = []
            elif current_h2 is not None:
                buf.append(line)

        if current_h2 and buf:
            body_txt = "\n".join(buf).strip()
            if body_txt:
                sections.append(f"## {current_h2}\n\n{body_txt[:2500]}")

        if not sections and fname in ("task.md", "spec.md"):
            sections.append(raw[:4000])

    body_parts = [
        f"# {title}",
        "",
        f"- **Task ID:** `{task_id}`",
        f"- **Recorded State:** `{state}`",
        "",
    ]
    body_parts.extend(sections)
    compiled = "\n\n".join(body_parts).strip()
    return compiled[:12000] + "\n"


def sync_task_to_ai_memory(task_dir: Path, state: str, apply: bool) -> bool:
    ai_bin = find_ai_memory_bin()
    workspace, project = resolve_memory_scope()
    wiki_path = f"decisions/spec-{task_dir.name}.md"
    if not apply:
        print(f"DRY_RUN_MEMORY {task_dir.name} -> ai-memory://{workspace}/{project}/{wiki_path}")
        return True
    if not ai_bin:
        print(f"WARN_MEMORY ai-memory binary not found; skipping wiki promotion for {task_dir.name}")
        return False

    body = extract_high_signal_markdown(task_dir, state)
    cmd = [
        ai_bin, "write-page",
        "--workspace", workspace,
        "--project", project,
        "--path", wiki_path,
        "--kind", "decision",
        "--tier", "semantic",
        "--tag", "spec-archive",
        "--tag", f"state-{state.lower()}",
        "--body", "-"
    ]
    try:
        cp = subprocess.run(cmd, input=body, text=True, capture_output=True, timeout=15)
        if cp.returncode == 0:
            print(f"MEMORY_SYNCED {task_dir.name} -> {workspace}/{project}/{wiki_path}")
            return True
        print(f"WARN_MEMORY failed to sync {task_dir.name}: {cp.stderr.strip() or cp.stdout.strip()}")
        return False
    except Exception as e:
        print(f"WARN_MEMORY exception syncing {task_dir.name}: {e}")
        return False


def is_referenced_in_tests(task_id: str) -> list[str]:
    refs = []
    ignored = {".git", "node_modules", ".pnpm-store", ".next", "dist", "build", "docs", "antigravity-prompts-v3"}
    for pattern in ("**/*.test.*", "**/*.spec.*"):
        for p in REPO_ROOT.glob(pattern):
            rel = p.relative_to(REPO_ROOT)
            if any(part in ignored for part in rel.parts) or not p.is_file():
                continue
            try:
                txt = p.read_text(encoding="utf-8", errors="ignore")
                if f"specs/{task_id}" in txt:
                    refs.append(str(rel))
            except Exception:
                pass
    return refs


def main():
    parser = argparse.ArgumentParser(description="Archive completed specs and consolidate decisions into ai-memory.")
    parser.add_argument("task_id", nargs="?", help="Specific task-id to archive")
    parser.add_argument("--all-completed", action="store_true", help="Select all specs with State: COMPLETE/COMPLETED")
    parser.add_argument("--backfill-memory", action="store_true", help="Consolidate all existing active and archived specs into ai-memory without moving active files")
    parser.add_argument("--no-memory", action="store_true", help="Skip automatic promotion to ai-memory")
    parser.add_argument("--apply", action="store_true", help="Execute changes (without --apply, runs in dry-run preview mode)")
    args = parser.parse_args()

    if args.backfill_memory:
        targets: list[tuple[Path, str]] = []
        for root_dir in (ARCHIVE_DIR, SPECS_DIR):
            if not root_dir.exists():
                continue
            for d in sorted(root_dir.iterdir()):
                if d.is_dir() and not d.name.startswith("_"):
                    targets.append((d, detect_state(d)))
        synced = 0
        for d, st in targets:
            if sync_task_to_ai_memory(d, st, args.apply):
                synced += 1
        mode = "APPLIED" if args.apply else "DRY_RUN"
        print(f"BACKFILL_MEMORY={mode} count={synced} total={len(targets)}")
        sys.exit(0)

    if not SPECS_DIR.exists():
        print("ARCHIVE_SPECS=SKIP specs directory not found")
        sys.exit(0)

    candidates: list[tuple[Path, str]] = []
    if args.task_id:
        target = SPECS_DIR / args.task_id
        if not target.exists() or not target.is_dir() or args.task_id.startswith("_"):
            print(f"ERROR: invalid or missing spec directory: {args.task_id}")
            sys.exit(1)
        candidates.append((target, detect_state(target)))
    elif args.all_completed:
        for d in sorted(SPECS_DIR.iterdir()):
            if not d.is_dir() or d.name.startswith("_"):
                continue
            st = detect_state(d)
            if st in COMPLETED_STATES:
                candidates.append((d, st))
    else:
        parser.print_help()
        sys.exit(1)

    if not candidates:
        print("ARCHIVE_SPECS=NONE 0 completed specs eligible for archiving")
        sys.exit(0)

    archived = 0
    skipped = 0
    for task_dir, state in candidates:
        refs = is_referenced_in_tests(task_dir.name)
        if refs:
            print(f"SKIP {task_dir.name} (referenced in tests: {', '.join(refs)})")
            skipped += 1
            continue
        if not args.no_memory:
            sync_task_to_ai_memory(task_dir, state, args.apply)
        dst = ARCHIVE_DIR / task_dir.name
        if args.apply:
            ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
            if dst.exists():
                shutil.rmtree(dst)
            shutil.move(str(task_dir), str(dst))
            print(f"ARCHIVED {task_dir.name} (state={state}) -> {dst.relative_to(REPO_ROOT)}")
        else:
            print(f"DRY_RUN {task_dir.name} (state={state}) -> docs/archive/specs/{task_dir.name}")
        archived += 1

    mode = "APPLIED" if args.apply else "DRY_RUN"
    print(f"ARCHIVE_SPECS={mode} count={archived} skipped={skipped}")


if __name__ == "__main__":
    main()
