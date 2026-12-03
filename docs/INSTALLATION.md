# Installation

UPAW has a portable Agent Skill and an optional Python runtime. Install only
the layer you need.

## Install the primary skill with `npx skills`

The [Skills CLI](https://github.com/vercel-labs/skills) installs the self-
contained primary UPAW skill into supported agents. It requires Node.js 22.20
or later as documented by the CLI on 2026-12-04.

```sh
npx skills add https://github.com/Misty4119/upaw/tree/v4.2.1/skills/universal-persistent-agent-workflow -a codex
```

For Claude Code:

```sh
npx skills add https://github.com/Misty4119/upaw/tree/v4.2.1/skills/universal-persistent-agent-workflow -a claude-code
```

The URL pins the release tag and selects only the self-contained skill
directory. This avoids treating the repository's root `SKILL.md` as the
installable source package.

The 26 focused component skills can also be installed individually, for
example:

```sh
npx skills add https://github.com/Misty4119/upaw/tree/v4.2.1/skills/upaw-engineering -a codex
```

The primary UPAW skill is the recommended entry when you want the complete
workflow. Component skills focus on one area and include their own referenced
guides and assets.

Run the command from the project where the skill should be installed. To inspect
the CLI's current options, run `npx skills add --help`. The CLI collects
anonymous usage data by default; set `DISABLE_TELEMETRY=1` or `DO_NOT_TRACK=1`
to disable it, as documented by the Skills CLI.

## Install manually

Copy `skills/universal-persistent-agent-workflow/` from the repository into
the appropriate project directory:

| Host | Project skill directory |
| --- | --- |
| Codex | `.agents/skills/universal-persistent-agent-workflow/` |
| Claude Code | `.claude/skills/universal-persistent-agent-workflow/` |

Keep the entire directory together. It contains `SKILL.md`, its on-demand
references and assets, the Apache-2.0 license, and the project attribution
notice. Host discovery behavior can vary; follow the current host's
documentation.

## Install the Python runtime from Git

Python 3.11 or later is required. No third-party runtime dependencies are
declared. With [uv](https://docs.astral.sh/uv/):

```sh
uvx --from "git+https://github.com/Misty4119/upaw.git@v4.2.1" upaw --help
```

Or install a persistent tool:

```sh
uv tool install --from "git+https://github.com/Misty4119/upaw.git@v4.2.1" upaw
upaw --help
```

For a local editable checkout:

```sh
python -m pip install -e .
upaw --help
```

The runtime uses the Python standard library and SQLite. Local command workers
are opt-in and run with the operating-system permissions of the current
process; UPAW is not a sandbox.

## Download a release artifact

- **Single-Skill ZIP:** one portable `SKILL.md`, references, assets, Traditional
  Chinese companion document, license, and attribution notice. It does not
  include Python runtime code.
- **Complete ZIP:** full source, local runtime, tests, documentation, and the
  nested single-skill distribution.
- **Python wheel and source archive:** installable runtime artifacts; no PyPI
  publication is implied.

Download assets from the [GitHub Releases page](https://github.com/Misty4119/upaw/releases).
Verify a downloaded artifact against `SHA256SUMS` from the same release.

## Plugin format

The root `plugin.json` and `skills/` layout follow Agent Plugins 1.0.0. The
`.codex-plugin/plugin.json` file follows OpenAI's plugin manifest layout and
points to the same skill tree. For an Agents API self-hosted sandbox, make the
UPAW plugin root available and register its path in
`environment.capability_directories`, as described in the
[OpenAI plugin guide](https://developers.openai.com/api/docs/guides/agents-api/tools/plugins).

These manifests are package-format integrations; they do not mean UPAW has
been submitted to or listed in a plugin marketplace. No OpenAI-hosted skill was
uploaded. See [Research and compatibility](RESEARCH_AND_COMPATIBILITY.md).
