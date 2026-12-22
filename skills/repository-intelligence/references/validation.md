# Validation and completion

Record every check with its command, result (`pass`, `fail`, `skipped`, `not_applicable`) and reason. Never report a check as passed if it did not run.

## Test policy

| Tests | Policy | Evidence label |
|---|---|---|
| The optional generator's own tests and synthetic fixtures in temporary directories | Allowed when Python is already installed | Tooling validation only; says nothing about the application |
| The application's test suite, builds, linters, type-checkers | Only with explicit authorization; never against real services, data, network or credentials | `test_passed` (or failed), with command, commit and date |
| Historical CI results | Local files only by default; reading an external CI run requires explicit user authorization. Never re-run without authorization | `ci_reported`, with source, run identifier, date and commit |
| Test files that exist but were not run | Not applicable | `test_present` |

## Source and scope checks

1. Capture the initial VCS state (commit, dirty status, staged paths) before editing, without exposing sensitive paths.
2. Confirm that proposed decisions and principles are not presented as approved.
3. Confirm that conflicts between code and ADRs are recorded in `decisions-and-drift.md` and that the ADRs are unchanged.
4. Re-read the highest-impact claims against their cited lines. Automated checks confirm that paths exist, not that claims are correct.

## Snapshot checks

Every check works with the agent's own tools. Record it in `manifest.json` with `"tool": "manual"`, or with the tool you actually used.

| Check | How to perform it manually | Generator equivalent |
|---|---|---|
| `cited_paths_exist` | Collect the backticked paths from every curated section and confirm each one exists. | `curated_references` |
| `ownership` | Confirm you replaced only generated regions and did not alter curated text written by someone else. | `ownership` |
| `json_parse` | Parse `manifest.json` with any available tool (`jq`, `node`, `python`). If none is available, review it carefully and record `skipped`. | `json_parse` |
| `secret_review` | Search the snapshot folder for the patterns below and for absolute home paths. Report the file and line, never the value. | `secret_scan_builtin` |
| `mermaid_structure` | Each diagram starts with a known type (`flowchart`, `sequenceDiagram`, ...), and quotes and brackets balance. | `mermaid_structure` |
| `mermaid_cli` | Only if `mmdc` is installed; otherwise `skipped`. | `mermaid_cli` |
| `gitleaks` | Only if `gitleaks` is installed; otherwise `skipped`. | `secret_scan_gitleaks` |
| `scope_diff` | With Git, `git status --porcelain` shows changes only inside the output directory, plus anything the user explicitly authorized. | final diff below |

Secret patterns to search for (regular expressions):

```text
-----BEGIN [A-Z ]*PRIVATE KEY-----
(AKIA|ASIA)[0-9A-Z]{16}
gh[pousr]_[A-Za-z0-9]{36,}
github_pat_[A-Za-z0-9_]{40,}
xox[abposr]-[A-Za-z0-9-]{10,}
AIza[0-9A-Za-z_-]{35}
[rs]k_live_[0-9A-Za-z]{20,}
sk-[A-Za-z0-9_-]{32,}
eyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.
[a-z]+://[^/\s:@]+:[^/\s:@]{3,}@
(password|secret|api[_-]?key|token)\s*[:=]\s*["'][^"'\s]{8,}
(/Users/|/home/)[A-Za-z0-9._-]+/
```

A pattern search reduces risk; it does not guarantee that no secrets are present.

## With the optional generator

1. Run it twice and confirm `--check` reports `snapshot is current`. This confirms deterministic regeneration and curated-content preservation on the real repository.
2. If an export was requested, confirm the generator printed `verified` for it (member paths, no duplicates, hashes match the manifest, no secret findings).
3. Report `graph_integrity` as well. Never report `mermaid_cli` or `secret_scan_gitleaks` as passed when they were skipped.

## Final diff

1. Compare the final working tree with the initial one, including untracked and staged files.
2. Confirm that only files inside the output directory changed, plus anything the user explicitly authorized (for example an ignore rule or a ZIP in `exports/`). If anything else changed, report it and stop. Do not silently revert user work.
3. Commit only when authorized and only task-owned paths can be staged. Never push.

## Completion report template

```text
Mode / depth:
Source commit or fingerprint / initial VCS state:
Files created or updated:
Tooling used (agent only, or generator with commands):
Export path and status:
Key findings (with evidence labels):
Conflicts and proposed decisions:
Changes since the previous snapshot:
Validation (pass / fail / skipped, with reasons):
Coverage limits and unresolved relationships:
Security and export limitations:
Confirmation that no application code, dependencies or infrastructure changed:
Commit status:
Deferred work and the recommended next decision:
```
