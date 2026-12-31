import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/animation-studio"
sys.path.insert(0, str(SKILL / "scripts"))
import estudio
import efeitos
import vozes


class Direction(unittest.TestCase):
    def test_plan_preserves_silence_original_and_explicit_roles(self):
        for sound in ["sem falas", "apenas música", "vídeo mudo", "manter o áudio original"]:
            self.assertNotIn("Elenco por idade", estudio.plan({"rota":"animacao", "som":sound}))
        self.assertIn("Narração", estudio.plan({"rota":"planejamento", "voz":"narracao"}))
        self.assertNotIn("dot_som", estudio.plan({"rota":"planejamento", "voz":"dialogo"}))
        self.assertIn("dot_som", estudio.plan({"rota":"animacao", "voz":"dialogo"}))
        self.assertEqual(estudio.panel(), (ROOT / "Estudio.html").read_text("utf8"))

    def test_rank(self):
        v = {"direcao":"confiante", "amostra":"fala.wav", "autorizada":True}
        self.assertEqual(vozes.decide(v), ["timbre","criar"])
        self.assertEqual(vozes.decide(dict(v, transcricao="Uma ponte!")), ["continuidade","criar"])
        self.assertEqual(vozes.decide(dict(v, preservar=True)), ["preservar"])


class Voice(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.root = Path(self.folder.name)
        self.input = self.root / "script.json"
        self.script = json.loads((SKILL / "assets/dialogo.json").read_text("utf8"))
        self.proof, self.batch = self.root / "teste", self.root / "lote"
        for f in ("config.json","model.safetensors","audiovae.pth"):
            (self.root/f).write_bytes(b"test")
        self.calls = []

    def fake(self, path, device):
        def take(text, seed, settings):
            self.calls.append((text, settings))
            return b"\0\x01"*24000
        return 48000, take

    def job(self, stage):
        self.input.write_text(json.dumps(self.script), "utf8")
        return vozes.render(self.input, self.root, stage, factory=self.fake,
                            approved=self.proof if stage == self.batch else None)

    def test_approved_lines_and_timing(self):
        a = self.job(self.proof)
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(a["falas"][1]["inicio"], .74)
        b = self.job(self.batch)
        self.assertEqual(len(self.calls), 3)
        self.assertEqual([q["reutilizada"] for q in b["falas"]], [True,True,False])
        self.assertEqual(a["falas"][0]["sha256"], b["falas"][0]["sha256"])
        with self.assertRaises(ValueError):
            self.job(self.proof)

    def test_rejects_bad_ids_and_unauthorized_samples(self):
        p = self.script["falas"][0]
        for key in ("../fora", "resposta", "a/b", " ilegal"):
            p["id"] = key
            with self.assertRaises(ValueError):
                self.job(self.proof)
        p["id"] = "teste"
        self.script["elenco"]["Lia"]["amostra"] = "privada.wav"
        with self.assertRaisesRegex(ValueError,"autorização"):
            self.job(self.proof)
        self.assertFalse(self.calls)

    def test_rejects_modified_line_or_files(self):
        self.job(self.proof)
        original = self.script["falas"][0]["texto"]
        self.script["falas"][0]["texto"] = "Mudou"
        with self.assertRaises(ValueError):
            self.job(self.batch)
        self.script["falas"][0]["texto"] = original
        (self.proof/"take-pergunta.wav").write_bytes(b"alterada")
        with self.assertRaises(ValueError):
            self.job(self.batch)
        self.assertFalse(self.batch.exists())

    def test_effects_invalid_timing(self):
        sheet = {"duracao":1,"efeitos":[{"arquivo":"a.wav","acao":"trava","inicio":.4,"fim":.2}]}
        (self.root/"a.wav").touch()
        with self.assertRaises(ValueError):
            efeitos.score(sheet, self.root)

    def test_foley_wav(self):
        ff = shutil.which(os.environ.get("FFMPEG","ffmpeg"))
        if not ff:
            self.skipTest("Instale o FFmpeg para montar a pista.")
        with vozes.wav_out(self.root/"trem.wav", 48000) as wav:
            wav.writeframes(b"\0\x04\0\xff"*120000)
        sheet = json.loads((SKILL/"assets/efeitos.json").read_text("utf8"))
        out = self.root/"pista.wav"
        efeitos.build(sheet,self.root,out,ff)
        self.assertGreater(out.stat().st_size,48000*5*6-1)
        self.assertLess(out.stat().st_size,48000*5*6+1024)
        with self.assertRaises(ValueError):
            efeitos.build(sheet,self.root,out,ff)
