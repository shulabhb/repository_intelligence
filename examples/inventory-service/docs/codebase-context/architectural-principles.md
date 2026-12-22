# Architectural principles

> Curated document. Write it from source evidence and cite repository paths. The generator creates this template once and never overwrites it.

Status values: `approved`, `observed_convention`, `proposed`, `superseded`. Proposed principles are not approved.

| ID | Statement | Status | Rationale | Acceptance evidence | Source |
|---|---|---|---|---|---|
| P-1 | Keep storage in process memory until a durable-storage requirement is confirmed. | approved | Prototype scope; avoids premature infrastructure. | No database or persistence dependency in `pyproject.toml`. | `docs/adr/0001-in-memory-storage.md` |
| P-2 | Stock quantities are never negative. | approved | Domain invariant. | A test rejects negative quantities on every write path (currently adjust only; see D-1). | `docs/adr/0001-in-memory-storage.md` |
| P-3 | Domain values are immutable; changes produce new values. | observed_convention | Simplifies reasoning about shared state. | `Item` stays `frozen=True`. | `src/inventory/models.py` |
| P-4 | Handlers stay transport-agnostic and return plain data. | proposed | Lets a transport be chosen later without rewriting handlers. | Handlers import nothing from a web framework. | `src/inventory/api.py` |
