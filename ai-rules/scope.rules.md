# scope.rules.md

* DO allow exactly 3 subjects only.

* DO NOT allow creation of more than 3 subjects.

* DO enforce subject_id as mandatory in every query and endpoint request.

* DO NOT process /chat or /study-mode without subject_id.

* DO retrieve with top_k = 5 strictly.

* DO NOT modify top_k value.

* DO enforce similarity threshold constant.

* DO NOT generate answer if similarity < threshold.

* DO filter retrieval strictly by subject_id.

* DO NOT allow cross-subject retrieval.

* DO refuse if no chunks found for subject.

* DO use exact refusal format:
  `Not found in your notes for {subject_name}`

* DO NOT change refusal wording, punctuation, or casing.

* DO return citation array in every successful answer.

* DO include file_name, chunk_id, and snippet in each citation.

* DO NOT return answer without at least one citation.

* DO use fixed confidence enum: High | Medium | Low.

* DO NOT introduce new confidence labels.

* DO compute confidence strictly from similarity bands.

* DO keep ChatResponse schema fixed.

* DO keep Study Mode output shape fixed.

* DO generate exactly 5 MCQs.

* DO generate exactly 3 short-answer questions.

* DO include citation in every MCQ and short answer.

* DO freeze features after Hour 6.

* DO NOT add new endpoints after Hour 6.

* DO NOT modify API contract after Hour 6.

* DO NOT create new database tables.

* DO NOT modify existing schema after freeze.

* DO NOT implement authentication.

* DO NOT implement multi-user system.

* DO NOT add caching layer.

* DO NOT add background jobs.

* DO allow UI styling flexibility.

* DO allow internal refactoring without schema changes.

* DO allow performance tuning without changing behavior.
