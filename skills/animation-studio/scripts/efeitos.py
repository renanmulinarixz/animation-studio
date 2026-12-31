"""Monta uma pista estéreo de efeitos por ação. Não altera as vozes nem o vídeo."""
import argparse
import json
import math
import os
from pathlib import Path
import subprocess
import sys

RATE = 48000


def number(data, key, low, high, default=None):
    n = data.get(key, default)
    if type(n) not in (int, float) or not math.isfinite(n) or not low <= n <= high:
        raise ValueError(f"Confira {key}. Intervalo permitido de {low} a {high}.")
    return n


def score(sheet, root):
    """Confere entradas e gera um grafo com tempos em segundos e volume relativo em dB."""
    if not isinstance(sheet, dict):
        raise ValueError("Forneça uma ficha JSON.")
    duration = number(sheet, "duracao", .1, 7200)
    events = sheet.get("efeitos")
    if not isinstance(events, list) or not 1 <= len(events) <= 64:
        raise ValueError("Separe a montagem em cenas com 1 a 64 efeitos.")
    files, filters = [], []
    for i, event in enumerate(events):
        if not isinstance(event, dict) or not event.get("acao") or not isinstance(event.get("arquivo"), str):
            raise ValueError(f"Indique ação e arquivo no efeito {i+1}.")
        src = (root / event["arquivo"]).resolve(strict=True)
        if src.suffix.lower() not in (".wav", ".flac", ".aiff", ".mp3", ".ogg", ".m4a") or not src.is_file():
            raise ValueError("Escolha um arquivo de áudio local.")
        files.append(src)
        a = number(event, "inicio", 0, duration)
        b = number(event, "fim", a, duration)
        length = b-a
        if length < .02:
            raise ValueError("O efeito precisa de pelo menos 20 ms.")
        offset = number(event, "recorte", 0, 7200, 0)
        level = number(event, "db", -90, 12, -12)
        fadein = number(event, "entrada", 0, length, min(.012, length/4))
        fadeout = number(event, "saida", 0, length-fadein, min(.09, length/3, length-fadein))
        pan = number(event, "pan", -1, 1, 0)
        cutoff = number(event, "filtro_hz", 120, 22000, 18000)
        start = round(a*RATE)
        filters.append(
            f"[{i}:a]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"atrim=start={offset}:duration={length},asetpts=PTS-STARTPTS,"
            f"highpass=f=42,lowpass=f={cutoff},stereotools=balance_out={pan},volume={level}dB,"
            f"afade=t=in:d={fadein},afade=t=out:st={length-fadeout}:d={fadeout},"
            f"adelay={start}S:all=1[s{i}]")
    sources = "".join(f"[s{i}]" for i in range(len(files)))
    total = round(duration*RATE)
    filters.append(f"{sources}amix=inputs={len(files)}:normalize=0:duration=longest,"
                   f"apad=whole_len={total},atrim=end_sample={total},"
                   "alimiter=limit=0.85:level=false:latency=true[out]")
    return files, ";".join(filters)


def build(sheet, root, output, ffmpeg):
    files, graph = score(sheet, root)
    if output.exists() or output.suffix.lower() != ".wav":
        raise ValueError("Escolha um novo arquivo WAV.")
    args = [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-n"]
    for src in files:
        args.extend(["-protocol_whitelist", "file", "-i", str(src)])
    subprocess.run([*args, "-filter_complex", graph, "-map", "[out]", "-ar", str(RATE),
                    "-ac", "2", "-c:a", "pcm_s24le", str(output.resolve())], check=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ficha", type=Path)
    p.add_argument("--saida", type=Path, required=True)
    p.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    a = p.parse_args()
    try:
        build(json.loads(a.ficha.read_text("utf-8-sig")), a.ficha.parent, a.saida, a.ffmpeg)
        print(a.saida)
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        sys.exit(f"Efeitos: {err}")
