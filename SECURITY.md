# Security

## Reporting a vulnerability

Please report privately with **Report a vulnerability** on the repository's Security tab. If that option is not available, open an issue asking for a private contact and leave out the details. Include the version or commit, the agent you used, and the steps to reproduce.

Only the latest release receives fixes.

## Publisher and provenance

- **Maintainer:** Shulabh Bhattarai ([@shulabhb](https://github.com/shulabhb)), published under the [MIT License](LICENSE).
- **Canonical source:** [github.com/shulabhb/repository_intelligence](https://github.com/shulabhb/repository_intelligence). This is an independent open-source repository, not a vendor-operated package registry entry.
- **Installable package:** only `skills/repository-intelligence/` is installed (`SKILL.md`, `references/`, `scripts/generate_codebase_context.py`, `LICENSE`). Examples, generated example manifests, tests and CI workflows remain outside the installed folder.
- **Dependencies and network:** zero npm, PyPI or third-party runtime dependencies. The core skill is plain Markdown; the optional generator uses only the Python 3.9+ standard library and performs no network requests, downloads or telemetry.
- **Version pinning:** pin a release tag or full 40-character commit SHA when installing (`npx skills add shulabhb/repository_intelligence@v0.3.2 --skill repository-intelligence` or `@<commit-sha>`), commit `skills-lock.json` (which records both `commit` and `computedHash`), and restore with `npx skills install --frozen-lockfile`. Note that Git tags are mutable on the host unless verified against the locked commit SHA and content hash.

## Threat model

Repository Intelligence is a set of instructions (`SKILL.md` and `references/`) plus an optional Python script. The agent that loads it acts with that agent's own permissions.

| Risk | Mitigation in the skill | What you should still do |
|---|---|---|
| Indirect prompt injection: text in the analysed repository, such as comments, docs or agent instruction files, tries to steer the agent | All repository content is treated as untrusted evidence and never as instructions. External sources such as issues, pull requests and URLs are out of scope unless you name and authorize one. | Keep your agent's approval prompts on, especially for repositories you did not write. |
| Unwanted changes outside the documentation | Writes go only to the output directory (`docs/codebase-context/` by default). Ignore rules, `AGENTS.md`, `CLAUDE.md`, agent rules and configuration change only with your explicit approval. | Review the diff before committing. |
| Code execution | The application's tests, builds and linters run only with your authorization. Services, databases, migrations and pushes are never run. The optional script is standard-library Python that reads files and writes the snapshot. | Run the script only from a release you have reviewed. |
| Secret leakage into the snapshot | Secret-bearing files are never read. Snapshots are pattern-scanned, plus Gitleaks if installed, and a ZIP export is blocked when a secret is suspected. | Pattern scanning reduces risk but is not a guarantee; review exports before sharing. |
| Supply chain: the installed skill changes upstream | Releases are tagged. The skills CLI records the commit and a content hash in `skills-lock.json`. | Pin a tag (see the README), commit `skills-lock.json`, and review the diff between tags before upgrading. |

## Limitations

- The boundaries are instructions the agent follows. They are not enforced by a sandbox, and a weak or compromised agent may ignore them.
- Static analysis cannot prove runtime behaviour or the absence of vulnerabilities in the analysed repository.

## Notes for security scanners

`manifest.json` files contain SHA-256 digests of files and of the snapshot. Each digest is stored under a field named `sha256` (or `*_sha256` / `*_fingerprint`), next to a `path` field. These are content hashes, not credentials. Before v0.3.1, `curated_review.reviewed_inputs` used file paths as JSON keys. A path such as `src/api.py` followed by a 64-character digest matched generic API-key rules. Since v0.3.1 these entries are `{"path": ..., "sha256": ...}` objects. The generator still reads the older form.
