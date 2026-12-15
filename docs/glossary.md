# Domain Glossary

Canonical terms, acronyms, and entities used across the project.

| Term | Definition | Aliases / Notes |
|---|---|---|
| Harness | AI coding client/assistant environment (Antigravity, Claude Code, Copilot, Codex, Cursor, Kiro) | AI IDE / Agent |
| HARNKIT | Harness-independent toolkit (formerly AI-KIT) providing LTM, Enterprise Docs, Team Memory MCP 2.0, and Governance | `harnkit` / legacy `ai-kit` |
| LTM | Local Long-Term Memory stored as append-only JSONL in `ltm/` | `ltm/bin/ltm.py` |
| Team Memory MCP | Git-backed stdio MCP server (`2024-11-05` + `2026-07-28` Level 1) sharing ADRs, lessons, and handoffs across a team | `team-memory-mcp` |
| Doc Merge & Promote | Native Markdown deduplication, conflict/broken-link check, and LTM-to-shared promotion (`scripts/doc_merge.py`) | `harnkit doc-merge` / `promote` |
| Sync Provenance | Cross-harness skill & wrapper alignment with `<!-- ai-kit:source="..." -->` tracking (`ai-kit/scripts/sync_mgr.py`) | `harnkit sync` |
| Transcript Telemetry | Read-only local harness transcript scanner for real API tokens, tool calls, and skill activations (`scripts/transcript_telemetry.py`) | `harnkit telemetry` |
| Secret Guard | Stdlib-only Secret & PII scanner/redactor (`scripts/secret_guard.py`) | Pre-commit / CI gate |
| Observability | Uniform NDJSON execution logging (`scripts/ai_kit_log.py`) + Web UI (`harnkit observability`) | Datadog/Vector-ready |
