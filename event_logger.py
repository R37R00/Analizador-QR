
import hashlib
import json
import uuid

from datetime import datetime, timezone
from pathlib import Path


DIRECTORIO_PROYECTO = Path(__file__).resolve().parent
DIRECTORIO_REGISTROS = DIRECTORIO_PROYECTO / "logs"
VERSION_REGLAS = "1.0"


def calcular_sha256(ruta_archivo: Path) -> str:
    """Calcula el hash SHA-256 de un archivo."""
    sha256 = hashlib.sha256()

    with ruta_archivo.open("rb") as archivo:
        for bloque in iter(lambda: archivo.read(65536), b""):
            sha256.update(bloque)

    return sha256.hexdigest()


def guardar_evento(
    ruta_imagen: str | Path,
    estado: str,
    resultado: dict | None = None,
    error: str | None = None,
) -> Path:
    """
    Guarda un registro JSON de un análisis QR.

    El registro documenta el procesamiento realizado.
    No constituye por sí solo una cadena de custodia completa.
    """
    ruta = Path(ruta_imagen)

    # Crear la carpeta de registros si todavía no existe.
    DIRECTORIO_REGISTROS.mkdir(parents=True, exist_ok=True)

    # Calcular el hash si el archivo existe y puede leerse.
    hash_imagen = None

    if ruta.is_file():
        try:
            hash_imagen = calcular_sha256(ruta)
        except OSError:
            hash_imagen = None

    # Preparar los datos del evento.
    evento = {
        "version_esquema": "1.0",
        "id_evento": str(uuid.uuid4()),
        "fecha_hora_utc": datetime.now(timezone.utc).isoformat(),
        "tipo_evento": "analisis_qr",
        "estado": estado,
        "imagen": {
            "nombre_archivo": ruta.name,
            "sha256": hash_imagen,
        },
        "analisis": {
            "version_reglas": VERSION_REGLAS,
            "contenido_extraido": (
                resultado.get("url") if resultado else None
            ),
            "evaluacion": (
                resultado.get("nivel_riesgo") if resultado else None
            ),
            "indicadores": (
                resultado.get("indicadores", []) if resultado else []
            ),
        },
        "error": error,
    }

    # Generar un nombre único para evitar sobrescribir registros.
    nombre_registro = (
        f"{datetime.now(timezone.utc):%Y%m%dT%H%M%S}_"
        f"{evento['id_evento']}.json"
    )

    ruta_registro = DIRECTORIO_REGISTROS / nombre_registro

    # Guardar el evento en formato JSON legible.
    with ruta_registro.open("x", encoding="utf-8") as archivo:
        json.dump(
            evento,
            archivo,
            ensure_ascii=False,
            indent=4,
        )

    return ruta_registro
