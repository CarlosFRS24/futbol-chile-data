with origen as (

    select * from {{ source('raw', 'fixture_details') }}

),

eventos as (

    select
        d.fixture_id || '-' || e.posicion                          as evento_id,
        d.fixture_id                                               as partido_id,
        e.posicion                                                 as orden_evento,
        (e.evento -> 'time' ->> 'elapsed')::int                    as minuto,
        (e.evento -> 'time' ->> 'extra')::int                      as minuto_adicional,
        (e.evento -> 'team' ->> 'id')::int                         as equipo_id,
        (e.evento -> 'player' ->> 'id')::int                       as jugador_id,
        e.evento -> 'player' ->> 'name'                            as jugador_nombre,
        (e.evento -> 'assist' ->> 'id')::int                       as asistente_id,
        e.evento -> 'assist' ->> 'name'                            as asistente_nombre,
        e.evento ->> 'type'                                        as tipo,
        e.evento ->> 'detail'                                      as detalle

    from origen d
    cross join lateral jsonb_array_elements(d.payload -> 'events')
        with ordinality as e(evento, posicion)

)

select * from eventos