# Privacy rules for GradeMate

## Identifiers
Prompts and logs may include a `student_id` only. Names and emails never appear in a model prompt or a usage log.

## Synthetic data
Development and evaluation use a synthetic course (`s01`…`s30`). Real Classroom exports are never committed to the repository.

## Attachments
Binaries, `node_modules` and `.venv` are not ingested. Only `.py` source files enter the work folder.
