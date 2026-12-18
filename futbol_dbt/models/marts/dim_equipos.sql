with participaciones as (

    select * from {{ ref('stg_participaciones') }}

),

version_mas_reciente as (

    select distinct on (equipo_id)
        equipo_id,
        equipo_nombre,
        equipo_logo_url,
        fecha_hora_utc as ultima_aparicion
    from participaciones
    order by equipo_id, fecha_hora_utc desc

),

temporadas as (

    select
        equipo_id,
        min(temporada)               as primera_temporada,
        max(temporada)               as ultima_temporada,
        count(distinct temporada)    as temporadas_en_primera
    from participaciones
    group by equipo_id

)

select
    v.equipo_id,
    v.equipo_nombre,
    v.equipo_logo_url,
    t.primera_temporada,
    t.ultima_temporada,
    t.temporadas_en_primera
from version_mas_reciente v
join temporadas t using (equipo_id)