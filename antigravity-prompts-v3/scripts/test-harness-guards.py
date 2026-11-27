#!/usr/bin/env python3
"""
Fast (<1s) deterministic regression suite for scripts/capability-guard.py.
Runs against an isolated temporary Git repository with zero external dependencies.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GUARD = str(HERE / "capability-guard.py")


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True, text=True)


def run_guard(repo: Path, *flags: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, GUARD, "--repo", str(repo), *flags],
        capture_output=True,
        text=True,
        timeout=10,
    )


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        git(repo, "init", "-b", "main")
        git(repo, "config", "user.email", "guard-test@example.com")
        git(repo, "config", "user.name", "Guard Test")

        (repo / "src").mkdir()
        (repo / "src" / "service.ts").write_text("export function sum(a: number, b: number) { return a + b; }\n")
        (repo / "src" / "service.test.ts").write_text(
            "it('adds positive numbers', () => { expect(sum(1, 2)).toBe(3); });\n"
            "it('adds zero', () => { expect(sum(0, 0)).toBe(0); });\n"
        )
        (repo / "evals" / "cases").mkdir(parents=True)
        (repo / "evals" / "cases" / "001.json").write_text('{"id": "001"}\n')
        git(repo, "add", ".")
        git(repo, "commit", "-m", "baseline")

        # 1. Pure declarative SQL (+ comment mentioning plpgsql) -> PASS + HIGH_RISK_SURFACE warn
        mig_dir = repo / "migrations"
        mig_dir.mkdir()
        (mig_dir / "001_declarative.sql").write_text(
            "-- Replaced LANGUAGE plpgsql trigger with CHECK constraint\n"
            "CREATE TABLE ledger (\n"
            "  id uuid PRIMARY KEY,\n"
            "  cents integer NOT NULL CHECK (cents >= 0)\n"
            ");\n"
        )
        cp = run_guard(repo, "--diff")
        assert cp.returncode == 0, f"1. Declarative SQL should pass: {cp.stdout}"
        assert "HIGH_RISK_SURFACE_DETECTED" in cp.stdout, f"1b. Expected HIGH risk floor warn: {cp.stdout}"

        # 2. Procedural SQL without pragma -> FAIL (--diff & --staged)
        proc = mig_dir / "002_rpc.sql"
        proc.write_text("CREATE OR REPLACE FUNCTION f() RETURNS int AS $$ BEGIN RETURN 1; END; $$ LANGUAGE plpgsql;\n")
        assert run_guard(repo, "--diff").returncode == 1, "2a. Untracked procedural SQL must fail"
        git(repo, "add", str(proc))
        cp_st = run_guard(repo, "--staged")
        assert cp_st.returncode == 1 and "PROCEDURAL_SQL_IN_MIGRATION" in cp_st.stdout, f"2b. Failed: {cp_st.stdout}"

        # 3. Empty pragma without reason -> FAIL
        proc.write_text("-- harness-allow: procedural-sql:\n" + proc.read_text())
        git(repo, "add", str(proc))
        assert run_guard(repo, "--staged").returncode == 1, "3. Empty pragma must fail"

        # 4. Valid auditable pragma -> PASS
        proc.write_text(
            "-- harness-allow: procedural-sql: approved in HUMAN_GATE (atomic lock)\n"
            "CREATE OR REPLACE FUNCTION f() RETURNS int AS $$ BEGIN RETURN 1; END; $$ LANGUAGE plpgsql;\n"
        )
        git(repo, "add", ".")
        git(repo, "commit", "-m", "approved migration")
        assert run_guard(repo, "--diff").returncode == 0, "4. Approved pragma must pass"

        # 5. Test weakening (.only / xit) -> FAIL
        test_file = repo / "src" / "service.test.ts"
        orig_test = test_file.read_text()
        test_file.write_text(orig_test + "it.only('focused', () => { expect(1).toBe(1); });\n")
        cp_only = run_guard(repo, "--diff")
        assert cp_only.returncode == 1 and "TEST_WEAKENING" in cp_only.stdout, f"5. it.only must fail: {cp_only.stdout}"

        # 6. Net test-case deletion -> FAIL without pragma, PASS on rename or with pragma
        test_file.write_text("it('adds positive numbers', () => { expect(sum(1, 2)).toBe(3); });\n")
        cp_del = run_guard(repo, "--diff")
        assert cp_del.returncode == 1 and "TEST_DELETION_SUSPECT" in cp_del.stdout, f"6a. Test deletion must fail: {cp_del.stdout}"
        test_file.write_text(
            "// harness-allow: test-removal: zero case merged into property test\n"
            "it('adds positive numbers', () => { expect(sum(1, 2)).toBe(3); });\n"
        )
        assert run_guard(repo, "--diff").returncode == 0, "6b. Pragma test-removal must pass"
        test_file.write_text(orig_test)

        # 7. Bare @ts-ignore -> FAIL
        svc = repo / "src" / "service.ts"
        orig_svc = svc.read_text()
        svc.write_text("// @ts-ignore\n" + orig_svc)
        cp_tsi = run_guard(repo, "--diff")
        assert cp_tsi.returncode == 1 and "ERROR_SUPPRESSION" in cp_tsi.stdout, f"7. @ts-ignore must fail: {cp_tsi.stdout}"
        svc.write_text(orig_svc)

        # 8. Eval tampering in host repo -> FAIL
        (repo / "evals" / "cases" / "001.json").write_text('{"id": "tampered"}\n')
        cp_ev = run_guard(repo, "--diff")
        assert cp_ev.returncode == 1 and "EVAL_TAMPERING" in cp_ev.stdout, f"8. Eval tampering must fail: {cp_ev.stdout}"
        git(repo, "checkout", "--", "evals/cases/001.json")

        # 9. Additive sprawl (>3 new prod files) & Intra-file bloat (>200 net lines) -> WARN (exit 0)
        for name in ("a.ts", "b.ts", "c.ts", "d.ts"):
            (repo / "src" / name).write_text("export const v = 1;\n")
        svc.write_text(orig_svc + "".join(f"export const line_{i} = {i};\n" for i in range(210)))
        cp_warn = run_guard(repo, "--diff")
        assert cp_warn.returncode == 0, f"9a. Warnings must not block exit 0: {cp_warn.stdout}"
        assert "ADDITIVE_FILE_SPRAWL" in cp_warn.stdout, f"9b. Expected sprawl warn: {cp_warn.stdout}"
        assert "INTRA_FILE_BLOAT" in cp_warn.stdout, f"9c. Expected intra-file bloat warn: {cp_warn.stdout}"

        # 10. PR --base mode catches committed violation on feature branch
        git(repo, "checkout", "-b", "feat/bad-pr")
        svc.write_text("// @ts-ignore\n" + orig_svc)
        git(repo, "add", "src/service.ts")
        git(repo, "commit", "-m", "sneak ts-ignore")
        cp_base = run_guard(repo, "--base", "main")
        assert cp_base.returncode == 1 and "ERROR_SUPPRESSION" in cp_base.stdout, f"10. --base PR guard failed: {cp_base.stdout}"

    print("GUARD_UNIT_SUITE=PASS scenarios=10")


if __name__ == "__main__":
    main()
