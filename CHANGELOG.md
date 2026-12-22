# Changelog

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
