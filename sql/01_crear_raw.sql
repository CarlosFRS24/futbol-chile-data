CREATE SCHEMA raw;

CREATE TABLE raw.fixtures (
    fixture_id      BIGINT       PRIMARY KEY,
    league_id       INTEGER      NOT NULL,
    season          INTEGER      NOT NULL,
    payload         JSONB        NOT NULL,
    archivo_origen  TEXT         NOT NULL,
    cargado_en      TIMESTAMPTZ  NOT NULL DEFAULT now()
);