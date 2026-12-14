# 0005 · Keep k = 5 for GradeMate corpus Q&A

**Context.** Grounded-answer prompts are mostly retrieved chunks. Dropping to k = 1 would cut tokens but can miss the second document needed for reasoning questions (policy + common mistakes).

**Decision.** Keep k = 5 for `answer()`.

**Evidence.** Offline golden runs committed under `evals/results/`: k = 5 scored 5/5 (1.00); k = 1 scored 4/5 (0.80) because g3 did not cite `notes/common-mistakes`. That is below the headroom we want for a two-document reasoning question, so we keep k = 5.

**Alternatives.** k = 3 (next candidate if cost matters). Larger k (more tokens, more distraction on a small corpus).

**Consequences.** About two tenths of a cent per question at promotional chat prices, plus embedding for the query. Revisit when the corpus grows or caching arrives in Week 10.
