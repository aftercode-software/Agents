"""Tests for the pure helpers of the edicion-reels scripts (no ffmpeg or whisper needed)."""

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "edicion-reels" / "scripts"))
import herramientas  # noqa: E402
import montar  # noqa: E402
import preparar  # noqa: E402
import subtitulos  # noqa: E402


class SubtitulosTest(unittest.TestCase):
    def test_agrupa_de_a_tres_y_corta_en_puntuacion(self):
        palabras = [[0, .2, "Te"], [.2, .4, "cotizaron?"], [.5, .7, "Desconfiá"], [.7, .9, "y"], [.9, 1.0, "te"], [1.0, 1.2, "cuento"]]
        grupos = subtitulos.agrupar(palabras, 3)
        self.assertEqual([[p[2] for p in g] for g in grupos], [["Te", "cotizaron?"], ["Desconfiá", "y", "te"], ["cuento"]])

    def test_claves_en_magenta_y_vuelta_al_color_de_la_pastilla(self):
        linea = subtitulos.eventos([[1.5, 2.0, "sistema"], [2.0, 2.25, "nuevo"]], {"Sistema"}, "pastilla")[0]
        self.assertIn("0:00:01.50,0:00:02.40", linea)
        self.assertIn("{\\c&H700CF3&}SISTEMA{\\c&H1D1616&} NUEVO", linea)

    def test_reemplazo_de_tramo(self):
        palabras = [[1.0, 1.2, "Primero,"], [1.2, 1.4, "y"], [1.4, 2.0, "coordenar."], [3.0, 3.5, "Listo"]]
        salida = subtitulos.reemplazar(palabras, [{"desde": 1.0, "hasta": 1.9, "texto": "Primero, hay que ordenar."}])
        self.assertEqual([p[2] for p in salida], ["Primero,", "hay", "que", "ordenar.", "Listo"])
        self.assertAlmostEqual(salida[0][0], 1.0)
        self.assertAlmostEqual(salida[3][1], 2.0)

    def test_no_junta_palabras_de_cortes_distintos(self):
        palabras = [[0, .3, "usuarios", 4], [.3, .5, "Si", 5], [.5, .7, "tenés", 5]]
        self.assertEqual([[p[2] for p in g] for g in subtitulos.agrupar(palabras, 3)], [["usuarios"], ["Si", "tenés"]])

    def test_une_bloques_que_duran_un_instante(self):
        palabras = [[0.0, 0.05, "Si"], [0.05, 0.08, "querés"], [0.08, 0.1, "tu"], [0.1, 0.5, "app"], [0.5, 0.9, "ya."]]
        self.assertEqual([[p[2] for p in g] for g in subtitulos.agrupar(palabras, 3)], [["Si", "querés", "tu", "app", "ya."]])

    def test_correcciones(self):
        self.assertEqual(subtitulos.corregir([[0, 1, "necesitas."]], {"necesitas.": "necesitás."})[0][2], "necesitás.")


