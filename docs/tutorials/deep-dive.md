# AI-KIT Extended Feature-by-Feature Demo & Governance Guide

> **Language:** English | [Italiano](deep-dive.it.md) | [Interactive Animated Walkthrough](https://spagonic.github.io/harnkit/demo/)

![AI-KIT Architecture](../assets/ai-kit-architecture-hero.jpg)

---

## 1. Global Installation (Once per Machine)

```bash
# Linux / macOS
curl -fsSL https://raw.githubusercontent.com/spagonic/harnkit/main/install.sh | sh
```
```powershell
# Windows (PowerShell)
irm https://raw.githubusercontent.com/spagonic/harnkit/main/install.ps1 | iex
```
Verify prerequisites and global skills:
```bash
ai-kit prereqs
ai-kit version
```

---

## 2. Project Setup & Existing Repo Safety

When installing AI-KIT on an existing repository:
```bash
ai-kit setup /path/to/repo --profile enterprise
```
- **Existing `docs/*.md` are never overwritten** (only missing structured templates are added).
- **Pre-edit backup** is created in `.ai-kit-backup/` before touching `AGENTS.md`, `CLAUDE.md`, or `.github/copilot-instructions.md`.
- **Cross-harness wrappers** keep Antigravity, Claude Code, Copilot, Codex, Kiro, and Cursor aligned on the same `AGENTS.md`.

---

## 3. Session Lifecycle & Token Efficiency (`SESSION START` / `SESSION END`)

- **`SESSION START` / `INIZIO SESSIONE`**: checks AI-KIT version (12h TTL), reads `ltm/runtime/last-recall.md` and `docs/`, pulls live `team-memory` updates (`team_recall`), and runs `doc-merge --shared` (read-only) to flag colleague updates or conflicts.
- **`SESSION END` / `FINE SESSIONE`**: presents a single pre-classified `[LOCAL]` vs `[SHARED]` list for one-shot confirmation, updates `docs/` / `team-memory`, saves LTM checkpoint + `regenerate`, cleans `tmp/`, and checks backups older than 7 days.
- **Caveman Mode (`🦴`)**: drops filler/prose while keeping paths, symbols, errors, and code blocks exact.

---

## 4. Knowledge Lifecycle: LTM ↔ Docs, `promote` & `doc-merge`

![Knowledge Lifecycle](../assets/ai-kit-knowledge-flow.jpg)

### Promote local LTM checkpoint to shared `docs/`
```bash
ai-kit promote --id chk_001 --target docs/decisions.md
```
1. Scans candidate text with `secret_guard.py` (blocks secrets/PII).
2. Checks for conflicts against `docs/decisions.md`.
3. Appends structured section with Git account attribution (`<!-- ai-kit:author="Name <email>" -->`) and marks `promoted_to` in LTM.

### Detect & merge redundant/conflicting docs (`doc-merge`)
```bash
ai-kit doc-merge --shared           # Read-only scan (IDENTICAL, REDUNDANT, CONFLICT, BROKEN_LINK)
ai-kit doc-merge --shared --apply   # Backup + collapse IDENTICAL sections preserving all authors
```
- **Live conflict check**: `ltm.py checkpoint` and `team-memory-mcp` (`team_record_decision`, `team_record_lesson`) also detect opposing values/polarity live at write time.

---

## 5. Shared Team Docs (`team-memory-mcp`) & Account Filter

- **MCP 2.0 (`2026-07-28`) Level 1**: `team-memory-mcp/server.py` supports stateless `server/discover`, `_meta.protocolVersion` negotiation, and `ttlMs` caching hints on `tools/list`, while remaining backward-compatible with `2024-11-05` `initialize`.
- **Shared Web UI with Account Filter**:
  ```bash
  ai-kit shared-doc --pull
  ```
  Filter shared Markdown docs by **Project**, **Folder**, and **Git Account** (`#authorFilter`).

---

## 6. Harness Alignment & Provenance (`ai-kit sync`)

```bash
ai-kit sync          # Read-only status: ALIGNED / DRIFT / MISSING
ai-kit sync --apply  # Sync global skills + stamp provenance marker on harness wrappers
```

---

## 7. Governance, Security, Telemetry & Automated Test Reports

![Governance and Telemetry](../assets/ai-kit-governance-telemetry.jpg)

- **Git Hooks & CI Gate**:
  ```bash
  ai-kit hooks install
  ai-kit ci-check
  ```
- **External Backups**:
  ```bash
  ai-kit backup --reason "pre-refactor"
  ```
- **Real Transcript Telemetry** (read-only across Claude Code, Codex, Kiro, Copilot, Antigravity — never stores prompts):
  ```bash
  ai-kit telemetry
  ai-kit observability   # Web UI with live Harness Telemetry bar + NDJSON log search/purge
  ```
- **Automated Test Report** (always generated in `ltm/reports/test-report-latest.md` & `.json`, plus GitHub Actions `$GITHUB_STEP_SUMMARY`):
  ```bash
  python scripts/test_report.py
  ```
