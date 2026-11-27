#!/usr/bin/env python3
from pathlib import Path
import json
import subprocess
import sys
import argparse
from datetime import datetime, timezone

HARNESS = Path(__file__).resolve().parent.parent

def find_repo_root(start: Path) -> Path:
    for p in [start, *start.parents]:
        if (p/".git").exists():
            return p
    if HARNESS.name in ("antigravity-prompts-v3", "antigravity-prompts-v2", "antigravity-prompts-v3-complete"):
        return HARNESS.parent
    return HARNESS

REPO = find_repo_root(HARNESS)
OUT = HARNESS / "generated"
OUT.mkdir(parents=True, exist_ok=True)

def run(*args):
    try:
        cp = subprocess.run(args, cwd=REPO, capture_output=True, text=True, timeout=20)
        return cp.returncode, cp.stdout.strip(), cp.stderr.strip()
    except Exception as e:
        return 999, "", str(e)

rc_head, head_commit, _ = run("git", "rev-parse", "--short", "HEAD")
rc_branch, branch_name, _ = run("git", "branch", "--show-current")
source_ref = f"{branch_name or 'unknown'}@{head_commit or 'unknown'}"

def make_header():
    return (
        f"> GENERATED CACHE — do not edit directly.\n"
        f"> Generator: antigravity-harness-v3\n"
        f"> Generated: {datetime.now(timezone.utc).isoformat()}\n"
        f"> Source revision: {source_ref}\n"
        f"> Source of truth: repository code, configs and Git history.\n\n"
    )

def render_content(content: str, header: str) -> str:
    lines = content.splitlines()
    first_line = lines[0] if lines else ""
    body = "\n".join(lines[1:])
    return first_line + "\n\n" + header + body.lstrip("\n") + "\n"

def is_ignored_path(p: Path) -> bool:
    ignored = {".git", "node_modules", ".pnpm-store", "target", "vendor", ".venv", "venv", "__pycache__", ".next", "dist", "build"}
    return any(part in ignored for part in p.parts)

