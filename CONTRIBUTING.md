# Contributing to UPAW

Thanks for helping improve Universal Persistent Agent Workflow. Changes should
strengthen the framework as one coherent product and preserve its portable,
evidence-grounded behavior.

## Before opening a pull request

1. Open an issue first for a substantial behavior or architecture change.
2. Keep changes scoped. Preserve existing user data and unrelated work.
3. Update the relevant English documentation; add or update Traditional
   Chinese documentation when the user-facing contract changes.
4. Update `CHANGELOG.md` for user-visible behavior, compatibility, or packaging
   changes.
5. If adding or renaming a skill, update `skills.sh.json` and keep every
   installable skill in exactly one grouping.
6. If changing the product page, keep its copy commands version-pinned and
   update them when cutting a release.
7. If adding a file intended for a release, rebuild the reviewed file inventory
   with `python scripts/build_release.py --refresh-manifest --output <new-zip>`.
   Review `MANIFEST.json` before building again without the refresh flag.
8. Run the tests, evaluation fixtures, and package validator described in
   [Development](docs/DEVELOPMENT.md).

## Pull request expectations

Explain the problem, the chosen change, relevant compatibility effects, and
what you verified. Mark model behavior, host support, and external integrations
as unverified unless you actually tested them on the named systems. Do not add
private prompts, task records, credentials, user databases, or generated local
reports.

Contributors must submit only material they have the right to license under
Apache-2.0. UPAW does not require a separate contributor license agreement or
DCO sign-off. Do not submit third-party material unless its license permits
inclusion and the required notices are supplied.

## Development help

See [Development](docs/DEVELOPMENT.md), [Architecture](docs/ARCHITECTURE.md),
and [Research and compatibility](docs/RESEARCH_AND_COMPATIBILITY.md).
