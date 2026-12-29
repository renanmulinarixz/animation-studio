"""Testes com vídeos sintéticos, sem rede e sem material de terceiros."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1] / "skills/animation-studio"
sys.path.insert(0, str(SKILL / "scripts"))
import referencia as ref
import estudio


class Briefing(unittest.TestCase):
    def test_scope_is_optional(self):
        request = {"rota": "edicao", "referencias": "cliente.mp4"}
        self.assertNotIn("dot_pesquisa", estudio.plan(request))
        focus = "Apenas os movimentos de câmera"
        draft = estudio.plan(dict(request, aproveitar=focus))
        self.assertIn(focus, draft)
        self.assertIn("dot_pesquisa", draft)
        self.assertNotIn("dot_geracao", draft)
        self.assertEqual(estudio.plan(dict(request, rota="animacao", aproveitar=focus))
                         .count("dot_pesquisa"), 1)
        with self.assertRaises(ValueError):
            estudio.plan(dict(request, aproveitar=True))

    def test_panel_matches_export(self):
        self.assertEqual(estudio.panel(), (SKILL.parents[1] / "Estudio.html").read_text("utf8"))


class Reference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.root = Path(temp.name)
        cls.video = cls.root / "cena & ação.mp4"
        cls.proof = cls.root / "prova.mp4"
        for file, transition in ((cls.video, 1), (cls.proof, 2)):
            subprocess.run([ref.FF, "-v", "error", "-f", "lavfi", "-i",
                            f"color=black:s=128x80:r=10:d={transition}[a];"
                            "color=white:s=128x80:r=10:d=1[b];[a][b]concat=n=2:v=1:a=0",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", file], check=True)

    def read(self, *params):
        page = ref.build(ref.parse(list(map(str, params))))
        return json.loads(page.with_name("mapa.json").read_text("utf8")), page

    def test_scene_and_offset(self):
        data, page = self.read("analisar", self.video, self.root / "com espaços",
                               "--inicio", .32, "--duracao", 1, "--passo", .5)
        frames = data["quadros"]
        self.assertAlmostEqual(frames[0]["tempo"], .4, places=3)
        self.assertLess(frames[-1]["tempo"], 1.32)
        changes = [f for f in frames if f["candidato"]]
        self.assertEqual(len(changes), 1)
        self.assertAlmostEqual(changes[0]["tempo"], 1, places=3)
        self.assertIn("cena &amp; ação", page.read_text("utf8"))
        for f in frames:
            self.assertTrue((page.parent / f["imagem"]).read_bytes().startswith(b"\xff\xd8"))

    def test_align_by_action(self):
        data, page = self.read("comparar", self.video, self.proof, self.root / "par",
                               "--par", 1, 2, "--janela", .2)
        pair, = data["pares"]
        for role, target in (("referencia", 1), ("prova", 2)):
            frames = pair[role]["quadros"]
            for frame, offset in zip(frames, (-.2, 0, .2), strict=True):
                self.assertAlmostEqual(frame["tempo"], target + offset, places=3)
            self.assertNotEqual((page.parent / frames[0]["imagem"]).read_bytes(),
                                (page.parent / frames[1]["imagem"]).read_bytes())
        self.assertEqual(len(list(page.parent.glob("*.jpg"))), 6)

    def test_no_partial_output_or_overwrite(self):
        target = self.root / "falha"
        for options in (["--inicio", 20], ["--passo", 0], ["--limiar", "nan"]):
            with self.assertRaises(ValueError):
                self.read("analisar", self.video, target, *options)
            self.assertFalse(target.exists())
        with self.assertRaises(ValueError):
            self.read("comparar", self.video, self.proof, target, "--par", 1, 2.95)
        self.assertFalse(target.exists())
        with self.assertRaises(ValueError):
            self.read("analisar", self.video, self.root)
        self.assertTrue(self.video.is_file())


if __name__ == "__main__":
    unittest.main()
