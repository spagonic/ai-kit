#!/usr/bin/env python3
"""self_update.py — Check for AI-KIT updates on GitHub and auto-update skills & projects.

Stdlib-only updater for AI-KIT (default repo: spagonic/ai-kit, branch: main).
Works for public GitHub repos out of the box (or private repos with --token / GITHUB_TOKEN).

Examples:
  python ~/.agents/skills/ai-kit/scripts/self_update.py --check
  python ~/.agents/skills/ai-kit/scripts/self_update.py --apply
  python ~/.agents/skills/ai-kit/scripts/self_update.py --apply --scan-dir C:\\temp
"""

from __future__ import annotations

import argparse
import datetime as dt
import io
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

DEFAULT_REPO = "spagonic/ai-kit"
DEFAULT_BRANCH = "main"
RELEASE_FILE = ".installed-release.json"


def parse_local_version(skills_root: Path) -> str:
    setup_py = skills_root / "ai-kit" / "scripts" / "ai_kit_setup.py"
    if not setup_py.is_file():
        return "0.0.0"
    text = setup_py.read_text(encoding="utf-8", errors="replace")
    m = re.search(r'^AI_KIT_VERSION\s*=\s*"([^"]+)"', text, re.MULTILINE)
    return m.group(1) if m else "0.0.0"


