# Decisions and drift

> Curated document. Write it from source evidence and cite repository paths. The generator creates this template once and never overwrites it.

Approved decisions are never edited to match code. Record conflicts here instead.

## Decision index

| ID | Decision | Status | Source |
|---|---|---|---|
| ADR 0001 | Store inventory in process memory; defer persistence; quantities never negative | approved | `docs/adr/0001-in-memory-storage.md` |

## Discrepancies

| Area | Implementation (evidence) | Approved intent (source) | Consequence | Decision needed |
|---|---|---|---|---|
| D-1: Quantity invariant | `create_item` builds `Item(sku, name, quantity)` without validation. `Item` validates only in `with_quantity`, so `POST /items` accepts a negative quantity (`verified_static`: `src/inventory/api.py::create_item`, `src/inventory/models.py::Item`) | "Quantities must never become negative; the store rejects such updates." (`docs/adr/0001-in-memory-storage.md`) | Negative stock can enter through creation even though adjustments are guarded. | Validate on creation (in `Item` or the store), or narrow the ADR wording to updates only. |

## Open decisions

1. D-1 above.
2. Transport for the router (no server exists; see `architecture.md`).
