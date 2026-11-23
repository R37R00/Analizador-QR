
from pathlib import Path

import qr_decoder
from event_logger import guardar_evento
from qr_decoder import decode_qr
from url_analyzer import analizar_url


def main():
    """Coordina la decodificación, el análisis y el registro del QR."""

    print("=" * 55)
    print("       ANALIZADOR DE SEGURIDAD DE CÓDIGOS QR")
    print("=" * 55)

    ruta_ingresada = input(
        "\nIntroduce la ruta de la imagen QR: "
    ).strip().strip('"')

    ruta_imagen = Path(ruta_ingresada)

    if not ruta_imagen.is_absolute():
        ruta_imagen = Path(__file__).resolve().parent / ruta_imagen

    try:
        # Paso 1: decodificar el código QR.
        print("\n[1/3] Decodificando el código QR...")

        contenido = decode_qr(str(ruta_imagen))

        if contenido is None:
            print("No se encontró un código QR legible.")

            ruta_registro = guardar_evento(
                ruta_imagen=ruta_imagen,
                estado="QR_no_legible",
                error="No se encontró un código QR legible en la imagen.",
            )

            print(f"Registro guardado en: {ruta_registro}")
            return

        print("Código QR decodificado correctamente.")
        print(f"Contenido extraído: {contenido}")

        # Paso 2: analizar el contenido sin visitar la URL.
        print("\n[2/3] Analizando el contenido...")

        resultado = analizar_url(contenido)

        # Registrar el análisis completado.
        ruta_registro = guardar_evento(
            ruta_imagen=ruta_imagen,
            estado="Completado",
            resultado=resultado,
        )

        print(f"Registro guardado en: {ruta_registro}")

        # Paso 3: mostrar el resultado.
        print("\n[3/3] Resultado del análisis")
        print("-" * 55)
        print(f"Contenido: {resultado['url']}")
        print(f"Evaluación: {resultado['nivel_riesgo']}")

        if resultado["indicadores"]:
            print("\nIndicadores encontrados:")

            for indicador in resultado["indicadores"]:
                print(f"  - {indicador}")
        else:
            print(
                "\nNo se detectaron indicadores según las reglas "
                "configuradas."
            )

        print(
            "\nNota: este resultado no garantiza que el destino sea seguro."
        )

    except (FileNotFoundError, ValueError) as error:
        print(f"\nError durante el procesamiento: {error}")

        try:
            ruta_registro = guardar_evento(
                ruta_imagen=ruta_imagen,
                estado="Error",
                error=str(error),
            )
            print(f"Registro del error guardado en: {ruta_registro}")

        except OSError as error_registro:
            print(
                "No se pudo guardar el registro del error: "
                f"{error_registro}"
            )

    except Exception as error:
        print(
            "\nSe produjo un error inesperado: "
            f"{type(error).__name__}: {error}"
        )

        try:
            ruta_registro = guardar_evento(
                ruta_imagen=ruta_imagen,
                estado="Error",
                error=f"{type(error).__name__}: {error}",
            )
            print(f"Registro del error guardado en: {ruta_registro}")

        except OSError as error_registro:
            print(
                "No se pudo guardar el registro del error: "
                f"{error_registro}"
            )


if __name__ == "__main__":
    main()
