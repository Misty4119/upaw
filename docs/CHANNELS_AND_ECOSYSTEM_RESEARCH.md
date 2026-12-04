# Additional distribution and ecosystem opportunities

**Checked:** 2026-12-04 after v4.2.3 and before v4.2.4. This is a dated
snapshot; marketplace policies, supported client versions, and review queues
can change.

## Existing baseline

UPAW has a public GitHub repository and the published v4.2.3 release, a live
GitHub Pages site, a public Skills.sh repository page, a `npx skills` install
path, and repository-hosted Claude Code and Codex/ChatGPT desktop plugin
catalogs. The Skills.sh page currently identifies the primary workflow skill;
it does not establish that all 27 skills are separately listed or ranked.
OpenAI identity verification is still in review, and UPAW has not been
submitted to its official plugin directory. A reachable page, an installable
repository, an automatically indexed gallery entry, and a reviewed vendor
listing are different distribution states.

## Highest-value additional channels

| Channel | What it offers | UPAW fit and requirements | Recommendation |
| --- | --- | --- | --- |
| **Gemini CLI Extension Gallery** | A vendor-maintained public gallery and native `gemini extensions install` flow. | UPAW has the root manifest, the `gemini-cli-extension` topic, and the published v4.2.3 tag. The official gallery auto-indexes public tagged repositories with the root manifest and topic; there is no application form. Its crawler runs daily and relies on GitHub Code Search, which can lag 24–48 hours or longer. At this check, the official code-search API query for `repo:Misty4119/upaw filename:gemini-extension.json` returned 0, so the gallery listing is **pending**, not live. The exact release install succeeded with Gemini CLI 0.49.0 on Windows and listed all 27 skills. | **Eligible and waiting for indexing.** If still absent after 24–48 hours, use the official GitHub search URL to trigger/check manifest indexing, then wait for the next crawler cycle. Do not call it listed until it appears in the Gallery. Local smoke tests passed with Node.js 24.23.0; Node 24.19.0 has an upstream Windows libuv assertion at exit. [Gallery/release rules](https://github.com/google-gemini/gemini-cli/blob/main/docs/extensions/releasing.md) · [Extension format](https://github.com/google-gemini/gemini-cli/blob/main/docs/extensions/reference.md) · [Agent Skills](https://geminicli.com/docs/cli/skills/) |
| **GitHub Copilot CLI skill commands** | GitHub-native search, preview, installation, update, and repository publishing commands. | `gh skill` is public preview and requires GitHub CLI 2.90.0+. A user can install directly from a repository with `gh skill install Misty4119/upaw universal-persistent-agent-workflow@v4.2.3 --agent github-copilot --scope user`. The version-pinned install was smoke-tested in an isolated directory using `--dir`; it fetched tag v4.2.3. Search is index-dependent; do not claim that UPAW is already indexed in public search. `gh skill publish` creates a GitHub Release; it is not a separate skills directory and would overlap UPAW's release workflow. | **Direct install verified; public search/listing not claimed.** Keep the preview label and version pin visible. Do not run the publisher command as a second release mechanism; it duplicates UPAW's existing release workflow. [GitHub instructions](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) · [`gh skill` manual](https://cli.github.com/manual/gh_skill) · [`gh skill publish`](https://cli.github.com/manual/gh_skill_publish) |
| **VS Code / Copilot Customization Marketplace** | Native browse and install for individual skills and agent plugins; plugin install deep links are supported. | The unified Customization Marketplace is in preview and its experimental GitHub Feed can search for skills. VS Code also supports Agent Plugins 1.0 packages with a root `plugin.json` and `skills/` tree; UPAW has both. A repository marketplace can be added by users, and a deep link can ask them to confirm adding it and installing `upaw`. Enterprise policy and harness choice can disable or hide these surfaces. | **Link added from the documented format; local install not tested because the `code` CLI is unavailable.** Present it as a preview client path, not a curated listing. Agent plugins are distinct from Visual Studio extensions, so a VS Code extension wrapper is unnecessary. [Marketplace and skills](https://code.visualstudio.com/docs/agent-customization/overview) · [Agent Skills reference](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference) · [Agent Plugin manifest and deep links](https://code.visualstudio.com/docs/agents/reference/agent-plugin-reference) |
| **GitHub's Awesome Copilot external-plugin catalog** | A curated catalog surfaced in Copilot CLI and VS Code. | Current contribution docs allow public GitHub-hosted external plugins through an issue form. The form requests a tag/ref and immutable commit SHA, license, author and listing metadata, and factual policy confirmations. Intake runs manifest/skill validation and a Copilot CLI install smoke test, then a maintainer reviews it. Apache-2.0 is an accepted SPDX expression. Updates need a new pinned ref/SHA and another review cycle. | **Not submitted.** Its contribution terms say contributions are licensed under MIT; the user ruled out accepting additional legal agreements. Keep this channel closed unless that permission changes. [Contribution and external-plugin workflow](https://github.com/github/awesome-copilot/blob/main/CONTRIBUTING.md) · [Plugin catalog](https://github.com/github/awesome-copilot/blob/main/docs/README.plugins.md) |
| **Anthropic's official plugin directory** | One listing can reach claude.ai, Cowork, and Claude Code through account sync. | Submission is through Anthropic's developer portal and requires a paid claude.ai plan (Pro, Max, Ultra, or an authorized Team/Enterprise owner). UPAW already has a Claude plugin manifest, marketplace metadata, privacy/terms URLs, and public source. Portal validation and human review remain. | **Pursue if the owner has an eligible Claude plan.** This is separate from the existing Claude Code repository marketplace and OpenAI's review. [Publish and distribute](https://code.claude.com/docs/en/plugins/publish) |

### Verified GitHub CLI behavior

The installed GitHub CLI reports v2.98.0. The read-only commands run against
this checkout produced these results:

- `gh skill preview Misty4119/upaw upaw-evidence` fetched and rendered the
  skill and its reference file.
- `gh skill search upaw-pattern-build` returned an empty result. GitHub's
  documented search uses public code search and is in preview; this is not
  evidence that direct repository installation is broken.
- `gh skill install Misty4119/upaw universal-persistent-agent-workflow@v4.2.3
  --dir <temporary-directory>` resolved the tag and installed the primary skill
  in an isolated directory. No project or user profile was changed.
- `gh skill publish --dry-run` failed on the repository-root skill because
  its directory is `.` while its declared name is
  `universal-persistent-agent-workflow`.
- `gh skill publish skills --dry-run` passed. The command validates and
  creates a GitHub Release when run without `--dry-run`; it should not be used
  to bypass or duplicate UPAW's existing release workflow.

These checks make GitHub CLI a real additional **installation** route today.
They do not establish an independent curated marketplace listing or a live
search result for UPAW.

### Live distribution checks after v4.2.3

- The public release is [v4.2.3](https://github.com/Misty4119/upaw/releases/tag/v4.2.3).
  Its Complete ZIP, Single-Skill ZIP, OpenAI skills-only ZIP, Python wheel,
  source archive, and `SHA256SUMS` are reachable; all five listed artifact
  digests matched files downloaded from the release.
- The project site returned HTTP 200. The public
  [Skills.sh repository page](https://skills.sh/Misty4119/upaw) also returned
  HTTP 200 and currently describes **one** skill: the primary
  `universal-persistent-agent-workflow`. Do not describe that page as a
  27-skill directory listing.
- A v4.2.3 launch announcement is published in the repository's
  [Announcements discussion](https://github.com/Misty4119/upaw/discussions/6).
  This is an owned-project feedback channel, not an external directory listing.
- The primary skill installed from the v4.2.3 GitHub tag through the Skills
  CLI. A separate isolated full-depth Codex install discovered all 27 skills;
  it was run with `DISABLE_TELEMETRY=1`, so this validation did not create a
  Skills.sh install-count signal. The Skills CLI documents that opting out
  disables its anonymous install telemetry. [CLI reference](https://www.skills.sh/docs/cli)
- The Python runtime command
  `uvx --from "git+https://github.com/Misty4119/upaw.git@v4.2.3" upaw --help`
  built the tagged Git source and ran successfully. `uvx` runs tools from an
  isolated temporary environment and supports Git/tag sources. [uv tool guide](https://docs.astral.sh/uv/guides/tools/)
- The tagged Gemini extension installed from GitHub Releases in an isolated
  temporary profile and listed all 27 skills. This verifies the native install
  path, not gallery indexing or model behavior.

## Other viable paths with material constraints

| Channel | Finding | Decision |
| --- | --- | --- |
| **OpenClaw / ClawHub** | OpenClaw can install Agent Skills directly from Git repositories. Its public ClawHub importer accepts public, non-fork repositories owned by the signed-in GitHub account. However, ClawHub states that every published skill is licensed MIT-0, provides no per-skill license override, and lets users redistribute commercially without attribution. UPAW's published license is Apache-2.0. Uploading would therefore make a different license grant for the submitted material. | Direct Git installation may be documented after a compatibility smoke test. **Do not publish to ClawHub without an explicit owner decision to dual-license the selected skills under MIT-0.** [OpenClaw install commands](https://docs.openclaw.ai/tools/skills) · [ClawHub format, import rules, and license](https://docs.openclaw.ai/clawhub/skill-format) |
| **Cursor Marketplace** | Cursor accepts plugin applications and reviews publisher identity/business legitimacy and plugin code. Its publisher terms include a worldwide, royalty-free, sublicensable and transferable license to Cursor to host, distribute, and promote the plugin, plus publisher warranties and ongoing obligations. | **Do not submit under the current authorization.** The owner explicitly barred accepting additional legal agreements; the submission terms exceed simply publishing under the repository's Apache license. [Cursor Publisher Terms](https://cursor.com/marketplace-publisher-terms) · [Application page](https://cursor.com/marketplace/publish) |
| **PyPI** | `pyproject.toml` already defines the optional `upaw` Python CLI package, Python 3.11+, and no runtime dependencies; v4.2.3 builds wheel and sdist assets. A live HEAD check of `pypi.org/pypi/universal-persistent-agent-workflow/json` and `pypi.org/pypi/upaw/json` returned 404 for both names on this date. PyPI recommends GitHub Actions Trusted Publishing via OIDC, short-lived credentials, and a manually gated `pypi` environment. | **Optional medium-priority improvement for the Python runtime.** It would simplify `uv tool install`/`pipx` installation and package discovery, but does not improve portable skill installation. Add it only if the owner wants the runtime to be a first-class product surface; isolate publishing in a least-privilege release job and keep manual approval. [Trusted Publishing guide](https://docs.pypi.org/trusted-publishers/) · [PyPA GitHub Actions publishing guide](https://packaging.python.org/en/latest/guides/publishing-package-distribution-releases-using-github-actions-ci-cd-workflows/) |

## Broader launch and feedback channels

- **Product Hunt** is a free, general product launch page, not an agent package
  registry. Its current requirements include a personal account with a verified
  email, posting access, product metadata, a logo and at least one gallery
  image. The maker should be present to answer feedback; its rules prohibit
  asking for or paying for upvotes. It is a reasonable launch-day experiment
  once the page has clear install screenshots and a short demo. The owner must
  post from their own personal account; no owner account or posting access was
  verified here. [Launch FAQ](https://help.producthunt.com/en/articles/17734646-8-launch-faq-and-myths) · [Product page requirements](https://help.producthunt.com/en/articles/17834537-4-build-your-product-page) · [Promotion rules](https://help.producthunt.com/en/articles/17734384-5-how-to-promote-your-launch-and-what-to-avoid)
- **Hacker News Show HN** could fit because UPAW is downloadable and users can
  try it without a UPAW account or service. However, the current HN notice says
  Show HNs are temporarily restricted and asks newer users to first become
  contributors. A post must be the maker's own, non-trivial project, with the
  author available to discuss it. HN prohibits generated or AI-edited post
  text and discourages using the site primarily for promotion. Do not submit
  until the restriction changes and the owner personally writes and posts a
  substantive, runnable demo. [Current Show HN notice](https://news.ycombinator.com/showlim) · [Show HN rules](https://news.ycombinator.com/showhn.html) · [HN guidelines](https://news.ycombinator.com/newsguidelines.html)

These are awareness/feedback channels, not durable install registries. They
should follow useful releases or a concrete public demo rather than repeat the
same announcement.

## Keep out of scope for now

- **Do not build a new `npx upaw` wrapper yet.** `npx skills` already installs
  the portable skill; GitHub/Copilot and native plugin commands add further
  install routes. A second bootstrap tool would need update, rollback,
  integrity and uninstall guarantees to earn its maintenance cost.
- **Do not build an MCP server solely for directory reach.** UPAW is a local
  workflow framework with no hosted service. An MCP server would add runtime,
  security and operations costs without improving its current core value.
- **Do not publish the Agent Plugins package as a Visual Studio extension.**
  VS Code's docs distinguish extension packages from agent plugins and support
  Git-based plugin marketplaces directly.
- A package appearing in a community search result, an agent client being able
  to load `SKILL.md`, an issue awaiting review, and an approved vendor listing
  are separate facts. Report each exact state.

## Recommended order

1. v4.2.3 is released and the required Gemini topic is present. The native
   install works, but GitHub Code Search currently returns zero for the root
   manifest. Wait for indexing; if the gallery is still absent after 24–48
   hours, trigger/check GitHub code indexing as Gemini's official guide says.
2. Keep the `gh skill` direct install command visible, label the feature as
   preview, and do not claim that UPAW appears in public search.
3. Treat VS Code's deep link as an optional preview path until it has been
   tested in a supported Copilot Agent Host client.
4. OpenAI developer identity verification is still in review; the owner reports
   the portal estimates 90 days. Treat this as an account-verification estimate,
   not an official plugin-review or listing SLA. UPAW has not been submitted for
   the plugin directory. If the owner has an eligible Claude plan, Anthropic's
   official directory is another separate submission path.
5. Consider PyPI only if the optional Python runtime becomes a first-class
   distribution target. Product Hunt and Show HN are human-led launch and
   feedback channels, not package registries.
6. Do not submit to Awesome Copilot, ClawHub, or Cursor while their MIT or
   publisher-license terms conflict with the current authorization.

## Additional ecosystem channels checked

This section adds platform-specific and protocol-based routes that are not
covered by the listing matrix above. Checks below use first-party specifications,
documentation, repositories, or terms as of **2026-12-04**.

| Channel | Verified current state and requirements | UPAW decision |
| --- | --- | --- |
| **Agent Skills / agentskills.io** | The official site defines the portable `SKILL.md` folder format and has a client showcase. The pages describe a specification and compatible clients; I found no public skill-submission form or centrally curated package registry there. [Overview](https://agentskills.io/home) · [Specification](https://agentskills.io/specification) · [Client showcase](https://agentskills.io/clients) | UPAW already uses this format. Keep treating the site as the format authority and compatibility reference, not as a listing destination. |
| **Well-Known Agent Skills discovery** | Cloudflare's `/.well-known/agent-skills/index.json` proposal is explicitly **Draft v0.2.0**, with artifact URLs and SHA-256 digests. The Vercel `skills` CLI currently accepts a domain source (`npx skills add example.com`) and documents the `/.well-known/agent-skills/index.json` discovery path. This is a publishing protocol, not a registry or review process, and the Cloudflare draft is not a ratified cross-vendor standard. [Draft](https://github.com/cloudflare/agent-skills-discovery-rfc) · [CLI source formats](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) | Defer. The current project site uses the GitHub Pages project path `/upaw/`; the well-known endpoint is origin-rooted, so this path alone cannot serve it. Consider it if UPAW adopts a custom domain or another origin-root host, then publish an index only for stable, versioned artifacts and verify generated digests in CI. No endpoint was added. |
| **LobeHub Skills Marketplace** | A live public marketplace provides search, categories, download/install details, ratings, and source/license metadata. The creator docs accept a public GitHub repository containing `SKILL.md` and related files through a creator-page **Submit Repository** action; publication/review status is shown to the creator. The docs do not state a review SLA or explain whether a multi-skill monorepo is ingested as one root skill or as every nested skill. [Marketplace](https://lobehub.com/skills) · [Creator submission](https://lobehub.com/docs/usage/community/become-a-creator) · [Marketplace details](https://lobehub.com/docs/usage/community/skills-market) | Strong potential reach, but **do not submit yet**. Current Terms (last updated 2024-03-01) grant LobeHub rights needed to use, modify, display, copy, and distribute submitted content within its Services and provide it to other users; the submitter also warrants rights to grant that license. This is an additional platform license beyond merely linking an Apache-2.0 GitHub repository. The owner must review/accept it first. If approved later, validate the expected package shape with one focused skill; do not assume the full UPAW monorepo will import as 27 separate cards. [Terms](https://lobehub.com/terms) |
| **Hermes Agent Skills Hub and community** | Any GitHub repo with a `skills/` directory can be added as a user-managed tap. The documented commands are `hermes skills tap add <owner/repo>`, then search/install from that source; tap skills are treated as community content and security-scanned. Hermes' optional official catalog accepts PRs under `optional-skills/<category>/<name>`, but its contributor guide directs niche/community skills to the Skills Hub and states PR contributions are licensed under MIT. It also identifies Discord as a place to share skills. [Skills/taps](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills) · [Optional catalog](https://hermes-agent.nousresearch.com/docs/reference/optional-skills-catalog) · [Contribution and licensing policy](https://github.com/NousResearch/hermes-agent/blob/main/CONTRIBUTING.md) | The repo layout fits the custom tap. A user can try `hermes skills tap add Misty4119/upaw` and then `hermes skills install Misty4119/upaw/upaw-evidence`; this is a **user-added source**, not a central public listing. Worth documenting as an optional install path after a local smoke test. Do not submit a PR to the official MIT-licensed catalog under the current no-extra-terms authorization. Owner-written sharing in Hermes community channels is a separate promotion option; no post was made. |
| **Hugging Face Skills Marketplace** | Hugging Face exposes a curated marketplace with `hf skills list/add/update`; the repository says users can contribute skills, and its publish script generates the marketplace metadata from the maintained repo. Its documented skills focus on Hub, datasets, model training, and related HF workflows; this is not an open index for arbitrary skill packs. [HF Skills docs](https://huggingface.co/docs/hub/agents-skills) · [Repository contribution/publish instructions](https://github.com/huggingface/skills#contribute-or-customize-a-skill) | Do not submit the general UPAW pack. Revisit only if UPAW authors a genuinely Hugging Face-specific skill with accurate Hub procedures; then follow the repository PR workflow and maintainer review. |
| **NVIDIA Verified Agent Skills** | NVIDIA's catalog is for product-owned skills. Skill changes are made in the owning source repo and use the NVSkills request/signing workflow; new catalog entries require an owner/team path. The trust pipeline includes security scanning, task-set evaluation, signed artifacts, and skill cards. Apache-2.0 is an allowed license, but the source repo must attest OSS clearance and no additional licenses/components; commits require DCO sign-off. [NVIDIA skills](https://docs.nvidia.com/skills/) · [Contribution requirements](https://github.com/NVIDIA/skills/blob/main/CONTRIBUTING.md) | Not a suitable directory for the generic UPAW framework. Consider only a concrete NVIDIA-specific workflow with a product-team sponsor and the required review/signing work; do not claim NVIDIA verification from ordinary `npx skills` installation. |
| **npm package + `skills sync`** | The current Vercel CLI documents stable `npx skills sync` (since CLI 1.9; `experimental_sync` remains an alias): it reads installed npm dependencies and links discovered root or `skills/<name>/SKILL.md` entries into agent directories. A project's `skills` array in `package.json` is separately described as a proposal/RFC, so do not rely on that field as settled behavior. npm Trusted Publishing can publish from GitHub Actions with OIDC instead of long-lived tokens and automatically attach provenance when both the package and source repository are public; it requires configuring the npm package's trusted publisher. [CLI sync docs](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-sync) · [npm Trusted Publishing](https://docs.npmjs.com/trusted-publishers/) | Possible versioned package channel, but UPAW has no `package.json` and its existing `npx skills add Misty4119/upaw` path already installs the skills directly. A skills-only npm package would add a parallel manifest, namespace/account setup, release automation, and support burden. Defer unless users specifically need npm-lockfile-managed skill dependencies. This does not justify advertising `npx upaw`. |
| **uv Git installation for the Python runtime** | `uvx` and `uv tool install` support Git package sources and pinned tags or commits. UPAW's `pyproject.toml` defines the `upaw` command. The exact command `uvx --from "git+https://github.com/Misty4119/upaw.git@v4.2.3" upaw --help` built the release tag and ran successfully. [uv tool sources](https://docs.astral.sh/uv/guides/tools/) | **Verified direct runtime install.** This is a runtime distribution path, not a skill directory or listing. It remains GitHub-hosted; UPAW is not published to PyPI. |
| **Open VSX Registry** | Open VSX publishes VS Code extensions as `.vsix` packages. Publishing requires an Eclipse account, an Open VSX namespace, a token, and accepting the Eclipse Foundation Publisher Agreement. [Publishing guide](https://github.com/eclipse-openvsx/openvsx/wiki/Publishing-Extensions) | Do not create a VS Code extension wrapper just to place Agent Skills there. UPAW already has an Agent Plugin install path; Agent Plugins are not VS Code extensions, and the extra publisher agreement is outside the current authorization. |

### Discovery and packaging improvements worth keeping

- Keep repository description, README opening, topics, skill `name`/`description`, and social preview aligned with search terms users actually use (for example, “Agent Skills”, “AI agent workflows”, “research”, “planning”, and “recovery”). NVIDIA's official contribution checklist specifically recommends workflow-oriented repository descriptions, relevant topics, a searchable two-sentence README opening, a GitHub-detected license, and a social preview image. [NVIDIA repository checklist](https://github.com/NVIDIA/skills/blob/main/CONTRIBUTING.md)
- Prefer version-pinned Git and package installs when describing reproducible setup. A short command should say which host directories it changes, whether it installs one skill or all of UPAW, and how to update/remove it. Keep the portable skills install and optional Python runtime install as distinct paths.
- A Well-Known index can improve machine-readable discovery later, but only after there is a stable origin-root URL and CI-generated SHA-256 digests. Until then, the public Git repo, existing Skills CLI route, plugin catalogs, and GitHub release remain simpler sources of truth.
