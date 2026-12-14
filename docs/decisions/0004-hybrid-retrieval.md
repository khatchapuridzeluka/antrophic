# 0004 · Hybrid retrieval (vectors + BM25) as the default

**Context.** Instructors ask about rubric item names, assignment ids like `a01`, and exact phrases such as "48 hours". Embeddings blur rare tokens; pure vector search can rank a feedback example above the late-policy line in the brief.

**Decision.** Retrieve with `hybrid()` in `src/retrieve.py`: top 20 by cosine and top 20 by BM25, merged with Reciprocal Rank Fusion (constant 60), then top k. The refusal threshold still uses the cosine score of the retrieved chunks.

**Alternatives.** Vector only (simpler, misses exact codes). BM25 only (no model, but synonyms never match). A reranker (better ordering, one more call; revisit Week 10).

**Consequences.** One extra pure-Python scoring pass per question. No extra model cost. Owned in `src/bm25.py`.
