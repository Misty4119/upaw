# Installation

UPAW has a portable Agent Skill and an optional Python runtime. Install only
the layer you need. Choose one UPAW delivery route per host: the Skills CLI
installs the standalone primary workflow; the native plugin installs the full
27-skill tree.

## Install the primary skill with `npx skills`

The [Skills CLI](https://github.com/vercel-labs/skills) installs the self-
contained primary UPAW skill into supported agents. It requires Node.js 22.20
or later as documented by the CLI on 2026-12-04.

```sh
npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow -a codex
```

For Claude Code:

```sh
npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow -a claude-code
```

The URL pins the release tag and selects only the self-contained skill
directory. This avoids treating the repository's root `SKILL.md` as the
installable source package.

To install into both Codex and Claude Code for the current project, pass both
agent names:

```sh
npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow -a codex -a claude-code
```

Add `--global` to make the skill available across your projects instead of
installing it under the current project:

```sh
npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow --global -a codex -a claude-code
```

The Skills CLI currently maps Codex's global skill directory to
`~/.agents/skills/` and Claude Code's to `~/.claude/skills/`. Let the CLI
manage those host-specific paths rather than copying the files by hand. Use
`npx skills update --global` to update global installs. See the CLI's current
[supported-agent path table](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)
and [command reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)
for options and any changes to host mappings.

The 26 focused component skills can also be installed individually, for
example:

```sh
npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/upaw-engineering -a codex
```

The primary UPAW skill is the recommended entry when you want the complete
workflow. Component skills focus on one area and include their own referenced
guides and assets.

Run the command from the project where the skill should be installed. To inspect
the CLI's current options, run `npx skills add --help`. The Skills CLI is a
third-party installer, not a UPAW service. Its current documentation says that
anonymous installation telemetry can include the skill name, skill files, and
a timestamp; it says no personal or device information is collected. To opt out,
set `DISABLE_TELEMETRY=1` (or the CLI's documented `DO_NOT_TRACK=1`) in the
installer environment. See the CLI's [telemetry details](https://www.skills.sh/docs/cli)
and [environment settings](https://github.com/vercel-labs/skills/blob/main/docs/troubleshooting.md).

## Install the complete plugin

UPAW includes GitHub-hosted repository marketplaces for Claude Code and Codex.
These are self-managed catalogs; they are separate from Anthropic's and OpenAI's
official public plugin directories. The plugin loads the 27 skills under
`skills/` from the same versioned source tree.

### Claude Code

Claude Code 2.1.292 or later supports a single shell command. Pin the marketplace source to the release you want:

```sh
claude plugin install upaw --marketplace Misty4119/upaw#v4.2.3
```

For earlier Claude Code releases that support plugins, add the marketplace and
install the plugin separately:

```sh
claude plugin marketplace add Misty4119/upaw
claude plugin install upaw@upaw
```

Repository-marketplace auto-updates are off by default. To update the plugin
after a new release, run:

```sh
claude plugin update upaw@upaw
```

### Codex CLI

Add the release-pinned repository marketplace and install the plugin:

```sh
codex plugin marketplace add Misty4119/upaw@v4.2.3
codex plugin add upaw@upaw
```

The marketplace entry points at the current versioned release tag. Codex CLI
marketplace commands can also be inspected with
`codex plugin marketplace --help`; plugin enablement and cache behavior depend on the installed Codex
client. The ChatGPT desktop app can also discover repository marketplaces from
`.agents/plugins/marketplace.json` in a trusted project.

### Gemini CLI

Install the primary workflow skill with Gemini CLI's native skill manager:

```sh
gemini skills install https://github.com/Misty4119/upaw --path skills/universal-persistent-agent-workflow --scope user
```

This fetches the skill from the repository's default branch. To install a
specific release with all 27 skills, use the extension route:

```sh
gemini extensions install https://github.com/Misty4119/upaw --ref v4.2.3
```

The skill install asks you to confirm the source. In an already-open Gemini
CLI session, run `/skills reload` to refresh skill discovery. The skill command
uses the default branch; the extension command pins the release tag.

The extension bundles Agent Skills from the repository's `skills/` directory.
It does not register MCP servers, hooks, shell commands, or background tasks.
Gemini CLI asks for consent when installing an extension. To check the
installed extension, run `gemini extensions list`.

The Gemini CLI Extension Gallery discovers eligible public GitHub repositories
from their root `gemini-extension.json`, the `gemini-cli-extension` repository
topic, and a tag. Indexing is automatic and can take 24–48 hours or longer, so
the gallery listing is not claimed until it appears there.

Run `gemini extensions list` and `gemini skills list --all` to confirm
discovery. To update the extension, run `gemini extensions update upaw`.

On Windows, Gemini CLI 0.49.0 with Node.js 24.19.0 installed the extension but
then exited with a libuv assertion. The same isolated install completed with
Node.js 24.23.0. Node.js 24.20.0 includes the upstream Windows assertion fix;
if you see `UV_HANDLE_CLOSING` after a success message, update Node.js and
check `gemini extensions list` before retrying. See the
[Node.js 24.20.0 release notes](https://nodejs.org/en/blog/release/v24.20.0).

### GitHub Copilot CLI

GitHub CLI 2.90.0 or later's preview `gh skill` feature can install the
primary skill into the GitHub Copilot user profile:

```sh
gh skill install Misty4119/upaw universal-persistent-agent-workflow@v4.2.3 --agent github-copilot --scope user
```

The command pins the version and installs only the primary workflow skill.
GitHub currently documents `gh skill` as a preview feature; its commands and
flags may change. UPAW has verified direct installation from the repository,
but does not claim that GitHub's public skill search already indexes UPAW.

### VS Code Agent Plugins

VS Code can install the full plugin from UPAW's GitHub-hosted marketplace. The
web link opens VS Code and asks before adding the marketplace and installing
the plugin:

[Install UPAW in VS Code](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Finstall%3Fsource%3DMisty4119%252Fupaw%2523v4.2.3%26plugin%3Dupaw)

This route requires Copilot Agent Host support and the `chat.plugins.enabled`
setting. Availability may depend on VS Code preview features and organization
policy. Review the marketplace and confirm the install in VS Code.

Use one delivery route per host. Installing the standalone primary skill and
the full plugin together loads the primary UPAW workflow twice.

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
uvx --from "git+https://github.com/Misty4119/upaw.git@v4.2.3" upaw --help
```

This runs the help command in uv's temporary tool environment; it does not
install a persistent `upaw` executable. To install a persistent tool, run:

```sh
uv tool install --from "git+https://github.com/Misty4119/upaw.git@v4.2.3" universal-persistent-agent-workflow
upaw --help
```

For a local editable checkout:

```sh
python -m pip install -e .
upaw --help
```

The runtime uses the Python standard library and SQLite. A local command worker
must select one exact job ID and explicitly opt in; commands still run with the
current process's operating-system permissions, so UPAW is not a sandbox. The
built-in worker discards stdout and stderr. See the [runtime CLI guide](27-v42-cli.md)
for the inspect-before-run sequence and verification limits.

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

The [OpenAI Agent Plugin ZIP](https://github.com/Misty4119/upaw/releases/download/v4.2.3/UPAW-v4.2.3-OpenAI-Plugin.zip)
is a root-layout skills-only package with 27 skills, listing metadata, icons,
license, privacy notice, and terms. It has no Python runtime or MCP server.
Uploading it in the OpenAI developer portal creates a submission draft; it does
not publish or list the plugin. OpenAI review and the publisher's own policy
attestations are separate steps.

## Plugin format

The root `plugin.json` and `skills/` layout follow Agent Plugins 1.0.0. The
`.codex-plugin/plugin.json` file follows OpenAI's plugin manifest layout and
points to the same skill tree. `.agents/plugins/marketplace.json` and
`.claude-plugin/marketplace.json` provide repository-hosted marketplace
catalogs. These self-managed catalogs do not imply acceptance into the vendors'
official public directories. For an Agents API self-hosted sandbox, make the
UPAW plugin root available and register its path in
`environment.capability_directories`, as described in the
[OpenAI plugin guide](https://developers.openai.com/api/docs/guides/agents-api/tools/plugins).

No OpenAI-hosted skill has been uploaded, and no official Anthropic/OpenAI
directory listing is claimed. See [Research and compatibility](RESEARCH_AND_COMPATIBILITY.md).
