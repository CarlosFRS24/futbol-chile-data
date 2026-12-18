with origen as (

    select * from {{ source('raw', 'fixtures') }}

),

locales as (

    select
        fixture_id                                          as partido_id,
        season                                              as temporada,
        (payload -> 'fixture' ->> 'date')::timestamptz      as fecha_hora_utc,
        'local'                                             as condicion,
        (payload -> 'teams' -> 'home' ->> 'id')::int        as equipo_id,
        payload -> 'teams' -> 'home' ->> 'name'             as equipo_nombre,
        payload -> 'teams' -> 'home' ->> 'logo'             as equipo_logo_url,
        (payload -> 'teams' -> 'away' ->> 'id')::int        as rival_id,
        (payload -> 'goals' ->> 'home')::int                as goles_favor,
        (payload -> 'goals' ->> 'away')::int                as goles_contra
    from origen

),

visitas as (

    select
        fixture_id,
        season,
        (payload -> 'fixture' ->> 'date')::timestamptz,
        'visita',
        (payload -> 'teams' -> 'away' ->> 'id')::int,
        payload -> 'teams' -> 'away' ->> 'name',
        payload -> 'teams' -> 'away' ->> 'logo',
        (payload -> 'teams' -> 'home' ->> 'id')::int,
        (payload -> 'goals' ->> 'away')::int,
        (payload -> 'goals' ->> 'home')::int
    from origen

)

select
    partido_id || '-' || condicion   as participacion_id,
    *
from (
    select * from locales
    union all
    select * from visitas
) as todas