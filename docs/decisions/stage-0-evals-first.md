# Stage 0: evaluation set first

Date: 2026-11-30

## Decision

Before building any retrieval or generation code, write the evaluation set and fix it.

- `evals/questions.yaml` holds 50 questions: 31 everyday, 6 article_number,
  5 multi_article, 8 trap.
- Each question lists `expected_articles` as groups. Retrieval must find at least one
  article of each group. Chunks are whole articles, so labels point to articles, not
  to chunk numbers.
- The split was drawn once with `evals/split.py` (seed 20261130): 35 development and
  15 held-out (10 everyday, 2 article_number, 1 multi_article, 2 trap). The script
  refuses to redraw. Held-out questions are never used to tune the prompt, the search
  or the model. They run only at the end of stage 4 and before deploying.

## Why

- Labels written before the system exists cannot copy what it retrieves.
- Many small prompt and search tweaks over the same 35 questions overfit to them. The
  held-out 15 are the check that the gains generalize.
- Trap questions test that the system says "no source" instead of inventing law.

## Known limits

- All 50 questions are marked `verified_by_hand: true`, but the check was made by
  Claude against the PDFs in `data/raw/`, not by a person and not against SPIJ or
  El Peruano live. The CTS copies are from 2018 (MTPE). Accepted on purpose: this is a
  learning project.
- Still open: TUO art. 41 = D.Leg. 650 art. 42 (the PDFs have no concordance table).
- Fixes made during the check: grat-009 now also needs DS 005 art. 3 (multi_article);
  cts-016 no longer states the joint 50% limit (it comes from DS 004 art. 14);
  cts-022 says the deposit is due 15 days after month six.
