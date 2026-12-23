
import json
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
CONFIG_FILE = PROJECT_DIR / "config" / "shorteners.json"


def cargar_acortadores() -> set[str]:
    """
    Carga los dominios de acortadores desde un archivo JSON local.

    No realiza conexiones de red.
    """
    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as archivo:
            configuracion = json.load(archivo)
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError(
            f"No se pudo cargar la configuración de acortadores: {error}"
        ) from error

    if not isinstance(configuracion, dict):
        raise ValueError("La configuración debe ser un objeto JSON.")

    dominios = configuracion.get("dominios")

    if not isinstance(dominios, list):
        raise ValueError(
            "La configuración debe contener una lista llamada 'dominios'."
        )

    resultado = set()

    for dominio in dominios:
        if not isinstance(dominio, str):
            raise ValueError("Todos los dominios deben ser texto.")

        dominio = dominio.strip().lower().rstrip(".")

        if not dominio or "/" in dominio or ":" in dominio:
            raise ValueError(f"Dominio de acortador inválido: {dominio!r}")

        resultado.add(dominio)

    return resultado
