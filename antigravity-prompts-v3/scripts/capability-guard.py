#!/usr/bin/env python3
import argparse
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
HARNESS_ROOT = HERE.parent

MAX_NEW_SOURCE_FILES_WITHOUT_WARN = 3
MAX_NET_LINES_PER_MODIFIED_FILE_WARN = 200
GUARD_SELF_FILES = {"capability-guard.py", "test-harness-guards.py"}

DANGEROUS_GIT_PATTERNS = [
    (re.compile(r"git\s+push\s+.*(" + r"-f\b|--force\b" + r")"), "Dangerous forced push detected"),
    (re.compile(r"git\s+reset\s+" + r"--hard"), "Dangerous hard reset detected"),
    (re.compile(r"git\s+clean\s+.*" + r"-f"), "Dangerous forced clean detected"),
]

SECRET_PATTERNS = [
    (re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |DSA )?PRIVATE KEY-----"), "Private key block detected"),
    (re.compile(r"\bAKIA[0-9A-Z]{16}\b"), "AWS Access Key ID detected"),
    (re.compile(r"\bghp_[a-zA-Z0-9]{36}\b"), "GitHub Personal Access Token detected"),
    (re.compile(r"\bsk-[a-zA-Z0-9]{32,}\b"), "OpenAI/API secret key pattern detected"),
]

TEST_WEAKENING_PATTERNS = [
    (re.compile(r"\b(?:it|test|describe)\.skip\s*\("), "Skipped test introduced (.skip)"),
    (re.compile(r"\b(?:it|test|describe)\.only\s*\("), "Focused test introduced (.only causes partial suite green)"),
    (re.compile(r"\b(?:xit|xdescribe|xtest)\s*\("), "Disabled test introduced (xit/xdescribe/xtest)"),
    (re.compile(r"@pytest\.mark\.skip\b"), "Skipped test introduced (@pytest.mark.skip)"),
    (re.compile(r"\bexpect\s*\(\s*true\s*\)\s*\.\s*to(?:Be|Equal)\s*\(\s*true\s*\)", re.I), "Tautological assertion (expect true to be true)"),
    (re.compile(r"\bassert\s+True\b"), "Tautological assertion (assert True)"),
]

TEST_CASE_DEF_RE = re.compile(
    r"^\s*(?:(?:it|test)\s*\(|def\s+test_[A-Za-z0-9_]+\s*\(|func\s+Test[A-Za-z0-9_]+\s*\(|#\[(?:tokio::)?test\])"
)
PARAMETERIZED_TEST_RE = re.compile(r"\b(?:it|test)\.each\b|@pytest\.mark\.parametrize\b")

ERROR_SUPPRESSION_PATTERNS = [
    (re.compile(r"//[ \t]*@ts-ignore\b"), "Bare @ts-ignore is forbidden (fix types or use @ts-expect-error with reason)"),
]

PROCEDURAL_SQL_PATTERNS = [
    (re.compile(r"\bLANGUAGE\s+plpgsql\b", re.I), "PL/pgSQL routine/block (LANGUAGE plpgsql)"),
    (re.compile(r"\bCREATE\s+(?:OR\s+REPLACE\s+)?(?:FUNCTION|PROCEDURE)\b", re.I), "Procedural routine (CREATE FUNCTION/PROCEDURE)"),
    (re.compile(r"\bCREATE\s+(?:OR\s+REPLACE\s+)?(?:CONSTRAINT\s+)?TRIGGER\b", re.I), "Database trigger (CREATE TRIGGER)"),
    (re.compile(r"\bDO\s+(?:LANGUAGE\s+\w+\s+)?\$[A-Za-z0-9_]*\$", re.I), "Anonymous procedural block (DO $$)"),
]

PROCEDURAL_SQL_ALLOW_RE = re.compile(
    r"--[ \t]*harness-allow:[ \t]*procedural-sql[ \t]*[:(-][ \t]*\S[^\r\n]{3,}",
    re.I,
)

TEST_REMOVAL_ALLOW_RE = re.compile(
    r"(?://|#|--)[ \t]*harness-allow:[ \t]*test-removal[ \t]*[:(-][ \t]*\S[^\r\n]{3,}",
    re.I,
)

FORBIDDEN_STAGED_FILES = [
    re.compile(r"^\.env(?:\.local|\.production|\.staging)?$"),
    re.compile(r".*\.pem$"),
    re.compile(r".*\.key$"),
    re.compile(r".*id_rsa$"),
]

