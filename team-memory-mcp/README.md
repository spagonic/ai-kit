# team-memory-mcp — Git-Backed Live Team Memory MCP Server

Server MCP **zero-dipendenze** (Python 3.10+ stdlib + `git`) incluso in **AI-KIT** per condividere in tempo reale decisioni (`decisions.md`), lezioni apprese (`lessons.md`) e handoff (`handoffs/`) tra tutti i membri del team.

## Perché un repository Git separato (o branch dedicato)?

- **Repository separato** (consigliato, es. `git@github.com:org/progetto-memory.git`): la memoria del team resta completamente disaccoppiata dai branch di sviluppo del codice.
- **Stesso repository su branch dedicato** (es. `TEAM_MEMORY_BRANCH=team-memory`): se preferisci non creare un secondo repo, punta allo stesso URL del repo di build usando un branch separato.

In entrambi i casi, il server mantiene un clone di cache isolato (`~/.cache/ai-kit-team-memory/<hash>`), così non tocca mai il tuo working tree locale.

---

## Configurazione nel client MCP

Aggiungi questo blocco nella configurazione MCP del tuo harness (Antigravity, Claude Code, Cursor, VS Code, ecc.):

```json
{
  "mcpServers": {
    "team-memory": {
      "command": "python",
      "args": ["C:/percorso/AI-KIT/team-memory-mcp/server.py"],
      "env": {
        "TEAM_MEMORY_GIT_URL": "https://github.com/tua-org/tuo-progetto-memory.git",
        "TEAM_MEMORY_BRANCH": "main",
        "TEAM_MEMORY_AUTHOR": "tuo-nome"
      }
    }
  }
}
```

### Variabili d'ambiente supportate

| Variabile | Obbligatoria | Default | Descrizione |
|---|---|---|---|
| `TEAM_MEMORY_GIT_URL` | Sì | — | URL remoto o path locale del repo Git di memoria |
| `TEAM_MEMORY_BRANCH` | No | `main` | Branch da usare (es. `team-memory` se sullo stesso repo del codice) |
| `TEAM_MEMORY_AUTHOR` | No | `git config user.name` | Nome autore inserito nei record strutturati |
| `TEAM_MEMORY_SUBDIR` | No | `""` | Sottocartella opzionale dentro il repo (es. `docs`) |
| `TEAM_MEMORY_LOCAL_CACHE` | No | `~/.cache/ai-kit-team-memory/<hash>` | Path della cache locale |
| `GIT_CONFIG_COUNT` / `GIT_CONFIG_KEY_n` / `GIT_CONFIG_VALUE_n` | No | — | Config git iniettata nel solo processo MCP (credential helper per-account, `user.name`/`user.email`). Generata da `ai_kit_setup.py --team-gh-user/--team-git-email` |

### Più account GitHub (`gh`) sulla stessa macchina

Se l'account `gh` attivo non è quello con accesso al repo memoria, il push fallisce (`fatal: unable to get password from user`). **Non usare `gh auth switch`** (cambia l'account per tutti i workspace). Usa:

```bash
python ai_kit_setup.py <PROJECT> --yes --team-git-url https://<user>@github.com/<org>/<repo>.git \
  --team-branch team-memory --team-subdir docs \
  --team-gh-user <user> --team-git-email <id>+<user>@users.noreply.github.com
```

Il setup installa `scripts/git_credential_gh_user.py` (token letto al volo da `gh auth token --user <user>`, mai su file) e lo inietta nel server via `GIT_CONFIG_*` in `.mcp.json` e `.vscode/mcp.json`. Variabili env custom già presenti vengono preservate ai re-run.

Verifica end-to-end: `python scripts/mcp_probe.py --config .vscode/mcp.json --server team-memory --call team_memory_status`.

---

## Tool MCP esposti

1. `team_memory_status` — Stato connessione Git, branch, ultimi commit e conteggio voci.
2. `team_recall(query, scope, limit)` — Esegue `git pull --rebase` e cerca su `decisions`, `lessons`, `handoffs`, `docs`.
3. `team_record_decision(...)` — Aggiunge una voce `ADR-NNNN` strutturata in `decisions.md` (indice + dettaglio) e fa `commit` + `push` (con retry automatico su push concorrenti).
4. `team_record_lesson(...)` — Aggiunge una voce strutturata in `lessons.md` e fa `commit` + `push`.
5. `team_publish_handoff(...)` — Crea `handoffs/YYYY-MM-DD-<autore>-<topic>.md` (zero conflitti di merge) e fa `commit` + `push`.
6. `team_sync_to_project_docs(project_path, dry_run)` — Sincronizza i file strutturati nella `docs/` del progetto locale prima di aprire una PR.

---

## Verifica rapida (Selftest)

```bash
python team-memory-mcp/server.py --selftest
```

## Portabilità `.mcp.json` / `.vscode/mcp.json`
I file `.mcp.json` e `.vscode/mcp.json` puntano al path locale di `team-memory-mcp/server.py` sulla macchina corrente; su un altro PC o OS riesegui `ai-kit setup --yes` per aggiornare i path locali.
