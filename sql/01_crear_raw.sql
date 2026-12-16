CREATE SCHEMA raw;
CREATE SCHEMA auditoria;

CREATE TABLE raw.fixtures (
    fixture_id      BIGINT       PRIMARY KEY,
    league_id       INTEGER      NOT NULL,
    season          INTEGER      NOT NULL,
    payload         JSONB        NOT NULL,
    archivo_origen  TEXT         NOT NULL,
    cargado_en      TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE raw.fixture_details (
    fixture_id      BIGINT       PRIMARY KEY REFERENCES raw.fixtures (fixture_id),
    payload         JSONB        NOT NULL,
    archivo_origen  TEXT         NOT NULL,
    cargado_en      TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE auditoria.ejecuciones (
    ejecucion_id          BIGINT       GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    proceso               TEXT         NOT NULL,
    inicio                TIMESTAMPTZ  NOT NULL DEFAULT now(),
    fin                   TIMESTAMPTZ,
    estado                TEXT         NOT NULL DEFAULT 'en_curso'
                          CHECK (estado IN ('en_curso', 'ok', 'error')),
    registros_insertados  INTEGER,
    mensaje_error         TEXT
);

CREATE TABLE raw.standings (
    league_id       INTEGER      NOT NULL,
    season          INTEGER      NOT NULL,
    payload         JSONB        NOT NULL,
    archivo_origen  TEXT         NOT NULL,
    cargado_en      TIMESTAMPTZ  NOT NULL DEFAULT now(),
    PRIMARY KEY (league_id, season)
);