
from pathlib import Path
from uuid import uuid4

from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

from event_logger import guardar_evento
from qr_decoder import decode_qr
from url_analyzer import analizar_url


# Configuración principal de la aplicación
DIRECTORIO_PROYECTO = Path(__file__).resolve().parent
DIRECTORIO_SUBIDAS = DIRECTORIO_PROYECTO / "evidencias"

EXTENSIONES_PERMITIDAS = {".png", ".jpg", ".jpeg", ".webp"}
TAMANO_MAXIMO = 5 * 1024 * 1024  # 5 MB

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = TAMANO_MAXIMO


@app.route("/", methods=["GET"])
def inicio():
    """Muestra la página principal del analizador QR."""
    return render_template("index.html")



@app.route("/analizar", methods=["POST"])
def analizar():
    """Recibe una imagen, analiza el QR y muestra el resultado."""

    archivo = request.files.get("imagen")

    if archivo is None or not archivo.filename:
        return render_template(
            "index.html",
            error="Selecciona una imagen QR antes de continuar."
        ), 400

    nombre_original = secure_filename(archivo.filename)
    extension = Path(nombre_original).suffix.lower()

    if extension not in EXTENSIONES_PERMITIDAS:
        return render_template(
            "index.html",
            error="Formato no permitido. Usa PNG, JPG, JPEG o WEBP."
        ), 400

    DIRECTORIO_SUBIDAS.mkdir(parents=True, exist_ok=True)
    ruta_imagen = DIRECTORIO_SUBIDAS / f"{uuid4().hex}{extension}"

    try:
        archivo.save(ruta_imagen)

        # Decodificar el QR sin visitar su contenido.
        contenido_qr = decode_qr(str(ruta_imagen))

        if contenido_qr is None:
            guardar_evento(
                ruta_imagen,
                estado="QR_no_legible"
            )

            return render_template(
                "index.html",
                error="No se encontró un código QR legible en la imagen."
            ), 400

        # Analizar el contenido extraído.
        resultado = analizar_url(contenido_qr)

        # Registrar el análisis completado.
        guardar_evento(
            ruta_imagen,
            estado="Completado",
            resultado=resultado
        )

        return render_template(
            "index.html",
            resultado=resultado
        )

    except (OSError, ValueError) as error:
        guardar_evento(
            ruta_imagen,
            estado="Error",
            error=str(error)
        )

        app.logger.warning(
            "No se pudo procesar la imagen: %s",
            error
        )

        return render_template(
            "index.html",
            error="El archivo no contiene una imagen válida o no pudo procesarse."
        ), 400

    except Exception:
        guardar_evento(
            ruta_imagen,
            estado="Error",
            error="Error interno durante el análisis."
        )

        app.logger.exception(
            "Error inesperado durante el análisis QR."
        )

        return render_template(
            "index.html",
            error="Ocurrió un error interno durante el análisis."
        ), 500


@app.errorhandler(413)
def solicitud_demasiado_grande(error):
    """Informa cuando una carga supera el límite permitido."""
    return render_template(
        "index.html",
        error="El archivo supera el límite permitido de 5 MiB."
    ), 413


if __name__ == "__main__":
    app.run(debug=True, use_reloader = False)