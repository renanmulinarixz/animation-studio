import sys
import tempfile
import unittest
import subprocess
import json
import tomllib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/animation-studio"
sys.path.insert(0, str(SKILL / "scripts"))
import estudio
import montar


class Intake(unittest.TestCase):
    def test_missing_answers(self):
        draft = estudio.plan({"tema": "Viagens"})
        self.assertNotIn("- O que vai aparecer", draft)
        self.assertNotIn("dot_geracao", draft)
        self.assertIn("Quem vai assistir?", draft)

    def test_custom(self):
        draft = estudio.plan({"estilo": "Xilogravura em tecido", "rota": "edicao",
                              "trabalho_sonoro": True})
        self.assertIn("Xilogravura em tecido", draft)
        self.assertIn("dot_som", draft)
        self.assertNotIn("dot_geracao", draft)
        self.assertNotIn("dot_animacao", draft)

    def test_voice_age(self):
        data = {"rota": "edicao", "trabalho_sonoro": True, "som": "Duas crianças em português"}
        self.assertIn("Elenco por idade", estudio.plan(data))
        self.assertNotIn("Elenco por idade", estudio.plan(dict(data, som="silêncio")))
        self.assertIn("criança escolar", (SKILL / "assets/elenco.csv").read_text("utf8"))
        self.assertTrue((SKILL / "references/elenco.md").is_file())

    def test_catalog(self):
        rows = estudio.catalog()
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        self.assertGreaterEqual(len(rows), 20)
        for r in rows:
            self.assertTrue(all(r.values()))
            self.assertNotIn(None, r)
            self.assertIn(r["prova"], estudio.plan({"estilo": r["nome"]}))
        self.assertNotIn("__CATALOGO__", estudio.panel())

    def test_package(self):
        for doc in [ROOT / "README.md", *SKILL.rglob("*.md")]:
            for ref in re.findall(r"\]\(([^)]+)\)", doc.read_text("utf8")):
                if not ref.startswith(("https:", "#")):
                    self.assertTrue((doc.parent/ref).exists(), ref)
        profiles = list((ROOT/".codex/agents").glob("dot_*.toml"))
        self.assertEqual(len(profiles), 10)
        for path in profiles:
            agent = tomllib.loads(path.read_text("utf8"))
            self.assertEqual(agent["name"], path.stem)
            self.assertTrue(agent["description"] and agent["developer_instructions"])


class Assembly(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.ficha = self.root / "corte.json"
        self.out = self.root / "resultado.mp4"
        self.source = self.root / "vídeo teste.mp4"
        subprocess.run([montar.FF, "-loglevel", "error", "-f", "lavfi", "-i",
                        "testsrc2=size=320x180:rate=30:duration=2", "-f", "lavfi", "-i",
                        "sine=frequency=440:sample_rate=48000:duration=2",
                        "-c:v", "libx264", "-c:a", "aac", self.source], check=True)

    def run_case(self, w, h, fps, sound, n, mix=None):
        data = dict(largura=w, altura=h, fps=fps, som=sound, mixagem=mix, planos=[
            dict(arquivo=self.source.name, inicio=.2, quadros=n), dict(arquivo=self.source.name, quadros=n)])
        self.ficha.write_text(json.dumps(data), "utf8")
        return montar.render(self.ficha, self.out)

    def test_wide_direct(self):
        self.assertEqual(self.run_case(320, 180, 30, "direto", 30)["segundos"], 2)
        with self.assertRaises(ValueError):
            self.run_case(320, 180, 30, "direto", 30)

    def test_vertical_mute(self):
        self.assertFalse(self.run_case(180, 320, 24, "silencio", 19)["audio"])

    def test_mix(self):
        self.assertTrue(self.run_case(240, 240, 25, "mixagem", 25, self.source.name)["audio"])

    def test_wrong_mix(self):
        with self.assertRaisesRegex(ValueError, "Mixagem"):
            self.run_case(240, 240, 25, "mixagem", 12, self.source.name)
        self.assertFalse(self.out.exists())

    def test_short_clip(self):
        with self.assertRaisesRegex(ValueError, "curto demais"):
            self.run_case(240, 240, 25, "silencio", 99)
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
