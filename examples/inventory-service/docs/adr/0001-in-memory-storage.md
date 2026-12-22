# ADR 0001: In-memory storage for the prototype

Status: approved

## Decision

Store inventory items in process memory. Persistence is deferred until a durable storage requirement is confirmed.

## Consequences

- Data is lost on restart.
- Only a single process can serve requests consistently.
- Quantities must never become negative; the store rejects such updates.
