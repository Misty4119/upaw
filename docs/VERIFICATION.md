# v4.2.1 verification record

This record distinguishes local software checks, package inspection, remote CI,
and agent-host behavior. Evidence in one category does not imply results in
another.

## Local environment

- Windows 11, CPython 3.11.15 and 3.13.3, SQLite 3.49.1, and uv 0.13.5.
- The package declares Python 3.11 or later and has no third-party runtime
  dependencies.

## Local software checks

- `python -X utf8 -B -m unittest discover -s tests -q`: **249 tests run** on
  CPython 3.13.3, with **246 passed** and **3 platform-conditional skips**.
- CPython 3.11.15: **249 tests run**, **246 passed**, and **3
  platform-conditional skips**. Regression coverage includes Windows paths
  whose short and canonical forms differ.
- `python -X utf8 -B scripts/run_v4_evals.py`: **44/44 deterministic routing
  fixtures passed**.
- `python -X utf8 -B scripts/run_v42_evals.py`: **13/13 deterministic local
  contract fixtures passed**.
- `python -X utf8 -B scripts/validate_package.py`: passed. The source inventory
  contains 526 files, 26 catalog components and 27 installable skill entries;
  500 local Markdown links passed. The Single-Skill ZIP contains one skill
  entry, 19 files and 36 checked links.
- The validator's credential scan found zero matches. It is a heuristic scan,
  not a guarantee that secrets are absent.
- Gitleaks v8.30.1 reported zero findings on the extracted Complete ZIP source
  tree.
- `actionlint` v1.7.12 accepted both GitHub Actions workflows.

## Distribution checks

- With Node.js 24.19.0, the Skills CLI installed the explicit primary-skill
  subdirectory from public `main` into isolated Codex and Claude Code projects.
  Both `skills list --json` results were `tracked`; each installed copy had 19
  files including `LICENSE` and `NOTICE`, with no runtime package or test tree.
  This verifies installation and file layout, not agent-host activation.
- The Complete ZIP builder succeeded twice from identical source and
  environment and produced byte-identical archives. The release's
  `SHA256SUMS` file is authoritative for the final published asset hashes.
- `uv build` produced a wheel and sdist. The separate release build command
  also succeeded in an isolated environment installed from the hash-locked
  `.github/build-requirements.txt` using `python -m build --no-isolation`.
- The wheel contains Apache-2.0 metadata, `LICENSE`, and `NOTICE`; the sdist
  contains both notice files. Both were installed into separate local targets.
  `python -m upaw version` and `python -m upaw export-skill` succeeded from
  each installation; each export contained exactly one skill entry and both
  notice files.
- Archive inspections found no `.upaw-local/`, private reports, or ignored
  nested resource paths in the checked Complete ZIP, wheel, and sdist.

## GitHub-hosted CI

The CI workflow defines Windows, macOS, and Ubuntu jobs on Python 3.11 and
3.13, plus a hash-locked wheel/sdist build and installed-wheel smoke test. The
workflow configuration passed local `actionlint`; actual hosted results are
available from the [GitHub Actions page](https://github.com/Misty4119/upaw/actions).

## Security, provenance, and limits

- Distribution checks reject symlink and noncanonical archive paths, ignored
  local paths, unexpected file types, manifest drift, and known credential
  patterns. These controls do not replace a complete secret scanner or legal
  review.
- Pre-release review findings about nested private Markdown and broad
  release-token exposure were fixed; regression coverage and the read-only
  build/publish-job split are included in this version.
- The build job has read-only repository permissions. A separate draft
  publication job holds `contents:write`, and `GH_TOKEN` is explicitly supplied
  only to the GitHub release creation step. Build tools are version- and
  hash-locked.
- The owner confirmed authorship and Apache-2.0 licensing of UPAW, ELO, and
  Self-Improving Orchestration. See
  [`research/input_provenance.json`](../research/input_provenance.json). This
  is an owner attestation, not an independent legal opinion.
- Deterministic fixtures do not measure model quality, automatic skill
  activation, or tool behavior on every host. The Python runtime is optional;
  host permissions and external actions remain controlled by the agent
  platform and user.
