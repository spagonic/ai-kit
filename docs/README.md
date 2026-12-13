# Project Documentation Index

Documentazione di progetto strutturata secondo lo standard **AI-KIT**.
Tutti gli AI coding agent e i membri del team devono rispettare gli schemi definiti in questi file.

## Mappa della documentazione

| File | Scopo | Chi / Quando aggiorna |
|---|---|---|
| [architecture.md](architecture.md) | Architettura, componenti, flussi dati, vincoli | A ogni modifica strutturale |
| [decisions.md](decisions.md) | Architecture Decision Log (ADR) | Quando si sceglie tra alternative tecniche |
| [lessons.md](lessons.md) | Errori scoperti, cause radice e workaround | Quando si risolve un bug non ovvio o blocco |
| [runbook.md](runbook.md) | Build, setup locale, deploy, troubleshooting | Quando cambiano comandi, env o procedure |
| [glossary.md](glossary.md) | Glossario di dominio e termini chiave | Quando si introducono nuovi concetti |
| [security.md](security.md) | Sicurezza, gestione segreti, permessi, compliance | Quando cambiano auth, ruoli o policy |
| [ltm-operations.md](ltm-operations.md) | Comandi CLI `ltm.py` e formato ledger JSONL | Gestito da AI-KIT |
| [handoffs/](handoffs/README.md) | Passaggi di consegne per autore/task (`YYYY-MM-DD-<autore>-<topic>.md`) | A fine task/sessione (zero conflitti di merge) |

## Regola d'oro per gli aggiornamenti

- **Non creare file sparsi** fuori da questa struttura (salvo `docs/specs/` per specifiche di feature).
- **Usa i template esistenti** in ciascun file (`decisions.md`, `lessons.md`, `handoffs/`).
- Se è attivo `team-memory-mcp`, usa i tool MCP (`team_record_decision`, `team_record_lesson`, `team_publish_handoff`) per condividere la conoscenza *live* sul repository Git del team.
