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
    -- Cada partido visto desde el local...
    SELECT season, local_id AS equipo_id, local AS equipo,
           goles_local AS gf, goles_visita AS gc
    FROM partidos
    UNION ALL
    -- ...y desde la visita
    SELECT season, visita_id, visita,
           goles_visita, goles_local
    FROM partidos
)

SELECT
    season,
    equipo_id,
    equipo,
    COUNT(*)                                      AS pj,
    SUM(CASE WHEN gf > gc THEN 1 ELSE 0 END)      AS pg,
    SUM(CASE WHEN gf = gc THEN 1 ELSE 0 END)      AS pe,
    SUM(CASE WHEN gf < gc THEN 1 ELSE 0 END)      AS pp,
    SUM(gf)                                       AS gf,
    SUM(gc)                                       AS gc,
    SUM(gf - gc)                                  AS dif,
    SUM(CASE WHEN gf > gc THEN 3
             WHEN gf = gc THEN 1
             ELSE 0 END)                          AS pts
FROM por_equipo
GROUP BY season, equipo_id, equipo
ORDER BY season, pts DESC, dif DESC, gf DESC;