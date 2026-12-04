# Verification records

## v4.2.4 — 2026-12-04

### Local software and distribution checks

- CPython 3.13.3: `python -X utf8 -B -m unittest discover -s tests` ran **266
  tests**, with **263 passing** and **3 skipped**.
- `scripts/run_v4_evals.py`: **44/44** deterministic routing fixtures passed;
  `scripts/run_v42_evals.py`: **13/13** local contract fixtures passed.
- `scripts/validate_package.py` passed for package version 4.2.4, including 27
  installable skills, the standalone skill archive, 558 inventoried files, and
  zero matches in its heuristic credential scan. The scan is not a guarantee
  that the package contains no secrets.
- The Complete ZIP and OpenAI plugin ZIP builders succeeded. The 27-skill
  plugin archive contains neither a Python runtime nor an MCP server.
- Two Complete ZIP builds from the same source and environment were byte-for-
  byte identical.
- The wheel and source distribution built in a temporary environment using
  `.github/build-requirements.txt` with `--require-hashes`. `pip-audit` found no
  known vulnerabilities in that locked build dependency set. The project has
  no third-party Python runtime dependencies.
- A Bandit scan found no high-severity findings. It reported eight medium
  `B608` SQL-construction patterns; manual review confirmed their identifiers
  come from fixed allowlists or constant tuples, while values use SQL
  parameters. The adaptation insert helper now enforces its table allowlist,
  with a regression test. Bandit also reports two low-severity notices for the
  explicitly opt-in local command worker, which uses `shell=False`; it is not
  an operating-system sandbox.

### Remote security status and limits

- At review time, GitHub reported **0 open CodeQL, Dependabot, and secret
  scanning alerts**. Dependabot security updates, secret scanning, and push
  protection were enabled. These provider results can change after this check.
- An active `Protect version tags` ruleset now prevents updates and deletions
  of `v*` tags and has no bypass actors; creation of new tags remains allowed.
  `gh skill publish skills --dry-run` passed its 27-skill validation without
  the previous tag-protection warning.
- The Skills.sh W011 warning concerns prompt-injection exposure from retrieved
  third-party content. The entry skills and research guidance now make that
  content's untrusted status and authority limits explicit. One before/after
  scenario check found the old wording ambiguous and the new wording clear;
  this is not a cross-model safety evaluation or a guarantee against prompt
  injection. Recheck the third-party rating after its next scan.
- Hosted CI has not yet run for this patch at the time this local record was
  written. Agent behavior and host activation are not certified by these tests.

## v4.2.1 verification record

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
