# Guida all'Installazione — AI-KIT

Questa guida spiega come installare **AI-KIT** (`ai-kit` + `team-memory-mcp`) su una nuova macchina o in un nuovo progetto, partendo dallo ZIP `dist/ai-kit.zip` o da questo repository.

## Prerequisiti

- **Python 3.10+** nel `PATH` (nessuna dipendenza esterna richiesta: `ltm.py`, `ai_kit_setup.py` e `team-memory-mcp/server.py` usano solo la libreria standard Python).
- **Git** nel `PATH` (richiesto per `team-memory-mcp` e consigliato per LTM).

---

## Opzione A — Installazione globale della skill (consigliata)

Estrai o clona **AI-KIT** e copia la cartella `ai-kit/` nella directory globale delle skill dell'utente:

- **Windows (PowerShell)**:
  ```powershell
  New-Item -ItemType Directory -Force "$env:USERPROFILE\.agents\skills" | Out-Null
  Copy-Item -Recurse -Force ".\ai-kit" "$env:USERPROFILE\.agents\skills\ai-kit"
  Copy-Item -Recurse -Force ".\caveman" "$env:USERPROFILE\.agents\skills\caveman"
  ```
- **Linux / macOS**:
  ```bash
  mkdir -p ~/.agents/skills
  cp -r ./ai-kit ~/.agents/skills/ai-kit
  cp -r ./caveman ~/.agents/skills/caveman
  ```

---

## Opzione B — Installazione locale a un singolo progetto

```powershell
New-Item -ItemType Directory -Force "<PROGETTO>\.agents\skills" | Out-Null
Copy-Item -Recurse -Force ".\ai-kit" "<PROGETTO>\.agents\skills\ai-kit"
```

---

## Applicare AI-KIT a un progetto nuovo o esistente

Esegui il wizard interattivo (salva le scelte in `.ai-kit.json` e può essere rilanciato più volte per aggiornare o completare i parametri; usa `--yes` per modalità non-interattiva):

```bash
python "$HOME/.agents/skills/ai-kit/scripts/ai_kit_setup.py" "<PERCORSO_PROGETTO>"
```

*(Su Windows PowerShell usa `$env:USERPROFILE\.agents\skills\ai-kit\scripts\ai_kit_setup.py`.)*

### Cosa fa lo script
- Esegue prima un **backup automatico** in `.ai-kit-backup/<YYYYMMDD-HHMMSS>/` (ignorato da Git) di tutti i file esistenti (`.kiro/`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursorrules`, `.windsurfrules`, `docs/`, `ltm/store/`, ecc.). Supporta `--dry-run` per anteprima.
- Se trova `.kiro/`, migra `steering/*.md` in `docs/`, `specs/` in `docs/specs/` e altri file custom in `docs/migrated/kiro/`, poi rimuove `.kiro/`.
- Migra regole ibride/legacy (`.cursorrules`, `.cursor/rules/`, `.windsurfrules`, `GEMINI.md`) in `docs/migrated/` senza perdere nulla (con `--cleanup-legacy` rimuove gli originali dopo la migrazione).
- Crea o aggiorna `ltm/` in modalità `agent-managed` (preservando eventuali ledger `ltm/store/*.jsonl` già esistenti).
- Crea i template enterprise mancanti in `docs/` (`README.md`, `architecture.md`, `decisions.md`, `lessons.md`, `runbook.md`, `glossary.md`, `security.md`, `handoffs/README.md`) senza sovrascrivere file già presenti.
- Crea o aggiorna `AGENTS.md` (con direttiva "correggi sempre", backup obbligatorio fuori Git, driver LTM e Caveman Mode), `CLAUDE.md`, `.github/copilot-instructions.md`, `scripts/backup.ps1` e `docs/ltm-operations.md`.
- Aggiunge a `.gitignore` le regole per `ltm/` e `.ai-kit-backup/`.
- Esegue `regenerate` e `validate`.

---

## Configurare `team-memory-mcp` (condivisione live su Git)

Vedi le istruzioni complete in [team-memory-mcp/README.md](team-memory-mcp/README.md).
In sintesi, aggiungi il server al tuo client MCP impostando `TEAM_MEMORY_GIT_URL` verso un repository Git separato (o verso lo stesso repo con `TEAM_MEMORY_BRANCH=team-memory`).

---

## Verifica post-installazione

```bash
# Nel progetto target:
python ltm/bin/ltm.py health
python ltm/bin/ltm.py validate

# Nella cartella AI-KIT (verifica MCP server):
python team-memory-mcp/server.py --selftest
```

---

## Evoluzione e rebuild del pacchetto ZIP

Dopo eventuali modifiche dentro questo repository, rigenera `dist/ai-kit.zip` e aggiorna la copia globale in `~/.agents/skills/`:

```bash
python scripts/build_dist.py --sync-global
```
