# inventory-service (synthetic example)

A deliberately tiny, fictional service used to demonstrate the repository-intelligence skill. It is not a real product.

- `src/inventory/` — Python package: models, an in-memory store, a minimal router and HTTP-style handlers.
- `web/src/client.ts` — TypeScript client for the handlers.
- `docs/adr/` — architectural decision records.
- `docs/codebase-context/` — the snapshot produced by the skill at `standard` depth.

Run the tests (from this directory):

```bash
PYTHONPATH=src python -m unittest discover -s tests
```
