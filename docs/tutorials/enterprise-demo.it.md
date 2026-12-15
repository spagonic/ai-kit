# HARNKIT (ex AI-KIT) Enterprise Tutorial & Demo

> **Lingua:** [English](enterprise-demo.md) | Italiano | [Guida Estesa per Funzionalità](deep-dive.it.md) | [Walkthrough Interattivo Animato](https://spagonic.github.io/harnkit/demo/)

![AI-KIT Enterprise Demo](../assets/ai-kit-demo.gif)

Guida pratica end-to-end per onboarding team, uso quotidiano multi-harness e demo walkthrough che mostrano funzionalità e benefici di **AI-KIT**.

## 1. Onboarding in 60 secondi (`--profile enterprise`)

```bash
# 1. Verifica installazione globale e prerequisiti
python3 ~/.agents/skills/ai-kit/scripts/ai_kit.py doctor

# 2. Setup enterprise di un nuovo repository o migrazione da .kiro/.cursorrules
python3 ~/.agents/skills/ai-kit/scripts/ai_kit.py setup /path/to/repo --profile enterprise \
  --team-git-url "https://github.com/org/team-memory.git" \
  --team-branch team-memory --team-subdir docs
```

*(Su Windows PowerShell sostituire `~/.agents/...` con `$env:USERPROFILE\.agents\...` e `python3` con `python`.)*

Cosa viene creato automaticamente:
- `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md` (regole unificate per tutti gli harness)
- `docs/` con schema ADR/Lessons/Runbook/Security/Handoffs
- `ltm/` (memoria locale persistente `stdlib-only`)
- `scripts/backup.py`, `scripts/backup_web.py`, `scripts/secret_guard.py`
- `ai-kit.policy.json` (policy di org verificabile in CI)
- `.mcp.json` e `.vscode/mcp.json` per `team-memory-mcp`

## 2. Comandi unificati `/harnkit` *(alias `/ai-kit` attivo per compatibilità)*

| Comando | Azione |
|---|---|
| `/harnkit help` | Elenca tutti i comandi disponibili |
| `/harnkit local-doc` | Apre Web UI LTM locale (`ltm_web.py`) |
| `/harnkit shared-doc` | Apre Web UI docs condivisi su Git (`team_web.py`, con filtro Account Git) |
| `/harnkit doc-merge` | Rileva doc ridondanti, in conflitto o link `.md` rotti (`--shared`, `--apply`) |
| `/harnkit promote` | Promuove un checkpoint/concetto LTM locale verso `docs/` condivisa |
| `/harnkit sync` | Verifica/sincronizza skill globali e provenienza wrapper harness (`--apply`) |
| `/harnkit telemetry` | Telemetria reale da transcript locali (token API, tool call, uso skill) |
| `/harnkit backup` | Esegue backup (se `--reason`) e apre Web UI ricerca/purge (`backup_web.py`) |
| `harnkit version` | Confronta versione global, workspace e remota (sola lettura) |
| `harnkit update` | Aggiorna skill globali e workspace (`--scan-dir`, `--sync-policy`, banner rename) |
| `harnkit observability` | Apre Web UI log NDJSON & Telemetria (`observability_web.py`) |
| `harnkit hooks` | Installa/verifica/rimuove Git hooks `pre-commit` e `pre-push` |
| `/harnkit digest` | Riepilogo decisioni, lezioni e handoff del team |
| `/harnkit secret-scan` | Scansiona file o `--staged` per segreti/PII |
| `/harnkit ci-check` | Gate CI completo (`--strict --policy --scan-secrets`) |

## 3. I 4 Web Server — Cosa puoi fare e come usarli

Tutte e 4 le Web UI girano in locale su `127.0.0.1` (zero dipendenze esterne) e offrono una **sidebar laterale sticky e richiudibile (`☰`)** con filtro per **Progetto**:

### 1. Local LTM Explorer (`ai-kit local-doc`)
![Local LTM Explorer](../assets/ui-local-doc.png)
- **Cosa puoi fare**: esplorare `checkpoints`, `open threads`, `sessions` ed `events`; filtrare per **Progetto** o **File/Path**; visualizzare `last-recall.md` e conflitti; eliminare record obsoleti o eseguire **Harmonize** (`--keep-last`, compattazione eventi, chiusura thread vecchi).
- **Come**:
  ```bash
  ai-kit local-doc                    # Avvia Web UI e apre il browser
  ai-kit local-doc --port 8765        # Porta fissa
  ```

### 2. Shared Team Docs (`ai-kit shared-doc`)
![Shared Team Docs](../assets/ui-shared-doc.png)
- **Cosa puoi fare**: cercare nella documentazione condivisa (`decisions.md`, `architecture.md`, `lessons.md`, `handoffs/`), filtrare per **Progetto**, **Cartella** e **Account Git**, leggere i file con autore visibile e aggiornare dal repo team con **Sync Git (Pull)**.
- **Come**:
  ```bash
  ai-kit shared-doc                   # Avvia Web UI documentazione condivisa (con filtro Account)
  ai-kit shared-doc --pull            # Esegue git pull prima di aprire la UI
  ai-kit doc-merge --shared           # Rileva sezioni ridondanti o in conflitto tra autori
  ai-kit promote --id <chk-id>        # Promuove concetto LTM locale verso doc condivisa
  ai-kit digest                       # Riepilogo attività team da terminale
  ```

### 3. Backup Manager (`ai-kit backup`)
![Backup Manager](../assets/ui-backup.png)
- **Cosa puoi fare**: cercare snapshot pre-edit tra backup `global` (`~/.ai-kit-backups/`), `local` (`.ai-kit-backup/`) e `skills-*`; filtrare per **Scope**, **Progetto** ed **Età minima (giorni)**; ispezionare i file nello snapshot; fare purge selettivo o `> N giorni`.
- **Come**:
  ```bash
  ai-kit backup                       # Apre Web UI ricerca/purge backup
  ai-kit backup --reason "pre-edit"   # Crea snapshot e poi apre la UI
  ai-kit backup --reason "snap" --no-web  # Solo snapshot CLI
  ```

### 4. Observability Logs (`ai-kit observability`)
![Observability Logs](../assets/ui-observability.png)
- **Cosa puoi fare**: ispezionare i log giornalieri NDJSON (`~/.ai-kit-logs/ai-kit-YYYY-MM-DD.jsonl`); filtrare per **Stato** (`ok`/`error`/`interrupted`), **Script** e **Progetto**; vedere numero file e dimensione su disco; eliminare righe o fare purge dei log più vecchi di `N` giorni (default `7`).
- **Come**:
  ```bash
  ai-kit observability                # Apre Web UI Observability (con barra Telemetria Harness reale)
  ai-kit observability --purge-days 7 # Purge da CLI dei log > 7 giorni
  ai-kit telemetry                    # Riepilogo CLI token reali, tool call e uso skill dai transcript
  ai-kit sync                         # Verifica allineamento skill globali e provenienza wrapper harness
  ```

## 4. Test Report Automatico & Walkthrough Interattivo

- **Walkthrough Interattivo Animato (10 capitoli, ~7 min):** [https://spagonic.github.io/harnkit/demo/](https://spagonic.github.io/harnkit/demo/)
- **Test Report Automatico (`scripts/test_report.py`):** esegue `verify_ai_kit.py`, `ltm.py selftest`, `server.py --selftest` (MCP `2024-11-05` + MCP 2.0 `2026-07-28` Livello 1) e tutti i 15 test E2E/unit, generando `ltm/reports/test-report-latest.md` + `$GITHUB_STEP_SUMMARY` in CI.
