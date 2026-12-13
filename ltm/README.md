# ltm/ — Local Long-Term Memory

Project-local memory managed in a harness-independent way (see `AGENTS.md` and `docs/ltm-operations.md`).

## Commit policy: repo-portable tooling, local-private memory

**Commit:** `ltm/bin/ltm.py`, `ltm/bin/ltm_web.py`, `ltm/config.json`, `ltm/manifest.json`, this README.
**Do NOT commit:** `ltm/store/`, `ltm/runtime/`, `ltm/reports/`, `ltm/snapshots/`.

## Commands

- `python ltm/bin/ltm.py files --limit 10`
- `python ltm/bin/ltm.py health`
- `python ltm/bin/ltm.py checkpoint --from-json <path>`
- `python ltm/bin/ltm.py regenerate`
- `python ltm/bin/ltm.py validate`
- `python ltm/bin/ltm.py delete --store checkpoints --ids <id> --confirm`
- `python ltm/bin/ltm.py harmonize --keep-last 20 --compact --confirm`
- `python ltm/bin/ltm_web.py` (Web UI: search, select/delete, harmonize)
