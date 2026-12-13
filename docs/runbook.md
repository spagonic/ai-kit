# Runbook Operativo — AI-KIT Enterprise

## Rollout su più repository aziendali
```bash
export AI_KIT_TEAM_GIT_URL="https://github.com/<org>/<team-memory-repo>.git"
python ~/.agents/skills/ai-kit/scripts/ai_kit_setup.py /path/repo-a /path/repo-b --yes
```

## Verifica conformità, policy & sicurezza (CI/CD o audit)
```bash
ai-kit ci-check --project /path/repo-a
ai-kit doctor --project /path/repo-a
```
Se segnala `project_drift`, segui il comando `Fix:` stampato (es. `ai-kit setup --yes` o `ai-kit update`).

## Manutenzione LTM (anti-bloat & anti-conflitti)
- Ispezione web interattiva: `python ltm/bin/ltm_web.py`
- Anteprima riarmonizzazione: `python ltm/bin/ltm.py harmonize --dry-run`
- Applica riarmonizzazione: `python ltm/bin/ltm.py harmonize --keep-last 20 --compact --confirm`
- Cancellazione selettiva: `python ltm/bin/ltm.py delete --store checkpoints --ids <id> --confirm`

## Backup esterni & Ripristino
- Crea backup pre-modifica: `python scripts/backup.py --reason "<motivo>"`
- Verifica backup > 7 giorni: `python scripts/backup.py --check-old --retention-days 7`
- Svecchia (solo su conferma utente): `python scripts/backup.py --prune --retention-days 7`
- Lista backup disponibili: `python scripts/backup.py --list`
