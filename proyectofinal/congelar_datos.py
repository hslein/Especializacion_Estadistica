"""Congela la TRM: la baja de datos.gov.co, la corta en una fecha fija y la guarda en esta carpeta.

Uso:  python congelar_datos.py
Fuente: Superintendencia Financiera de Colombia, datos.gov.co, conjunto 32sa-8pi3 (CC BY-SA 4.0).
"""
import hashlib
import io
from pathlib import Path

import pandas as pd
import requests

URL = "https://www.datos.gov.co/resource/32sa-8pi3.csv"
CORTE = "2026-12-12"   # última fecha de inicio de vigencia que entra en el análisis
DESTINO = Path(__file__).resolve().parent / "trm_congelada.csv"


def preparar(tabla: pd.DataFrame) -> pd.DataFrame:
    """Deja las fechas como AAAA-MM-DD, ordena y corta en CORTE."""
    for columna in ["vigenciadesde", "vigenciahasta"]:
        tabla[columna] = pd.to_datetime(tabla[columna]).dt.strftime("%Y-%m-%d")
    tabla = tabla[tabla["vigenciadesde"] <= CORTE].sort_values("vigenciadesde")
    return tabla[["vigenciadesde", "vigenciahasta", "valor", "unidad"]].reset_index(drop=True)


def main() -> None:
    # El portal entrega mil filas si no se le pide un límite.
    respuesta = requests.get(URL, params={"$limit": 50000, "$order": "vigenciadesde ASC"}, timeout=120)
    respuesta.raise_for_status()
    tabla = preparar(pd.read_csv(io.StringIO(respuesta.text)))
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    tabla.to_csv(DESTINO, index=False, lineterminator="\n")
    huella = hashlib.md5(DESTINO.read_bytes()).hexdigest()
    print(f"{len(tabla)} filas guardadas en {DESTINO}. MD5: {huella}")


if __name__ == "__main__":
    main()
