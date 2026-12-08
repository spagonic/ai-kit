#!/usr/bin/env python3
"""check_install.py — Post-installation & project health check for AI-KIT.

Verifies prerequisites (Python 3.10+, Git, PowerShell), installed AI-KIT skills
(ai-kit, caveman), optional team-memory-mcp selftest, and (if --project is given)
target project setup (AGENTS.md, docs/, scripts/backup.ps1, .gitignore, LTM).
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def parse_last_json(text: str) -> dict[str, Any]:
    for line in reversed(text.splitlines()):
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            try:
                data = json.loads(line)
                if isinstance(data, dict):
                    return data
            except json.JSONDecodeError:
                pass
    return {}


def check_item(name: str, ok: bool, detail: str, required: bool = True) -> dict[str, Any]:
    return {"name": name, "ok": ok, "required": required, "detail": detail}


def run_cmd(cmd: list[str], cwd: Path | None = None, timeout: int = 30) -> tuple[int, str, str]:
    proc = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )
    return proc.returncode, proc.stdout.strip(), proc.stderr.strip()


def find_skills_root(explicit: Path | None) -> Path:
    if explicit:
        return explicit.expanduser().resolve()
    return (Path.home() / ".agents" / "skills").resolve()


def find_mcp_server(script_path: Path, skills_root: Path) -> Path | None:
    candidates = [
        script_path.parent.parent.parent / "team-memory-mcp" / "server.py",
        skills_root.parent / "team-memory-mcp" / "server.py",
        Path.cwd() / "team-memory-mcp" / "server.py",
    ]
    for c in candidates:
        if c.is_file():
            return c.resolve()
    return None


def check_prerequisites() -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    py_ok = sys.version_info >= (3, 10)
    results.append(
        check_item(
            "python_version",
            py_ok,
            f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro} (need >= 3.10)",
        )
    )

    git_bin = shutil.which("git")
    if git_bin:
        rc, out, err = run_cmd([git_bin, "--version"])
        results.append(check_item("git", rc == 0, out or err or git_bin))
    else:
        results.append(check_item("git", False, "git not found in PATH"))

    ps_bin = shutil.which("pwsh") or shutil.which("powershell")
    results.append(
        check_item(
            "powershell",
            ps_bin is not None,
            ps_bin or "pwsh/powershell not found in PATH (needed for scripts/backup.ps1)",
            required=sys.platform.startswith("win"),
        )
    )
    return results


def check_skills(skills_root: Path) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    ai_kit_dir = skills_root / "ai-kit"
    expected_ai_kit = [
        ai_kit_dir / "SKILL.md",
        ai_kit_dir / "scripts" / "ai_kit_setup.py",
        ai_kit_dir / "scripts" / "check_install.py",
        ai_kit_dir / "resources" / "ltm.py",
        ai_kit_dir / "resources" / "backup.ps1",
        ai_kit_dir / "resources" / "ltm-operations.md",
        ai_kit_dir / "resources" / "docs_templates" / "README.md",
    ]
    missing = [str(p.relative_to(ai_kit_dir)) for p in expected_ai_kit if not p.is_file()]
    results.append(
        check_item(
            "skill_ai_kit",
            len(missing) == 0,
            str(ai_kit_dir) if not missing else f"missing in {ai_kit_dir}: {missing}",
        )
    )

    caveman_skill = skills_root / "caveman" / "SKILL.md"
    results.append(
        check_item(
            "skill_caveman",
            caveman_skill.is_file(),
            str(caveman_skill) if caveman_skill.is_file() else f"missing {caveman_skill}",
        )
    )
    return results


def check_mcp(mcp_server: Path | None) -> list[dict[str, Any]]:
    if not mcp_server:
        return [check_item("team_memory_mcp", False, "team-memory-mcp/server.py not found", required=False)]
    rc, out, err = run_cmd([sys.executable, str(mcp_server), "--selftest"], timeout=30)
    passed = rc == 0 and '"selftest": "passed"' in out
    detail = "selftest passed (6 tools)" if passed else (err or out or f"exit={rc}")
    return [check_item("team_memory_mcp", passed, detail)]


def check_project(project: Path) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    if not project.is_dir():
        return [check_item("project_dir", False, f"directory not found: {project}")]

    agents = project / "AGENTS.md"
    if agents.is_file():
        text = agents.read_text(encoding="utf-8", errors="replace")
        markers = [
            "Correggi sempre i problemi rilevati",
            "scripts/backup.ps1",
            "Mai scripting inline",
            "INIZIO SESSIONE",
            "FINE SESSIONE",
        ]
        missing = [m for m in markers if m not in text]
        results.append(
            check_item(
                "project_AGENTS_md",
                len(missing) == 0,
                "all directives & keywords present" if not missing else f"missing: {missing}",
            )
        )
    else:
        results.append(check_item("project_AGENTS_md", False, f"missing {agents}"))

    backup_ps1 = project / "scripts" / "backup.ps1"
    results.append(
        check_item(
            "project_backup_ps1",
            backup_ps1.is_file(),
            str(backup_ps1) if backup_ps1.is_file() else f"missing {backup_ps1}",
        )
    )

    ps_bin = shutil.which("pwsh") or shutil.which("powershell")
    if backup_ps1.is_file() and ps_bin:
        cmd = [ps_bin, "-NoProfile"]
        if Path(ps_bin).stem.lower() == "powershell":
            cmd.extend(["-ExecutionPolicy", "Bypass"])
        cmd.extend(["-File", str(backup_ps1), "-CheckOld", "-RetentionDays", "7"])
        rc, out, err = run_cmd(cmd, cwd=project, timeout=15)
        ok = rc == 0 and '"action": "check_old"' in out
        results.append(check_item("project_backup_checkold", ok, "check_old OK" if ok else (err or out)))

    gitignore = project / ".gitignore"
    if gitignore.is_file():
        gi_text = gitignore.read_text(encoding="utf-8", errors="replace")
        has_ltm = "ltm/store/*.jsonl" in gi_text and "tmp/" in gi_text
        results.append(
            check_item(
                "project_gitignore",
                has_ltm,
                "ltm/ and tmp/ ignored" if has_ltm else "missing ltm/ or tmp/ ignore rules",
            )
        )
    else:
        results.append(check_item("project_gitignore", False, "missing .gitignore"))

    docs_ok = (project / "docs" / "ltm-operations.md").is_file() and (project / "docs" / "README.md").is_file()
    results.append(
        check_item(
            "project_docs",
            docs_ok,
            "docs/README.md + docs/ltm-operations.md present" if docs_ok else "missing docs/README.md or docs/ltm-operations.md",
        )
    )

    ltm_py = project / "ltm" / "bin" / "ltm.py"
    if ltm_py.is_file():
        rc_h, out_h, err_h = run_cmd([sys.executable, str(ltm_py), "health"], cwd=project)
        rc_v, out_v, err_v = run_cmd([sys.executable, str(ltm_py), "validate"], cwd=project)
        rc_s, out_s, err_s = run_cmd([sys.executable, str(ltm_py), "selftest"], cwd=project)
        h_data = parse_last_json(out_h)
        v_data = parse_last_json(out_v)
        s_data = parse_last_json(out_s)
        h_ok = rc_h == 0 and h_data.get("overall") == "healthy"
        v_ok = rc_v == 0 and v_data.get("valid") is True
        s_ok = rc_s == 0 and s_data.get("selftest") == "pass"
        results.append(check_item("project_ltm_health", h_ok, "healthy" if h_ok else (err_h or out_h)))
        results.append(check_item("project_ltm_validate", v_ok, "valid" if v_ok else (err_v or out_v)))
        results.append(check_item("project_ltm_selftest", s_ok, "11 tests pass" if s_ok else (err_s or out_s)))
    else:
        results.append(check_item("project_ltm_py", False, f"missing {ltm_py}"))

    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify AI-KIT installation and optional target project.")
    parser.add_argument("--skills-root", type=Path, help="Global skills directory (default: ~/.agents/skills)")
    parser.add_argument("--project", type=Path, help="Optional target project path to verify")
    parser.add_argument("--with-mcp", action="store_true", help="Also run team-memory-mcp --selftest")
    parser.add_argument("--json", action="store_true", help="Output JSON report")
    args = parser.parse_args()

    script_path = Path(__file__).resolve()
    skills_root = find_skills_root(args.skills_root)

    checks: list[dict[str, Any]] = []
    checks.extend(check_prerequisites())
    checks.extend(check_skills(skills_root))
    if args.with_mcp:
        checks.extend(check_mcp(find_mcp_server(script_path, skills_root)))
    if args.project:
        checks.extend(check_project(args.project.resolve()))

    failed_required = [c for c in checks if c["required"] and not c["ok"]]
    overall_ok = len(failed_required) == 0

    if args.json:
        print(json.dumps({"overall": "pass" if overall_ok else "fail", "checks": checks}, indent=2))
    else:
        for c in checks:
            tag = "OK" if c["ok"] else ("FAIL" if c["required"] else "WARN")
            print(f"[{tag:4s}] {c['name']}: {c['detail']}")
        print(f"\nResult: {'PASS' if overall_ok else 'FAIL'} ({len(checks) - len(failed_required)}/{len(checks)} checks OK)")

    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
