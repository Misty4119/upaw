# Universal Persistent Agent Workflow (UPAW)

**One coherent workflow framework for AI agents that need to plan proportionately, act within authority, verify outcomes, and continue safely across sessions.**

[Product site](https://misty4119.github.io/upaw/) · [繁體中文](README.zh-TW.md) · [Documentation](docs/README.md) · [Getting started](docs/GETTING_STARTED.md) · [Releases](https://github.com/Misty4119/upaw/releases)

[![CI](https://github.com/Misty4119/upaw/actions/workflows/ci.yml/badge.svg)](https://github.com/Misty4119/upaw/actions/workflows/ci.yml)
[![Skills.sh](https://skills.sh/b/Misty4119/upaw)](https://skills.sh/Misty4119/upaw)
[![Latest release](https://img.shields.io/github/v/release/Misty4119/upaw)](https://github.com/Misty4119/upaw/releases)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

UPAW is an independent product with a single workflow model—not a loose collection of unrelated skills. Its portable instructions, modular guidance, and optional local runtime work together while keeping host permissions and external effects under the host's control.

## Start in under a minute

Install the main skill into a project with the community Skills CLI (Node.js 22.20+):

    npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow -a codex

For Claude Code, use `-a claude-code`. The CLI installs the self-contained portable skill; it does not install or run the optional Python runtime. See [all installation choices](docs/INSTALLATION.md).

To make it available across projects in both Codex and Claude Code, add `--global --agent codex --agent claude-code` to the command. The Skills CLI selects each host's global skill directory and provides update commands.

To install the full 27-skill plugin in Claude Code (2.1.292+), run:

    claude plugin install upaw --marketplace Misty4119/upaw

For Codex CLI, add the repository marketplace and install its plugin:

    codex plugin marketplace add Misty4119/upaw
    codex plugin add upaw@upaw

For Gemini CLI, install the primary skill with its native skill manager:

    gemini skills install https://github.com/Misty4119/upaw --path skills/universal-persistent-agent-workflow --scope user

To install all 27 skills as a pinned extension, see the [Gemini CLI options](docs/INSTALLATION.md#gemini-cli).

For GitHub Copilot CLI, install the primary skill (the `gh skill` feature is in
preview):

    gh skill install Misty4119/upaw universal-persistent-agent-workflow@v4.2.3 --agent github-copilot --scope user

For VS Code, open UPAW's repository marketplace install link and review the
consent prompt:

[Install UPAW in VS Code](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Finstall%3Fsource%3DMisty4119%252Fupaw%2523v4.2.3%26plugin%3Dupaw)

Use one UPAW delivery route per host; installing both the standalone primary skill and full plugin loads the primary workflow twice.

Then ask your agent to do a real task. UPAW keeps simple work direct and helps structure larger work around a clear outcome, bounded actions, evidence, and an appropriate stopping point.

## What UPAW provides

- A portable workflow for orienting, choosing effort, acting, checking results, adapting, and stopping or continuing.
- Five effort levels, fourteen task patterns, nine domain profiles, and 26 composable component skills.
- Evidence, recovery, collaboration, tool-boundary, and governed-improvement practices.
- Optional Python 3.11+ CLI and local SQLite records, with no third-party runtime dependencies.
- A self-contained primary skill, Complete source archive, Python wheel/source archive, and SHA-256 checksums in GitHub Releases.

## Choose an installation

| Need | Install | Includes |
| --- | --- | --- |
| Use UPAW as an agent skill | `npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow -a codex` | Portable instructions, references, assets, license and attribution notice |
| Install for Codex and Claude Code across projects | `npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow --global --agent codex --agent claude-code` | One global install routed to each host's skill directory |
| Install the full plugin in Claude Code | `claude plugin install upaw --marketplace Misty4119/upaw` | All 27 skills from the repository marketplace; Claude Code 2.1.292+ |
| Install the full plugin in Codex CLI | `codex plugin marketplace add Misty4119/upaw` then `codex plugin add upaw@upaw` | All 27 skills from the repository marketplace |
| Install the primary skill in Gemini CLI | `gemini skills install https://github.com/Misty4119/upaw --path skills/universal-persistent-agent-workflow --scope user` | Native skill install from the repository's default branch; for a pinned full extension see the install guide |
| Install the full extension in Gemini CLI | `gemini extensions install https://github.com/Misty4119/upaw --ref v4.2.3` | All 27 skills from a pinned tag; public Gallery indexing is automatic after the manifest, topic, and tag are present |
| Install the primary skill in GitHub Copilot CLI | `gh skill install Misty4119/upaw universal-persistent-agent-workflow@v4.2.3 --agent github-copilot --scope user` | Version-pinned primary skill; `gh skill` is currently in preview |
| Install the full plugin in VS Code | [Open UPAW in VS Code](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Finstall%3Fsource%3DMisty4119%252Fupaw%2523v4.2.3%26plugin%3Dupaw) | Repository marketplace route for Copilot Agent Host; preview and organization-policy availability may vary |
| Use the local CLI from a release | `uvx --from "git+https://github.com/Misty4119/upaw.git@v4.2.3" upaw --help` | Python CLI and bundled portable resources |
| Inspect or develop the framework | Download the Complete ZIP or clone this repository | Source, docs, tests, schemas, samples, eval fixtures |
| Use one portable skill ZIP | Download UPAW-v4.2.3-Single-Skill.zip | One Agent Skill entry, references, assets, license and notice; no runtime |
| Prepare an OpenAI skills-only plugin draft | [Download the OpenAI Plugin ZIP](https://github.com/Misty4119/upaw/releases/download/v4.2.3/UPAW-v4.2.3-OpenAI-Plugin.zip) | Root-layout package with 27 skills, metadata, icons, privacy and terms; no runtime or MCP server |

The Python package is available from GitHub source and release artifacts. It is **not published to PyPI**. GitHub Copilot CLI and VS Code routes install directly from the repository; they are not curated public listings. Gemini Gallery indexing is automatic and may take time. Claude Code and Codex repository marketplaces are self-managed GitHub catalogs. OpenAI developer identity verification is in review; UPAW has not been submitted for plugin review. No Anthropic public-directory listing is claimed. No MCP server is bundled.

## Example: inspect the routing recommendation

From a source checkout with Python 3.11 or later:

    python scripts/upaw.py profiles
    python scripts/upaw.py route-text "Review this API change for correctness and security"

The router is advisory. It does not authorize an action or invoke tools. The optional local runtime can store workflow records in SQLite; it does not authenticate actors or provide an operating-system sandbox.

## Architecture at a glance

    User goal and host policy
              ↓
       UPAW main skill ─────── Optional Python CLI / local records
              ↓
      effort + task pattern + domain guidance
              ↓
      authorized host tools or local operations
              ↓
      outcome and effects verified → stop or safe handoff

The host supplies models, tools, identity, authorization, isolation, and scheduling. UPAW supplies workflow guidance and explicit local utilities. A stored checkpoint is not permission; a recommendation is not an execution; a hash is not proof of correctness.

## Documentation

- [Installation](docs/INSTALLATION.md)
- [Getting started](docs/GETTING_STARTED.md)
- [Architecture and boundaries](docs/ARCHITECTURE.md)
- [Research and compatibility decisions](docs/RESEARCH_AND_COMPATIBILITY.md)
- [Development and validation](docs/DEVELOPMENT.md)
- [Release process](docs/RELEASING.md)
- [Changelog](CHANGELOG.md)
- [Security policy](SECURITY.md)
- [Privacy notice](PRIVACY.md) · [Terms](TERMS.md)
- [Contributing](CONTRIBUTING.md)

## Verify a release

Download artifacts from [GitHub Releases](https://github.com/Misty4119/upaw/releases), then compare their SHA-256 digests with the matching `SHA256SUMS` file. The Complete ZIP includes a file inventory and integrity checks; these establish package identity, not author identity or behavioral correctness.

## License and attribution

UPAW is licensed under [Apache License 2.0](LICENSE). The project owner confirmed authorship and Apache-2.0 licensing of the UPAW, Evidence-Led Orchestration (ELO), and Self-Improving Orchestration source materials. Research claims are paraphrased and cited in [the literature registry](research/literature_registry.json). The original input archives contained no separate license files; the owner confirmation and its limits are recorded in [source provenance](research/input_provenance.json). No third-party source code or paper text is vendored.

## Current limits

UPAW does not promise background work between sessions, automatic host activation, model quality, authenticated external effects, or cross-provider benchmark results. Optional local command workers require an exact job ID and explicit opt-in, then run with the current process's operating-system permissions; this is not a sandbox. Use a real host sandbox when isolation is required. See the [security and authority model](docs/05-security-authority.md).
