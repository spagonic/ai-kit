# AGENTS.md — AI-KIT Workspace Instructions (Harness-Independent)

Istruzioni condivise per qualsiasi AI coding agent/harness (Antigravity, Claude Code, GitHub Copilot, Codex, Kiro, Cursor, ecc.).

## Regole operative

1. **Correggi sempre i problemi rilevati**: quando individui bug, inconsistenze, duplicati, riferimenti obsoleti o gap tecnici verificati, correggili direttamente invece di limitarti a segnalarli (chiedi conferma solo per azioni distruttive o irreversibili).
2. **Analisi esplicita**: se l'utente chiede solo di analizzare/verificare senza modifiche, resta in sola lettura.
3. **Backup automatico prima di ogni modifica (fuori Git)**: prima di qualsiasi modifica ai file di progetto, esegui `python scripts/backup.py --reason "<motivo>"`. I backup sono salvati fuori dal repository Git (`~/.ai-kit-backups/<progetto>/`).
4. **Mai scripting inline — Script ingegnerizzati in `tmp/`**: non eseguire script inline (`python -c`, one-liner complessi). Crea sempre script temporanei in `tmp/` (ignorata da Git) ingegnerizzati, parametrici, riutilizzabili e con documentazione automatica (`--help` / `Get-Help`, docstring/`.SYNOPSIS`).
5. **Consultare `docs/` prima di operare**: leggere la documentazione di progetto pertinente prima di modificare codice o configurazioni.
6. **Aggiornare `docs/` dopo scoperte**: mantenere allineata la documentazione di progetto seguendo i template strutturati.
7. **Mai inferire**: solo fatti verificati, dichiarare ipotesi come tali.
8. **Release bump obbligatorio (solo su autorizzazione)**: ad ogni modifica a file distribuiti (`ai-kit/`, `caveman/`, `team-memory-mcp/`, `README.md`, `INSTALL.md`), prima del commit/push autorizzato incrementa `AI_KIT_VERSION` in `ai-kit/scripts/ai_kit_setup.py`, esegui `python scripts/build_dist.py --sync-global` e `python scripts/verify_ai_kit.py`.
9. **Mai commit/push/release/bump senza autorizzazione esplicita**: esegui `git commit`, `git push`, `gh release` o bump versione solo quando richiesto dall'utente, dopo verifica completa (edge case cross-OS, path, shell e test suite).
10. **Comando unico `/ai-kit <comando>`**: se l'utente scrive `/ai-kit <comando>` in chat (`help`, `prereqs`, `local-doc`, `shared-doc`, `version`, `update`, `backup`, `setup`, `doctor`, `ci-check`, `secret-scan`, `digest`, `ltm`, `mcp-probe`), esegui `python ~/.agents/skills/ai-kit/scripts/ai_kit.py <comando>` (su Windows `$env:USERPROFILE\.agents\skills\ai-kit\scripts\ai_kit.py`).

## Memoria LTM & Documentazione Team (Driver obbligatorio)

Questo workspace usa memoria locale a lungo termine in `ltm/` (gestita via `python ltm/bin/ltm.py`, vedi `docs/ltm-operations.md`):

- **A inizio sessione / quando serve contesto**: leggi `ltm/runtime/last-recall.md` e `ltm/runtime/active-context.json`, oppure esegui:
  - `python ltm/bin/ltm.py files --limit 10`
  - `python ltm/bin/ltm.py sessions --limit 5`
  - `python ltm/bin/ltm.py search "<termine>"`
- **Ad ogni sessione con decisioni, modifiche o nuove conoscenze**: registra un checkpoint in LTM e rigenera il runtime:
  - `python ltm/bin/ltm.py checkpoint --from-json <path_json>` (o `capture-turn`)
  - `python ltm/bin/ltm.py regenerate`
- **Ispezione, pulizia e riarmonizzazione LTM**:
  - Web UI: `python ltm/bin/ltm_web.py` (ricerca, selezione/cancellazione, rilevamento conflitti, riarmonizzazione)
  - CLI: `python ltm/bin/ltm.py delete --store checkpoints --ids <id> --confirm` / `python ltm/bin/ltm.py harmonize --keep-last 20 --compact --confirm`

