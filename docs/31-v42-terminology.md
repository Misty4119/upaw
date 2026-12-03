# Operational terminology and language strategy

These terms identify behavior. They are not claims about consciousness or intrinsic
model improvement. Use common words and examples before introducing an acronym.

| Term | Meaning in UPAW | Avoid inferring |
| --- | --- | --- |
| Agent host | System supplying the model, tools and execution controls | Every product exposes the same tools |
| Harness | Instructions, context, tools, routing and checks around a model | A new foundation model or weight update |
| Runtime awareness | Check currently available capabilities and limitations | Subjective self-awareness |
| Intensity | Amount of workflow structure and effort | Permission level or risk score |
| Topology | How real workers or sequential roles are arranged | Actual dispatch from a diagram |
| Evidence | A scoped observation/source supporting a claim | Truth from a PASS label or a hash |
| Acceptance | Decision that specified criteria are met | General correctness outside the criteria |
| Strategy decision | Choice among approaches with tradeoffs and next action | Legacy Gate acceptance of a criterion |
| Checkpoint | Minimal recoverable record of live work | Authoritative current provider state |
| Task knowledge | Sourced facts and artifacts relevant to a task | Permission to act |
| SIM / improvement memory | Rationale and outcomes for the harness optimizer | Instructions automatically loaded by task agents |
| Candidate | Inert proposed change, bound to exact bytes | Installed or trusted policy |
| Retention test | Check that older useful behavior still works | Memorization of evaluation answers |
| Retirement | Exclude a lesson from ordinary recall while preserving history | Irreversible deletion of evidence |
| CRSI | Research setting for continued harness optimization across compatible model/task changes | Unlimited self-rewriting or guaranteed progress |

The current skill uses `Orient`, `Decide`, `Act`, `Verify`, `Adapt`, and `Stop or
continue` as plain operational verbs. It does not prescribe hidden reasoning traces,
force a fixed number of reflection rounds, or imply that stronger rhetoric improves
performance. Use exact identifiers in schemas and APIs; communicate with the user
in the requested language.

The canonical machine-facing skill is English because the package's API identifiers
and research terminology are English. A full Traditional Chinese portable version
is included. This is an engineering choice, not evidence that English necessarily
outperforms Chinese. A model's tokenizer vocabulary size is not a measurement of
instruction understanding. The package has not run a vocabulary comprehension
benchmark across OpenAI, Anthropic and Google models.

Official guides support clear outcome requirements, relevant context, examples and
empirical iteration. Some model-specific advice explicitly warns that older prompts
can cause over-verification. Pin model/host/effort and test relevant tasks before
carrying that advice to another model. Keep task success, constraint adherence,
tool selection, cost and language separate in comparisons.

Sources checked on 2026-12-03:

- [OpenAI model optimization](https://developers.openai.com/api/docs/guides/model-optimization).
- [OpenAI skill evaluation](https://developers.openai.com/blog/eval-skills).
- [Claude prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices).
- [Gemini prompt design](https://ai.google.dev/gemini-api/docs/prompting-strategies).

The experiment protocol is in [evals/README.md](../evals/README.md). No provider-specific
prompt wrapper, model selector or hard-coded latest-model list is required for using
the portable skill.
