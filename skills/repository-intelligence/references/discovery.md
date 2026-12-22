# Discovery guide

Work out what the repository is from evidence. Assume no language, framework or layout.

## 1. Scope

1. Find the root. With Git, use `git rev-parse --show-toplevel` and list files with `git ls-files --cached --others --exclude-standard`, which respects ignore rules. Without Git, use your file-listing tool and skip the exclusions below.
2. Exclude: VCS metadata; dependency, cache and build folders (`node_modules`, `vendor`, `.venv`, `target`, `dist`, `build` and similar); secret-bearing files (`.env*`, keys, credentials); runtime data and logs; data dumps; lockfiles; binaries; and agent tooling folders (`.agents`, `.claude`, `.cursor` and similar, which may contain installed skills). Note nested repositories and submodules, but do not analyse them unless asked.
3. Record what you excluded, by reason, and any area you could not access.

## 2. Stacks

Identify ecosystems from the files that declare them, not from guesses. Common examples:

| Evidence | Ecosystem |
|---|---|
| `package.json`, `tsconfig.json`, `deno.json` | JavaScript / TypeScript |
| `pyproject.toml`, `setup.py`, `requirements*.txt` | Python |
| `go.mod`, `go.work` | Go |
| `Cargo.toml` | Rust |
| `pom.xml`, `build.gradle*`, `settings.gradle*` | JVM |
| `*.csproj`, `*.sln` | .NET |
| `Gemfile`, `composer.json`, `mix.exs`, `pubspec.yaml`, `Package.swift`, `CMakeLists.txt` | Ruby, PHP, Elixir, Dart, Swift, C/C++ |
| `Dockerfile`, `docker-compose*`, `*.tf`, Helm charts, CI workflows | Deployment and operations |

Anything else: count files by extension and say the stack is unidentified. Read dependency lists to name frameworks, and cite the manifest line.

## 3. Components and monorepos

1. Look for workspace definitions, for example `pnpm-workspace.yaml`, `workspaces` in `package.json`, `nx.json`, `turbo.json`, `lerna.json`, Cargo `[workspace]`, `go.work`, Gradle `settings.gradle`, or multiple independent manifests.
2. Treat each workspace package, service or deployable as a component. For each one, record its path, language, purpose, entry points, tests, and dependencies on other components, with evidence.
3. With more than about 15 components, give a compact table of all of them and analyse in depth only the ones the user cares about or that most others depend on. List what you did not analyse.

## 4. Entry points and interfaces

Look for each kind that exists, and say which kinds do not: executable mains, server bootstraps, route or handler registrations, CLI definitions (`bin`, `scripts`, console entry points), scheduled jobs and workers, message consumers, UI roots, public library exports, infrastructure definitions. Findings based on framework conventions (file-based routing, decorators, annotations, dependency injection) are `inferred` until you read the registration.

## 5. Relationships

| Label | Use when |
|---|---|
| `verified_static` | You read the import, call, configuration or schema line that creates the relationship. |
| `inferred` | Naming, directory convention or framework behaviour suggests it, but you did not read a line that proves it. |
| `unresolved` | It depends on runtime values: dynamic dispatch, reflection, dependency injection containers, plugin loading, generated code, environment-specific configuration, or cross-service calls through URLs, queues or databases. |

Never draw a diagram edge you cannot label. Show `inferred` edges with a dashed line (`-.->` in Mermaid).

## 6. Tests and quality signals

List test locations and frameworks as `test_present`. Note CI workflows and what they claim to run. CI results you can see but did not run are `ci_reported`.

## 7. Coverage and large repositories

1. Read manifests, entry points and the most-depended-on modules first. Sample the rest.
2. In `current-state.md` and `manifest.json`, state what you read fully, what you sampled and what you did not read.
3. Never describe a sampled analysis as complete.
4. Compute file counts with a tool (for example `git ls-files | wc -l`, or your file search) rather than counting by hand. If you can only estimate, say so.

## 8. Empty and early repositories

Record what exists, the stated intent (README and other files in the repository, or what the user tells you; external trackers only if the user explicitly authorizes them) and open questions: purpose, users, non-goals, quality priorities and constraints. Mark everything proposed as `proposed`. Do not create code, APIs or schemas.
