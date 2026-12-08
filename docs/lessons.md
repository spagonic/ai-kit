# Lessons Learned & Known Workarounds

Registro condiviso di bug non ovvi, problemi di ambiente, limitazioni di librerie e workaround verificati.

## Template nuova voce

```markdown
### [YYYY-MM-DD] <Titolo breve del problema>
- **Autore**: <nome/handle>
- **Area**: <modulo / CI / DB / auth / build>
- **Sintomo**: Cosa succedeva (errore esatto o comportamento osservato)?
- **Causa radice**: Perché succedeva?
- **Soluzione / Workaround**: Come risolverlo o evitarlo in futuro.
```

---

## Voci registrate

### [2026-12-08] Falsi positivi ZIP/Drift su Windows vs Linux per CRLF/LF
- **Autore**: AI-KIT Session
- **Area**: CI / `verify_ai_kit.py` / `check_install.py`
- **Sintomo**: `check_zip_parity` e `project_drift` fallivano su checkout Git Windows/Linux per differenze `\r\n` vs `\n`.
- **Causa radice**: `core.autocrlf` converte i line ending al checkout mentre lo ZIP mantiene i byte originali.
- **Soluzione / Workaround**: Normalizzare `\r\n` → `\n` prima del confronto SHA-256 / byte-level.

### [2026-12-08] Clone Git fresco con LTM in stato `degraded`
- **Autore**: AI-KIT Session
- **Area**: LTM / `check_install.py`
- **Sintomo**: Subito dopo `git clone`, `ltm.py health` e `validate` fallivano per assenza di `ltm/store/` e `ltm/runtime/` (gitignored).
- **Causa radice**: Git non traccia directory vuote né ledger locali privati.
- **Soluzione / Workaround**: `check_install.py` esegue automaticamente `ltm.py repair` + `regenerate` se `ltm/store` o `ltm/runtime` mancano.

### [2026-12-08] Conflitto `untracked working tree files` in `team-memory-mcp`
- **Autore**: AI-KIT Session
- **Area**: `team-memory-mcp/server.py`
- **Sintomo**: `git pull --rebase` falliva su `lessons.md` non tracciato dopo che un altro dev aveva pushato prima.
- **Causa radice**: `ensure_base_files()` creava tutti i file base locali ma `commit_and_push` committava solo il file target.
- **Soluzione / Workaround**: `ensure_base_files()` ritorna i path creati e `commit_and_push` li committa subito; `sync_pull()` esegue `git clean -fd` prima del pull.