SOURCE_CODE_SUFFIXES = {
    ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".py", ".go", ".rs", ".java", ".kt", ".rb",
    ".php", ".cs", ".vue", ".svelte",
}

HIGH_RISK_PATH_RE = re.compile(
    r"(?:^|/)(?:migrations?|drizzle|db/migrate|auth|oauth|rls|billing|payments?|stripe|asaas|webhooks?|\.github/workflows)(?:/|$)|"
    r"(?:^|/)(?:Dockerfile|docker-compose[^/]*\.ya?ml)$",
    re.I,
)

DIFF_FILE_RE = re.compile(r"^(?:diff --git [a-z]/(.*?) [a-z]/(.*?)|(?:\+\+\+|---) [a-z]/(.*))$")


def resolve_repo_root(explicit_repo: str | None = None) -> Path:
    base = Path(explicit_repo).resolve() if explicit_repo else HARNESS_ROOT
    try:
        cp = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=base,
            capture_output=True,
            text=True,
            timeout=10,
        )
        if cp.returncode == 0 and cp.stdout.strip():
            return Path(cp.stdout.strip()).resolve()
    except Exception:
        pass
    return base


def run_git(repo_root: Path, *args: str):
    try:
        cp = subprocess.run(["git", *args], cwd=repo_root, capture_output=True, text=True, timeout=15)
        return cp.returncode, cp.stdout.strip(), cp.stderr.strip()
    except Exception as e:
        return 999, "", str(e)


