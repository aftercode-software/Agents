import importlib.util
import tempfile
import unittest
import zipfile
from datetime import date
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/informes-mantenimiento/scripts/filtrar_whatsapp.py"
spec = importlib.util.spec_from_file_location("filtrar_whatsapp", SCRIPT)
modulo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo)

ANDROID = """30/9/2026, 18:00 - Cliente: Mensaje de septiembre
1/10/2026, 09:15 - Los mensajes y las llamadas están cifrados de extremo a extremo.
1/10/2026, 09:16 - Cliente: Hola, ¿pueden cambiar el banner?
Tiene que decir "Promo octubre"
15/10/2026, 13:05 - Matías: Listo, banner actualizado
15/10/2026, 13:06 - Matías: IMG-20261015-WA0001.jpg (archivo adjunto)
31/10/2026, 23:59 - Cliente: Gracias
1/11/2026, 00:00 - Cliente: Mensaje de noviembre
"""

IOS = """‎[01/10/26, 9:16:02 a. m.] Cliente: Falla el formulario de contacto
[03/10/26, 6:40:10 p. m.] Matías: Corregido
‎[03/10/26, 6:41:00 p. m.] Matías: ‎<adjunto: 00000012-PHOTO-2026-10-03-18-41-00.jpg>
[02/11/26, 10:00:00 a. m.] Cliente: Fuera de rango
"""


class FiltrarWhatsappTest(unittest.TestCase):
    octubre = (date(2026, 10, 1), date(2026, 10, 31))

    def test_android_filtra_inclusive_y_une_lineas(self):
        seleccion = modulo.filtrar(ANDROID, *self.octubre)
        self.assertEqual([m["fecha"][:10] for m in seleccion],
                         ["2026-10-01", "2026-10-01", "2026-10-15", "2026-10-15", "2026-10-31"])
        self.assertIsNone(seleccion[0]["autor"])
        self.assertIn("Promo octubre", seleccion[1]["texto"])
        self.assertEqual(seleccion[3]["adjuntos"], ["IMG-20261015-WA0001.jpg"])

    def test_ios_am_pm_e_invisibles(self):
        seleccion = modulo.filtrar(IOS, *self.octubre)
        self.assertEqual(len(seleccion), 3)
        self.assertEqual(seleccion[0]["fecha"], "2026-10-01 09:16:02")
        self.assertEqual(seleccion[1]["fecha"], "2026-10-03 18:40:10")
        self.assertEqual(seleccion[2]["adjuntos"], ["00000012-PHOTO-2026-10-03-18-41-00.jpg"])

    def test_detecta_mes_dia(self):
        texto = "10/25/26, 14:00 - Cliente: formato estadounidense\n"
        self.assertEqual(modulo.filtrar(texto, *self.octubre)[0]["fecha"], "2026-10-25 14:00:00")

    def test_zip_en_memoria_y_extraccion_segura(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = Path(carpeta) / "chat.zip"
            with zipfile.ZipFile(ruta, "w") as archivo:
                archivo.writestr("Chat de WhatsApp con Cliente.txt", ANDROID)
                archivo.writestr("../IMG-20261015-WA0001.jpg", b"imagen")
            texto, nombres = modulo.leer_chat(ruta)
            self.assertIn("banner", texto)
            destino = Path(carpeta) / "adjuntos"
            extraidos, faltantes = modulo.extraer_adjuntos(ruta, ["IMG-20261015-WA0001.jpg", "otro.jpg"], destino)
            self.assertEqual([Path(e).parent for e in extraidos], [destino])
            self.assertEqual(faltantes, ["otro.jpg"])


if __name__ == "__main__":
    unittest.main()
