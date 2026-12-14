# Retrieval spec · GradeMate

> This document describes the Python lab implementation. See the [course checklist](course-status.md) for the .NET migration.

## 1 · What the documents are

| Folder in `data/corpus/` | What is in it | Who owns the real version | How often it changes | Documents |
|---|---|---|---|---|
| `assignments/` | brief and rubric for the active assignment | instructor | per assignment | 2 |
| `policy/` | grading and privacy rules for GradeMate | team | when product rules change | 2 |
| `notes/` | common mistakes and feedback examples | instructor / team | per assignment | 2 |

Not in the corpus, on purpose: Wi-Fi passwords, exam answers for other courses, personal student contact details. We refuse those.

## 2 · Chunking

- Split on: `## ` headings
- Header glued to each chunk before embedding: `title · section`
- Maximum size: 1,200 characters · Overlap: one paragraph when a section is split

## 3 · Retrieval

- Embedding model: `openai/text-embedding-3-small` (or offline trigram-hash in tests)
- Retriever: hybrid (vectors + BM25, RRF) · k = 5
- Refusal threshold: best cosine score 0.25 (starting value; tuned with the golden set)

## 4 · Answering

- Model: `google/gemini-3.8-flash` from `GRADEMATE_MODEL`
- Reply shape: `{answer, citations, grounded}`, validated in code
- Every sentence cites a retrieved source as `[n]`. A failed citation check is a refusal, never a warning.
- Refuse before calling the model when nothing scores above the threshold.

## 5 · What the user sees

- A cited answer: "Style can lose points even when tests pass [1]." with a chip to the rubric section.
- A refusal: "I can't answer that from GradeMate's course sources." Next step: open the assignment brief or ask the instructor.

## 6 · Acceptance criteria

- AC1 "Can a submission lose Style points when all tests pass?" returns `answered`, citing `assignments/a01-rubric`
- AC2 "What is the Wi-Fi password for the library?" returns `refused` without a model call
- AC3 a reply citing a source that was not retrieved is refused
- AC4 every answer and refusal writes one log line with the reason
- AC5 `evals/golden.yaml` passes at 0.70 or above (offline run committed; live run when the key is available)