## Workflow di inizio sessione ("INIZIO SESSIONE")

Quando l'utente dice `"INIZIO SESSIONE"`, esegui direttamente:

1. Check versione AI-KIT (TTL 12h): `python ~/.agents/skills/ai-kit/scripts/self_update.py --check --project . --ttl-hours 12` (su Windows PowerShell `$env:USERPROFILE\.agents\skills\ai-kit\scripts\self_update.py`); se `update_available` o `workspace_outdated`, informa l'utente e proponi update (wizard `-i` se `requires_wizard=true`, scelta tra tutti i workspace o singolo progetto).
2. Leggi `ltm/runtime/last-recall.md` e `ltm/runtime/active-context.json` (oppure `python ltm/bin/ltm.py files --limit 10` / `sessions --limit 5` / `health`).
3. Leggi `docs/README.md` e i file in `docs/` pertinenti al task.
4. Attiva tutte le direttive operative (`correggi sempre`, backup `scripts/backup.py` prima di ogni modifica, mai scripting inline/`tmp/`, Caveman Mode) e riassumi contesto attivo, thread aperti e prossimi passi. **Output obbligatorio in caveman `full` (no prosa).**

## Workflow di fine sessione ("FINE SESSIONE")

Quando l'utente dice `"FINE SESSIONE"`, esegui direttamente:

1. Leggi i file di documentazione in `docs/` pertinenti (incluso `docs/lessons.md` se presente).
2. Identifica cosa è stato imparato/sviluppato nella sessione (procedure, errori scoperti, workaround, modifiche architetturali).
3. Aggiorna la documentazione in `docs/` e rimuovi eventuali informazioni obsolete o duplicate.
4. Salva checkpoint e rigenera il runtime in `ltm/`.
5. Valuta gli script in `tmp/`: se utili al progetto, promuovili a script strutturali in `scripts/` con documentazione ed esempi d'uso in `docs/` (altrimenti rimuovili).
6. Controlla i backup più vecchi di 1 settimana (`python scripts/backup.py --check-old --retention-days 7`) e **chiedi sempre all'utente** se svecchiarli (`--prune`) oppure mantenerli.

## Documentazione e componenti del progetto

- `docs/ltm-operations.md` — CLI LTM e formati JSONL
- `ai-kit/SKILL.md` — Skill distribuibile + template enterprise in `resources/docs_templates/`
- `caveman/SKILL.md` — Skill efficienza token (caveman mode)
- `team-memory-mcp/README.md` — MCP server Git-backed per condivisione live di team
- `README.md` / `INSTALL.md` — Panoramica e guida all'installazione di AI-KIT

## Efficienza Token & Caveman Mode (SEMPRE ATTIVO — livello `full`)

OGNI risposta (incluso `INIZIO SESSIONE` / `FINE SESSIONE`) DEVE iniziare con `🦴` ed essere all'osso in caveman **full**:
- **Indicatore obbligatorio (`🦴`)**: inizia OGNI risposta con `🦴` per confermare Caveman attivo.
- **Stile `full`**: elimina articoli superflui, congiunzioni inutili, convenevoli, riempitivi, hedging. Frammenti OK, sinonimi corti. NO prosa.
- **Mantieni esatti**: termini tecnici, path, simboli, errori, blocchi di codice. Codice, commit e PR in formato normale.
- **Esempio NO**: `"Sessione avviata. Ho letto i file in docs/ e non risultano thread aperti. Dimmi su cosa lavorare."`
- **Esempio SÌ**: `"🦴 Sessione OK. LTM vuoto, docs pronti, 0 thread aperti. Su cosa lavoriamo?"`
- **Auto-Clarity**: usa testo chiaro completo solo per warning di sicurezza, azioni irreversibili o sequenze ambigue, poi riprendi caveman.
- **Disattivazione**: solo su richiesta esplicita (`"stop caveman"` / `"normal mode"`).
