# Optional tooling

The skill works without any of this. The optional generator, `scripts/generate_codebase_context.py`, adds what an agent cannot do reliably by hand: byte-identical regeneration, file hashes and a source fingerprint, automated drift checks, staleness tracking tied to exact file contents, Python AST analysis and a verified ZIP export.

It uses only the Python standard library (3.9 or newer), works offline, and parses source without importing or executing it. Never install Python just to run it.

## Commands

Run from the skill directory against any repository:

```bash
python <skill-dir>/scripts/generate_codebase_context.py --root /path/to/repo
```

Or, after copying it into the repository's `scripts/` folder:

```bash
python scripts/generate_codebase_context.py                    # Minimal depth (default)
python scripts/generate_codebase_context.py --depth standard
python scripts/generate_codebase_context.py --check            # report drift, write nothing
python scripts/generate_codebase_context.py --mark-reviewed    # after a real review
python scripts/generate_codebase_context.py --zip              # verified export to exports/
```

| Option | Purpose |
|---|---|
| `--root PATH` | Repository root. Defaults to the Git top level, or the current directory. |
| `--output PATH` | Snapshot directory, relative to the root. Default `docs/codebase-context`. |
| `--exports-dir PATH` | ZIP directory, relative to the root. Default `exports`. |
| `--depth` | `minimal`, `standard` or `full`. Can also be set in `generator-config.json`. |
| `--mode` | `auto` (default), `foundation`, `discovery`, `consolidation` or `audit`. `auto` picks Foundation for repositories with no source files, Discovery for a first snapshot and Consolidation when sources changed since the last one. |
| `--no-vcs` | Treat the root as a plain directory, for example for an example folder nested inside another repository. |
| `--exclude GLOB` | Extra exclusion, repeatable. `*` matches across `/`. |
| `--secret-scanner` | `auto` (default; uses Gitleaks if installed), `builtin`, or `gitleaks` (required). |
| `--mermaid-cli` | `auto` (default; uses `mmdc` if installed), `off`, or `required`. |
| `--replace-export` | Allow replacing an existing ZIP that has different content. |
| `--quiet` | Suppress the summary. |

Exit codes: `0` success, `1` drift found by `--check`, `2` usage or safety error, `3` export blocked, `4` ownership conflict (other files were still written).

`generator-config.json` in the snapshot directory is optional:

```json
{"depth": "standard", "exclude": ["legacy/*", "fixtures/large/*"], "max_file_bytes": 1000000, "max_graph_nodes": 20000}
```

## What it adds to the snapshot

1. `manifest.json` with `"producer": "script"`, SHA-256 hashes for every snapshot file, an input fingerprint (SHA-256 over sorted `path NUL sha256` lines of included files, excluding the snapshot, exports and the generator), the generator's own hash, automated validation checks, and per-file review baselines. The timestamp changes only when something else changed. Fields that vary by environment (`tooling.python`, `validation`) are declared in the manifest.
2. `codebase-graph.json` (Standard and Full): `file`, `class`, `function`, `method` and `route` nodes with stable IDs (`file:<path>`, `py:<path>::<qualname>`). Edges are `defines` and `imports` (`verified_static`), and `calls`, `inherits` and `handled_by` (`inferred`). It also lists unresolved first-party imports with reasons, and external modules. Non-Python files are `inventory_only` file nodes. Above the node cap, symbols are truncated in sorted order and the omission is recorded.
3. `diagrams/component-dependencies.mmd`: the Python import graph, at file level for small codebases and directory level for larger ones. It is omitted, with the reason recorded, when there is no Python.
4. Curated templates for missing files. Existing curated files, including an agent's `diagrams/components.mmd`, are never modified.
5. Ownership markers: generated JSON carries `"generator": "repository-intelligence"`, and generated text and Mermaid files start with a header comment. Files without these markers are never overwritten.

## What the generator analyses

| Language | Analysis |
|---|---|
| Python | Standard-library `ast`. Files, classes, functions and methods with line spans. First-party imports resolved by path (`verified_static`). Calls to directly named functions or imported-module attributes, base classes and route decorators (`inferred`). Entry points, test functions, and stdlib versus third-party imports. |
| Everything else on the allowlist | Inventory only: path, language, category, size, line count and hash. No imports, symbols or calls are claimed. |

For non-Python semantics, the agent reads the source and records findings in curated files with their evidence status. If the repository already has a trusted local parser (for example the TypeScript compiler), the agent may use it read-only with authorization and should label results with that tool.

## Optional local tools

Neither tool is installed or downloaded by the skill. When a tool is missing, the check is recorded as `skipped`, which makes overall validation `partial`, never `pass`.

| Tool | Used for | If unavailable |
|---|---|---|
| [Gitleaks](https://github.com/gitleaks/gitleaks) (`gitleaks`) | Scans snapshot files before they are written to the manifest and export. Tries `gitleaks dir` and falls back to `gitleaks detect --no-git`. Uses `--redact`; only the rule, file and line are recorded. | The built-in pattern scan still runs and still blocks exports. `--secret-scanner gitleaks` turns a missing Gitleaks into a `fail`. |
| [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) (`mmdc`) | Renders every diagram to SVG in a temporary directory to confirm it parses. | A structural check still runs (diagram type, balanced quotes and brackets). It is reported as structural only. `--mermaid-cli required` turns a missing `mmdc` into a `fail`. |

## Built-in secret patterns

Private key headers, AWS access key IDs, GitHub, Slack, Google, Stripe live and `sk-` style API keys, JWTs, credentials in URLs, and quoted assignments to names like `password`, `secret`, `api_key` or `token`. Snapshot outputs are also checked for absolute home-directory paths.

Findings report the rule, path and line, never the value. Source files are scanned too. Those findings are counted in the manifest and printed locally, but they do not block exports, because source bodies are never exported. Add `ri-allow-secret` (or `gitleaks:allow`) to a line to mark a verified false positive.

## Limitations

1. Python call resolution is name-based. It does not follow assignments, instances, decorators that wrap functions, dependency injection or dynamic imports.
2. Route detection recognises `@<obj>.get/post/put/patch/delete/route/api_route/websocket("/path")` decorators. It does not see routes registered by other mechanisms.
3. The structural Mermaid check is not a parser. Only `mmdc` validates syntax.
4. Outside Git, `.gitignore` support is approximate: root file only, no negation.
5. Pattern-based secret scanning has false negatives and false positives. It reduces risk; it is not a guarantee.
6. Python files are parsed with the grammar of the Python version that runs the generator. Newer syntax may appear as parse failures on older interpreters; these are recorded, not hidden.

## Tests

From the source repository root (tests stay outside the installed skill folder):

```bash
python -m unittest discover -s tests -v
```

The tests build synthetic repositories in temporary directories. They cover determinism, exclusions, secret detection, curated-content preservation, staleness, ZIP integrity, path safety, and Gitleaks and Mermaid CLI behaviour through stand-in executables. Git-based tests are skipped when `git` is unavailable.
