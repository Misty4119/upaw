# Agent workflow and distribution ecosystem review

**Reviewed:** 2026-12-04. This is a design record, not a claim that every client
has been behaviorally tested with UPAW.

## Primary sources reviewed

- [Agent Skills format specification](https://agentskills.io/specification)
- [OpenAI Skills guide](https://developers.openai.com/api/docs/guides/tools-skills)
- [OpenAI plugin skills](https://developers.openai.com/plugins/concepts/skills)
- [OpenAI plugin packaging for Agents API](https://developers.openai.com/api/docs/guides/agents-api/tools/plugins)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Claude Code plugins](https://code.claude.com/docs/en/plugins)
- [Agent Plugins 1.0.0](https://agent-plugins.org/specification)
- [Skills CLI, source and installation options](https://github.com/vercel-labs/skills)
- [Model Context Protocol architecture](https://modelcontextprotocol.io/docs/learn/architecture)
- [GitHub secure use of Actions](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub immutable releases](https://docs.github.com/en/code-security/concepts/supply-chain-security/immutable-releases)
- [GitHub private vulnerability reporting](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/configure-vulnerability-reporting/configure-for-a-repository)
- [setuptools PEP 639 configuration](https://setuptools.pypa.io/en/latest/userguide/pyproject_config.html)
- [uv tool installation](https://docs.astral.sh/uv/guides/tools/)

## Findings

### Skills are portable directories, but hosts still own execution

The Agent Skills standard requires a directory with a `SKILL.md` frontmatter
entry and supports references, scripts, and assets. Names must match their
folder; `name` and `description` have small bounded metadata fields. OpenAI
documents Skills as reusable instructions plus supporting files. Skills API
uploads are versioned service objects and require authenticated API calls;
they are separate from copying a public skill directory into an agent project.

Claude Code documents project and personal skill paths, supporting resources,
and plugin packaging with a marketplace mechanism. A Vercel Skills CLI command
can install a named directory from GitHub into supported agent paths and has a
lockfile for pinning source commits. CLI agent detection does not prove that the
skill behaves as intended inside every model or host.

### Plugin manifests are not a marketplace listing

There are two relevant formats:

- The vendor-neutral Agent Plugins 1.0.0 format uses a root `plugin.json` and a
  fixed `skills/` directory. It defines discovery and metadata, not guaranteed
  client behavior or registry availability.
- OpenAI's plugin packaging guide uses `.codex-plugin/plugin.json` with a
  `skills` path. OpenAI-hosted skill uploads use a separate Skills API.

UPAW includes both manifests pointing to one skill tree. It does not need an
MCP server for its current instructions or local CLI, and no remote MCP service
is embedded. Adding a server would create authentication, side-effect, hosting,
and ongoing monitoring obligations without a current live-data use case.

### Distribution should follow UPAW's product layers

The primary skill is the lowest-friction product entry and contains its
references, assets, license, and attribution notice. Component skills that are exposed to installers
also need their own referenced materials; the release builder vendors these
from canonical project references so individual installs remain intact. The Python runtime is optional, uses the
standard library, and can be run from a release tag using `uvx`. The Complete
archive remains the development and offline distribution format. GitHub
Releases provide checksums and Python build artifacts without adding a PyPI
publisher account or upload credential.

The public manifest is a reviewed file allowlist in addition to `.gitignore`.
That is intentional: ignored local files are excluded by default, and a newly
added file must be explicitly admitted by refreshing and reviewing the manifest.
This protects the Complete archive from incidental local reports or notes.

### Release and governance practices adopted

- Pin GitHub Actions to full commit SHAs and grant read-only workflow
  permissions by default.
- Build a draft release from a pushed tag, attach the artifacts and checksum
  file, then review and publish. GitHub's immutable-release flow supports
  completing asset upload before publication.
- Enable private vulnerability reporting, Issues, Discussions, dependency
  update proposals, and a branch ruleset that requires successful CI while
  preventing force-push and deletion of `main`.
- Preserve a clear vulnerability path and sanitize issue templates; keep
  private task records and local agent configuration outside the repository.
- Keep fixture-based software verification separate from model activation
  tests, provider benchmarks, marketplace publication, and legal review.

## Decisions for UPAW

| Ecosystem practice | UPAW decision |
| --- | --- |
| Progressive disclosure in Agent Skills | Adopt; the compact root skill points to separate references and domain components. |
| Skill CLI one-command Git install | Adopt as the recommended primary-skill route; pin exact skill name and document the CLI's Node requirement/telemetry behavior. |
| Claude Code plugin marketplace | Keep as a future option; repository layout is documented, but do not claim listing or submit without a need. |
| Generic Agent Plugins manifest | Include; it is a second package format with no server dependency. |
| OpenAI plugin manifest | Include `.codex-plugin/plugin.json`; do not upload a hosted skill because no API publication is required for the public repository release. |
| MCP server | Defer; no live remote data or actions are part of this workflow framework. |
| PyPI publication | Defer; tag-based `uvx` installation and GitHub assets meet current needs without registry credentials. |
| Immutable release | Use draft-then-publish; enable immutable release behavior if available for the repository account. |
| Cross-host claims | Limit to format and installation paths; report actual host workflow behavior only after testing it. |

## License and attribution boundary

The owner confirmed on 2026-12-04 that the UPAW, ELO, and Self-Improving
Orchestration source materials were authored by them and authorized Apache-2.0
licensing for this release. The source ZIPs had no license files. This statement
is stored in `research/input_provenance.json` and is an owner assertion, not an
independent legal conclusion. Research notes use citations and paraphrases; no
third-party source code or paper text is included.

The Agent Skills format supports optional license metadata but does not prescribe
a project license. Comparable tooling uses different licenses: Vercel's Skills
CLI uses MIT, while the OpenAI bundled skill-installer includes an Apache-2.0
license file ([Vercel Skills CLI license](https://github.com/vercel-labs/skills/blob/main/LICENSE),
[OpenAI skill-installer license](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/LICENSE.txt)).
UPAW keeps the owner-authorized Apache-2.0 terms for the owner's authored
materials, with `LICENSE` and `NOTICE` propagated to every distribution. This
decision is based on the owner's confirmation; it does not relicense
third-party prose, code, or papers, which are not vendored.
