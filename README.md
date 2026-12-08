# AI-KIT — Harness-Independent Workspace, Enterprise Docs & Live Team Memory

Kit completo, **zero-dipendenze** (Python 3.10+ stdlib), per rendere qualsiasi progetto **indipendente dall'AI coding harness** (**Antigravity, Claude Code, GitHub Copilot, Codex, Kiro, Cursor**) e dotato di:
1. **Memoria locale personale (LTM)** persistente tra sessioni (`ltm/`).
2. **Documentazione enterprise strutturata** condivisa su Git (`docs/`), con un unico pattern di aggiornamento uguale per tutto il team.
3. **Condivisione *live* su Git** tramite il server MCP [`team-memory-mcp`](team-memory-mcp/README.md) (su repository Git separato o branch dedicato).

## Cosa contiene AI-KIT

```text
AI-KIT/
├── ai-kit/
│   ├── SKILL.md                              # Definizione della skill (standard SKILL.md)
│   ├── scripts/
│   │   ├── ai_kit_setup.py                   # Script idempotente (backup, migrazione ibrida, docs enterprise, LTM)
│   │   └── check_install.py                  # Verifica prerequisiti, skill installate, MCP e progetto target
│   └── resources/
│       ├── backup.ps1                        # Script backup esterno (fuori Git) + check retention 7 giorni
│       ├── ltm.py                            # CLI Python stdlib-only per la memoria LTM
│       ├── ltm-operations.md                 # Guida operativa e formato record JSONL
│       └── docs_templates/                   # Template enterprise (architecture, decisions, lessons, runbook, glossary, security, handoffs)
├── caveman/
│   └── SKILL.md                              # Skill efficienza token (caveman mode, default full)
├── team-memory-mcp/
│   ├── server.py                             # Server MCP stdio Git-backed (stdlib-only)
│   └── README.md                             # Configurazione MCP e tool esposti
├── README.md                                 # Panoramica, uso e distribuzione
├── INSTALL.md                                # Guida passo-passo all'installazione e setup
├── scripts/
│   ├── backup.ps1                            # Backup esterno (fuori Git) + check retention 7 giorni
│   ├── build_dist.py                         # Rigenera dist/ai-kit.zip e sincronizza la skill locale
│   └── verify_ai_kit.py                      # Verifica sintassi, ZIP parity e setup E2E
└── dist/ai-kit.zip                           # Pacchetto pronto per la distribuzione
```

## Come funziona su qualsiasi progetto

Quando applichi la skill a un progetto, viene creata una struttura standard riconosciuta da tutti i principali agenti:

| File / Cartella | Scopo | Harness supportati |
|---|---|---|
| `AGENTS.md` | Fonte unica di verità: regole operative, driver LTM, schema `docs/`, workflow `"INIZIO SESSIONE"` / `"FINE SESSIONE"` | Antigravity, Codex, Cursor, Kiro, Copilot |
| `CLAUDE.md` | Wrapper `@AGENTS.md` | Claude Code |
| `.github/copilot-instructions.md` | Puntatore a `AGENTS.md` | GitHub Copilot |
| `docs/` | Documentazione enterprise strutturata (`README.md`, `architecture.md`, `decisions.md`, `lessons.md`, `runbook.md`, `glossary.md`, `security.md`, `handoffs/`, `ltm-operations.md`) | Tutti (condivisa via Git) |
| `ltm/` | Ledger JSONL locali (`store/`), runtime (`last-recall.md`, `active-context.json`) e CLI `ltm/bin/ltm.py` (`mode: "agent-managed"`) | Tutti + uso da terminale |
| `team-memory-mcp` | Server MCP per recall/publish *live* su un repository Git separato (o branch dedicato) | Client MCP (Antigravity, Claude Code, Cursor, VS Code) |
| `.gitignore` | Esclude dati locali privati (`ltm/store/*.jsonl`, `ltm/runtime/*`, `ltm/reports/*`, `ltm/snapshots/*`) | Git |

## Uso rapido su un nuovo progetto

1. Apri o crea la cartella del progetto (es. `C:\temp\mio-progetto`).
2. Esegui il wizard interattivo (puoi rilanciarlo quando vuoi per modificare i parametri salvati in `.ai-kit.json`):
   ```bash
   python "C:\Users\carlo\.agents\skills\ai-kit\scripts\ai_kit_setup.py" "C:\temp\mio-progetto"
   ```
3. Verifica che tutto sia sano:
   ```bash
   cd C:\temp\mio-progetto
   python ltm/bin/ltm.py health
   python ltm/bin/ltm.py validate
   ```
4. *(Opzionale per team live)* Configura `team-memory-mcp/server.py` nel tuo client MCP puntando `TEAM_MEMORY_GIT_URL` al repository Git condiviso del team (vedi [team-memory-mcp/README.md](team-memory-mcp/README.md)).

## Regole operative incluse in `AGENTS.md`

- **Correggi sempre i problemi rilevati**: fix diretto per bug, inconsistenze, duplicati, riferimenti obsoleti e gap verificati (conferma solo per azioni distruttive/irreversibili o analisi pure).
- **Backup automatico fuori Git (`scripts/backup.ps1`)**: eseguito prima di ogni modifica in `~/.ai-kit-backups/<progetto>/`; a fine sessione (`"FINE SESSIONE"`) verifica i backup > 7 giorni (`-CheckOld -RetentionDays 7`) e chiede all'utente se svecchiarli (`-Prune`).
- **Mai scripting inline**: script temporanei sempre ingegnerizzati e parametrici in `tmp/` (gitignored), da promuovere in `scripts/` a fine sessione se utili.
- **Caveman Mode**: risposte telegrafiche ad alta efficienza token (disattivabile con `"stop caveman"`).

## Verifica del repository AI-KIT

```bash
python scripts/verify_ai_kit.py
python team-memory-mcp/server.py --selftest
```

## Come distribuire AI-KIT

1. **Pacchetto ZIP (`dist/ai-kit.zip`)**:
   - Invia lo ZIP a un altro PC o collega.
   - Dopo eventuali modifiche, rigenera lo ZIP e aggiorna la tua copia globale locale con:
     ```bash
     python scripts/build_dist.py --sync-global
     ```
2. **Repository Git**:
   - Fai push di questo repository su GitHub/GitLab aziendale; chiunque può clonarlo e seguire [INSTALL.md](INSTALL.md).
3. **Installazione per singolo progetto**:
   - Copia `ai-kit/` dentro `.agents/skills/ai-kit/` del progetto target.

Per i dettagli completi di installazione vedi [INSTALL.md](INSTALL.md).
