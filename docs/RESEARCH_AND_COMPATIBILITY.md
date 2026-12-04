# Research and compatibility

**Research checked:** 2026-12-04. Standards and host support can change; use the
linked official documentation for current behavior.

## Standards and ecosystem choices

- **Agent Skills:** UPAW uses the open `SKILL.md` directory format, including
  frontmatter, a folder name matching `name`, and bundled references/assets.
  The spec recommends keeping the entry under 500 lines and loading supporting
  files progressively. See the [Agent Skills specification](https://agentskills.io/specification).
- **Skills CLI:** `npx skills add` is a practical GitHub-based distribution
  path for supported agents such as Codex and Claude Code. It supports both
  project and global scope; UPAW documents the CLI's own Node.js requirement,
  host mappings and telemetry controls. See the
  [Skills CLI repository](https://github.com/vercel-labs/skills), its
  [agent paths](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)
  and the dated
  [distribution ecosystem review](../research/distribution_ecosystem_review_2026-12-04.md).
- **Skills.sh:** UPAW has a live community directory page and the root
  `skills.sh.json` groups its 27 installable entries by workflow area. The
  grouping only affects the directory page after the CLI reports an install
  with telemetry enabled; it does not change installation behavior. The
  listing is confirmed, but the custom grouping was not yet visible when last
  checked. See the [customization guide](https://www.skills.sh/docs/customize).
- **Agent Plugins:** UPAW includes a v1.0.0 `plugin.json` and fixed `skills/`
  location, plus repository-hosted Claude Code and Codex marketplace catalogs.
  VS Code can install the plugin through a consent-gated repository marketplace
  deep link when Copilot Agent Host support is available. This is a client-side
  route, not a curated listing. See the
  [Agent Plugins specification](https://agent-plugins.org/specification) and
  [VS Code plugin installation](https://code.visualstudio.com/docs/agent-customization/agent-plugins#_share-and-install-plugins-with-deep-links).
- **Claude Code:** the GitHub-hosted marketplace points at the repository root;
  Claude Code discovers the existing `skills/` tree by default. The plugin
  manifest also carries Anthropic directory metadata and policy links, but an
  official directory listing requires a paid claude.ai account and a separate
  portal submission. Marketplace auto-updates are off by default. See
  [publishing a plugin](https://code.claude.com/docs/en/plugins/publish) and the
  [manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference).
- **OpenAI plugin packaging:** the portable root `plugin.json` carries current
  listing metadata and references to the existing `skills/` tree and icons; the
  release builds a root-layout skills-only ZIP for the developer portal. The
  `.agents/plugins/marketplace.json` file separately supports Codex CLI and the
  ChatGPT desktop app as a repository marketplace. Uploading a ZIP creates a
  draft and does not publish a directory listing. The optional hosted Skills
  API is a separate versioned upload service and is not used here. OpenAI
  developer identity verification is currently in review; UPAW has not been
  submitted for plugin review. See the
  [official plugin guide](https://developers.openai.com/plugins/build/plugins),
  [directory submission guide](https://developers.openai.com/plugins/deploy/submission),
  and [Skills API guide](https://developers.openai.com/api/docs/guides/tools-skills).
- **MCP:** UPAW does not ship an MCP server. MCP standardizes context and tool
  exchange, while UPAW describes workflow decisions and evidence. A bundled
  server would add maintenance and authority surfaces without improving the
  current portable workflow. See the
  [MCP architecture](https://modelcontextprotocol.io/docs/learn/architecture).
- **Codex and Claude Code:** UPAW distributes Agent Skills files for host
  discovery. The Python runtime is separate. Installation instructions link to
  each host's native documentation and do not claim that a file install proves
  runtime behavior on every host.

## Additional verified host paths

- **Gemini CLI:** a root `gemini-extension.json` exposes the existing 27-skill
  tree as an extension. The public gallery discovers tagged repositories from
  the `gemini-cli-extension` topic and root manifest; indexing is automatic,
  not an accepted vendor review. Gemini CLI 0.49.0 on Windows installed and
  discovered the extension with Node.js 24.23.0; Node.js 24.19.0 installed the
  files but exited with a libuv assertion. Node.js 24.20.0 includes the
  upstream Windows assertion fix. The built-in `gemini skills install` path
  also completed in an isolated profile. See the [extension reference](https://github.com/google-gemini/gemini-cli/blob/main/docs/extensions/reference.md),
  [gallery release requirements](https://github.com/google-gemini/gemini-cli/blob/main/docs/extensions/releasing.md),
  and [Agent Skills support](https://geminicli.com/docs/cli/skills/).
- **GitHub Copilot CLI:** `gh skill install` can fetch UPAW's primary skill
  from an immutable release tag into a user-selected host scope. GitHub marks
  this CLI feature as preview; successful direct installation does not mean
  GitHub's public skill search has indexed UPAW. See the
  [GitHub CLI skill manual](https://cli.github.com/manual/gh_skill) and
  [Copilot skill guide](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills).

## Design decisions

| Decision | Reason |
| --- | --- |
| Keep one UPAW entry and workflow model | ELO and Self-Improving Orchestration inform the design but remain integrated into one product, not parallel controllers. |
| Keep the portable skill usable without Python | The core value is workflow guidance; local persistence and deterministic utilities are optional. |
| Publish via GitHub releases, `npx skills`, `gh skill`, Gemini extensions, and repository marketplaces | Use maintained host installers and inspectable versioned sources without creating a redundant npm wrapper. |
| Provide Python wheel/sdist as release assets, not PyPI | The CLI remains installable from a version tag; publishing to PyPI adds account and supply-chain operations with no current need. |
| Keep marketplace catalogs in the repository; do not add an MCP server | UPAW has no live remote service. Repository marketplaces provide native installs; no official vendor-directory listing is claimed. |
| Require an explicit manifest refresh for new files | Prevents local reports or notes from silently entering a release when a package is rebuilt. |
| Use a small static GitHub Pages site and CodeQL default setup | A clear product entry point and low-maintenance Python/Actions scanning add value without a site generator or custom CodeQL workflow. Neither guarantees search traffic or validates skill behavior. |

## Verified compatibility scope

The repository tests target Python 3.11+ and the package uses Python's standard
library at runtime. CI exercises Windows, macOS, and Linux on supported Python
versions. Install smoke tests cover the Skills CLI, GitHub Copilot CLI, and
Gemini CLI skill/extension discovery. The VS Code marketplace link is checked
against the documented URL format but has not been opened in a local VS Code
client. These checks establish packaging and file discovery, not cross-model
or task-quality results. Runtime activation, model quality, and external tool
effects remain host-dependent.

UPAW's evaluation fixtures are deterministic software checks and proposals.
They are not cross-model benchmarks and do not establish automatic skill
activation quality. Refer to the release notes and evaluation docs for exact
counts and limits.

## Attribution and source provenance

The project owner has confirmed authorship of UPAW, ELO, and Self-Improving
Orchestration and authorized Apache-2.0 licensing for this release. Research
facts are paraphrased with citations in
[`research/literature_registry.json`](../research/literature_registry.json).
The source archives had no original license files, and their exact bytes are
not bundled as third-party material. This provenance record is an owner
statement, not an independent legal opinion.
