
import ipaddress
import re
from urllib.parse import urlsplit


def analizar_url(url: str) -> dict:
    """
    Analiza una URL mediante reglas estáticas.

    No visita la URL ni realiza conexiones a Internet.
    Los indicadores encontrados no confirman por sí solos
    que el destino sea malicioso.
    """
    indicadores = []

    url = url.strip()

    if not url:
        return {
            "url": url,
            "nivel_riesgo": "No evaluable",
            "indicadores": ["La URL está vacía."]
        }

    if len(url) > 200:
        indicadores.append(
            "La URL es inusualmente larga."
        )

    try:
        partes = urlsplit(url)

        if partes.scheme.lower() not in ("http", "https"):
            indicadores.append(
                "El esquema no es HTTP ni HTTPS."
            )

        if not partes.hostname:
            indicadores.append(
                "No se pudo identificar el nombre del host."
            )
        else:
            host = partes.hostname.lower()

            # Detectar direcciones IP utilizadas como destino.
            try:
                ipaddress.ip_address(host)
                indicadores.append(
                    "El destino utiliza una dirección IP en lugar de un dominio."
                )
            except ValueError:
                pass

            # Detectar nombres de dominio con codificación Punycode.
            if "xn--" in host:
                indicadores.append(
                    "El dominio contiene Punycode; conviene revisar posibles "
                    "caracteres visualmente similares."
                )

            # Detectar credenciales incluidas en la URL.
            if partes.username is not None or partes.password is not None:
                indicadores.append(
                    "La URL contiene información de usuario o contraseña."
                )

            # Detectar puertos explícitos poco habituales.
            try:
                puerto = partes.port
                if puerto is not None and puerto not in (80, 443):
                    indicadores.append(
                        f"La URL especifica un puerto no habitual: {puerto}."
                    )
            except ValueError:
                indicadores.append(
                    "La URL contiene un número de puerto inválido."
                )

            # Buscar términos que pueden aparecer en enlaces de phishing.
            patrones_sospechosos = (
                r"login",
                r"verify",
                r"verification",
                r"account",
                r"password",
                r"secure",
                r"payment",
                r"wallet",
            )

            texto_url = (host + partes.path + "?" + partes.query).lower()

            encontrados = [
                patron
                for patron in patrones_sospechosos
                if re.search(patron, texto_url)
            ]

            if encontrados:
                indicadores.append(
                    "La URL contiene términos que pueden aparecer en "
                    "páginas de autenticación o pago: "
                    + ", ".join(encontrados)
                    + "."
                )

    except ValueError:
        indicadores.append(
            "No se pudo interpretar correctamente la URL."
        )

    if indicadores:
        nivel = "Revisión necesaria"
    else:
        nivel = "Sin indicadores detectados por las reglas actuales"

    return {
        "url": url,
        "nivel_riesgo": nivel,
        "indicadores": indicadores
    }


if __name__ == "__main__":
    url_prueba = input(
        "Introduce la URL extraída del código QR: "
    ).strip()

    resultado = analizar_url(url_prueba)

    print("\n--- Resultado del análisis ---")
    print(f"URL analizada: {resultado['url']}")
    print(f"Resultado: {resultado['nivel_riesgo']}")

    if resultado["indicadores"]:
        print("\nIndicadores encontrados:")
        for indicador in resultado["indicadores"]:
            print(f"- {indicador}")
    else:
        print(
            "\nNo se detectaron indicadores según las reglas configuradas."
        )
