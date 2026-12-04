# UPAW 4.2 architecture and implemented boundaries

## Composition

The package retains one workflow hierarchy: S0 constitutional constraints; S1
shared operations; S2 task patterns; S3 domain profiles; S4 host/tool contracts;
S5 project context; S6 governed skill candidates. ELO and the supplied CRSI skill
are design inputs, not second controllers loaded alongside UPAW. Their duplicated
rules are consolidated into the root and nine demand-loaded references.

The host supplies the model, tools, authenticated identity, operating-system
isolation, native worker dispatch and scheduling. UPAW supplies portable instructions
and optional local records/checks. A caller's boolean, actor string, model name or
receipt reference does not authenticate a host capability.

## Three layers of implementation

| Layer | Implemented behavior | What the host still supplies |
| --- | --- | --- |
| Portable skill | Orient, decide, act, verify, adapt, close/continue | Actual reasoning execution and tools |
| Advisory utilities | Five-tier routing; topology recommendation; delegation structure; paired-trial arithmetic | Semantic signal quality, worker dispatch, authentic trial traces |
| Explicit local control | SQLite Work/Task/Evidence/Action; lease/epoch; capability and experience records | Real-world policy, receipts, model calls, durable scheduling |

`orchestrate` is separate from the legacy router. It can recommend useful collaboration
at a lower intensity without changing the old 44 route fixtures. Availability,
independence and benefit are explicit inputs. Expired capability observations,
missing budgets or missing stopping conditions degrade to direct work. Shared writes
cannot select parallel writers; sequential work selects a pipeline with at most one
active worker. Bounded deliberation compares independent positions and evidence.

These conservative heuristics are a transparent baseline, not a learned optimum.
The portable skill can use judgment in a real host, while respecting the same authority
and resource boundaries. A recommendation never overrides host policy.

## State and memory

| Record | Purpose | Trust and default use |
| --- | --- | --- |
| Task/Work/Checkpoint | Live progress, constraints, acceptance and resume | Reconcile against current artifacts and providers |
| Evidence/artifacts | Source claims and observations tied to deliverables | Byte identity and narrow validators do not establish universal truth |
| Capability snapshot | Time-bounded declared observation of a host | `advertised` and `probed` are caller assertions, not permission tokens |
| Experience/SIM | Why an optimizer changed or proposed changing a workflow | Inert, untrusted optimizer data; never automatically inserted into task prompts |
| Experience review | Digest-bound verdict, narrower scope, evidence and expiry | Local reviewer metadata; `keep` is not deployment approval |
| Strategy decision | Alternatives, uncertainty and next bounded action | Separate from legacy criterion accept/reject decisions |

Core schema remains 2. Runtime schema remains 1. Explicit `adaptation-init` adds
adaptation schema 1 without changing existing tables. Reading an old workspace does
not initialize optional tables. Immutable rows and append-only review history retain
failed predictions. A privileged process can still replace local SQLite files.

Scope matching is deliberately explicit. A project/model/domain filter can see exact
matches and entries deliberately scoped to `*`; an omitted filter sees only generic
entries for that dimension. Use a version-qualified model identifier when necessary.
Context includes host/model/harness versions; revalidate aliases and environment
changes before reuse. `keep` and `scope-limit` entries with unexpired evidence can
be returned, while pending/refine/retire/expired entries require explicit inspection.
Search is bounded local lexical matching, not semantic retrieval or applicability proof.

## Improvement is a separate decision

Task iteration changes the current result. Harness adaptation proposes a reusable
change. Evaluation improvement proposes different checks. These are operational
scopes, not permission levels. The same candidate must not control its own hidden
holdout, scoring rules and release decision. `skill-propose` snapshots inert candidates;
there is no auto-install or auto-promote operation. A retained negative lesson may
be useful even when the change it describes failed.

`eval-report` compares supplied paired observations. It rejects missing pairs,
duplicate trials, changed grader identity and invalid metrics. Unexecuted trials
remain explicit; safety failures are vetoes, not averaged score penalties. Holdout
and retention regressions block a recommendation. `review-eligible` is the strongest
possible recommendation and still requires independent interpretation and release
authority. The analyzer cannot authenticate input, verify hidden-test separation,
or certify a model's language understanding.

## Runtime corrections

Runtime effects now contribute to Work acceptance, effective risk, acceptance/review
snapshots and resume blockers. Unknown or unverified effects cannot be omitted from
completion. Task and Work identifiers must be unambiguous for effect ownership.
Terminal parents cannot create or dispatch new effects. Queued jobs whose parent
is cancelled are not executed, and a claimed job is checked again before execution.

Cancellation is not rollback: a local command or provider request that already
started may still have effects. Preserve uncertain state and reconcile it. Leases
and epochs prevent stale local commits, not duplicate provider effects. Local command
execution still lacks OS sandboxing and descendant containment; stdout/stderr are
directed to the null device to avoid buffering potentially sensitive or unlimited
output. Run untrusted workloads only inside a host-supplied sandbox with resource
limits. In v4.2.3, the built-in `worker-once` path also requires the operator to
inspect a job and select its exact `--job-id` together with
`--allow-local-commands`; a broad opt-in no longer selects an arbitrary queued
command. `worker-claim` applies the same exact-ID requirement when an external
worker is allowed to claim commands. This is target selection, not authenticated
authorization or a sandbox. The command executor is optional and disabled unless
explicitly selected.

## Compatibility

Existing skill names, catalog IDs, 14 patterns and core CLI commands remain available.
Documents 01–25 are historical references. Current root instructions, v4.2 documents,
schemas and executable contracts take precedence. The complete source supports
development and optional runtime; the generated single-entry archive supports a
standalone portable instruction workflow. Neither is universally host-certified.
