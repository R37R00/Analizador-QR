
from pathlib import Path

import cv2
import numpy as np

def decode_qr(image_path: str) -> str | None:

    ruta_imagen = Path(image_path)

    if not ruta_imagen.is_file():
        raise FileNotFoundError(
            f"No se encontró el archivo de imagen: {ruta_imagen}"
        )

    import numpy as np

    # Leer los bytes de la imagen, incluso si la ruta contiene
    # caracteres especiales.

    # Comprobar que el archivo existe antes de leerlo.
    if not ruta_imagen.is_file():
        raise FileNotFoundError(
            f"No se encontró el archivo de imagen: {ruta_imagen}"
        )

    # Leer los bytes de la imagen.
    try:
        datos_imagen = np.fromfile(
            str(ruta_imagen),
            dtype=np.uint8,
        )
    except OSError as error:
        raise ValueError(
            f"No se pudo leer el archivo de imagen: {ruta_imagen}"
        ) from error

    # Evitar que OpenCV intente decodificar un búfer vacío.
    if datos_imagen.size == 0:
        raise ValueError(
            f"El archivo de imagen está vacío: {ruta_imagen}"
        )

    # Decodificar los bytes mediante OpenCV.
    imagen = cv2.imdecode(datos_imagen, cv2.IMREAD_COLOR)

    if imagen is None:
        raise ValueError(
            f"El archivo existe, pero no contiene una imagen válida "
            f"o no se pudo decodificar: {ruta_imagen}"
        )

    detector = cv2.QRCodeDetector()

    # Primer intento: decodificar un solo código QR.
    contenido, _, _ = detector.detectAndDecode(imagen)

    if contenido:
        return contenido

    # Segundo intento: buscar códigos QR mediante el método múltiple.
    detectados, contenidos, _, _ = detector.detectAndDecodeMulti(imagen)

    if detectados:
        for texto in contenidos:
            if texto:
                return texto

    return None


if __name__ == "__main__":
    ruta = input(
        "Introduce la ruta de la imagen del código QR: "
    ).strip().strip('"')

    try:
        resultado = decode_qr(ruta)

        if resultado is None:
            print(
                "No se detectó ningún código QR legible. "
                "Comprueba la imagen e inténtalo de nuevo."
            )
        else:
            print("Código QR decodificado correctamente.")
            print(f"Contenido extraído: {resultado}")

    except (FileNotFoundError, ValueError) as error:
        print(f"Error: {error}")
