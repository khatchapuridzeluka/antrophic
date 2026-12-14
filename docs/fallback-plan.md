# Grounded Q&A model fallback

> This document describes the Python lab implementation. See the [course checklist](course-status.md) for the .NET migration.

1. Route structured answer generation for `/ask` after the usual retrieval check.
2. Try `GRADEMATE_MODEL` first and `GRADEMATE_FALLBACK_MODEL` second. The defaults select Google and Anthropic models through OpenRouter.
3. Give each model a 12-second client timeout with SDK retries disabled. Connection failures, timeouts, rate limits and temporary server errors can advance the chain. Invalid or unauthorized requests surface directly.
4. Cache lifetime is zero because questions may contain submission context. The router log records outcome, model, position and latency.
5. If both models are unavailable, return the ordinary refusal shape with a reason asking the instructor to try again shortly. Retrieval and citation checks still apply to successful model calls.

`tests/test_router.py` verifies fallback, exhausted retries and a non-retryable request using simulated provider outcomes. A live latency and cost comparison is pending.
