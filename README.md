# Universal Persistent Agent Workflow (UPAW)

**One coherent workflow for AI agents: plan proportionately, act within host authority, verify outcomes, and continue safely.**

[Product site](https://misty4119.github.io/upaw/) · [繁體中文](README.zh-TW.md) · [Documentation](docs/README.md) · [Releases](https://github.com/Misty4119/upaw/releases)

[![CI](https://github.com/Misty4119/upaw/actions/workflows/ci.yml/badge.svg)](https://github.com/Misty4119/upaw/actions/workflows/ci.yml)
[![Skills.sh](https://skills.sh/b/Misty4119/upaw)](https://skills.sh/Misty4119/upaw)
[![Latest release](https://img.shields.io/github/v/release/Misty4119/upaw)](https://github.com/Misty4119/upaw/releases)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

<p>
  <a href="docs/INSTALLATION.md"><img alt="Get started" src="https://img.shields.io/badge/Get_started-Install_UPAW-5147E8?style=for-the-badge"></a>
  <a href="https://misty4119.github.io/upaw/#overview"><img alt="Watch the 15-second workflow overview" src="https://img.shields.io/badge/Watch-15s_workflow_overview-00A98D?style=for-the-badge"></a>
</p>

UPAW is an independent workflow framework, not a loose collection of unrelated skills. A portable main skill, focused components, optional Python utilities, and local records work together while the agent host retains control of tools and permissions.

## Install the main skill

With Node.js 22.20 or later, install UPAW into the current project:

```sh
npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow -a codex
```

For Claude Code, change `-a codex` to `-a claude-code`. This installs the self-contained portable skill; it does not install the optional Python runtime.

[Choose another host or install the full plugin →](docs/INSTALLATION.md)

## The workflow

UPAW keeps routine work direct. As risk or uncertainty grows, it adds structure around the outcome, effort, authorized action, evidence, and next step.

![UPAW workflow: define the outcome, match effort to risk, act within host authority, check evidence, and leave a next step.](site/assets/upaw-workflow-diagram.png)

The host supplies models, tools, identity, authorization, and isolation. UPAW supplies workflow guidance and optional local utilities. A recommendation does not execute an action; a saved checkpoint is not permission or a sandbox.

After installing, try a concrete outcome such as: “Review this API change for correctness and security.” Then check the host agent’s plan, authorized actions, and evidence against your own requirements.

## What you get

- One portable workflow for orientation, effort selection, action, verification, and continuation.
- Five effort levels, fourteen task patterns, nine domain profiles, and 26 composable component skills alongside the primary skill.
- Evidence, recovery, collaboration, tool-boundary, and governed-improvement practices.
- An optional Python 3.11+ CLI and local SQLite records, with no third-party runtime dependencies.

The workflow router is advisory: it does not authorize an action or invoke tools. UPAW does not promise background work between sessions, model quality, or authenticated external effects.

## Install routes and downloads

UPAW supports the community Skills CLI, repository-hosted Claude Code and Codex plugins, Gemini CLI skills and extensions, GitHub Copilot CLI skills, and a VS Code marketplace link. Availability and preview status depend on the host. The full guide lists tested commands, version pins, update steps, and manual installs.

| Need | Where to start |
| --- | --- |
| Install the portable skill | [Skills CLI instructions](docs/INSTALLATION.md#skills-cli) |
| Install a native plugin or skill | [Host-specific routes](docs/INSTALLATION.md) |
| Use the optional local Python CLI | [Runtime installation](docs/INSTALLATION.md#python-runtime) |
| Download a ZIP, wheel, or source archive | [Latest GitHub Release](https://github.com/Misty4119/upaw/releases/latest) |
| Inspect, develop, or validate UPAW | [Development guide](docs/DEVELOPMENT.md) |

UPAW is not published to PyPI. Directory listings and review status are stated in the installation guide; a direct install link does not imply a curated vendor listing.

## Privacy and security boundaries

UPAW has no hosted service and does not collect or transmit workflow records. Optional runtime records are local files. The host agent controls access to tools and external services. See the [security policy](SECURITY.md) and [privacy notice](PRIVACY.md).

## Verify a release

Download release files from [GitHub Releases](https://github.com/Misty4119/upaw/releases) and compare SHA-256 digests with the matching `SHA256SUMS` file. The Complete ZIP also includes a file inventory and integrity checks; these establish package identity, not author identity or behavioral correctness.

## License and attribution

UPAW is licensed under [Apache License 2.0](LICENSE). The project owner confirmed authorship and Apache-2.0 licensing of the UPAW, Evidence-Led Orchestration (ELO), and Self-Improving Orchestration source materials. Research claims are paraphrased and cited in [the literature registry](research/literature_registry.json). The original input archives contained no separate license files; the owner confirmation and its limits are recorded in [source provenance](research/input_provenance.json). No third-party source code or paper text is vendored.