class TranscripcionTest(unittest.TestCase):
    def test_srt_ida_y_vuelta_ignora_cues_vacias(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "a.srt"
            ruta.write_text("1\n00:00:00,000 --> 00:00:00,020\n\n2\n00:00:00,020 --> 00:00:00,170\n¿Te\n", encoding="utf-8")
            self.assertEqual(herramientas.leer_srt(ruta), [(0.02, 0.17, "¿Te")])
            ruta.write_text(preparar.escribir_srt([(62.5, 63.25, "hola")]), encoding="utf-8")
            self.assertEqual(herramientas.leer_srt(ruta), [(62.5, 63.25, "hola")])


class PlanTest(unittest.TestCase):
    def test_animacion_continua_y_palabras_en_el_corte(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "plan.json"
            plan.write_text('{"piezas":[{"inicio":2,"fin":4,"tipo":"cam"},'
                            '{"inicio":10,"fin":12,"tipo":"anim","frames":"f_x"},'
                            '{"inicio":20,"fin":21.5,"tipo":"anim","frames":"f_x"}]}', encoding="utf-8")
            datos = montar.cargar(plan)
        self.assertEqual([p.get("desde") for p in datos["piezas"]], [None, 0.0, 2.0])
        self.assertEqual(datos["animaciones"], {"f_x": 3.5})
        self.assertEqual(montar.palabras_en_corte(datos, [[20.5, 21.0, "hola"]]), [[4.5, 5.0, "hola", 2, 5.5]])
        # A word that starts a few ms before the cut still gets its subtitle.
        [[inicio, fin, texto, _, _]] = montar.palabras_en_corte(datos, [[9.97, 10.4, "cuando"]])
        self.assertEqual((round(inicio, 3), round(fin, 3), texto), (2.0, 2.4, "cuando"))


class TomasACamaraTest(unittest.TestCase):
    def test_por_defecto_no_se_tapa_y_los_bordes_se_ajustan(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "mirada.json").write_text('{"abajo": [[2.0, 2.5]]}')
            plan = montar.calcular({"cubrir_con": "nada", "piezas": [{"inicio": 0.5, "fin": 4.0, "tipo": "cam"}]})
            montar.ajustar_por_mirada(plan, base, [[1.0, 1.5, "hola"], [1.6, 3.0, "che"]])
        pieza = plan["piezas"][0]
        self.assertEqual((pieza["inicio"], pieza["fin"]), (0.85, 3.25))
        self.assertEqual(pieza["cubrir"], [])
        self.assertNotIn("congelar", pieza)


class CortarTest(unittest.TestCase):
    def test_por_defecto_corta_el_borde_mirando_abajo(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "mirada.json").write_text('{"abajo": [[0.0, 1.2]]}')
            plan = montar.calcular({"piezas": [{"inicio": 0.5, "fin": 4.0, "tipo": "cam"}]})
            notas = montar.ajustar_por_mirada(plan, base, [[0.6, 0.9, "Ya"], [1.5, 3.0, "con"]])
        self.assertEqual(plan["piezas"][0]["inicio"], 1.4)  # 1.2 + 0.2 margin
        self.assertTrue(any("se pierden: Ya" in n for n in notas))


class AudioTest(unittest.TestCase):
    def test_musica_se_mezcla_bajo_la_voz(self):
        plan = {"duracion": 20.0, "musica": {"archivo": "m.wav", "volumen_db": -2}}
        cadena = montar.cadena_audio(plan)
        self.assertIn("sidechaincompress", cadena)
        self.assertIn("volume=-2dB", cadena)
        self.assertTrue(cadena.endswith("[a]"))
        self.assertNotIn("[1:a]", montar.cadena_audio({"duracion": 20.0}))


class MiradaTest(unittest.TestCase):
    def test_recorta_silencio_y_cubre_si_habla(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            (base / "mirada.json").write_text('{"abajo": [[4.6, 6.0], [10.0, 10.5]]}')
            plan = montar.calcular({"cubrir_con": "placa",
                                    "piezas": [{"inicio": 1.0, "fin": 5.0, "tipo": "cam", "bordes_manuales": True},
                                               {"inicio": 9.0, "fin": 11.0, "tipo": "cam", "bordes_manuales": True}]})
            palabras = [[1.2, 4.5, "gancho"], [9.2, 10.8, "frase"]]
            montar.ajustar_por_mirada(plan, base, palabras)
        self.assertEqual(plan["piezas"][0]["fin"], 4.55)  # 0.2 s before the look-down, but not inside "gancho"
        self.assertEqual(plan["piezas"][1]["cubrir"], [[9.8, 10.7]])  # 0.2 s margin on both sides
        self.assertTrue(any("Placa" in e for e in montar.placas(plan)))


if __name__ == "__main__":
    unittest.main()
