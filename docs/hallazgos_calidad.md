## Caso 2: Antofagasta vs Palestino (2022, fecha 27, fixture 828579)

- **Qué pasó:** partido suspendido (estadio cerrado por orden municipal). El Tribunal de
  Disciplina de la ANFP otorgó el triunfo a Palestino por 3-0.
- **En API-Football:**
  - `/fixtures` lo registra como "Match Finished" 0-3, con 0 eventos.
  - `/standings` NO lo cuenta (Palestino y Antofagasta con 29 partidos jugados).
- **Evidencia:** resolución del tribunal (prensa), sitios de resultados y 0 eventos en nuestros datos.
- **Conclusión:** la tabla de `/standings` de la API está incompleta para este caso.
  Nuestro cálculo refleja el fallo del tribunal.
- **Limitación:** la ANFP no publica en su web la tabla oficial 2022 (verificado el 16-12-2026).
- **Regla:** contar el partido en la tabla de posiciones; excluirlo de estadísticas de juego.
- **Alineaciones:** la API devuelve 2 registros de alineación, pero con formación,
  titulares y suplentes en NULL (no listas vacías). Tratar NULL y lista vacía como "sin alineación".
- **Gestión de datos Maestros** la API devuelve los nombres de los equipos sin tildes y sin ñ, implementar tabla de mapeo en la semana 6.