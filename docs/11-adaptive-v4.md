> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# UPAW v4 — Architecture and Six Orthogonal Dimensions

UPAW v4 is a **task-appropriate** control layer, NOT a new universal LLM execution framework. Never create a heavyweight graph for a one-line edit solely because the surrounding repository is large. Never ignore high-risk authorization solely because the edit is one line.

1. **Intensity**: direct / lite / standard / deep / program. Sets workflow overhead; never grants permissions.
2. **Pattern**: answer, patch, build, debug, explore, research, experiment, audit, migrate, incident, monitor, recover, creative, data. Determines workflow shape.
3. **Risk guard**: low / standard / high / critical / unknown. Derive actual privileges from authenticated host; unknown + external side effect means stop.
4. **Durability**: ephemeral / session / workspace / external durable; writing a checkpoint requires actual authorization.
5. **Concurrency**: single agent default / eligible isolated parallel / host orchestrated. Work independence and tool isolation matter more than size.
6. **Domain**: engineering, media, science, research, writing, business, data, operations, general. Determines correct validators and deliverable semantics.

## Examples
- Fix typo: Direct + Patch + Low + Ephemeral + Single + Writing.
- One-file production payment configuration: Lite + Migrate + Critical + audited + Single + Operations. Must pass host policy; local route does NOT grant permission.
- Medium website: Standard + Build + Standard + Workspace + Single initially + Engineering.
- Large integration: Program + Build + varying per-action risk + durable + isolated parallel where appropriate + Engineering.
- Long research synthesis: Deep + Research + sources/freshness, no invented CI success.
- Scientific experiment: Deep/Program + Experiment + pre-registered protocol and reproducibility.

## Deployment envelopes
Skill-only guidance for any Markdown agent; optional local Python standard library router and SQLite state; host integrations for real authorization and actions; external scheduler/remote protocols as optional future adapters. Version 4.0.0 has no builtin remote scheduler, authenticated user database, vector store or live MCP/A2A provider.
