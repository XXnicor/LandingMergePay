#!/usr/bin/env python3
"""
Audit and prune project skill directories to enforce the Harness v3 Skill Budget (6–10 high-signal skills).
- Consolidates canonical skills into `.agents/skills/`.
- Archives generic persona/methodology skills (already covered by `workflows/` & `policies/`)
  into `<repo>/docs/archive/skills-legacy/` with zero data loss.
- Replaces duplicate physical skill folders (`skills`, `.agent/skills`, `.claude/skills`, `.codex/skills`)
  with clean relative symlinks to `.agents/skills`.
"""
from pathlib import Path
import argparse
import os
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
HARNESS_ROOT = HERE.parent

# Generic methodology, persona, or framework wrapper skills superseded by Harness v3 workflows/policies
GENERIC_OR_REDUNDANT_SKILLS = {
    "code-review",
    "test-driven-development",
    "superpowers-test-driven-development",
    "systematic-debugging",
    "verification-before-completion",
    "security-guidance",
    "dependency-and-secrets-auditor",
    "playwright-e2e-reviewer",
    "database-rls-test-reviewer",
    "database-query-and-integrity-reviewer",
    "data-access-and-permissions-reviewer",
    "implement-task",
    "release-check",
    "safe-refactor",
    "verify-change",
    "maverick",
    "maverick-antigravity",
    "orchestrator-scrum-master",
    "agent-code-reviewer",
    "agent-qa-engineer",
    "review-resolver",
    "ai-multi-provider-orchestrator",
}

GENERIC_SKILL_PATTERNS = [
    re.compile(r"^senior-"),
    re.compile(r"^tdd-"),
    re.compile(
        r"-(?:code-reviewer|implementation-specialist|bug-investigator|test-specialist|"
        r"task-scope-planner|release-engineer|migration-orchestrator|idiom-reviewer|"
        r"adapter-reviewer|adversarial-architect|arch-reviewer|flow-reviewer|"
        r"eventing-reviewer|migration-reviewer|domain-reviewer)$"
    ),
]


def is_redundant_skill(name: str) -> bool:
    if name in GENERIC_OR_REDUNDANT_SKILLS:
        return True
    return any(p.search(name) for p in GENERIC_SKILL_PATTERNS)


def find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p / ".git").exists():
            return p
    if HARNESS_ROOT.name in ("antigravity-prompts-v3", "antigravity-prompts-v2", "antigravity-prompts-v3-complete"):
        return HARNESS_ROOT.parent
    return HARNESS_ROOT


def has_active_code_edits(repo: Path) -> list[str]:
    try:
        cp = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if cp.returncode != 0:
            return []
        dirty = []
        for line in cp.stdout.splitlines():
            if not line.strip():
                continue
            path_part = line[3:].strip()
            if not any(
                path_part.startswith(p)
                for p in (
                    "antigravity-prompts-v3",
                    "WORKFLOW.md",
                    "docs/",
                    "skills",
                    ".agent/",
                    ".agents/skills",
                    ".claude/skills",
                    ".codex/skills",
                )
            ):
                dirty.append(line)
        return dirty
    except Exception:
        return []


