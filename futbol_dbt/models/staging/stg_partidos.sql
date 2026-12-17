with origen as (

    select * from {{ source('raw', 'fixtures') }}

),

limpio as (

    select
        fixture_id                                                  as partido_id,
        league_id                                                   as liga_id,
        season                                                      as temporada,
        (payload -> 'fixture' ->> 'date')::timestamptz              as fecha_hora_utc,
        payload -> 'league' ->> 'round'                             as ronda_texto,
        nullif(regexp_replace(payload -> 'league' ->> 'round', '\D', '', 'g'), '')::int
                                                                    as numero_fecha,
        payload -> 'fixture' -> 'status' ->> 'short'                as estado,
        (payload -> 'fixture' -> 'venue' ->> 'id')::int             as estadio_id,
        payload -> 'fixture' ->> 'referee'                          as arbitro,
        (payload -> 'teams' -> 'home' ->> 'id')::int                as equipo_local_id,
        (payload -> 'teams' -> 'away' ->> 'id')::int                as equipo_visita_id,
        (payload -> 'goals' ->> 'home')::int                        as goles_local,
        (payload -> 'goals' ->> 'away')::int                        as goles_visita,
        (payload -> 'score' -> 'halftime' ->> 'home')::int          as goles_local_1t,
        (payload -> 'score' -> 'halftime' ->> 'away')::int          as goles_visita_1t,
        cargado_en

    from origen

)

select * from limpio