#!/usr/bin/env python3
"""Enterprise test suite for AI-KIT (stdlib unittest)."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class AIKitEnterpriseTests(unittest.TestCase):
    def test_01_setup_idempotent_team_mcp_and_drift(self) -> None:
        setup_py = ROOT / "ai-kit" / "scripts" / "ai_kit_setup.py"
        check_py = ROOT / "ai-kit" / "scripts" / "check_install.py"

        with tempfile.TemporaryDirectory(prefix="aikit-test-") as tmp:
            proj = Path(tmp) / "repo"
            proj.mkdir()
            (proj / "AGENTS.md").write_text("# Custom Header\n\nKeep this rule.\n", encoding="utf-8")

            r1 = subprocess.run(
                [
                    sys.executable,
                    str(setup_py),
                    str(proj),
                    "--yes",
                    "--team-git-url",
                    "https://example.com/team-mem.git",
                    "--team-branch",
                    "team-memory",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn('"valid": true', r1.stdout.lower())

            agents = (proj / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("# Custom Header", agents)
            self.assertIn("Keep this rule.", agents)
            self.assertIn("INIZIO SESSIONE", agents)
            self.assertIn("FINE SESSIONE", agents)

            cfg = json.loads((proj / ".ai-kit.json").read_text(encoding="utf-8"))
            m = re.search(r'^AI_KIT_VERSION\s*=\s*"([^"]+)"', setup_py.read_text(encoding="utf-8"), re.MULTILINE)
            self.assertIsNotNone(m)
            self.assertEqual(cfg.get("ai_kit_version"), m.group(1))
            self.assertIn("ltm/bin/ltm.py", cfg.get("resource_hashes", {}))
            self.assertTrue((proj / ".mcp.json").is_file())

            # Strict check_install passes when synced
            chk_ok = subprocess.run(
                [sys.executable, str(check_py), "--skills-root", str(ROOT), "--project", str(proj), "--strict"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk_ok.returncode, 0, chk_ok.stdout + chk_ok.stderr)

            # Introduce drift in ltm.py -> strict check must fail
            (proj / "ltm" / "bin" / "ltm.py").write_text("# drifted\n", encoding="utf-8")
            chk_drift = subprocess.run(
                [sys.executable, str(check_py), "--skills-root", str(ROOT), "--project", str(proj), "--strict"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(chk_drift.returncode, 0)
            self.assertIn("project_drift", chk_drift.stdout)

    def test_01b_team_mcp_gh_user_vscode_and_env_merge(self) -> None:
        setup_py = ROOT / "ai-kit" / "scripts" / "ai_kit_setup.py"
        check_py = ROOT / "ai-kit" / "scripts" / "check_install.py"
        with tempfile.TemporaryDirectory(prefix="aikit-mcp-") as tmp:
            proj = Path(tmp) / "repo"
            proj.mkdir()
            base = [sys.executable, str(setup_py), str(proj), "--yes", "--team-git-url", "https://example.com/m.git",
                    "--team-branch", "team-memory", "--team-subdir", "docs", "--author", "alice"]
            subprocess.run(base + ["--team-gh-user", "alice-gh", "--team-git-email", "alice@users.noreply.github.com"],
                           capture_output=True, text=True, check=True)

            for path, key in ((proj / ".mcp.json", "mcpServers"), (proj / ".vscode" / "mcp.json", "servers")):
                env = json.loads(path.read_text(encoding="utf-8"))[key]["team-memory"]["env"]
                self.assertEqual(env["TEAM_MEMORY_SUBDIR"], "docs")
                self.assertEqual(env["TEAM_MEMORY_AUTHOR"], "alice")
                pairs = {env[f"GIT_CONFIG_KEY_{i}"]: env[f"GIT_CONFIG_VALUE_{i}"] for i in range(int(env["GIT_CONFIG_COUNT"]))}
                self.assertIn("--user alice-gh", pairs["credential.https://github.com.helper"])
                self.assertEqual(pairs["user.email"], "alice@users.noreply.github.com")
            self.assertTrue((proj / "scripts" / "git_credential_gh_user.py").is_file())
            self.assertTrue((proj / "scripts" / "mcp_probe.py").is_file())

            # User-added env keys must survive a re-run (config comes from .ai-kit.json)
            mcp = json.loads((proj / ".mcp.json").read_text(encoding="utf-8"))
            mcp["mcpServers"]["team-memory"]["env"]["CUSTOM_VAR"] = "keep"
            (proj / ".mcp.json").write_text(json.dumps(mcp), encoding="utf-8")
            subprocess.run([sys.executable, str(setup_py), str(proj), "--yes"], capture_output=True, text=True, check=True)
            env2 = json.loads((proj / ".mcp.json").read_text(encoding="utf-8"))["mcpServers"]["team-memory"]["env"]
            self.assertEqual(env2["CUSTOM_VAR"], "keep")
            self.assertIn("GIT_CONFIG_COUNT", env2)

            chk = subprocess.run([sys.executable, str(check_py), "--skills-root", str(ROOT), "--project", str(proj), "--strict"],
                                 capture_output=True, text=True, check=False)
            self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
            self.assertIn("project_vscode_mcp_json", chk.stdout)

    def test_02_backup_create_list_check_old_and_prune(self) -> None:
        backup_py = ROOT / "scripts" / "backup.py"
        with tempfile.TemporaryDirectory(prefix="aikit-bk-") as tmp:
            tmp_path = Path(tmp)
            proj = tmp_path / "proj"
            bk_root = tmp_path / "backups"
            proj.mkdir()
            (proj / "app.py").write_text("print('ok')\n", encoding="utf-8")

            res = subprocess.run(
                [sys.executable, str(backup_py), "--project", str(proj), "--backup-root", str(bk_root), "--reason", "unit"],
                capture_output=True,
                text=True,
                check=True,
            )
            payload = json.loads(res.stdout)
            self.assertEqual(payload["action"], "backup")
            self.assertEqual(payload["files_count"], 1)

            # Create an artificial 10-day-old backup folder
            container = Path(payload["backup_path"]).parent
            old_dir = container / "20200101-000000"
            old_dir.mkdir()
            (old_dir / "old.txt").write_text("old", encoding="utf-8")

            chk = subprocess.run(
                [sys.executable, str(backup_py), "--project", str(proj), "--backup-root", str(bk_root), "--check-old", "--retention-days", "7"],
                capture_output=True,
                text=True,
                check=True,
            )
            chk_data = json.loads(chk.stdout)
            self.assertEqual(chk_data["old_count"], 1)

            pruned = subprocess.run(
                [sys.executable, str(backup_py), "--project", str(proj), "--backup-root", str(bk_root), "--prune", "--retention-days", "7"],
                capture_output=True,
                text=True,
                check=True,
            )
            pruned_data = json.loads(pruned.stdout)
            self.assertEqual(pruned_data["removed"], ["20200101-000000"])
            self.assertFalse(old_dir.exists())

    def test_03_ltm_delete_harmonize_and_web_api(self) -> None:
        setup_py = ROOT / "ai-kit" / "scripts" / "ai_kit_setup.py"
        with tempfile.TemporaryDirectory(prefix="aikit-ltm-") as tmp:
            proj = Path(tmp) / "proj"
            proj.mkdir()
            subprocess.run([sys.executable, str(setup_py), str(proj), "--yes"], capture_output=True, check=True)

            ltm_py = proj / "ltm" / "bin" / "ltm.py"
            # Add duplicate + conflicting checkpoints
            for summary, files in [
                ("Same summary", "a.py"),
                ("Same summary", "a.py"),
                ("Different summary on same file", "a.py"),
                ("Unwanted entry", "junk.py"),
            ]:
                subprocess.run(
                    [sys.executable, str(ltm_py), "checkpoint", "--summary", summary, "--files", files],
                    cwd=str(proj),
                    capture_output=True,
                    check=True,
                )

            # Delete junk entry via CLI
            del_res = subprocess.run(
                [sys.executable, str(ltm_py), "delete", "--store", "checkpoints", "--match", "Unwanted", "--confirm"],
                cwd=str(proj),
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertIn("chk_000004", del_res.stdout)

            # Harmonize (dedupes the 2 identical summaries, flags conflict on a.py)
            harm_res = subprocess.run(
                [sys.executable, str(ltm_py), "harmonize", "--keep-last", "20", "--confirm"],
                cwd=str(proj),
                capture_output=True,
                text=True,
                check=True,
            )
            harm_json = json.loads(harm_res.stdout.splitlines()[-1])
            self.assertEqual(harm_json["harmonized"]["duplicate_ids"], ["chk_000001"])
            self.assertEqual(harm_json["harmonized"]["kept_checkpoints_count"], 2)
            self.assertEqual(len(harm_json["harmonized"]["conflicts"]), 1)

            # Test ltm_web HTTP API on ephemeral port
            sys.path.insert(0, str(proj / "ltm" / "bin"))
            try:
                import ltm_web  # type: ignore
                from http.server import ThreadingHTTPServer

                server = ThreadingHTTPServer(("127.0.0.1", 0), ltm_web.make_handler(proj))
                port = server.server_address[1]
                t = threading.Thread(target=server.serve_forever, daemon=True)
                t.start()
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/state", timeout=5) as resp:
                        state = json.loads(resp.read().decode("utf-8"))
                    self.assertEqual(len(state["stores"]["checkpoints"]), 2)
                    self.assertEqual(len(state["harmonize_preview"]["conflicts"]), 1)
                finally:
                    server.shutdown()
                    server.server_close()
            finally:
                sys.path.pop(0)

    def test_04_self_update_check_and_apply(self) -> None:
        self_update = ROOT / "ai-kit" / "scripts" / "self_update.py"
        from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

        with tempfile.TemporaryDirectory(prefix="aikit-upd-") as tmp:
            tmp_path = Path(tmp)
            srv_root = tmp_path / "remote"
            (srv_root / "ai-kit" / "scripts").mkdir(parents=True)
            (srv_root / "dist").mkdir(parents=True)
            (srv_root / "ai-kit" / "scripts" / "ai_kit_setup.py").write_text('AI_KIT_VERSION = "9.9.0"\n', encoding="utf-8")
            (srv_root / "release.json").write_text(json.dumps({"sha": "abc123def456"}), encoding="utf-8")
            shutil.copy2(ROOT / "dist" / "ai-kit.zip", srv_root / "dist" / "ai-kit.zip")

            skills_root = tmp_path / "skills"
            shutil.copytree(ROOT / "ai-kit", skills_root / "ai-kit")

            class QuietHandler(SimpleHTTPRequestHandler):
                def __init__(self, *a, **kw):
                    super().__init__(*a, directory=str(srv_root), **kw)

                def log_message(self, fmt, *a):
                    return

            server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
            port = server.server_address[1]
            t = threading.Thread(target=server.serve_forever, daemon=True)
            t.start()
            try:
                base_url = f"http://127.0.0.1:{port}"
                chk = subprocess.run(
                    [sys.executable, str(self_update), "--skills-root", str(skills_root), "--base-url", base_url, "--check"],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                chk_data = json.loads(chk.stdout)
                self.assertTrue(chk_data["update_available"])
                self.assertEqual(chk_data["remote_version"], "9.9.0")

                app = subprocess.run(
                    [sys.executable, str(self_update), "--skills-root", str(skills_root), "--base-url", base_url, "--apply"],
                    capture_output=True,
                    text=True,
                    check=True,
                )
                app_data = json.loads(app.stdout)
                self.assertEqual(app_data["status"], "updated")
                self.assertIn("ai-kit", app_data["applied"]["updated_dirs"])
                self.assertTrue((skills_root / "ai-kit" / ".installed-release.json").is_file())
            finally:
                server.shutdown()
                server.server_close()

    def test_05_global_skills_install_and_check_with_mcp(self) -> None:
        with tempfile.TemporaryDirectory(prefix="aikit-install-") as tmp:
            tmp_path = Path(tmp)
            skills_root = tmp_path / ".agents" / "skills"
            skills_root.mkdir(parents=True)
            for name in ("ai-kit", "caveman", "team-memory-mcp"):
                shutil.copytree(ROOT / name, skills_root / name)

            chk = subprocess.run(
                [
                    sys.executable,
                    str(skills_root / "ai-kit" / "scripts" / "check_install.py"),
                    "--skills-root",
                    str(skills_root),
                    "--with-mcp",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
            self.assertIn("Result: PASS", chk.stdout)


if __name__ == "__main__":
    unittest.main()
