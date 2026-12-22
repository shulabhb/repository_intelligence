# Security and reliability

> Curated document. Write it from source evidence and cite repository paths. The generator creates this template once and never overwrites it.

Static inspection cannot establish security. Record evidence and gaps, not guarantees.

## Trust boundaries

No network listener, authentication or authorization exists in the repository (`verified_static`). Once a transport is added, every handler in `src/inventory/api.py` becomes an unauthenticated entry point unless a boundary is introduced.

## Sensitive data handling

Items hold a SKU, a name and a quantity; no personal data is modelled (`src/inventory/models.py`). The repository contains `.env.example`, which was excluded from collection as secret-bearing by policy; its contents were not read. The built-in scan found no suspected secrets in source (see `manifest.json`).

## Failure modes and recovery

| Failure | Behaviour | Evidence |
|---|---|---|
| Process restart | All items are lost; accepted by ADR 0001 | `docs/adr/0001-in-memory-storage.md` |
| Duplicate SKU | `KeyError` raised, store unchanged | `test_passed`: `tests/test_store.py` |
| Unknown SKU on adjust | `KeyError` from dictionary lookup; untested | `verified_static`: `src/inventory/store.py::InMemoryStore.adjust` |
| Concurrent requests | No locking around the shared store; behaviour under concurrency is `unknown` | `src/inventory/api.py` |
