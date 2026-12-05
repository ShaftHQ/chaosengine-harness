# AI/LLM/Agent Architecture

Production AI systems.

## Rules

- Prompt as code: versioned, tested.
- Retrieval grounded; cite sources.
- Tool calls sandboxed; least privilege.
- Output validation (schema) before use.
- Guardrails: PII, injection, cost caps.
- Eval harness with golden set.

## Failure modes

- Hallucination acted on.
- Prompt injection.
- Unbounded token cost.
- No eval regression.

## Checklist

- [ ] Eval set exists
- [ ] Output validated
- [ ] Cost cap set
- [ ] Guardrails tested
