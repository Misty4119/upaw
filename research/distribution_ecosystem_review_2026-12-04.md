# Distribution ecosystem review — 2026-12-04

This is a dated implementation snapshot, not a compatibility guarantee. The
repository owner authorized publication of UPAW's source and the project
maintainer reviewed the cited public platform documentation on this date.

## Decisions

- **Use the existing Skills CLI for portable installs.** It supports direct
  repository skill paths, project or global scope, and several host targets in
  one command. Its maintained agent map currently routes Codex global skills to
  `~/.agents/skills/` and Claude Code global skills to `~/.claude/skills/`.
  UPAW documents this as a community distribution tool, not a vendor-owned
  installer. [CLI commands](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)
  · [Supported hosts and paths](https://github.com/vercel-labs/skills/blob/main/docs/agents.md)
- **Do not publish a redundant `npx upaw` wrapper yet.** The existing CLI and
  repository-hosted Claude/Codex plugin catalogs already cover portable and
  native installs. A separate npm package would add registry ownership,
  release, security and support work without adding a clear user capability.
  Revisit only if UPAW can offer meaningful cross-host setup, rollback,
  integrity verification or uninstall behavior beyond the existing tooling.
- **Curate the Skills.sh page with `skills.sh.json`.** The grouping file can
  organize the 27 installable entries into task-oriented sections when the
  repository appears in that community directory. It changes presentation,
  not CLI install behavior, and is picked up after an eligible CLI install with
  telemetry enabled. The repository does not add a directory badge until its
  listing is confirmed. [Page customization](https://www.skills.sh/docs/customize)
  · [Directory documentation and telemetry](https://www.skills.sh/docs)
- **Publish a static GitHub Pages product page.** It points visitors to the
  versioned install command and canonical repository docs, without adding a
  build framework, third-party script or separate documentation copy. This is
  a clearer share target; GitHub does not promise traffic or search-ranking
  improvements. [Pages publishing sources](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
- **Enable CodeQL default setup for the public repository.** This is GitHub's
  recommended low-maintenance start and supports Python and GitHub Actions.
  It analyzes supported code and workflows; it does not evaluate skill
  instructions, model behavior, license provenance or package correctness, so
  UPAW's existing tests, package validator and release checks remain necessary.
  [Default setup](https://docs.github.com/en/code-security/how-tos/find-and-fix-code-vulnerabilities/configure-code-scanning/configure-code-scanning)
  · [CodeQL scope](https://docs.github.com/en/code-security/concepts/code-scanning/codeql/codeql-code-scanning)
- **Keep official vendor directories separate from source publication.**
  OpenAI and Anthropic directory review, account eligibility, policy statements
  and publication steps are independent. A ZIP in GitHub Releases or a
  repository marketplace is not an official listing. [OpenAI submission](https://developers.openai.com/plugins/deploy/submission)
  · [Anthropic publication](https://code.claude.com/docs/en/plugins/publish)

## Known constraints

The Skills CLI documents anonymous install telemetry by default and provides
opt-out controls. This belongs to the CLI provider, not UPAW; UPAW does not add
its own installer telemetry. UPAW's Skills.sh page is indexed, but the custom
grouping may not show until a CLI install with telemetry enabled follows the
grouping configuration. GitHub Pages can improve the product's share and
onboarding experience, but the amount of resulting traffic is unknown. Vendor
directory submissions remain unpublished until reviewed and explicitly
published by an eligible account.

The UPAW page at [skills.sh/Misty4119/upaw](https://skills.sh/Misty4119/upaw)
and its badge both returned HTTP 200 on this date; the badge reported one
install. The custom categories were not visible on the rendered page. The
maintainer did not trigger another CLI install with telemetry enabled to
force an update; the grouping can be picked up during an ordinary install.

The initial CodeQL setup completed successfully for `actions` and `python` on
the existing `main` commit; both analyses reported zero results, warnings and
errors, and there were no open code-scanning alerts at that time. This is a
dated baseline only, not a claim that future revisions will remain alert-free.
