-- One row per article of a norm. Only the version in force is stored (stage 1
-- decision); valid_from / valid_to stay NULL until validity dates are handled.

CREATE TABLE IF NOT EXISTS articles (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    norm_id     TEXT NOT NULL,   -- e.g. 'ds-001-97-tr', same ids as evals/questions.yaml
    number      TEXT NOT NULL,   -- e.g. '2', '8-A', 'unico'
    text        TEXT NOT NULL,   -- full article text, as in the source
    valid_from  DATE,
    valid_to    DATE,
    source_url  TEXT,
    UNIQUE (norm_id, number)
);
