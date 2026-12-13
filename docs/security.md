# Security & Compliance Guidelines

Linee guida di sicurezza del progetto per sviluppatori e AI agent.

## 1. Gestione Segreti
- **Mai** committare chiavi API, token, password, certificati o file `.env` nel repository.
- Usare secret manager / variabili d'ambiente locali; in `docs/` documentare solo i *nomi* delle variabili.
- **Secret & PII Guard (`scripts/secret_guard.py`)**: scanner `stdlib-only` per private key, token GitHub (`ghp_`, `github_pat_`), AWS (`AKIA...`), Google (`AIza...`), Slack (`xox...`), Stripe (`sk_live_`), Bearer token e assegnazioni `password=/secret=/api_key=`.
  - **LTM (`ltm/bin/ltm.py`)**: redazione automatica (`[REDACTED]`) prima di scrivere checkpoint/summary/decisioni in `ltm/store/*.jsonl`.
  - **Team Memory MCP (`team-memory-mcp/server.py`)**: scansione pre-commit obbligatoria; se rileva segreti blocca `git commit`/`git push` condiviso.
  - **CI / Pre-commit**: `python scripts/secret_guard.py --staged` oppure `/ai-kit ci-check`.

## 2. Autenticazione e Autorizzazione
- **Meccanismo Auth**: multi-account GitHub isolato per progetto tramite `scripts/git_credential_gh_user.py` (`gh auth token --user <account>`) iniettato via `GIT_CONFIG_*` in `.mcp.json` / `.vscode/mcp.json` (nessun token su disco, nessun `gh auth switch` globale).
- **Modello permessi / ruoli**: policy organizzativa in `ai-kit.policy.json` (`require_backup`, `require_team_mcp`, `block_secrets`, `required_docs`) verificata da `check_install.py --policy --scan-secrets`.

## 3. Superficie di Attacco e Dipendenze
- **Validazione input**: zero dipendenze esterne (`stdlib-only`), path traversal bloccato in `backup_web.py` (allowlist directory backup) e `self_update.py` (blocco `..`/path assoluti in ZIP).
- **Policy aggiornamento dipendenze / audit**: `self_update.py` verifica commit SHA GitHub, crea backup pre-update in `~/.ai-kit-backups/skills-*` e classifica upgrade `requires_wizard` / `destructive`.