def get_git_tracked_paths(repo: Path) -> set[str]:
    try:
        cp = subprocess.run(
            ["git", "ls-tree", "-r", "HEAD", "--name-only"],
            cwd=repo,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if cp.returncode == 0:
            return set(cp.stdout.splitlines())
    except Exception:
        pass
    return set()


def collect_skill_dirs(base: Path) -> list[Path]:
    if not base.exists() or base.is_symlink():
        return []
    return sorted([d for d in base.iterdir() if d.is_dir() and (d / "SKILL.md").exists()])


def extract_description(skill_md: Path) -> str:
    txt = skill_md.read_text(encoding="utf-8", errors="ignore")
    for line in txt.splitlines()[:15]:
        if line.lower().startswith("description:"):
            return line.split(":", 1)[1].strip().strip('"').strip("'")
    return "Skill especializada do projeto"


def main():
    parser = argparse.ArgumentParser(description="Audit and prune duplicate/generic agent skills.")
    parser.add_argument("--repo", default="", help="Target repository root (defaults to parent of harness)")
    parser.add_argument("--keep", default="", help="Comma-separated extra skill names to force keep")
    parser.add_argument("--apply", action="store_true", help="Execute pruning and symlink deduplication")
    parser.add_argument("--force", action="store_true", help="Proceed even if working tree has active code edits")
    args = parser.parse_args()

    repo = Path(args.repo).resolve() if args.repo else find_repo_root(HARNESS_ROOT)
    force_keep = {s.strip() for s in args.keep.split(",") if s.strip()}

    canonical_dir = repo / ".agents" / "skills"
    mirror_locations = [
        (repo / "skills", Path(".agents/skills")),
        (repo / ".agent" / "skills", Path("../.agents/skills")),
        (repo / ".claude" / "skills", Path("../.agents/skills")),
        (repo / ".codex" / "skills", Path("../.agents/skills")),
    ]
    archive_dir = repo / "docs" / "archive" / "skills-legacy"

    all_discovered: dict[str, Path] = {}
    for src_dir in [canonical_dir, *[m[0] for m in mirror_locations]]:
        for sdir in collect_skill_dirs(src_dir):
            if sdir.name not in all_discovered:
                all_discovered[sdir.name] = sdir

    keep_skills = []
    archive_skills = []
    for name in sorted(all_discovered.keys()):
        if name in force_keep or not is_redundant_skill(name):
            keep_skills.append(name)
        else:
            archive_skills.append(name)

    duplicate_dirs = [m[0] for m in mirror_locations if m[0].exists() and not m[0].is_symlink()]

    print(f"=== SKILL AUDIT ({repo.name}) ===")
    print(f"Total unique skills discovered: {len(all_discovered)}")
    print(f"Keep active ({len(keep_skills)}): {', '.join(keep_skills)}")
    print(f"Archive redundant ({len(archive_skills)}): {', '.join(archive_skills) or 'none'}")
    print(f"Duplicate physical folders ({len(duplicate_dirs)}): {', '.join(str(d.relative_to(repo)) for d in duplicate_dirs) or 'none'}")

    if not args.apply:
        print("PRUNE_SKILLS=DRY_RUN (pass --apply to execute)")
        sys.exit(0)

    dirty = has_active_code_edits(repo)
    if dirty and not args.force:
        print("PRUNE_SKILLS=ABORTED active uncommitted code edits detected in repository:")
        for d in dirty[:10]:
            print(f"  {d}")
        print("Commit/stash active work first or pass --force.")
        sys.exit(2)

    tracked_paths = get_git_tracked_paths(repo)
    canonical_dir.mkdir(parents=True, exist_ok=True)

    # 1. Ensure all kept skills exist in canonical_dir
    for name in keep_skills:
        src = all_discovered[name]
        dst = canonical_dir / name
        if src.resolve() != dst.resolve():
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst)

    # 2. Remove redundant skills from canonical_dir (only copy to docs/archive/ if NOT already preserved in Git HEAD)
    backed_up_local = 0
    preserved_in_git = 0
    for name in archive_skills:
        src = all_discovered[name]
        rel_skill_md = str((src / "SKILL.md").relative_to(repo))
        already_in_git = rel_skill_md in tracked_paths or f".agents/skills/{name}/SKILL.md" in tracked_paths
        if not already_in_git:
            archive_dir.mkdir(parents=True, exist_ok=True)
            dst = archive_dir / name
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(src, dst)
            backed_up_local += 1
        else:
            preserved_in_git += 1
        cand = canonical_dir / name
        if cand.exists():
            shutil.rmtree(cand)

    # 3. Write clean README.md in canonical_dir
    archive_note = (
        "Skills legadas removidas permanecem preservadas no histórico Git do repositório."
        if preserved_in_git and not backed_up_local
        else "Skills genéricas legadas foram preservadas em `docs/archive/skills-legacy/`."
    )
    readme_lines = [
        f"# Skills Ativas — {repo.name}",
        "",
        "Catálogo enxuto de skills de domínio, infraestrutura e análise profunda (conforme `policies/context.md` §7).",
        archive_note,
        "",
        "| Skill | Descrição |",
        "|---|---|",
    ]
    for name in keep_skills:
        desc = extract_description(canonical_dir / name / "SKILL.md")
        readme_lines.append(f"| [`{name}`](./{name}/SKILL.md) | {desc} |")
    (canonical_dir / "README.md").write_text("\n".join(readme_lines) + "\n", encoding="utf-8")

    # 4. Replace duplicate physical directories with relative symlinks
    for dup_path, rel_target in mirror_locations:
        if dup_path.exists() or dup_path.is_symlink():
            if dup_path.is_symlink():
                dup_path.unlink()
            else:
                shutil.rmtree(dup_path)
            dup_path.parent.mkdir(parents=True, exist_ok=True)
            os.symlink(rel_target, dup_path)

    print(
        f"PRUNE_SKILLS=APPLIED active={len(keep_skills)} pruned={len(archive_skills)} "
        f"(git_history={preserved_in_git}, local_archive={backed_up_local}) deduped_symlinks={len(mirror_locations)}"
    )


if __name__ == "__main__":
    main()
