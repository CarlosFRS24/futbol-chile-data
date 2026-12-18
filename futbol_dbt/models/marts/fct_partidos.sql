with partidos as (

    select * from {{ ref('stg_partidos') }}

),

excepciones as (

    select * from {{ ref('excepciones_partidos') }}

),

unido as (

    select
        p.partido_id,
        p.temporada,
        p.numero_fecha,
        p.fecha_hora_utc,
        (p.fecha_hora_utc at time zone 'America/Santiago')::date     as fecha_local,
        p.estadio_id,
        p.equipo_local_id,
        p.equipo_visita_id,
        p.arbitro,
        p.estado,

        -- Resultado en cancha: NULL si el partido no se jugó
        case when e.tipo_excepcion = 'no_jugado_resultado_administrativo'
             then null else p.goles_local end                          as goles_local_cancha,
        case when e.tipo_excepcion = 'no_jugado_resultado_administrativo'
             then null else p.goles_visita end                         as goles_visita_cancha,

        -- Resultado oficial: el del tribunal si existe, si no el de la API
        coalesce(split_part(e.resultado_oficial, '-', 1)::int, p.goles_local)   as goles_local_oficial,
        coalesce(split_part(e.resultado_oficial, '-', 2)::int, p.goles_visita)  as goles_visita_oficial,

        e.partido_id is not null                                       as tiene_excepcion,
        e.tipo_excepcion

    from partidos p
    left join excepciones e on e.partido_id = p.partido_id

),

final as (

    select
        *,
        case
            when goles_local_oficial > goles_visita_oficial then 'L'
            when goles_local_oficial < goles_visita_oficial then 'V'
            else 'E'
        end                                                            as resultado_oficial,
        goles_local_oficial + goles_visita_oficial                     as total_goles_oficial
    from unido

)

select * from final