def read_installed_meta(skills_root: Path) -> dict[str, Any]:
    meta_path = skills_root / "ai-kit" / RELEASE_FILE
    if meta_path.is_file():
        try:
            data = json.loads(meta_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except json.JSONDecodeError:
            pass
    return {}


def http_get_bytes(url: str, token: str = "", timeout: int = 20) -> bytes:
    headers = {"User-Agent": "ai-kit-updater/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_remote_info(
    repo: str,
    branch: str,
    token: str = "",
    base_url: str = "",
) -> dict[str, Any]:
    if base_url:
        raw_setup_url = f"{base_url.rstrip('/')}/ai-kit/scripts/ai_kit_setup.py"
        zip_url = f"{base_url.rstrip('/')}/dist/ai-kit.zip"
        meta_url = f"{base_url.rstrip('/')}/release.json"
        remote_sha = ""
        try:
            meta = json.loads(http_get_bytes(meta_url, token).decode("utf-8"))
            remote_sha = str(meta.get("sha", ""))
        except Exception:
            pass
    else:
        api_url = f"https://api.github.com/repos/{repo}/commits/{branch}"
        remote_sha = ""
        try:
            commit_data = json.loads(http_get_bytes(api_url, token).decode("utf-8"))
            remote_sha = str(commit_data.get("sha", ""))[:12]
        except Exception:
            pass
        ref = remote_sha or branch
        raw_setup_url = f"https://raw.githubusercontent.com/{repo}/{ref}/ai-kit/scripts/ai_kit_setup.py"
        zip_url = f"https://github.com/{repo}/raw/{ref}/dist/ai-kit.zip"

    setup_text = http_get_bytes(raw_setup_url, token).decode("utf-8", errors="replace")
    m = re.search(r'^AI_KIT_VERSION\s*=\s*"([^"]+)"', setup_text, re.MULTILINE)
    remote_version = m.group(1) if m else "unknown"
    return {
        "repo": repo,
        "branch": branch,
        "remote_version": remote_version,
        "remote_sha": remote_sha,
        "zip_url": zip_url,
    }


def version_tuple(v: str) -> tuple[int, ...]:
    nums = [int(x) for x in re.findall(r"\d+", v)]
    return tuple(nums) if nums else (0,)


def check_for_updates(skills_root: Path, repo: str, branch: str, token: str = "", base_url: str = "") -> dict[str, Any]:
    local_version = parse_local_version(skills_root)
    meta = read_installed_meta(skills_root)
    local_sha = str(meta.get("sha", ""))
    remote = fetch_remote_info(repo, branch, token=token, base_url=base_url)

    newer_ver = version_tuple(remote["remote_version"]) > version_tuple(local_version)
    newer_sha = bool(remote["remote_sha"] and local_sha and remote["remote_sha"] != local_sha)
    first_track = bool(remote["remote_sha"] and not local_sha and remote["remote_version"] == local_version)
    update_available = newer_ver or newer_sha

    return {
        "skills_root": str(skills_root),
        "local_version": local_version,
        "local_sha": local_sha or None,
        "remote_version": remote["remote_version"],
        "remote_sha": remote["remote_sha"] or None,
        "update_available": update_available,
        "sha_untracked_locally": first_track,
        "zip_url": remote["zip_url"],
    }


def backup_skills(skills_root: Path) -> str | None:
    targets = [skills_root / name for name in ("ai-kit", "caveman", "team-memory-mcp") if (skills_root / name).exists()]
    if not targets:
        return None
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    dest_base = Path.home() / ".ai-kit-backups" / f"skills-{stamp}"
    dest_base.mkdir(parents=True, exist_ok=True)
    for src in targets:
        shutil.copytree(src, dest_base / src.name, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    return str(dest_base)


def apply_update(skills_root: Path, zip_url: str, remote_version: str, remote_sha: str, token: str = "") -> dict[str, Any]:
    raw_zip = http_get_bytes(zip_url, token=token, timeout=45)
    with zipfile.ZipFile(io.BytesIO(raw_zip)) as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"Corrupted ZIP entry: {bad}")

        backup_dir = backup_skills(skills_root)
        skills_root.mkdir(parents=True, exist_ok=True)

        # Clean extract into staging temp inside skills_root, then replace target folders
        staging = skills_root / ".ai-kit-update-staging"
        if staging.exists():
            shutil.rmtree(staging)
        staging.mkdir(parents=True)
        try:
            for member in zf.infolist():
                rel = Path(member.filename)
                if rel.is_absolute() or ".." in rel.parts:
                    continue
                zf.extract(member, staging)

            updated_dirs: list[str] = []
            for folder in ("ai-kit", "caveman", "team-memory-mcp"):
                src = staging / folder
                if src.is_dir():
                    dest = skills_root / folder
                    if dest.exists():
                        shutil.rmtree(dest)
                    shutil.copytree(src, dest)
                    updated_dirs.append(folder)
        finally:
            if staging.exists():
                shutil.rmtree(staging, ignore_errors=True)

    meta = {
        "version": parse_local_version(skills_root) or remote_version,
        "sha": remote_sha,
        "updated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    (skills_root / "ai-kit" / RELEASE_FILE).write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return {"updated_dirs": updated_dirs, "backup_dir": backup_dir, "installed": meta}


def upgrade_projects(skills_root: Path, projects: list[Path], scan_dir: Path | None) -> list[dict[str, Any]]:
    targets: list[Path] = [p.expanduser().resolve() for p in projects if p.expanduser().is_dir()]
    if scan_dir and scan_dir.expanduser().is_dir():
        resolved_scan = scan_dir.expanduser().resolve()
        if (resolved_scan / ".ai-kit.json").is_file() and resolved_scan not in targets:
            targets.append(resolved_scan)
        for child in sorted(resolved_scan.iterdir(), key=lambda x: x.name.lower()):
            if child.is_dir() and (child / ".ai-kit.json").is_file() and child not in targets:
                targets.append(child)

    setup_py = skills_root / "ai-kit" / "scripts" / "ai_kit_setup.py"
    check_py = skills_root / "ai-kit" / "scripts" / "check_install.py"
    results: list[dict[str, Any]] = []
    for proj in targets:
        s_proc = subprocess.run([sys.executable, str(setup_py), str(proj), "--yes"], capture_output=True, text=True, check=False)
        c_proc = subprocess.run([sys.executable, str(check_py), "--skills-root", str(skills_root), "--project", str(proj), "--strict"], capture_output=True, text=True, check=False)
        results.append({
            "project": str(proj),
            "setup_ok": s_proc.returncode == 0,
            "strict_check_ok": c_proc.returncode == 0,
        })
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Check for and apply AI-KIT updates from GitHub.")
    parser.add_argument("--repo", default=os.environ.get("AI_KIT_REPO", DEFAULT_REPO), help=f"GitHub owner/repo (default: {DEFAULT_REPO})")
    parser.add_argument("--branch", default=os.environ.get("AI_KIT_BRANCH", DEFAULT_BRANCH), help=f"Git branch (default: {DEFAULT_BRANCH})")
    parser.add_argument("--skills-root", type=Path, default=Path.home() / ".agents" / "skills", help="Global skills directory")
    parser.add_argument("--token", default=os.environ.get("GITHUB_TOKEN", ""), help="Optional GitHub token (for private repos)")
    parser.add_argument("--base-url", default="", help="Optional HTTP base URL (for testing/mirrors)")
    parser.add_argument("--check", action="store_true", help="Only check if an update is available")
    parser.add_argument("--apply", action="store_true", help="Download and apply update to --skills-root")
    parser.add_argument("--projects", nargs="*", type=Path, default=[], help="Optional projects to upgrade after --apply")
    parser.add_argument("--scan-dir", type=Path, default=None, help="Optional parent dir to auto-upgrade .ai-kit.json projects")
    args = parser.parse_args()

    skills_root = args.skills_root.expanduser().resolve()
    try:
        info = check_for_updates(skills_root, args.repo, args.branch, token=args.token, base_url=args.base_url)
    except urllib.error.HTTPError as exc:
        print(json.dumps({"error": f"HTTP {exc.code}: {exc.reason} (verify repo is public or pass --token)"}, indent=2))
        return 1
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, indent=2))
        return 1

    if not args.apply:
        print(json.dumps(info, indent=2))
        return 0

    if not info["update_available"] and not args.projects and not args.scan_dir:
        # Still record sha if untracked or report up-to-date
        res = {"status": "up_to_date", **info}
        print(json.dumps(res, indent=2))
        return 0

    applied = apply_update(
        skills_root,
        info["zip_url"],
        info["remote_version"],
        info["remote_sha"] or "",
        token=args.token,
    )
    upgraded = upgrade_projects(skills_root, args.projects, args.scan_dir) if (args.projects or args.scan_dir) else []
    print(json.dumps({"status": "updated", "check": info, "applied": applied, "upgraded_projects": upgraded}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
