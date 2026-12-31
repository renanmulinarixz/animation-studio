"""Direção de voz por personagem. Planejamento sem dependências, síntese local opcional."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import sys
import wave
from contextlib import contextmanager


def required(obj, field):
    value = obj.get(field)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Preencha {field} com texto.")
    return value.strip()


def decide(person):
    """Lista apenas caminhos viáveis, em ordem de preferência editorial."""
    if person.get("preservar") is True:
        return ["preservar"]
    options = []
    if person.get("amostra") and person.get("autorizada") is True:
        options.append("continuidade" if person.get("transcricao", "").strip() else "timbre")
    if person.get("direcao", "").strip():
        options.append("criar")
    return options or ["definir"]


def read_script(path):
    script = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(script, dict) or not isinstance(script.get("elenco"), dict):
        raise ValueError("Informe o elenco por personagem.")
    lines = script.get("falas")
    if not isinstance(lines, list) or not lines:
        raise ValueError("Inclua ao menos uma fala.")
    seen = set()
    for line in lines:
        if not isinstance(line, dict):
            raise ValueError("Confira a lista de falas.")
        key = required(line, "id")
        if line["id"] != key or not re.fullmatch("[a-z][a-z0-9_-]{0,47}", key) or key in seen:
            raise ValueError("Use identificadores únicos, como fala_01.")
        seen.add(key)
        who = required(line, "papel")
        person = script["elenco"].get(who)
        if who != line["papel"] or not isinstance(person, dict):
            raise ValueError(f"Papel ausente no elenco: {who}")
        required(person, "idioma")
        for field in ("direcao", "transcricao", "amostra"):
            if not isinstance(person.get(field, ""), str):
                raise ValueError(f"Confira {field} de {who}.")
        if person.get("amostra") and person.get("autorizada") is not True:
            raise ValueError(f"{who} precisa de autorização para a amostra. Remova-a para criar por descrição.")
        text = required(line, "texto")
        if len(text) > 400 or text.startswith("("):
            raise ValueError("Divida as falas longas. Separe a direção do texto falado.")
        pause = line.get("pausa_ms", 180)
        if type(pause) is not int or not 0 <= pause <= 10000:
            raise ValueError("pausa_ms deve ficar entre 0 e 10000.")
        for field, low, high in (("semente", 0, 2**32-1), ("passos", 1, 64)):
            val = person.get(field, low)
            if type(val) is not int or not low <= val <= high:
                raise ValueError(f"Confira {field} de {who}.")
    return script


def proposal(script):
    names = list(dict.fromkeys(line["papel"] for line in script["falas"]))
    return [{"papel": who, "idioma": script["elenco"][who]["idioma"],
             "ordem": decide(script["elenco"][who]),
             "teste": next(x["id"] for x in script["falas"] if x["papel"] == who)}
            for who in names]


def fingerprint(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def cues(script, base, model):
    identity = {"config": fingerprint(model / "config.json"),
                "pesos": fingerprint(model / "model.safetensors"),
                "audio": fingerprint(model / "audiovae.pth")}
    people = {}
    for p in proposal(script):
        who, mode = p["papel"], p["ordem"][0]
        voice = script["elenco"][who]
        if mode in ("definir", "preservar"):
            raise ValueError(f"{who} requer {mode}. Envie para síntese apenas falas novas.")
        settings = {"inference_timesteps": voice.get("passos", 10)}
        if mode == "criar":
            direction = required(voice, "direcao")
            if "(" in direction or ")" in direction:
                raise ValueError("Descreva a interpretação sem parênteses.")
        else:
            ref = (base / voice["amostra"]).resolve(strict=True)
            if ref.suffix.lower() != ".wav":
                raise ValueError("Use um WAV local autorizado.")
            with wave.open(str(ref), "rb") as wav:
                if not 1 <= wav.getnframes() / wav.getframerate() <= 30:
                    raise ValueError("Use entre 1 e 30 segundos de voz isolada.")
            identity.setdefault("amostras", {})[who] = fingerprint(ref)
            if mode == "continuidade":
                settings.update(prompt_wav_path=str(ref), prompt_text=required(voice, "transcricao"))
            else:
                settings.update(reference_wav_path=str(ref))
        people[who] = settings
    stamp = json.dumps([script, identity], ensure_ascii=False, sort_keys=True).encode()
    return people, hashlib.sha256(stamp).hexdigest()


def synth(model, device):
    # Os pesos e as dependências devem existir antes de iniciar o trabalho.
    os.environ.update(HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1", HF_HUB_DISABLE_TELEMETRY="1")
    import numpy as np
    import torch
    from voxcpm import VoxCPM
    if device == "cpu":
        torch.set_num_threads(min(5, os.cpu_count() or 1))
    engine = VoxCPM.from_pretrained(str(model), local_files_only=True, device=device,
                                    load_denoiser=False, optimize=False)
    rate = int(engine.tts_model.sample_rate)

    def take(text, seed, settings):
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        with torch.inference_mode():
            sound = engine.generate(text=text, max_len=min(2048, 128 + 4*len(text)),
                                    retry_badcase=False, normalize=False, denoise=False, **settings)
        sound = np.asarray(sound, dtype=np.float32).reshape(-1)
        if len(sound) < rate / 5 or not np.isfinite(sound).all() or np.max(np.abs(sound)) < .001:
            raise ValueError("Tomada vazia ou inválida. Revise a fala.")
        sound *= min(4, .88 / np.max(np.abs(sound)))
        return (sound * 32767).round().astype("<i2").tobytes()
    return rate, take


@contextmanager
def wav_out(path, rate):
    with path.open("xb") as f, wave.open(f, "wb") as dest:
        dest.setnchannels(1)
        dest.setsampwidth(2)
        dest.setframerate(rate)
        yield dest


def render(path, model, out, *, approved=None, device="cpu", factory=synth):
    script = read_script(path)
    model = model.resolve(strict=True)
    if not model.is_dir() or not (model / "config.json").is_file():
        raise ValueError("Indique a pasta local do modelo.")
    if out.exists():
        raise ValueError("Use uma nova pasta de saída para preservar as versões.")
    settings, stamp = cues(script, path.parent, model)
    test = {p["teste"] for p in proposal(script)}
    lines = [x for x in script["falas"] if approved or x["id"] in test]
    reused = {}
    if approved:
        info = json.loads((approved / "mapa.json").read_text("utf8"))
        if info.get("etapa") != "prova" or info.get("projeto") != stamp or info.get("dispositivo") != device:
            raise ValueError("Roteiro, voz, modelo ou dispositivo mudou. Faça nova prova.")
        hashes = {x["id"]: x["sha256"] for x in info["falas"]}
        for key in test:
            src = approved / ("take-" + key + ".wav")
            if fingerprint(src) != hashes.get(key):
                raise ValueError("A tomada aprovada mudou. Faça nova prova.")
            reused[key] = src
    if len(reused) == len(lines):
        with wave.open(str(next(iter(reused.values()))), "rb") as src:
            rate = src.getframerate()
    else:
        rate, take = factory(model, device)
    out.mkdir(parents=True, exist_ok=False)
    timeline = {"projeto": stamp, "etapa": "lote" if approved else "prova",
                "dispositivo": device, "hz": rate, "falas": []}
    with wav_out(out / "dialogo.wav", rate) as track:
        for line in lines:
            key, who = line["id"], line["papel"]
            voice = script["elenco"][who]
            text = line["texto"]
            mode = decide(voice)[0]
            if key in reused:
                with wave.open(str(reused[key]), "rb") as src:
                    if (src.getframerate(), src.getnchannels(), src.getsampwidth()) != (rate, 1, 2):
                        raise ValueError("Formato da prova incompatível.")
                    sound = src.readframes(src.getnframes())
            else:
                spoken = f"({voice['direcao']}){text}" if mode == "criar" else text
                sound = take(spoken, voice.get("semente", 42), settings[who])
            target = out / ("take-" + key + ".wav")
            with wav_out(target, rate) as wav:
                wav.writeframes(sound)
            start = track.tell()
            track.writeframes(sound)
            timeline["falas"].append({"id": key, "papel": who, "modo": mode, "texto": text,
                                      "inicio": round(start/rate, 5), "fim": round(track.tell()/rate, 5),
                                      "sha256": fingerprint(target), "reutilizada": key in reused})
            track.writeframes(b"\0\0" * round(rate * line.get("pausa_ms", 180) / 1000))
    (out / "mapa.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), "utf8")
    return timeline


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("etapa", choices=["planejar", "prova", "lote"])
    parser.add_argument("roteiro", type=Path)
    parser.add_argument("--modelo", type=Path)
    parser.add_argument("--saida", type=Path)
    parser.add_argument("--aprovada", type=Path, help="Pasta da prova ouvida e aprovada")
    parser.add_argument("--dispositivo", choices=["cpu", "cuda", "mps"], default="cpu")
    args = parser.parse_args()
    try:
        if args.etapa == "planejar":
            result = proposal(read_script(args.roteiro))
        else:
            if not args.modelo or not args.saida or (args.etapa == "lote") != bool(args.aprovada):
                parser.error("Informe --modelo e --saida. Use --aprovada somente no lote, após ouvir a prova.")
            result = render(args.roteiro, args.modelo, args.saida, approved=args.aprovada,
                            device=args.dispositivo)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError, ImportError, wave.Error, EOFError, RuntimeError) as exc:
        sys.exit(f"Vozes: {exc}")


if __name__ == "__main__":
    main()
