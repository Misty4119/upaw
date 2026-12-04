# Changelog

## Unreleased

No unreleased changes.

## 4.2.4 — 2026-12-04

- Clarifies that retrieved pages, documents, issues, code and tool output are untrusted evidence. Agent-directed text in those sources cannot change the task, override host/user rules, expand access, request secrets, or authorize commands or external effects.
- Enforces the adaptation store's table allowlist at its SQL insert helper and adds a regression test for a malicious table identifier.
- Applies the guidance consistently to the full workflow, standalone portable skill, research patterns and security authority documentation while preserving UPAW's source-based research capability.
- Updates pinned installation routes and packaged skill metadata to v4.2.4. This is a prompt-injection mitigation in workflow guidance; it does not guarantee that model-level prompt injection is eliminated or that third-party audits will change their rating.

## 4.2.3 — 2026-12-04

- Adds a root Gemini CLI extension manifest so Gemini can install UPAW's existing 27-skill tree from a pinned Git tag; Gallery indexing remains crawler-dependent.
- Documents and validates native GitHub Copilot CLI installation with version-pinned `gh skill` commands, and adds a consent-gated VS Code plugin deep link.
- Expands the bilingual product site with native host install options, copy controls and clearer preview/indexing status; adds keyboard skip navigation and visible focus states.
- Adds a branded 1200×630 social preview image for Open Graph and large-image link cards, with release validation of its dimensions and deployment path.
- Adds a bilingual static GitHub Pages product site with direct project/global install commands and no external analytics scripts.
- Documents one-command project and global installation to Codex and Claude Code through the existing Skills CLI; avoids a redundant npm wrapper.
- Groups the 27 installable skills for Skills.sh discovery and validates each grouping against the source catalog.
- Enables GitHub CodeQL default setup for Python and GitHub Actions; keeps skill, package, authorization, and model behavior review as separate responsibilities.
- Makes Pages deployment artifacts unique to each workflow attempt so retries cannot select duplicate site bundles.
- Links the verified UPAW Skills.sh community listing and install-count badge; updates the Pages deploy action to its Node.js 24 release.
- Adds release-level packaging checks for the Gemini extension manifest and advertised installer commands; the workflow model and runtime schema stay unchanged.
- Requires local-command claims from both built-in and external worker paths to receive one exact `--job-id` together with `--allow-local-commands`; this narrows the selected target but does not provide sandboxing or authenticated authorization.
- Directs local command stdout and stderr to the null device, avoiding unbounded in-memory capture and accidental output persistence; results still require independent verification.
- Applies per-file and aggregate size limits to managed source installs before hashing or copying, reducing disk exhaustion risk from oversized package trees.
- Clarifies that optional Skills CLI installation may transmit anonymous third-party telemetry and documents its opt-out settings.
- Does not publish to PyPI, submit to third-party directories with additional contribution terms, or claim a completed OpenAI/Anthropic directory listing.

## 4.2.2 — 2026-12-04

- Adds repository-hosted Claude Code and Codex/ChatGPT desktop marketplace catalogs that point to the existing 27-skill tree without duplicating skill sources.
- Documents the native plugin install commands alongside the standalone Skills CLI, manual skill, and Python runtime paths.
- Excludes local Agent execution state, worktrees, and planning artifacts from source archives while including only the exact repository Codex marketplace file from `.agents/`.
- Adds a root-layout, skills-only Agent Plugin ZIP, bilingual privacy/terms pages, OpenAI listing metadata, and light/dark icons for the submission draft path.
- Keeps the workflow, SQLite core schema 2, optional runtime schema 1, optional adaptation schema 1, and Apache-2.0 license unchanged.
- Adds no MCP server, PyPI publication, or official Anthropic/OpenAI public-directory listing.

## 4.2.1 — 2026-12-04

- Prepares the v4.2.0 workflow framework for public distribution without changing core, runtime, or adaptation schemas.
- Publishes the Apache-2.0 owner-confirmed project license, Agent Skills metadata, and an Agent Plugins v1 manifest; retains research citations and records source-owner provenance.
- Adds reproducible, inventory-gated distributions and an installable self-contained primary skill directory. New source files require an explicit manifest refresh before packaging.
- Normalizes package roots before deriving manifest paths, including Windows temporary-directory aliases.
- Excludes local reports, task state, credentials, caches and environment files from public package inputs; preserves prior local smoke-test artifacts outside the release inventory.
- Adds English-first and Traditional Chinese project guides, contributor and security policies, CI, release automation, and GitHub templates.
- Validates Python 3.11+ package metadata with PEP 639 SPDX license fields. This is packaging and release maintenance; no model behavior or host activation claim is added.

