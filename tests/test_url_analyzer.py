
import unittest

from url_analyzer import analizar_url


class TestAnalizarURL(unittest.TestCase):

    def test_url_legitima_sin_indicadores_conocidos(self):
        resultado = analizar_url("https://tryhackme.com/p/R37R00")

        self.assertEqual(
            resultado["nivel_riesgo"],
            "Sin indicadores detectados por las reglas actuales",
        )
        self.assertEqual(resultado["indicadores"], [])

    def test_url_vacia(self):
        resultado = analizar_url("   ")

        self.assertEqual(resultado["nivel_riesgo"], "No evaluable")
        self.assertTrue(resultado["indicadores"])

    def test_destino_con_direccion_ip(self):
        resultado = analizar_url("http://192.0.2.10/inicio")

        self.assertTrue(
            any("dirección IP" in indicador
                for indicador in resultado["indicadores"]),
            resultado["indicadores"],
        )

    def test_esquema_distinto_de_http_https(self):
        resultado = analizar_url("ftp://example.com/archivo")

        self.assertTrue(
            any("esquema no es HTTP ni HTTPS" in indicador
                for indicador in resultado["indicadores"]),
            resultado["indicadores"],
        )

    def test_termino_sospechoso_en_la_url(self):
        resultado = analizar_url("https://example.com/verify-account")

        self.assertTrue(
            any("verify" in indicador
                for indicador in resultado["indicadores"]),
            resultado["indicadores"],
        )

    def test_dominio_con_punycode(self):
        resultado = analizar_url("https://xn--e1afmkfd.example/")

        self.assertTrue(
            any("Punycode" in indicador
                for indicador in resultado["indicadores"]),
            resultado["indicadores"],
        )

    def test_credenciales_en_la_url(self):
        resultado = analizar_url(
            "https://usuario:clave@example.com/"
        )

        self.assertTrue(
            any("contraseña" in indicador
                for indicador in resultado["indicadores"]),
            resultado["indicadores"],
        )

    def test_puerto_no_habitual(self):
        resultado = analizar_url("https://example.com:8443/")

        self.assertTrue(
            any("puerto no habitual" in indicador
                for indicador in resultado["indicadores"]),
            resultado["indicadores"],
        )

    def test_puerto_invalido(self):
        resultado = analizar_url("https://example.com:abc/")

        self.assertTrue(
            any("puerto inválido" in indicador
                for indicador in resultado["indicadores"]),
            resultado["indicadores"],
        )

    def test_url_muy_larga(self):
        url = "https://example.com/" + ("a" * 201)
        resultado = analizar_url(url)

        self.assertTrue(
            any("inusualmente larga" in indicador
                for indicador in resultado["indicadores"]),
            resultado["indicadores"],
        )

    def test_acortador_configurado(self):
        resultado = analizar_url("https://qr.fm/H6nOrp")

        self.assertTrue(
            any(
                "acortador de URL conocido" in indicador
                for indicador in resultado["indicadores"]
            ),
            resultado["indicadores"],
        )

    def test_dominio_que_contiene_nombre_de_acortador(self):
        resultado = analizar_url(
            "https://qr.fm.example.com/abc123"
        )

        self.assertFalse(
            any(
                "acortador de URL conocido" in indicador
                for indicador in resultado["indicadores"]
            ),
            resultado["indicadores"],
        )

    def test_ruta_corta_en_dominio_no_configurado(self):
        resultado = analizar_url("https://example.com/a8X2")

        self.assertTrue(
            any(
                "ruta corta" in indicador
                for indicador in resultado["indicadores"]
            ),
            resultado["indicadores"],
        )


if __name__ == "__main__":
    unittest.main()