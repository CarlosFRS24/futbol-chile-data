from api import consultar, guardar_raw, ErrorAPI

ID_PRIMERA = 265
TEMPORADAS = [2021, 2020, 2019, 2018]   # gasta hasta 4 consultas   # gasta hasta 5 consultas

permitidas = []
bloqueadas = []

for anio in TEMPORADAS:
    try:
        datos = consultar("fixtures", params={"league": ID_PRIMERA, "season": anio})
        ruta = guardar_raw(datos, f"partidos_primera_{anio}")
        print(f"{anio}: OK — {datos['results']} partidos guardados en {ruta}")
        permitidas.append(anio)
    except ErrorAPI as error:
        print(f"{anio}: BLOQUEADA — {error}")
        bloqueadas.append(anio)

print(f"\nPermitidas: {permitidas}")
print(f"Bloqueadas: {bloqueadas}")