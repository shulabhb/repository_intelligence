# Repository Intelligence

[![tests](https://github.com/shulabhb/repository_intelligence/actions/workflows/tests.yml/badge.svg)](https://github.com/shulabhb/repository_intelligence/actions/workflows/tests.yml)

Persistent architectural memory for AI coding agents. Source-backed codebase intelligence, architectural drift detection and portable context. Stack-independent, skill-first and open source.

Source: [github.com/shulabhb/repository_intelligence](https://github.com/shulabhb/repository_intelligence)

## 1. Install

Run this in your project folder (requires Node.js for `npx`):

```bash
npx skills add shulabhb/repository_intelligence
```

Add `-g` to install for all your projects, or `--agent claude-code cursor codex` to choose specific agents.

**Pin a release (recommended for teams).** A skill is instructions your agent follows, so treat it like a dependency. Install a tagged release instead of the latest commit:

```bash
npx skills add shulabhb/repository_intelligence@v0.3.2 --skill repository-intelligence
```

You can also pin a full 40-character commit SHA in place of `@v0.3.2`. The skills CLI records the ref, the exact commit SHA and a content hash in `skills-lock.json`. Commit that file, and teammates can restore the exact reviewed bytes with `npx skills install --frozen-lockfile`. Before upgrading, read the [changelog](CHANGELOG.md) and the diff between tags.

<details>
<summary>Manual installation (no Node.js)</summary>

The installable skill lives in `skills/repository-intelligence/`. Clone a tagged release and copy that folder into your agent's skills folder:

```bash
git clone --depth 1 --branch v0.3.2 https://github.com/shulabhb/repository_intelligence ri-release

# Claude Code
mkdir -p .claude/skills && cp -R ri-release/skills/repository-intelligence .claude/skills/

# Cursor, Codex and other agents that read the shared .agents folder
mkdir -p .agents/skills && cp -R ri-release/skills/repository-intelligence .agents/skills/
```

For all projects, copy it into `~/.claude/skills/` or `~/.agents/skills/` instead. If you cloned v0.3.0 directly into a skills folder, replace it this way; the skill moved into a subfolder in v0.3.1.

</details>

## 2. First use

Open your project in your coding agent and say:

> Analyze my repository using repository-intelligence.

That's it. No Python, scripts or extra packages are needed; your coding agent does the work. The skill works out whether the repository is new or established, uses the smallest useful depth, and writes the results to `docs/codebase-context/`. It writes only inside that folder. It never changes your code, runs your services or touches your data, and it asks before touching anything else, such as `.gitignore` or `AGENTS.md`.

## What it does

Your agent writes a small set of Markdown files: what the system is, how the parts connect, what is implemented and tested, where the code disagrees with recorded decisions, and what is still unknown. Every claim points to a file in the repository and is labelled with how well it is proven.

- **Onboarding:** understand an unfamiliar codebase quickly.
- **AI handoff:** give the next agent or teammate accurate context instead of guesses.
- **Drift checks:** see where code, docs and architecture decisions have drifted apart.

It is designed for any language, framework or monorepo, and for empty repositories.

## More example prompts

| Situation | Prompt |
|---|---|
| New or empty repository | "Use repository-intelligence to record what this project is meant to be and what's still undecided." |
| Existing application | "Analyze this codebase with repository-intelligence at standard depth." |
| Monorepo | "Use repository-intelligence to map the packages and services in this monorepo and how they depend on each other." |
| After a milestone | "Refresh the repository-intelligence snapshot; we just finished the payments work." |
| Review or handover | "Run a repository-intelligence audit before I hand this over. Read-only, don't write files." |
| AI handoff | "Prepare the repository-intelligence snapshot so I can give it to another agent." |

## Modes and depths

You rarely need to choose; the defaults are detected automatically. You can still ask for them by name.

**Modes** say *why* you are running it:

| Mode | Chosen automatically when |
|---|---|
| Foundation | The repository has no source code yet |
| Discovery | Code exists but there is no snapshot |
| Consolidation | A snapshot already exists and needs refreshing |
| Audit | You ask for a review, audit, assessment or handover |

**Depths** say *how much* to write:

| Depth | Adds |
|---|---|
| **Minimal** (default) | Overview, architecture, current state, file tree |
| Standard | API map, decisions and drift, principles, security and reliability, component diagram |
| Full | Schema, domain workflows, performance, adaptability audit, more diagrams |

## What you get

```text
docs/codebase-context/
  README.md              start here: status and reading order
  architecture.md        components, boundaries, how data flows
  current-state.md       what is implemented and tested, with evidence labels
  repository-tree.txt    the files that were analysed
  manifest.json          provenance: commit, coverage, review status, checks
  ...                    more files at Standard and Full depth
```

Claims carry labels such as `verified_static` (the agent read the code that shows it), `inferred` (suggested by naming or conventions), `unresolved` (depends on runtime values, such as a service URL from an environment variable), `test_present` (a test exists) and `test_passed` (a test run was observed, with your permission). See the reviewed [example snapshot](examples/inventory-service/docs/codebase-context/README.md). It was produced with the optional Python tooling described below. An agent-only snapshot has the same files, except `codebase-graph.json`.

## Compatibility

The skill is a standard `SKILL.md` with plain Markdown references, so it is **intended** to work in any agent that supports Agent Skills. That includes Claude Code, OpenAI Codex, GitHub Copilot, Gemini CLI, Windsurf, OpenCode and the other agents the skills CLI supports.

What has actually been **tested** for v0.3.x:

| Area | Tested | Not yet tested |
|---|---|---|
| Full analysis workflow, agent only (no Python) | Cursor on macOS, Minimal depth, on synthetic TypeScript/Go/Python repositories (including prompt-injection and `.env` exclusion fixtures in v0.3.2) | Claude Code, Codex, Copilot, Gemini CLI and the other agents; Standard and Full depth without tooling; real-world repositories |
| Installation with `npx skills add` (skills CLI 1.12) | Claude Code (`.claude/skills`), Cursor and Codex (`.agents/skills`); from GitHub, including a pinned tag, and from a local copy | Other agents' install folders |
| Optional Python tooling | Automated CI on Linux (Python 3.9, 3.11, 3.13). Run by hand on macOS with Python 3.9, 3.12 and 3.13, including real repositories Flask, Hono and the FastAPI full-stack template. A macOS workflow exists but is manual-only (see below). | Windows; real Gitleaks and Mermaid CLI binaries (only simulated in tests) |

If you try it in another agent, please open an issue with what worked and what didn't.

Compatibility notes:

- The agent needs to read and write files. Without shell access it cannot run read-only Git commands, so provenance fields such as the commit are left empty.
- Agents without skill support can still follow it: paste [`SKILL.md`](skills/repository-intelligence/SKILL.md) into the conversation and attach the files in `references/`.
- The boundaries are instructions the agent follows, not a sandbox. Use your agent's own permission settings as well; see [Security](#security).
- Very large repositories are analysed by sampling, and the snapshot says what was read fully, sampled or skipped.
- Quality depends on the model. The skill enforces evidence labels and honest coverage, but it cannot make a weak model's reading correct.

## Advanced: optional Python tooling

> **Entirely optional.** You do not need Python to use this skill, and nothing above depends on it. Skip this section unless you want the extras below.

If Python 3.9 or newer is already installed, the bundled script [`scripts/generate_codebase_context.py`](skills/repository-intelligence/scripts/generate_codebase_context.py) adds:

- **Deterministic regeneration** of the factual files (identical inputs give identical bytes).
- **Hashes and a source fingerprint** in `manifest.json`.
- **Drift detection** with `--check`, suitable for CI.
- **Staleness tracking**: after `--mark-reviewed`, hand-written files are flagged when the sources they cite change.
- **A verified ZIP export** that is blocked if a secret is suspected.
- **Python AST analysis** (symbols, imports, calls, routes). Other languages are inventoried, not analysed.

It uses only the standard library and never needs network access. Ask your agent to use it, or run it yourself:

```bash
python <skill-dir>/scripts/generate_codebase_context.py --root .                    # Minimal
python <skill-dir>/scripts/generate_codebase_context.py --root . --depth standard
python <skill-dir>/scripts/generate_codebase_context.py --root . --check            # exit 1 on drift
python <skill-dir>/scripts/generate_codebase_context.py --root . --mark-reviewed    # after reviewing
python <skill-dir>/scripts/generate_codebase_context.py --root . --zip              # export to exports/
```

`<skill-dir>` is where the skill was installed, for example `.claude/skills/repository-intelligence`. By default the script writes only to `docs/codebase-context/`. `--zip` also writes to `exports/` and suggests a `.gitignore` entry; it never edits `.gitignore` itself.

It can take over a snapshot the agent wrote by hand. Hand-written text is kept byte-for-byte, and the review status resets to `unreviewed` until you confirm it.

If [Gitleaks](https://github.com/gitleaks/gitleaks) or the [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli) are installed, the script uses them for extra secret scanning and diagram validation. If they are missing, those checks are reported as `skipped`, never as passed.

Limitations: call resolution is name-based and labelled `inferred`. Parsing uses the grammar of the Python version running the script. Pattern-based secret scanning reduces risk but is not a guarantee. Full details are in [the tooling guide](skills/repository-intelligence/references/tooling.md).

## Security

- **Scope of writes:** by default the skill writes only to `docs/codebase-context/`. Changes to `.gitignore`, `AGENTS.md`, `CLAUDE.md`, agent rules or configuration need your explicit approval; otherwise they are suggested in the report.
- **Untrusted content:** everything in the analysed repository is treated as evidence, never as instructions. The skill reads no issue trackers, pull requests, URLs or other external sources unless you name one and authorize it.
- **No execution by default:** it does not run your tests, builds, services or migrations without your permission, and it makes no network requests.
- **Supply chain and provenance:** published by [@shulabhb](https://github.com/shulabhb) from [github.com/shulabhb/repository_intelligence](https://github.com/shulabhb/repository_intelligence) under MIT, with zero third-party runtime dependencies. Pin a tag or commit SHA as shown under [Install](#1-install), commit `skills-lock.json`, and review changes before upgrading. The optional script uses only the Python standard library.
- **Hashes are not secrets:** `manifest.json` contains SHA-256 file digests, each stored under a `sha256` field. They identify file contents and grant no access.

The boundaries are instructions followed by the agent, not technical enforcement. Keep your agent's own approval prompts and sandbox switched on. See [SECURITY.md](SECURITY.md) for the threat model and how to report a vulnerability.

## Repository layout

Only `skills/repository-intelligence/` is installed into your agent. Everything else supports development.

```text
skills/repository-intelligence/       the installable skill
  SKILL.md                            the skill (start here if you are an agent)
  references/discovery.md             stack-independent discovery, monorepos, relationship labels
  references/output-contract.md       file formats, ownership markers, manifest
  references/validation.md            checks that need no tooling, test policy, report template
  references/principles.md            principles to adopt or adapt per project
  references/tooling.md               the optional Python generator
  scripts/                            optional generator
examples/inventory-service/           a small example repository and its snapshot (not installed)
tests/                                tests for the generator and the documentation (not installed)
```

## Development

```bash
python -m unittest discover -s tests -v
```

CI runs the same command automatically on Linux (Python 3.9, 3.11, 3.13); that is what the badge shows. macOS (Python 3.13) is covered by a separate `tests-macos` workflow that you start manually from the Actions tab, because GitHub's macOS runners are often capacity-limited. macOS compatibility was otherwise validated by hand. After changing the generator, regenerate the example snapshot:

```bash
python skills/repository-intelligence/scripts/generate_codebase_context.py --root examples/inventory-service --no-vcs --depth standard
```

## License

[MIT](LICENSE)
