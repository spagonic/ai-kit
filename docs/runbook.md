# Operations Runbook — AI-KIT Enterprise

## Multi-Repository Rollout
```bash
export AI_KIT_TEAM_GIT_URL="https://github.com/<org>/<team-memory-repo>.git"
ai-kit setup /path/repo-a --yes --profile enterprise
```

## Compliance, Policy & Security Gate (CI/CD or Audit)
```bash
ai-kit ci-check --project /path/repo-a
ai-kit doctor --project /path/repo-a
```
If `project_drift` is reported, follow the printed `Fix:` command (e.g. `ai-kit setup --yes` or `ai-kit update`).

## LTM Maintenance (Anti-Bloat & Conflict Resolution)
- Interactive Web UI: `ai-kit local-doc` (or `python ltm/bin/ltm_web.py`)
- Preview harmonization: `ai-kit ltm harmonize --dry-run`
- Apply harmonization: `ai-kit ltm harmonize --keep-last 20 --compact --confirm`
- Selective delete: `ai-kit ltm delete --store checkpoints --ids <id> --confirm`

## External Backups & Observability Logs
- Create pre-edit backup: `ai-kit backup --reason "<reason>" --no-web`
- Open Backup Search & Purge UI: `ai-kit backup`
- Check backups older than 7 days: `python scripts/backup.py --check-old --retention-days 7`
- Prune old backups (only with user confirmation): `python scripts/backup.py --prune --retention-days 7`
- Open Observability Logs Web UI: `ai-kit observability`
- Detect redundant/conflicting/broken-link docs: `ai-kit doc-merge` (`--shared` for team-memory, `--apply` to collapse identical sections with backup)
- Promote local LTM entry to shared docs: `ai-kit promote --id <chk-id> --target docs/decisions.md`
- Check/sync harness alignment & provenance: `ai-kit sync` (`--apply` to sync skills and stamp provenance)
- Inspect real harness transcript telemetry (tokens, tool calls, skill usage): `ai-kit telemetry`
