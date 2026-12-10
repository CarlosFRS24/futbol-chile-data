from api import consultar, guardar_raw

# 1) Consultar ligas de Chile (-1 consulta)
ligas = consultar("leagues", params={"country": "Chile"})
ruta = guardar_raw(ligas, "ligas_chile")
print(f"Guardado en {ruta} - {ligas['results']} ligas encontradas\n")

# 2) Mostrar un resumen: id, nombre, tipo y seasons disponibles
for item in ligas["response"]:
    liga = item["league"]
    temporadas = [t["year"] for t in item["seasons"]]
    print(f"{liga['id']:>5} | {liga['name']:<30} | {liga['type']:<6} | {temporadas}")


