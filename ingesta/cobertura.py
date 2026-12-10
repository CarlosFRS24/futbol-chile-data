import json
from pathlib import Path

CARPETA_RAW = Path("data/raw")
ID_PRIMERA = 265

# 1) Buscar el archivo de ligas más reciente
archivos = sorted(CARPETA_RAW.glob("ligas_chile_*.json"))
if not archivos:
    raise SystemExit("No hay archivos de ligas. Corre primero explorar.py")
ultimo = archivos[-1]
print(f"Leyendo {ultimo}\n")

# 2) Cargar el JSON desde el archivo (0 consultas a la API)
with open(ultimo, encoding="utf-8") as f:
    datos = json.load(f)

# 3) Encontrar la Primera División dentro de la lista
primera = next(item for item in datos["response"] if item["league"]["id"] == ID_PRIMERA)

# 4) Mostrar la cobertura de cada temporada
print(f"{'Año':<6}{'Eventos':<9}{'Alineac.':<10}{'Stats partido':<15}{'Stats jugador':<15}{'Tabla':<7}{'Jugadores'}")
for temporada in primera["seasons"]:
    c = temporada["coverage"]
    fx = c["fixtures"]
    print(
        f"{temporada['year']:<6}"
        f"{str(fx['events']):<9}"
        f"{str(fx['lineups']):<10}"
        f"{str(fx['statistics_fixtures']):<15}"
        f"{str(fx['statistics_players']):<15}"
        f"{str(c['standings']):<7}"
        f"{c['players']}"
    )