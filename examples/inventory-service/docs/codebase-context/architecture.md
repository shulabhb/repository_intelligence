# Architecture

> Curated document. Write it from source evidence and cite repository paths. The generator creates this template once and never overwrites it.

Status: reviewed against input fingerprint recorded in `manifest.json`.

## Overview

A single-process Python service that keeps inventory items in memory and exposes three HTTP-style handlers through a small in-house router. A separate TypeScript client calls two of those handlers. There is no web server, persistence or authentication in the repository (`verified_static`).

## Components

| Component | Responsibility | Evidence | Status |
|---|---|---|---|
| Models | Immutable `Item` value; `with_quantity` rejects negative quantities | `src/inventory/models.py::Item` | implemented, `verified_static` |
| Store | Process-local dictionary keyed by SKU; add, get, adjust, list | `src/inventory/store.py::InMemoryStore` | implemented, `test_passed` (see current state) |
| Router | Maps `(method, path)` to handler functions; no HTTP transport | `src/inventory/routing.py::Router` | implemented, `verified_static` |
| Handlers | `list_items`, `create_item`, `adjust_item` and serialization | `src/inventory/api.py` | implemented, `verified_static` |
| CLI entry point | Creates one demo item and prints the list as JSON | `src/inventory/__main__.py::main` | implemented, `verified_static` |
| Web client | `listItems` and `createItem` over `fetch` | `web/src/client.ts` | implemented, `inferred` (inventory-only language) |

## Boundaries and data flow

1. `src/inventory/api.py` creates module-level singletons `router` and `store`, so all handlers share one in-memory store per process (`verified_static`).
2. Handlers construct `Item` values and call the store; the store calls `Item.with_quantity` for adjustments (`src/inventory/store.py::InMemoryStore.adjust`).
3. Nothing in the repository binds the router to a network listener. How `web/src/client.ts` would reach the handlers is `unresolved`.
4. Dependencies point one way: `api` → `routing`, `store`, `models`; `store` → `models` (see `diagrams/component-dependencies.mmd`).

## Open questions

1. What transport will serve the router? (No server code exists.)
2. Should `POST /items` validate quantity? See D-1 in `decisions-and-drift.md`.
