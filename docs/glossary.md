# Domain Glossary

Canonical terms, acronyms, and entities used across the project.

| Term | Definition | Aliases / Notes |
|---|---|---|
| Harness | AI coding client/assistant environment (Antigravity, Claude Code, Copilot, Codex, Cursor, Kiro) | AI IDE / Agent |
| LTM | Local Long-Term Memory stored as append-only JSONL in `ltm/` | `ltm/bin/ltm.py` |
| Team Memory MCP | Git-backed stdio MCP server sharing ADRs, lessons, and handoffs across a team | `team-memory-mcp` |
| Secret Guard | Stdlib-only Secret & PII scanner/redactor (`scripts/secret_guard.py`) | Pre-commit / CI gate |
| Observability | Uniform NDJSON execution logging (`scripts/ai_kit_log.py`) + Web UI (`ai-kit observability`) | Datadog/Vector-ready |
