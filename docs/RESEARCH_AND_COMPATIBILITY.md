# Research and compatibility

**Research checked:** 2026-12-04. Standards and host support can change; use the
linked official documentation for current behavior.

## Standards and ecosystem choices

- **Agent Skills:** UPAW uses the open `SKILL.md` directory format, including
  frontmatter, a folder name matching `name`, and bundled references/assets.
  The spec recommends keeping the entry under 500 lines and loading supporting
  files progressively. See the [Agent Skills specification](https://agentskills.io/specification).
- **Skills CLI:** `npx skills add` is a practical GitHub-based distribution
  path for supported agents such as Codex and Claude Code. UPAW documents the
  CLI's own Node.js requirement and telemetry controls. See the
  [Skills CLI repository](https://github.com/vercel-labs/skills).
- **Agent Plugins:** UPAW includes a v1.0.0 `plugin.json` and fixed `skills/`
  location. This is a package-format integration; there is no claim of
  marketplace listing or host-specific plugin validation. See the
  [Agent Plugins specification](https://agent-plugins.org/specification) and
  [compatible clients](https://agent-plugins.org/compatible-clients).
- **OpenAI plugin packaging:** `.codex-plugin/plugin.json` points to UPAW's
  existing skill tree using the current OpenAI plugin manifest shape. The
  optional hosted Skills API is a separate versioned upload service and was not
  used for this release. See the [official plugin guide](https://developers.openai.com/api/docs/guides/agents-api/tools/plugins)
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

## Design decisions

| Decision | Reason |
| --- | --- |
| Keep one UPAW entry and workflow model | ELO and Self-Improving Orchestration inform the design but remain integrated into one product, not parallel controllers. |
| Keep the portable skill usable without Python | The core value is workflow guidance; local persistence and deterministic utilities are optional. |
| Publish via GitHub releases and `npx skills` | Git tags, inspectable source and bundled assets work without maintaining a separate package registry. |
| Provide Python wheel/sdist as release assets, not PyPI | The CLI remains installable from a version tag; publishing to PyPI adds account and supply-chain operations with no current need. |
| Do not add an MCP server or marketplace submission | No live remote service is required; no unverified directory listing is claimed. |
| Require an explicit manifest refresh for new files | Prevents local reports or notes from silently entering a release when a package is rebuilt. |

## Verified compatibility scope

The repository tests target Python 3.11+ and the package uses Python's standard
library at runtime. CI exercises Windows, macOS, and Linux on supported Python
versions. The `npx skills` CLI supports a wider set of hosts; that does not mean
UPAW has been behaviorally evaluated in every host or model. Runtime activation,
model quality, and external tool effects remain host-dependent.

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