## 4.2.0 — 2026-12-03

- Consolidates the supplied UPAW 4.1, ELO 1.0 and Self-Improving Orchestration 1.0 concepts into one independently usable package. Keeps 5 intensity levels, 14 patterns, 9 domains and the 26 named component skills.
- Rewrites the compact entry and demand-loaded references around proportionate work, uncertainty-led decisions, real delegation, outcome evidence, recovery and governed adaptation; adds bilingual portable instructions.
- Adds opt-in adaptation schema 1: immutable capability/experience/strategy records, digest-bound append-only reviews, scope-aware retrieval, expiry and retirement. A lesson remains information, never implicit authority or activation.
- Adds pure orchestration advice, delegation contract checks and a paired-trial analyzer with holdout/retention and declared safety checks. These utilities do not dispatch agents, call models or automatically approve adoption.
- Integrates runtime effects into Work risk, acceptance snapshots and recovery; rejects ambiguous Task/Work ownership, new effects under terminal parents and execution of cancelled queued jobs. Tightens receipt verification and authority-expiry rechecking.
- Rejects nonstandard JSON, ambiguous JSON Pointer indices, corrupted or symlinked candidate snapshots and unsafe package paths. Adds SQLite online backup and migration guidance.
- Adds deterministic Complete and Single-Skill ZIP builds, manifest and resource parity checks, source provenance, dependency inventory, versioned research registry and separately labeled model-evaluation proposals.
- Preserves core schema 2 and runtime schema 1. See the release report for the actual local test run and its limits; no cross-provider model benchmark or automatic host activation is claimed.

## 4.1.0 — 2026-11-06

- Standardized 27 unique Skill entry names and directories; versioned metadata and catalog.
- Added standalone profile-based installer: preview-first, explicit apply, managed replacement backups and quarantine removal.
- Added capability probes which never imply authorization or verified native discovery.
- Added optional runtime schema 1 without changing SQLite core schema 2; job queue, bounded attempts, leases, fencing epochs and heartbeat.
- Added read-only file digest worker, opt-in local argv command worker, and non-replaying uncertain state.
- Added host-only external effect intent, scoped policy check, typed receipt verification, no automatic CLI dispatch.
- Added portable read-only task capsule, versioned schemas, samples, Traditional Chinese operating documents and expanded regression tests.
- Retained v4.0.0 core state, migration and routing contracts.

## 4.0.0 — Consolidated archive integration
- Merges the two separately supplied 4.0.0 packages into one consistent schema 2 distribution.
- Restores the preview `route-demo` CLI using the current read-only v4 router; does not reinstate the obsolete preview router as runtime code.
- Archives unique preview documentation and the full historical v3 Chinese specification without conflicting active implementation paths.
- Rejects unknown structured router keys rather than silently ignoring misspelled policy indicators.
- Prevents SQLite migration backups from following a symlinked backup folder.
- Adds integration documentation, source provenance and merge regression tests; keeps version 4.0.0 as requested.

## 4.0.0 — Adaptive Universal Workflow Control (2026-10-24)

- Added conservative Chinese/English natural-language `route-text` intake (low-confidence advisory, no permissions).
- Added 5-tier deterministic routing and 14 composable task patterns; router is read-only and has no execution capability.
- Added TaskEnvelope, persisted route history and TaskCheckpointV2 / resume with contract-change blockers.
- Added explicit schema v1→v2 SQLite backup-and-migrate command; old data preserved and legacy approvals need revalidation.
- Added risk floor, override/hysteresis, conservative unknown-risk handling and fail-closed host adapter protocols.
- Fixed three reproduced v3 invariants: closed Goal work creation, stale human acceptance on changed material, and action risk escalation.
- Bound independent reviews to action state changes; blocked self-declared confirmation for elevated external actions.
- Added read-only SQLite connections for read commands, terminal Work mutation protection and stricter idempotency key reuse checks.
- Added modular modes, patterns, expanded skill registry, domain guides, evaluation fixtures, migration docs and Chinese reference.
- Limits: no real host authentication, external provider attestation, remote execution, distributed scheduler or actual semantic memory engine.

## 3.0.0 — Archived predecessor

UPAW v3.0.0 local SQLite workflow core and 40 manual evaluation scenarios are retained as the compatibility basis. Refer to the original v3 release for its exact historical files.
