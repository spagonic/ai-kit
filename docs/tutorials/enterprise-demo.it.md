# AI-KIT Enterprise Tutorial & Video Demo

> **Lingua:** [English](enterprise-demo.md) | Italiano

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

## 2. Comandi unificati `/ai-kit`

| Comando | Azione |
|---|---|
| `/ai-kit help` | Elenca tutti i comandi disponibili |
| `/ai-kit local-doc` | Apre Web UI LTM locale (`ltm_web.py`) |
| `/ai-kit shared-doc` | Apre Web UI docs condivisi su Git (`team_web.py`) |
| `/ai-kit backup` | Esegue backup (se `--reason`) e apre Web UI ricerca/purge (`backup_web.py`) |
| `ai-kit version` | Confronta versione global, workspace e remota (sola lettura) |
| `ai-kit update` | Aggiorna skill globali e workspace (`--scan-dir`, `--sync-policy`) |
| `ai-kit observability` | Apre Web UI log NDJSON (`observability_web.py`) |
| `ai-kit hooks` | Installa/verifica/rimuove Git hooks `pre-commit` e `pre-push` |
| `/ai-kit digest` | Riepilogo decisioni, lezioni e handoff del team |
| `/ai-kit secret-scan` | Scansiona file o `--staged` per segreti/PII |
| `/ai-kit ci-check` | Gate CI completo (`--strict --policy --scan-secrets`) |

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

## 4. Storyboard per Video Demo (4 minuti)

### Scena 1 — Il problema (0:00 - 0:45)
- Mostra un progetto con `.cursorrules`, `CLAUDE.md`, `.kiro/` disallineati e nessun contesto tra sessioni.
- Esegui `ai_kit.py setup . --profile enterprise` e mostra la migrazione automatica con backup.

### Scena 2 — Risparmio token & continuità LTM (0:45 - 1:45)
- Scrivi `INIZIO SESSIONE` in chat: mostra check versione automatico, lettura LTM/docs e risposte compatte `🦴` Caveman Mode.
- Lancia `/ai-kit local-doc` per mostrare ricerca checkpoint, conflitti e harmonize nella Web UI.

### Scena 3 — Condivisione Team & Sicurezza Enterprise (1:45 - 3:00)
- Mostra `team-memory-mcp`: registra una decisione (`team_record_decision`) e aprila con `/ai-kit shared-doc`.
- Prova a inserire un token `ghp_...` finto e mostra il blocco automatico di `secret_guard.py` + `/ai-kit ci-check`.

### Scena 4 — Backup Manager & Multi-Workspace Update (3:00 - 4:00)
- Lancia `/ai-kit backup --reason "demo"` e mostra la Web UI ricerca/purge tra backup globali e locali.
- Lancia `/ai-kit version --scan-dir ~/projects` + `/ai-kit update --scan-dir ~/projects` per mostrare l'aggiornamento centralizzato con dual-version tracking.