def build_stack():
    lines = ["# Generated Stack", "", "## Detected Ecosystems & Runtimes"]
    # Node / TS (root + monorepo workspaces)
    pkg_files = []
    if (REPO / "package.json").exists():
        pkg_files.append(REPO / "package.json")
    for pattern in ["apps/*/package.json", "packages/*/package.json", "frontend/package.json", "backend/package.json", "services/*/package.json"]:
        for p in sorted(REPO.glob(pattern)):
            if p not in pkg_files and not is_ignored_path(p.relative_to(REPO)):
                pkg_files.append(p)

    if pkg_files:
        lines.append("- **Node.js / JavaScript / TypeScript**")
        for marker in ["package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "bun.lock", "pnpm-workspace.yaml"]:
            if (REPO / marker).exists():
                lines.append(f"  - Workspace/Lockfile: `{marker}`")
        if len(pkg_files) > 1:
            rel_pkgs = [str(p.relative_to(REPO)) for p in pkg_files]
            lines.append("  - Package manifests: " + ", ".join(f"`{r}`" for r in rel_pkgs))
        try:
            merged_deps = {}
            root_scripts = {}
            for p in pkg_files:
                pkg = json.loads(p.read_text(encoding="utf-8"))
                deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
                for k, v in deps.items():
                    if k not in merged_deps:
                        merged_deps[k] = v
                if p == REPO / "package.json" and pkg.get("scripts"):
                    root_scripts = pkg["scripts"]

            interesting = [
                "next", "react", "typescript", "@supabase/ssr", "@supabase/supabase-js",
                "bullmq", "ioredis", "playwright", "@playwright/test", "vitest", "jest",
                "zod", "tailwindcss", "express", "fastify", "drizzle-orm", "drizzle-kit",
                "prisma", "@tanstack/react-query", "zustand", "pino", "vue", "svelte"
            ]
            found = [f"`{name}` ({merged_deps[name]})" for name in interesting if name in merged_deps]
            if found:
                lines.append("  - Key packages: " + ", ".join(found))
            if root_scripts:
                lines.append("  - Root scripts: " + ", ".join(f"`{k}`" for k in sorted(root_scripts.keys())))
        except Exception:
            pass

    # Python
    py_markers = ["pyproject.toml", "requirements.txt", "Pipfile", "setup.py", "poetry.lock"]
    found_py = []
    for m in py_markers:
        for p in sorted(REPO.glob(f"**/{m}")):
            if not is_ignored_path(p.relative_to(REPO)) and len(p.relative_to(REPO).parts) <= 3:
                found_py.append(str(p.relative_to(REPO)))
    if found_py:
        lines.append(f"- **Python** (Markers: {', '.join(f'`{m}`' for m in sorted(set(found_py)))})")

    # Go
    go_mods = [str(p.relative_to(REPO)) for p in sorted(REPO.glob("**/go.mod")) if not is_ignored_path(p.relative_to(REPO)) and len(p.relative_to(REPO).parts) <= 3]
    if go_mods:
        lines.append(f"- **Go** (Markers: {', '.join(f'`{m}`' for m in go_mods)})")

    # Rust
    cargo_tomls = [str(p.relative_to(REPO)) for p in sorted(REPO.glob("**/Cargo.toml")) if not is_ignored_path(p.relative_to(REPO)) and len(p.relative_to(REPO).parts) <= 3]
    if cargo_tomls:
        lines.append(f"- **Rust** (Markers: {', '.join(f'`{m}`' for m in cargo_tomls)})")

    # Java / Kotlin
    jvm_markers = ["pom.xml", "build.gradle", "build.gradle.kts"]
    found_jvm = []
    for m in jvm_markers:
        for p in sorted(REPO.glob(f"**/{m}")):
            if not is_ignored_path(p.relative_to(REPO)) and len(p.relative_to(REPO).parts) <= 3:
                found_jvm.append(str(p.relative_to(REPO)))
    if found_jvm:
        lines.append(f"- **JVM (Java/Kotlin)** (Markers: {', '.join(f'`{m}`' for m in sorted(set(found_jvm)))})")

    if len(lines) == 3:
        lines.append("- No standard package manager or ecosystem configuration recognized.")
    return "\n".join(lines) + "\n"

def build_test_manifest():
    patterns = [
        "**/*.test.ts", "**/*.test.tsx", "**/*.spec.ts", "**/*.spec.tsx", "e2e/**/*",
        "**/test_*.py", "**/*_test.py", "tests/**/*.py",
        "**/*_test.go", "tests/**/*.rs", "**/src/test/**/*.java", "**/src/test/**/*.kt"
    ]
    test_files = set()
    for pat in patterns:
        for p in REPO.glob(pat):
            if p.is_file() and not is_ignored_path(p.relative_to(REPO)):
                test_files.add(p)

    lines = ["# Generated Test Manifest", "", f"Detected test-like files: **{len(test_files)}**", ""]
    for p in sorted(test_files)[:300]:
        lines.append(f"- `{p.relative_to(REPO)}`")
    if len(test_files) > 300:
        lines.append(f"- ... {len(test_files) - 300} more files")
    return "\n".join(lines) + "\n"

def build_schema():
    migration_dirs = [
        REPO / "supabase/migrations", REPO / "migrations", REPO / "db/migrations",
        REPO / "prisma/migrations", REPO / "alembic/versions", REPO / "drizzle"
    ]
    for pattern in ["apps/*/drizzle", "apps/*/migrations", "packages/*/drizzle", "packages/*/migrations", "backend/migrations", "backend/sql/migrations"]:
        for d in sorted(REPO.glob(pattern)):
            if d.is_dir() and d not in migration_dirs:
                migration_dirs.append(d)

    migrations = []
    for d in migration_dirs:
        if d.exists():
            migrations.extend([p for p in d.rglob("*") if p.is_file() and p.suffix in {".sql", ".ts", ".py", ".up.sql"}])

    lines = ["# Generated DB/Schema Snapshot", "", f"Detected migration files: **{len(migrations)}**", ""]
    for p in sorted(set(migrations))[-200:]:
        lines.append(f"- `{p.relative_to(REPO)}`")
    if not migrations:
        lines.append("- No conventional database migration directory detected.")
    return "\n".join(lines) + "\n"

def build_capabilities():
    lines = ["# Generated Capabilities", "", "## Git Status"]
    lines.append(f"- branch: `{branch_name or 'unknown'}`")
    lines.append(f"- HEAD: `{head_commit or 'unknown'}`")
    lines += ["", "## Detected Configurations & Tooling"]
    candidates = [
        ".ai-memory.toml", "playwright.config.ts", "playwright.config.js", "eslint.config.js", "eslint.config.mjs",
        "tsconfig.json", "next.config.ts", "next.config.js", "docker-compose.yml", "compose.yml",
        "supabase/config.toml", ".github/workflows", "Dockerfile", "Makefile", "pytest.ini"
    ]
    for c in candidates:
        if (REPO / c).exists():
            lines.append(f"- `{c}`")

    # MCP Discovery
    mcp_configs = [
        Path.home() / ".gemini" / "antigravity-ide" / "mcp_config.json",
        Path.home() / ".gemini" / "config" / "mcp_config.json",
        Path.home() / ".config" / "Code" / "User" / "mcp.json"
    ]
    detected_mcps = {}
    for mcp_file in mcp_configs:
        if mcp_file.exists():
            try:
                data = json.loads(mcp_file.read_text(encoding="utf-8"))
                servers = data.get("mcpServers", {})
                for name, cfg in servers.items():
                    if name not in detected_mcps:
                        detected_mcps[name] = cfg
            except Exception:
                pass

    lines += ["", "## Configured MCP Servers"]
    mcp_roles = {
        "ai-memory": "Memória semântica e episódica de longo prazo (OKF Wiki + SQLite FTS5/vetorial)",
        "agy-argon": "Raciocínio profundo e revisão arquitetural (Google 4 Argon)",
        "context7": "Documentação oficial de bibliotecas em tempo real",
        "supabase": "Inspeção de schema e validação local PostgreSQL",
        "firecrawl": "Pesquisa web e extração de documentação em Markdown",
        "chrome-devtools-mcp": "Depuração em tempo real no navegador",
        "StitchMCP": "Geração e iteração de designs de interface"
    }
    if detected_mcps:
        for name in sorted(detected_mcps.keys()):
            role = mcp_roles.get(name, "Servidor MCP disponível para o agente")
            lines.append(f"- **`{name}`**: {role}")
    else:
        lines.append("- Nenhum servidor MCP detectado nas configurações do ambiente.")

    return "\n".join(lines) + "\n"

def strip_dynamic_lines(text: str) -> str:
    # Filter out timestamp and source ref lines for fresh comparison
    return "\n".join(l for l in text.splitlines() if not l.startswith("> Generated:") and not l.startswith("> Source revision:"))

def main():
    parser = argparse.ArgumentParser(description="Generate context snapshots cache")
    parser.add_argument("--check-freshness", action="store_true", help="Check if on-disk cache matches current state")
    args = parser.parse_args()

    files = {
        "stack.md": build_stack(),
        "test-manifest.md": build_test_manifest(),
        "db-schema.md": build_schema(),
        "capabilities.md": build_capabilities(),
    }

    if args.check_freshness:
        stale = []
        for name, raw_content in files.items():
            path = OUT / name
            if not path.exists():
                stale.append(f"MISSING: {name}")
                continue
            existing = strip_dynamic_lines(path.read_text(encoding="utf-8"))
            generated = strip_dynamic_lines(render_content(raw_content, make_header()))
            if existing.strip() != generated.strip():
                stale.append(f"STALE: {name}")
        if stale:
            print("CACHE_FRESHNESS=FAIL", ", ".join(stale))
            sys.exit(1)
        print("CACHE_FRESHNESS=PASS all generated files match current repository state")
        sys.exit(0)

    header = make_header()
    for name, raw_content in files.items():
        rendered = render_content(raw_content, header)
        (OUT / name).write_text(rendered, encoding="utf-8")

    print(f"GENERATED_CONTEXT=PASS repo={REPO}")

if __name__ == "__main__":
    main()
