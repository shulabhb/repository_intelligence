# API map

> Mixed document. The marked region is regenerated; everything outside it is curated and preserved byte-for-byte.

<!-- repository-intelligence:generated:start -->
## Detected interfaces (generated)

Route candidates found by decorator convention (evidence: `inferred`). Verify framework registration before relying on them.

| Method | Path template | Handler |
|---|---|---|
| GET | `/items` | `src/inventory/api.py::list_items` (line 15) |
| POST | `/items` | `src/inventory/api.py::create_item` (line 20) |
| POST | `/items/{sku}/adjust` | `src/inventory/api.py::adjust_item` (line 27) |

Entry points: `src/inventory/__main__.py`, `tests/test_store.py`.

Non-Python interfaces (HTTP handlers, CLIs, events, UI) are not detected by the generator.
<!-- repository-intelligence:generated:end -->

## Interfaces (curated)

| Interface | Kind | Contract | Auth boundary | Evidence |
|---|---|---|---|---|
| `GET /items` | Router handler | Returns a list of `{sku, name, quantity}` sorted by SKU | None | `verified_static`: `src/inventory/api.py::list_items` |
| `POST /items` | Router handler | Keyword arguments `sku`, `name`, `quantity` (default 0); duplicate SKU raises `KeyError` | None | `verified_static`: `src/inventory/api.py::create_item` |
| `POST /items/{sku}/adjust` | Router handler | `delta` added to quantity; negative result raises `ValueError` | None | `verified_static`: `src/inventory/api.py::adjust_item` |
| `python -m inventory` | CLI | Prints demo inventory as JSON | Local process | `verified_static`: `src/inventory/__main__.py` |
| `listItems`, `createItem` | TypeScript client | `fetch` to `/items`; JSON request body | None | `inferred`: `web/src/client.ts` |

Errors are raised as Python exceptions. No mapping to HTTP status codes exists, because there is no transport (`unresolved`). The client sends a JSON body, but the handlers take keyword arguments. Whatever transport is added must translate between them.
