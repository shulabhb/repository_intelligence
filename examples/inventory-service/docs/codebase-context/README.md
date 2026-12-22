# Codebase context

> Mixed document. The marked region is regenerated; everything outside it is curated and preserved byte-for-byte.

<!-- repository-intelligence:generated:start -->
## Snapshot status (generated)

| Field | Value |
|---|---|
| Generator | repository-intelligence 0.3.0 |
| Depth | standard |
| Mode | discovery |
| Source commit | none (not analysed as a Git repository) |
| Working tree | not applicable |
| Input fingerprint | `df22b2dbf0fd463c` |
| Included files | 13 |
| Curated review | reviewed |

## Files

| File | Ownership | Freshness |
|---|---|---|
| [api-map.md](api-map.md) | mixed | reviewed |
| [architectural-principles.md](architectural-principles.md) | curated | reviewed |
| [architecture.md](architecture.md) | curated | reviewed |
| [codebase-graph.json](codebase-graph.json) | generated | current |
| [current-state.md](current-state.md) | mixed | reviewed |
| [decisions-and-drift.md](decisions-and-drift.md) | curated | reviewed |
| [diagrams/component-dependencies.mmd](diagrams/component-dependencies.mmd) | generated | current |
| [repository-tree.txt](repository-tree.txt) | generated | current |
| [security-and-reliability.md](security-and-reliability.md) | curated | reviewed |

Freshness values: `current` (regenerated now), `template_unfilled` (curated template not yet written), `unreviewed`, `reviewed`, `stale` (cited sources changed since the last review).
Validation results are recorded in `manifest.json`; skipped checks are never reported as passed.

## Regenerate

```bash
python <skill-dir>/scripts/generate_codebase_context.py --root . --depth standard --no-vcs
python <skill-dir>/scripts/generate_codebase_context.py --root . --depth standard --no-vcs --check
python <skill-dir>/scripts/generate_codebase_context.py --root . --depth standard --no-vcs --zip
```
<!-- repository-intelligence:generated:end -->

## Reading notes (curated)

Scope: the whole repository (a synthetic example). Mode: Discovery. Depth: Standard.

Reading order:

1. [architecture.md](architecture.md): what the service is and how it fits together.
2. [current-state.md](current-state.md): what is implemented and how well it is evidenced.
3. [decisions-and-drift.md](decisions-and-drift.md): one confirmed conflict with ADR 0001.
4. [api-map.md](api-map.md) and [security-and-reliability.md](security-and-reliability.md).

Omitted: Full-depth files (`schema.md`, `performance.md` and others) were not requested. There is no database and no measured performance data.

The generator runs with `--no-vcs` here because this example sits inside the skill's own repository.
