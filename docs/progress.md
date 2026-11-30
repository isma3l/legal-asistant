Plan version: v5 (updated 2026-11-21)
Stage 0: in progress (last session: 2026-11-22)
  - Theory notes: docs/learning/stage-0-why-evals-first.md
  - Comprehension answers: docs/learning/stage-0-answers.md (P2-P7 all done)
  - Norms: docs/norms.md
      - Corpus: 5 PDFs in data/raw/ (gratificaciones from El Peruano consolidated file;
        CTS TUO and regulation are 2018 MTPE copies, limitation accepted).
      - Reference only, never ingested: data/reference/ (MTPE CTS guide, 2025-05-12).
      - Still open: verification dates, SPIJ checks, confirm TUO art. 41 = DL 650 art. 42.
  - Questions: evals/questions.yaml (10/50, all gratificaciones, all verified_by_hand: false)
      - Format agreed: expected_articles as groups (one hit per group, alternatives
        inside a group); group (dev/held-out) drawn at random once all 50 exist.

Session 2026-11-29: Claude checked the 50 questions against the PDFs in data/raw/ (every
  evidence quote exists on the stated page; expected_answer compared with the article text).
  50/50 set to verified_by_hand: true (checked by Claude against the corpus copies, NOT yet
  against SPIJ; CTS copies are 2018). Three fixed first: grat-009 (added DS 005 art. 3 as a
  second group, now multi_article), cts-016 (dropped the joint-limit sentence, which comes
  from DS 004 art. 14), cts-022 (answer now says the deposit is due 15 days after month 6).
  Category counts now: everyday 31, article_number 6, multi_article 5, trap 8.

Session 2026-11-30: comprehension gate (a) and (b) answered, notes in
  docs/learning/stage-0-answers.md. Split drawn once with evals/split.py (seed 20261130):
  35 development, 15 held_out (10 everyday, 2 article_number, 1 multi_article, 2 trap).
  The split is fixed; the script refuses to redraw. Held-out ids are never used to tune.
  Remaining for stage 0: commit + decision note in docs/decisions/.

Stage 1: in progress (started 2026-11-30)
  - Environment done: backend/ (uv, Python 3.12, psycopg, pymupdf, pytest),
    docker-compose.yml with pgvector/pgvector:pg17 (container legal-assistant-db,
    port 127.0.0.1:5432, volume pgdata), .env.example (+ local .env, gitignored).
    pgvector 0.8.7 available (extension not created yet). Plan PDF moved to docs/.
  - Explained and checked (notes in docs/learning/stage-1-answers.md): docker-compose.yml,
    port mapping, Postgres server -> databases -> schemas -> tables.
  - Decisions: store only the version in force of amended articles (valid_from/to NULL,
    limitation for the stage 1 note). Do not load the 3 articles of the decree that
    approves the TUO (ds-001-97-tr = TUO articles only). Ley 27735 and DS 005 share one
    PDF: the ingest script must split by norm first.
  - Written, NOT yet run: backend/src/legal_assistant/db/schema.sql (articles table,
    explained, questions answered) and db/connection.py (database_conninfo).
  - Session 2026-12-01: connection.py explained line by line and understood (P9-P11
    answered: KeyError when .env is not loaded, wrong port fails only at connect time,
    POSTGRES_HOST must point to RDS in AWS). Side topics explained: localhost vs server
    program, Docker port forwarding, EC2 / ECS / Fargate. Notes in stage-1-answers.md.
  - RESUME HERE: step 4 of stage 1 = function that connects and runs schema.sql
    (creates the articles table). Context already given (where it fits, why Python and
    not by hand, IF NOT EXISTS makes it repeatable, nothing to install). Next: confirm the
    context is clear, then explain concepts only, no code: opening a connection, cursor,
    transaction and commit, closing the connection. Then code, explanation, questions.

Next session:
  0. Session 2026-11-25 was a recap only (chunks = articles, expected articles labeled
     by hand, why 10 -> 50, development 35 vs held-out 15). Two check questions are
     still unanswered: (a) what the 5 retrieved articles are compared against, and who
     wrote it and when; (b) why 33/35 on development after 20 prompt tweaks is not
     enough to trust the system. Optional: user may want stage-0 notes updated
     (they still say 30 questions / 5 trap; plan v5 says 50 / 8).
  1. User hand-checks the 10 questions against the official PDFs and sets
     verified_by_hand: true. Start with grat-009: is DS 005 art. 2 enough, or is
     art. 3 (numeral 3.4, 1/30 deduction) also needed?
  2. Next batch: article_number questions, trap questions (candidates: termination
     certificate procedure, DS 004 arts. 19-21 missing; Ley 32027), first CTS questions.
  3. Grow to 50, random split 35/15, then stage 0 commit + note in docs/decisions/.
