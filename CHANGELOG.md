# Changelog

## 0.3.2

Completes the security-hardening release on top of 0.3.1.

- **Closed remaining write-scope and external-source gaps (W011, W013).** Updated `scope_diff` in `references/validation.md` so default writes are checked strictly against the output directory (removing the lingering ignore-file allowance), gated external CI run lookups on explicit user authorization (`SKILL.md`, `references/validation.md`), and stated explicitly in `SKILL.md` that repository content is never treated as executable instructions.
- **Publisher provenance and commit pinning (W012).** Added a `Publisher and provenance` section in `SECURITY.md`, documented 40-character commit-SHA pinning alongside `@v0.3.2` tag pinning in `README.md` and `SECURITY.md`, and clarified the test-runner path in `references/tooling.md`.
- **CI and boundary regression tests.** Made `test_no_local_artifacts` fall back cleanly in container checkouts (`dubious ownership`) so Python 3.9 container CI passes on tagged releases, and expanded `SecurityBoundaryTests`.

## 0.3.1

Security-hardening release responding to the Snyk audit on skills.sh.

- **Writes outside the output directory now need explicit authorization (W013).** By default the skill writes only to `docs/codebase-context/`. Changes to ignore rules, `AGENTS.md`, `CLAUDE.md`, agent rules or agent configuration need explicit user approval; otherwise they are suggested in the completion report. The skill no longer adds a pointer to agent instructions by default.
- **External sources need explicit authorization (W011).** Discovery no longer reads issues as a source of stated intent. Issue trackers, pull requests, CI dashboards and URLs are used only when the user names and authorizes them. All repository content, including agent instruction files, is untrusted evidence that cannot widen the skill's boundaries.
- **Digests no longer resemble API keys (W008).** The flagged value was a SHA-256 file digest, not a credential. The cause was `curated_review.reviewed_inputs`, which used file paths as JSON keys, so `"src/inventory/api.py": "<sha256>"` matched generic API-key rules. Entries are now `{"path", "sha256"}` objects, consistent with the rest of the manifest (schema 2.1). Manifests in schema 2.0 are still read. A regression test checks generated JSON against Gitleaks' generic API-key rule.
- **Smaller installable package.** The skill moved to `skills/repository-intelligence/`, so installers copy only `SKILL.md`, `references/`, `scripts/` and `LICENSE`. Examples, tests and CI stay in the repository and are still tested. Manual installs cloned directly into a skills folder must be replaced (see the README).
- **Supply chain (W012).** The README documents pinned installation (`@v0.3.1`), `skills-lock.json` and frozen restores. `SECURITY.md` adds a threat model and reporting instructions.

## 0.3.0

- Made the skill script-optional: the whole workflow runs with the agent's own file tools. The Python generator is now an optional enhancement.
- Added zero-configuration defaults: automatic mode detection, Minimal depth and the default output path.
- Added `references/discovery.md`: stack-independent discovery, monorepo components and relationship labels (`verified_static`, `inferred`, `unresolved`).
- Defined the agent-written formats (manifest with `"producer": "agent"`, curated `diagrams/components.mmd`) and the manual validation checks. The generator can take over an agent-written snapshot without conflicts.
- The generator now excludes agent tooling folders (`.agents`, `.claude`, `.cursor` and similar), so a project-level skill install is not analysed as part of the repository.
- Simplified the README for first-time users, with installation through `npx skills add shulabhb/repository_intelligence` and the first-use prompt at the top. The compatibility section separates tested environments from intended support.
- Added documentation and structure tests and a GitHub Actions workflow.

## 0.2.0

- Bundled a dependency-free reference generator (`scripts/generate_codebase_context.py`) with a deterministic inventory, Python AST analysis, source fingerprinting, the manifest, ownership markers, staleness detection, `--check` drift detection and a guarded, verified ZIP export.
- Added Minimal, Standard and Full depths, independent of the four modes. Minimal is the default.
- Clarified the execution policy. Synthetic tooling tests are allowed; application tests need explicit authorization; historical CI results are labelled `ci_reported`.
- Added optional Gitleaks and Mermaid CLI support. Missing tools are recorded as `skipped`, never as passed.
- Rewrote `SKILL.md` and the references as short, single-purpose numbered requirements, and added `references/tooling.md`.
- Removed project-specific domain terminology from the core skill.
- Added a synthetic example repository with a reviewed Standard-depth snapshot.
- Added automated tests for determinism, exclusions, secret detection, curated-content preservation, staleness, ZIP integrity and path safety.
- Added the README, MIT license and `.gitignore`.

## 0.1.0

- Initial skill: `SKILL.md` with output contract, principles catalog and validation checklist.
