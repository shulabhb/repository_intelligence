# Engineering and product principles catalog

A starting point, not a set of approved decisions. Adopt or adapt a principle only when it fits the product and the evidence. Preserve existing approved ADRs and raise conflicts instead of overwriting them.

| Principle | Intent and example acceptance evidence |
|---|---|
| Evidence over assumptions | Distinguish verified facts, intent, inference and missing evidence. Make limitations visible instead of implying maturity. |
| Honest capability coverage | Distinguish unsupported, unknown, unassessed, passed and failed states. Absence of evidence is not success. |
| Incremental processing | Recompute affected state rather than everything when it lowers cost without harming correctness. Verify equivalence with a full rebuild. Small batch systems may reasonably recompute everything. |
| Selective retention | Keep only what correctness, obligations, audit and recovery need. Document retention periods, deletion and recovery tests. |
| Provider and framework independence | Avoid unnecessary vendor, model, identity or tool coupling. Do not abstract prematurely or promise portability without tests. |
| Adaptable domain rules | Use versioned contracts and extensible rule sets when domain variability justifies them. Document extension points and compatibility. |
| Explicit decision authority | Define who or what authorizes consequential actions. AI may advise; it does not silently replace approved judgment. |
| Integrity and provenance | Preserve identities, versions, history and evidence through migrations, optimizations and retention. Verify the audit and recovery paths. |
| Continuous benchmarking | Use reproducible workloads and record environment, version, sample size and baseline. Never invent performance numbers. |
| Operational resilience | Consider the failures that fit the architecture: duplicate, delayed or out-of-order input, contention, crashes, disk exhaustion, dependency outages. Test the applicable ones. |
| Independence from test scaffolding | The product must not depend on a demo, fixture or stub to function, unless that is an explicit requirement. |
| Infrastructure discipline | Add queues, services or data stores only when requirements or measurements justify them. Record the tradeoff. |
| Minimal integration friction | Deliver value from existing interfaces and data where possible. Measure setup effort and time to first value. |
| External validation | Test early with independent users and representative safe inputs. Use production data only with permission and safeguards. |
| Human effort and simplicity | Optimize for the target user's workflow and supervision burden. Avoid features without clear value. |
| Security and privacy by design | Minimize sensitive data, make trust boundaries explicit, use least privilege. Never claim security from static inspection alone. |
| Contract and migration discipline | State interface and schema compatibility, versioning and rollback expectations. Record breaking changes. |
| Codebase intelligence | Refresh the snapshot after major stages, flag stale curated content, and keep generation separate from runtime. |

## Product philosophy template

Record these as project facts or open questions, never as invented requirements:

1. Purpose: what problem the product solves, for whom, and why.
2. Core responsibilities: outcomes it must deliver reliably.
3. Non-goals: what it should not become.
4. Quality attributes: which qualities matter, and why.
5. Success measures: how the team will know it delivered value.
6. Tradeoffs: where simplicity, safety, cost, extensibility or performance take precedence.
7. Decision authority: what is approved, by whom, and what is still open.

## Principle record

For each adopted principle in `architectural-principles.md`, record:

| Field | Content |
|---|---|
| ID | Stable identifier, for example `P-03` |
| Statement | One sentence, in the project's own language |
| Status | `approved`, `observed_convention`, `proposed` or `superseded` |
| Rationale | Why it matters for this product |
| Acceptance evidence | An observable check |
| Source | ADR, user decision or code reference |

A research prototype, a game and a payments system need different invariants. Adopt only what applies.
