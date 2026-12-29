"""Trae los datos actualizados desde la planilla pública de Google Sheets.

La tarea programada de Claude escribe, en la hoja "datos", una fila por dataset:
columna A = nombre del dataset, columna B = CSV completo. Este script descarga la
hoja como CSV (sin claves: la planilla es pública con enlace) y reemplaza
data/<dataset>.csv por el contenido de la columna B cuando no está vacía.
Si la descarga falla, se usan los CSV que ya están en el repo.
"""
import csv
import io
import re
import sys
import urllib.request
from pathlib import Path

SHEET_ID = "1-cf-Upg6RNcmhJJ8l8J9-S06FfPShSYkPi15ah8kTQs"
URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/export?format=csv&gid=0"
DATA = Path(__file__).parent / "data"
NOMBRE_OK = re.compile(r"^[a-z0-9_]+$")


def main() -> int:
    try:
        with urllib.request.urlopen(URL, timeout=60) as r:
            texto = r.read().decode("utf-8")
    except Exception as exc:  # noqa: BLE001
        print(f"AVISO: no se pudo descargar la planilla ({exc}); uso los CSV del repo")
        return 0
    filas = list(csv.reader(io.StringIO(texto)))
    cambiados = []
    for fila in filas[1:]:
        if len(fila) < 2 or not fila[1].strip():
            continue
        nombre = fila[0].strip()
        destino = DATA / f"{nombre}.csv"
        if not NOMBRE_OK.match(nombre) or not destino.exists():
            print(f"AVISO: dataset desconocido '{nombre}', lo salteo")
            continue
        contenido = fila[1]
        # Control mínimo: misma cabecera que el CSV del repo.
        cab_nueva = next(csv.reader(io.StringIO(contenido)), [])
        cab_repo = next(csv.reader(io.StringIO(destino.read_text(encoding="utf-8"))), [])
        if cab_nueva != cab_repo:
            print(f"AVISO: '{nombre}' trae otras columnas ({cab_nueva}); lo salteo")
            continue
        destino.write_text(contenido if contenido.endswith("\n") else contenido + "\n", encoding="utf-8")
        cambiados.append(nombre)
    print("Datos desde la planilla:", ", ".join(cambiados) if cambiados else "ninguno")
    return 0


if __name__ == "__main__":
    sys.exit(main())
