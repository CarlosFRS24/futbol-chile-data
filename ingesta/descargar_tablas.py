from psycopg.types.json import Jsonb

from api import consultar, guardar_raw
from db import conectar
from ejecuciones import iniciar_ejecucion, finalizar_ejecucion
from registro import obtener_logger

PROCESO = "descargar_tablas"
ID_PRIMERA = 265
TEMPORADAS = [2022, 2023, 2024]   # gasta 3 consultas

log = obtener_logger(PROCESO)

SQL_UPSERT = """
    INSERT INTO raw.standings (league_id, season, payload, archivo_origen)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT (league_id, season) DO UPDATE
    SET payload        = EXCLUDED.payload,
        archivo_origen = EXCLUDED.archivo_origen,
        cargado_en     = now()
"""


def ejecutar(progreso):
    for anio in TEMPORADAS:
        datos = consultar("standings", params={"league": ID_PRIMERA, "season": anio})
        ruta = guardar_raw(datos, f"tabla_primera_{anio}")

        if not datos["response"]:
            log.warning("Temporada %s: la API no devolvió tabla", anio)
            continue

        with conectar() as conn:
            conn.execute(SQL_UPSERT, (ID_PRIMERA, anio, Jsonb(datos["response"][0]), ruta.name))
        progreso["insertados"] += 1
        log.info("Temporada %s: tabla guardada", anio)


if __name__ == "__main__":
    progreso = {"insertados": 0}
    ejecucion_id = iniciar_ejecucion(PROCESO)
    try:
        ejecutar(progreso)
    except (Exception, KeyboardInterrupt) as error:
        log.exception("La ejecución %s falló", ejecucion_id)
        finalizar_ejecucion(ejecucion_id, "error", progreso["insertados"], repr(error))
        raise SystemExit(1)
    else:
        finalizar_ejecucion(ejecucion_id, "ok", progreso["insertados"])
        log.info("Fin: %s tablas guardadas", progreso["insertados"])