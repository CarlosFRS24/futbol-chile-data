-- Regla: en cada partido con detalle descargado, la cantidad de eventos de gol
-- debe ser igual al total del marcador.
-- Se excluyen las excepciones documentadas en el seed excepciones_partidos.

with goles_por_eventos as (

    select partido_id, count(*) as goles_eventos
    from {{ ref('stg_eventos') }}
    where tipo = 'Goal'
    group by partido_id

),

partidos_con_detalle as (

    select p.*
    from {{ ref('stg_partidos') }} p
    where exists (
        select 1
        from {{ source('raw', 'fixture_details') }} d
        where d.fixture_id = p.partido_id
    )

)

select
    p.partido_id,
    p.goles_local + p.goles_visita      as goles_marcador,
    coalesce(g.goles_eventos, 0)        as goles_eventos
from partidos_con_detalle p
left join goles_por_eventos g on g.partido_id = p.partido_id
where coalesce(g.goles_eventos, 0) <> p.goles_local + p.goles_visita
  and p.partido_id not in (
      select partido_id from {{ ref('excepciones_partidos') }}
  )