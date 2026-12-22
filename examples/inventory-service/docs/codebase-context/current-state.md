# Current state

> Mixed document. The marked region is regenerated; everything outside it is curated and preserved byte-for-byte.

<!-- repository-intelligence:generated:start -->
## Inventory (generated)

| Language | Files | Lines | Analysis |
|---|---:|---:|---|
| ignore-rules | 1 | 2 | inventory_only |
| json | 1 | 6 | inventory_only |
| markdown | 2 | 27 | inventory_only |
| python | 7 | 143 | ast |
| toml | 1 | 7 | inventory_only |
| typescript | 1 | 25 | inventory_only |

| Category | Files |
|---|---:|
| config | 3 |
| docs | 2 |
| source | 7 |
| test | 1 |

### Python static analysis

- Files parsed: 7 of 7.
- Symbols: 4 classes, 19 functions and methods.
- First-party import edges: 9; unresolved first-party imports: 0.
- Calls resolved to first-party symbols: 18 of 43 seen (inferred).
- Third-party modules imported: 0.
- Entry points (`__main__` guard or `__main__.py`): `src/inventory/__main__.py`, `tests/test_store.py`.

### Tests present

Evidence status: `test_present`. These files exist; this inventory does not show that they pass.

| Test file | Language | Test functions |
|---|---|---:|
| `tests/test_store.py` | python | 3 |

### Coverage limits

- Python is analysed with the standard-library AST parser; other languages are inventoried only.
- Dynamic dispatch, reflection, dependency injection and runtime imports are not resolved.
- Static inventory does not establish runtime behaviour, security or performance.
<!-- repository-intelligence:generated:end -->

## Feature status (curated)

Implementation: `implemented`, `partial`, `proposed`, `deferred`, `unknown`, `not_applicable`.
Evidence: `verified_static`, `test_present`, `test_passed`, `ci_reported`, `inferred`, `documented_intent`, `reported_unverified`, `unresolved`.

| Feature | Implementation | Evidence | Reference |
|---|---|---|---|
| Add, get and list items | implemented | `test_passed` (add/get); `verified_static` (list) | `src/inventory/store.py`, `tests/test_store.py` |
| Duplicate SKU rejection | implemented | `test_passed` | `src/inventory/store.py::InMemoryStore.add` |
| Negative quantity rejection on adjust | implemented | `test_passed` | `src/inventory/models.py::Item.with_quantity` |
| Negative quantity rejection on create | not implemented | `verified_static` | `src/inventory/api.py::create_item` (see D-1) |
| HTTP transport | deferred | `verified_static` (absent) | `src/inventory/routing.py` |
| Persistence | deferred | `documented_intent` | `docs/adr/0001-in-memory-storage.md` |
| Web client: list and create | implemented | `inferred` | `web/src/client.ts` |
| Web client: adjust | not implemented | `inferred` | `web/src/client.ts` |

Test run record for `test_passed`: `PYTHONPATH=src python -m unittest discover -s tests`, 3 tests, OK. Run on 2026-12-22 against the input fingerprint in `manifest.json`. This is a synthetic fixture, so running it falls under the tooling test policy.

## Known gaps and technical debt

1. No tests for `src/inventory/api.py` or `src/inventory/routing.py` (`test_present` covers the store only).
2. No tests or type checking for `web/src/client.ts`; `web/package.json` defines no scripts.
3. `InMemoryStore.list` shadows the built-in name `list` inside the class body. This is harmless today, but confusing.
