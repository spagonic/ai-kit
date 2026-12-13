#!/usr/bin/env python3
"""ai_kit_log.py — Unified NDJSON observability logger for all AI-KIT scripts.

Writes one structured JSON line per script execution to ~/.ai-kit-logs/ai-kit.jsonl
(or AI_KIT_LOG_FILE), ready for Datadog / Vector / FluentBit / ELK or `ai-kit observability`.

Usage in any script:
  from ai_kit_log import run_logged
  if __name__ == "__main__":
      raise SystemExit(run_logged("my_script.py", main))
"""

from __future__ import annotations

import datetime as dt
import json
import os
import platform
import re
import sys
import time
from pathlib import Path
from typing import Callable

MAX_LOG_BYTES = 10 * 1024 * 1024  # 10 MB simple rotation
_SECRET_RE = re.compile(
    r"(?:gh[pousr]_[A-Za-z0-9]{10,}|github_pat_[A-Za-z0-9_]{10,}|AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9\-_]{16,}|AIza[0-9A-Za-z\-_]{20,}|xox[baprs]-[0-9A-Za-z\-]{10,})"
)
_SENSITIVE_FLAGS = ("--token", "--password", "--secret", "--api-key")


def default_log_file() -> Path:
    env_path = os.environ.get("AI_KIT_LOG_FILE", "").strip()
    if env_path:
        return Path(env_path).expanduser().resolve()
    return Path.home() / ".ai-kit-logs" / "ai-kit.jsonl"


def redact_argv(argv: list[str]) -> list[str]:
    out: list[str] = []
    mask_next = False
    for arg in argv:
        if mask_next:
            out.append("[REDACTED]")
            mask_next = False
            continue
        if any(arg == flg for flg in _SENSITIVE_FLAGS):
            out.append(arg)
            mask_next = True
            continue
        if any(arg.startswith(f"{flg}=") for flg in _SENSITIVE_FLAGS):
            k = arg.split("=", 1)[0]
            out.append(f"{k}=[REDACTED]")
            continue
        out.append(_SECRET_RE.sub("[REDACTED]", arg))
    return out


def emit_event(record: dict) -> None:
    if os.environ.get("AI_KIT_LOG_DISABLE", "").strip() == "1":
        return
    log_path = default_log_file()
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        if log_path.is_file() and log_path.stat().st_size > MAX_LOG_BYTES:
            rotated = log_path.with_suffix(".jsonl.1")
            if rotated.exists():
                rotated.unlink()
            log_path.replace(rotated)
        line = json.dumps(record, ensure_ascii=False, separators=(",", ":"))
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(line + "\n")
        if os.environ.get("AI_KIT_LOG_STDERR", "").strip() == "1":
            sys.stderr.write(line + "\n")
    except OSError:
        pass


def run_logged(script_name: str, main_fn: Callable[[], int | None], project: str = "") -> int:
    start = time.perf_counter()
    exit_code = 0
    status = "ok"
    err_msg = ""
    try:
        rc = main_fn()
        exit_code = int(rc) if rc is not None else 0
        if exit_code != 0:
            status = "error"
    except KeyboardInterrupt:
        exit_code = 130
        status = "interrupted"
    except SystemExit as exc:
        code = exc.code
        exit_code = code if isinstance(code, int) else (0 if code is None else 1)
        if exit_code == 130:
            status = "interrupted"
        elif exit_code != 0:
            status = "error"
    except Exception as exc:
        exit_code = 1
        status = "error"
        err_msg = str(exc)
        raise
    finally:
        dur_ms = round((time.perf_counter() - start) * 1000, 2)
        rec = {
            "timestamp": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "service": "ai-kit",
            "script": script_name,
            "project": project or str(Path.cwd()),
            "os": platform.system().lower(),
            "python": platform.python_version(),
            "argv": redact_argv(sys.argv[1:]),
            "duration_ms": dur_ms,
            "exit_code": exit_code,
            "status": status,
        }
        if err_msg:
            rec["error"] = err_msg
        emit_event(rec)
    return exit_code
