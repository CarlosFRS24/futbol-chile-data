CREATE SCHEMA calidad;

CREATE VIEW calidad.tabla_calculada AS
WITH partidos AS (
    SELECT
        season,
        (payload -> 'teams' -> 'home' ->> 'id')::int  AS local_id,
        payload -> 'teams' -> 'home' ->> 'name'       AS local,
        (payload -> 'teams' -> 'away' ->> 'id')::int  AS visita_id,
        payload -> 'teams' -> 'away' ->> 'name'       AS visita,
        (payload -> 'goals' ->> 'home')::int          AS goles_local,
        (payload -> 'goals' ->> 'away')::int          AS goles_visita
    FROM raw.fixtures
    WHERE payload -> 'fixture' -> 'status' ->> 'short' = 'FT'
),
por_equipo AS (
    SELECT season, local_id AS equipo_id, local AS equipo,
           goles_local AS gf, goles_visita AS gc
    FROM partidos
    UNION ALL
    SELECT season, visita_id, visita, goles_visita, goles_local
    FROM partidos
)
SELECT
    season,
    equipo_id,
    equipo,
    COUNT(*)                                                AS pj,
    SUM(CASE WHEN gf > gc THEN 1 ELSE 0 END)                AS pg,
    SUM(CASE WHEN gf = gc THEN 1 ELSE 0 END)                AS pe,
    SUM(CASE WHEN gf < gc THEN 1 ELSE 0 END)                AS pp,
    SUM(gf)                                                 AS gf,
    SUM(gc)                                                 AS gc,
    SUM(gf - gc)                                            AS dif,
    SUM(CASE WHEN gf > gc THEN 3 WHEN gf = gc THEN 1 ELSE 0 END) AS pts
FROM por_equipo
GROUP BY season, equipo_id, equipo;

CREATE VIEW calidad.tabla_oficial AS
SELECT
    s.season,
    (fila -> 'team' ->> 'id')::int                   AS equipo_id,
    fila -> 'team' ->> 'name'                        AS equipo,
    (fila ->> 'rank')::int                           AS posicion,
    (fila -> 'all' ->> 'played')::int                AS pj,
    (fila -> 'all' ->> 'win')::int                   AS pg,
    (fila -> 'all' ->> 'draw')::int                  AS pe,
    (fila -> 'all' ->> 'lose')::int                  AS pp,
    (fila -> 'all' -> 'goals' ->> 'for')::int        AS gf,
    (fila -> 'all' -> 'goals' ->> 'against')::int    AS gc,
    (fila ->> 'goalsDiff')::int                      AS dif,
    (fila ->> 'points')::int                         AS pts
FROM raw.standings s
CROSS JOIN LATERAL jsonb_array_elements(s.payload -> 'league' -> 'standings' -> 0) AS fila;

SELECT
    COALESCE(c.season, o.season)    AS season,
    COALESCE(c.equipo, o.equipo)    AS equipo,
    c.pts  AS pts_calc,  o.pts  AS pts_oficial,  c.pts - o.pts AS dif_pts,
    c.pj   AS pj_calc,   o.pj   AS pj_oficial,
    c.gf   AS gf_calc,   o.gf   AS gf_oficial,
    c.gc   AS gc_calc,   o.gc   AS gc_oficial
FROM calidad.tabla_calculada c
FULL OUTER JOIN calidad.tabla_oficial o
    ON  o.season    = c.season
    AND o.equipo_id = c.equipo_id
WHERE c.equipo_id IS NULL
   OR o.equipo_id IS NULL
   OR c.pts IS DISTINCT FROM o.pts
   OR c.pj  IS DISTINCT FROM o.pj
   OR c.gf  IS DISTINCT FROM o.gf
   OR c.gc  IS DISTINCT FROM o.gc
ORDER BY season, equipo;