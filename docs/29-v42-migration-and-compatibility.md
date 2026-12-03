# Migration, downgrade and host compatibility

## 4.1.0 to 4.2.0

1. Finish or pause writers. Preserve the 4.1 source and a SQLite backup of the workspace.
2. Extract the new complete package into a separate directory. Never overwrite `.upaw`
   with a package archive and never run an archive directly over an installation.
3. Run `version`, `doctor`, `status` and relevant read-only task/work views against
   the existing workspace. Core schema 2 and runtime schema 1 remain readable.
4. Reconcile old `in_flight`, `dispatched` and `uncertain` effects with the actual
   provider. New gates may reveal blockers the old version missed. Do not weaken
   criteria to make these blockers disappear.
5. Use `adaptation-init` only if scoped optimizer records are wanted. This adds
   adaptation schema 1. It is not required for existing core workflows.
6. Use the new code for subsequent writes. Test any host integration against its
   real policy, receipt verifier and cancellation behavior before production use.

The legacy `migrate` command is for a quiescent v3 schema-1 database, not a v4 upgrade.
It preserves a backup and upgrades to core schema 2. It does not restore external
provider state, and must not run while another writer is active.

`scripts/backup_workspace.py` uses SQLite's backup API to create a consistent database
snapshot, including committed WAL state. It backs up the database only: preserve
artifact and candidate files separately. It does not copy host credentials or restore
external provider state. Restore into a separate workspace before considering replay.

## Changes that intentionally reject previously accepted input

- Nonstandard JSON constants, duplicate keys, nonfinite values and overflow are rejected.
- Task and Work identifiers cannot collide. Legacy ambiguous effect ownership fails closed.
- Runtime effects now participate in Work risk, snapshots, acceptance and resume.
  An old approval can therefore become stale when effects exist or change.
- Terminal parents cannot queue new effects or dispatch them. Queued jobs under
  cancelled parents do not execute. Claimed work is checked again before execution.
- Candidate snapshots cannot traverse symlinks or reuse corrupted digest paths;
  untrusted candidate metadata cannot override inspection integrity results.
- JSON Pointer array indices follow RFC 6901: negative, signed and leading-zero
  array indices are rejected, while ordinary object keys remain supported.

These are correctness fixes, not silent database transformations. Existing completed
work is not reopened. Review historical completions independently if they relied on
the corrected behavior; the software cannot reconstruct unrecorded provider events.

## Downgrade

Additive tables are not an endorsement of downgrading active work. v4.1 does not
understand new adaptation semantics and has the older runtime acceptance defects.
Do not run old writers against a workspace that is relying on v4.2 gates or job
states. To roll back an isolated experiment, stop all writers, preserve the newer
state, restore its pre-upgrade backup into a separate workspace, and reconcile all
external effects before any replay. Keep both records for investigation.

## Distribution choices

| Target | Recommended artifact | What was verified in this release |
| --- | --- | --- |
| Markdown-only chat/project | `PORTABLE.en.md` or `PORTABLE.zh-TW.md` | Standalone instructions and reference closure |
| One-entry skill uploader | Nested `UPAW-v4.2.0-Single-Skill.zip` | One SKILL entry, valid names, local links and archive integrity; nested ZIP bytes covered by the complete manifest |
| Local Agent Skills directory | Complete folder or one-entry folder as appropriate | Structure and installer dry-run/backup behavior |
| Python local process | Complete source CLI | Tests in the reported local Python environment |
| Python wheel | Build locally with an available setuptools backend | Resource layout checked; see release evidence for actual wheel smoke |
| Native multi-agent/scheduled host | Host integration plus matching instructions | No universal activation or scheduler certification |

Host profile paths remain candidate hints. They are not proof that a particular
ChatGPT, Claude, Gemini or other account supports native skills, file execution,
subagents, model routing or persistent background work. Product names are not model
identities. Record the actual model snapshot, host version and tools used in evals.

The OpenAI hosted Skills API documentation inspected on 2026-12-03 requires exactly
one `SKILL.md` per uploaded skill version. This constraint is the reason for the
portable export; it is not a universal Agent Skills filesystem rule. Recheck living
documentation before import: [official Skills guide](https://developers.openai.com/api/docs/guides/tools-skills).

## Runtime resource limits

The built-in local command runner is opt-in and not an OS sandbox. It has a wall-clock
timeout but does not promise bounded captured output, descendant-process containment,
network restriction or credential isolation. Use a host-supplied container/resource
boundary when those guarantees matter. A skill instruction or path validator cannot
provide process isolation. Native host approval remains authoritative; existing
valid grants should be reused within their scope and expiry.