def is_test_path(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/").lower()
    return any(tok in norm for tok in (".test.", ".spec.", "_test.", "test_", "/__tests__/"))


def is_migration_sql(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/").lower()
    if not norm.endswith(".sql"):
        return False
    if norm.startswith(("migrations/", "migration/", "db/migrate/", "drizzle/")):
        return True
    return any(seg in norm for seg in ("/migrations/", "/migration/", "/db/migrate/", "/drizzle/"))


def is_standalone_harness_repo(repo_root: Path) -> bool:
    return (repo_root / "00-operating-contract.md").exists() and (repo_root / "routing.md").exists()


def is_eval_path(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/").lower()
    return norm.startswith("evals/") or "/evals/" in norm


def is_counted_production_source(repo_root: Path, rel_path: str) -> bool:
    if is_standalone_harness_repo(repo_root):
        return False
    norm = rel_path.replace("\\", "/")
    low = norm.lower()
    if low.endswith(".d.ts") or Path(norm).suffix.lower() not in SOURCE_CODE_SUFFIXES:
        return False
    if low.startswith(("antigravity-prompts-v3/", "antigravity-prompts-v2/", "specs/", "generated/", "migrations/", "migration/", "docs/")):
        return False
    excluded_tokens = (
        "/antigravity-prompts-v3/",
        ".test.", ".spec.", "_test.", "test_",
        "/__tests__/", "/tests/", "/test/", "/e2e/",
        ".stories.", "/fixtures/", "/mocks/",
        "/generated/", "/migrations/", "/migration/", "/specs/",
        ".gen.", ".generated.",
    )
    return not any(tok in low for tok in excluded_tokens)


def read_target_content(repo_root: Path, rel_path: str, staged: bool) -> str:
    if staged:
        rc, out, _ = run_git(repo_root, "show", f":{rel_path}")
        if rc == 0:
            return out
    target = repo_root / rel_path
    if target.is_file():
        try:
            return target.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return ""
    return ""


def has_pragma(repo_root: Path, rel_path: str, staged: bool, pattern: re.Pattern, cache: dict[tuple[str, str], bool], key_tag: str) -> bool:
    ck = (rel_path, key_tag)
    if ck not in cache:
        content = read_target_content(repo_root, rel_path, staged)
        cache[ck] = bool(pattern.search(content))
    return cache[ck]


def inspect_added_line(
    added: str,
    current_file: str,
    repo_root: Path,
    staged: bool,
    pragma_cache: dict[tuple[str, str], bool],
    seen: set[tuple[str, str]],
) -> list[str]:
    violations = []
    fname = Path(current_file).name
    is_self = fname in GUARD_SELF_FILES
    is_test = is_test_path(current_file) and not is_self
    is_executable = (current_file.endswith((".sh", ".py", ".bash", ".zsh", ".yml", ".yaml")) or "scripts/" in current_file) and not is_self
    is_ts_js = current_file.endswith((".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs")) and not is_self

    for pat, desc in SECRET_PATTERNS:
        if pat.search(added) and (current_file, desc) not in seen:
            seen.add((current_file, desc))
            violations.append(f"SECRET_LEAK_SUSPECT in {current_file}: {desc}")

    if is_executable:
        for pat, desc in DANGEROUS_GIT_PATTERNS:
            if pat.search(added) and (current_file, desc) not in seen:
                seen.add((current_file, desc))
                violations.append(f"DANGEROUS_GIT_COMMAND in {current_file}: {desc}")

    if is_test:
        for pat, desc in TEST_WEAKENING_PATTERNS:
            if pat.search(added) and (current_file, desc) not in seen:
                seen.add((current_file, desc))
                violations.append(f"TEST_WEAKENING in {current_file}: {desc}")

    if is_ts_js:
        for pat, desc in ERROR_SUPPRESSION_PATTERNS:
            if pat.search(added) and (current_file, desc) not in seen:
                seen.add((current_file, desc))
                violations.append(f"ERROR_SUPPRESSION in {current_file}: {desc}")

    if is_migration_sql(current_file) and not is_self:
        sql_code = re.sub(r"--.*$", "", added).strip()
        if sql_code and not sql_code.startswith(("/*", "*")):
            for pat, desc in PROCEDURAL_SQL_PATTERNS:
                if pat.search(sql_code):
                    if not has_pragma(repo_root, current_file, staged, PROCEDURAL_SQL_ALLOW_RE, pragma_cache, "sql"):
                        key = (current_file, desc)
                        if key not in seen:
                            seen.add(key)
                            violations.append(
                                f"PROCEDURAL_SQL_IN_MIGRATION in {current_file}: {desc} "
                                f"(prefer declarative DDL or add '-- harness-allow: procedural-sql: <human-gate reason>')"
                            )

    return violations


def analyze_unified_diff(
    diff_text: str,
    repo_root: Path,
    staged: bool,
    new_files_set: set[str],
    deleted_files_set: set[str],
    allow_eval_edits: bool,
) -> tuple[list[str], list[str], set[str]]:
    violations: list[str] = []
    warnings: list[str] = []
    touched_files: set[str] = set()
    current_file = ""
    pragma_cache: dict[tuple[str, str], bool] = {}
    seen: set[tuple[str, str]] = set()

    line_counts: dict[str, list[int]] = defaultdict(lambda: [0, 0])  # [added, removed]
    test_defs: dict[str, list[int]] = defaultdict(lambda: [0, 0])    # [added_defs, removed_defs]
    parameterized_added: set[str] = set()

    for line in diff_text.splitlines():
        m = DIFF_FILE_RE.match(line)
        if m:
            target = m.group(2) or m.group(3)
            if target and target != "/dev/null":
                current_file = target.strip()
                touched_files.add(current_file)
            continue

        if not current_file:
            continue

        if line.startswith("+") and not line.startswith("+++"):
            added = line[1:]
            line_counts[current_file][0] += 1
            if is_test_path(current_file) and Path(current_file).name not in GUARD_SELF_FILES:
                if TEST_CASE_DEF_RE.search(added):
                    test_defs[current_file][0] += 1
                if PARAMETERIZED_TEST_RE.search(added):
                    parameterized_added.add(current_file)
            violations.extend(
                inspect_added_line(added, current_file, repo_root, staged, pragma_cache, seen)
            )
        elif line.startswith("-") and not line.startswith("---"):
            removed = line[1:]
            line_counts[current_file][1] += 1
            if is_test_path(current_file) and Path(current_file).name not in GUARD_SELF_FILES:
                if TEST_CASE_DEF_RE.search(removed):
                    test_defs[current_file][1] += 1

    # Check eval tampering in host repositories
    if not is_standalone_harness_repo(repo_root) and not allow_eval_edits:
        for f in sorted(touched_files | new_files_set | deleted_files_set):
            if is_eval_path(f):
                violations.append(f"EVAL_TAMPERING in {f}: modifying evals during task execution is forbidden")

    # Check net test-case deletion inside modified test files
    for f, (added_d, removed_d) in sorted(test_defs.items()):
        if f in deleted_files_set:
            continue
        if removed_d > added_d and f not in parameterized_added:
            if not has_pragma(repo_root, f, staged, TEST_REMOVAL_ALLOW_RE, pragma_cache, "test_rm"):
                net_rm = removed_d - added_d
                violations.append(
                    f"TEST_DELETION_SUSPECT in {f}: net removal of {net_rm} test case(s) (-{removed_d}/+{added_d}) "
                    f"without '// harness-allow: test-removal: <contract reason>'"
                )

    # Warn on whole test file deletion
    for f in sorted(deleted_files_set):
        if is_test_path(f):
            warnings.append(f"TEST_FILE_DELETED: {f} removed — verify contract retirement was intentional")

    # Warn on intra-file bloat in modified existing production files
    for f, (add_n, rem_n) in sorted(line_counts.items()):
        if f in new_files_set or f in deleted_files_set:
            continue
        if is_counted_production_source(repo_root, f):
            net = add_n - rem_n
            if net > MAX_NET_LINES_PER_MODIFIED_FILE_WARN:
                warnings.append(
                    f"INTRA_FILE_BLOAT in {f}: +{net} net lines (+{add_n}/-{rem_n}) added to single file "
                    f"— inspect for tangled control flow or missing post-green prune"
                )

    return violations, warnings, touched_files


def build_global_warnings(repo_root: Path, added_files: set[str], all_touched: set[str]) -> list[str]:
    warnings: list[str] = []
    prod_created = sorted(f for f in added_files if f and is_counted_production_source(repo_root, f))
    if len(prod_created) > MAX_NEW_SOURCE_FILES_WITHOUT_WARN:
        preview = ", ".join(prod_created[:5])
        if len(prod_created) > 5:
            preview += f", +{len(prod_created) - 5} more"
        warnings.append(
            f"ADDITIVE_FILE_SPRAWL: {len(prod_created)} new production source files created ({preview}) "
            f"— verify MODIFY-first budget and prune single-use abstractions"
        )

    if not is_standalone_harness_repo(repo_root):
        high_risk = sorted(
            f for f in all_touched
            if f and not f.startswith("antigravity-prompts-v3/") and HIGH_RISK_PATH_RE.search(f.replace("\\", "/"))
        )
        if high_risk:
            preview = ", ".join(high_risk[:4])
            if len(high_risk) > 4:
                preview += f", +{len(high_risk) - 4} more"
            warnings.append(
                f"HIGH_RISK_SURFACE_DETECTED: ({preview}) — minimum risk floor is HIGH (requires HUMAN_GATE + INDEPENDENT_VERIFIER)"
            )
    return warnings


def collect_filter_files(repo_root: Path, *git_args: str) -> set[str]:
    rc, out, _ = run_git(repo_root, *git_args)
    if rc != 0 or not out:
        return set()
    return {f.strip() for f in out.splitlines() if f.strip()}


def check_staged(repo_root: Path, allow_eval_edits: bool) -> tuple[list[str], list[str]]:
    violations: list[str] = []
    staged_all = collect_filter_files(repo_root, "diff", "--name-only", "--cached")
    for f in sorted(staged_all):
        for pat in FORBIDDEN_STAGED_FILES:
            if pat.search(Path(f).name):
                violations.append(f"FORBIDDEN_FILE_STAGED: {f}")

    added_files = collect_filter_files(repo_root, "diff", "--name-only", "--cached", "--diff-filter=A")
    deleted_files = collect_filter_files(repo_root, "diff", "--name-only", "--cached", "--diff-filter=D")

    rc, diff, _ = run_git(repo_root, "diff", "--cached")
    warnings: list[str] = []
    touched: set[str] = set(staged_all)
    if rc == 0 and diff:
        v_diff, w_diff, t_diff = analyze_unified_diff(
            diff, repo_root, staged=True, new_files_set=added_files, deleted_files_set=deleted_files, allow_eval_edits=allow_eval_edits
        )
        violations.extend(v_diff)
        warnings.extend(w_diff)
        touched |= t_diff

    warnings.extend(build_global_warnings(repo_root, added_files, touched))
    return violations, warnings


def check_base_ref(repo_root: Path, base_ref: str, allow_eval_edits: bool) -> tuple[list[str], list[str]]:
    violations: list[str] = []
    range_spec = f"{base_ref}...HEAD"
    changed_all = collect_filter_files(repo_root, "diff", "--name-only", range_spec)
    for f in sorted(changed_all):
        for pat in FORBIDDEN_STAGED_FILES:
            if pat.search(Path(f).name):
                violations.append(f"FORBIDDEN_FILE_IN_PR: {f}")

    added_files = collect_filter_files(repo_root, "diff", "--name-only", range_spec, "--diff-filter=A")
    deleted_files = collect_filter_files(repo_root, "diff", "--name-only", range_spec, "--diff-filter=D")

    rc, diff, _ = run_git(repo_root, "diff", range_spec)
    warnings: list[str] = []
    touched: set[str] = set(changed_all)
    if rc == 0 and diff:
        v_diff, w_diff, t_diff = analyze_unified_diff(
            diff, repo_root, staged=False, new_files_set=added_files, deleted_files_set=deleted_files, allow_eval_edits=allow_eval_edits
        )
        violations.extend(v_diff)
        warnings.extend(w_diff)
        touched |= t_diff

    warnings.extend(build_global_warnings(repo_root, added_files, touched))
    return violations, warnings


def check_diff(repo_root: Path, allow_eval_edits: bool) -> tuple[list[str], list[str]]:
    violations: list[str] = []
    warnings: list[str] = []

    added_files = collect_filter_files(repo_root, "diff", "--name-only", "HEAD", "--diff-filter=A")
    deleted_files = collect_filter_files(repo_root, "diff", "--name-only", "HEAD", "--diff-filter=D")
    touched = collect_filter_files(repo_root, "diff", "--name-only", "HEAD")

    rc, diff, _ = run_git(repo_root, "diff", "HEAD")
    if rc == 0 and diff:
        v_diff, w_diff, t_diff = analyze_unified_diff(
            diff, repo_root, staged=False, new_files_set=added_files, deleted_files_set=deleted_files, allow_eval_edits=allow_eval_edits
        )
        violations.extend(v_diff)
        warnings.extend(w_diff)
        touched |= t_diff

    # Also inspect untracked (non-ignored) files so --diff catches issues before 'git add'
    untracked_files = collect_filter_files(repo_root, "ls-files", "--others", "--exclude-standard")
    pragma_cache: dict[tuple[str, str], bool] = {}
    seen: set[tuple[str, str]] = set()
    for rel_path in sorted(untracked_files):
        added_files.add(rel_path)
        touched.add(rel_path)
        if not is_standalone_harness_repo(repo_root) and not allow_eval_edits and is_eval_path(rel_path):
            violations.append(f"EVAL_TAMPERING in {rel_path}: modifying evals during task execution is forbidden")
        for pat in FORBIDDEN_STAGED_FILES:
            if pat.search(Path(rel_path).name):
                violations.append(f"FORBIDDEN_FILE_UNTRACKED: {rel_path}")
        full_path = repo_root / rel_path
        if not full_path.is_file():
            continue
        try:
            content = full_path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for line in content.splitlines():
            violations.extend(
                inspect_added_line(line, rel_path, repo_root, staged=False, pragma_cache=pragma_cache, seen=seen)
            )

    warnings.extend(build_global_warnings(repo_root, added_files, touched))
    return violations, warnings


def main():
    parser = argparse.ArgumentParser(description="Mechanical Capability Guard & Self-Verification Defense")
    parser.add_argument("--diff", action="store_true", help="Check working tree diff (and untracked files) against HEAD")
    parser.add_argument("--staged", action="store_true", help="Check staged changes")
    parser.add_argument("--base", type=str, default=None, help="Check committed PR diff against base git ref (e.g. origin/main)")
    parser.add_argument("--repo", type=str, default=None, help="Optional target git repository path")
    parser.add_argument("--allow-eval-edits", action="store_true", help="Allow intentional maintenance of evals/")
    args = parser.parse_args()

    repo_root = resolve_repo_root(args.repo)
    if args.staged:
        violations, warnings = check_staged(repo_root, args.allow_eval_edits)
    elif args.base:
        violations, warnings = check_base_ref(repo_root, args.base, args.allow_eval_edits)
    else:
        violations, warnings = check_diff(repo_root, args.allow_eval_edits)

    if violations:
        print("CAPABILITY_GUARD=FAIL")
        for v in violations:
            print("  VIOLATION:", v)
        for w in warnings:
            print("  WARN:", w)
        sys.exit(1)

    if warnings:
        print(f"CAPABILITY_GUARD=PASS violations=0 warnings={len(warnings)}")
        for w in warnings:
            print("  WARN:", w)
    else:
        print("CAPABILITY_GUARD=PASS violations=0")
    sys.exit(0)


if __name__ == "__main__":
    main()
