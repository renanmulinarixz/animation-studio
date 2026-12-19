"""Monta clipes por corte seco. Escolha explícita de som, sem serviços externos."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess as sp
import tempfile

FF = os.environ.get("FFMPEG", "ffmpeg")


def ff(args):
    job = sp.run([FF, "-nostdin", "-hide_banner", "-nostats", "-n", "-xerror", *map(str, args)],
                 capture_output=True, text=True, encoding="utf8", errors="replace")
    if job.returncode:
        raise ValueError(job.stderr[-1300:])
    return job.stdout, job.stderr


def positive(n):
    return type(n) is int and n > 0


def verify(file, width, height, fps, total, has_audio):
    out, report = ff(["-i", file, "-progress", "pipe:1", "-map", "0:v:0",
                      "-map", "0:a?", "-f", "null", "-"])
    head = report.split("Stream mapping:")[0]
    found = re.findall(r"^frame=\s*(\d+)", out, re.M)
    if not found or int(found[-1]) != total:
        raise ValueError(f"Esperava {total} quadros. Decodificados {found[-1:]}")
    for field in ("Video: h264", f"{width}x{height}", f" {fps} fps", "yuv420p"):
        if field not in head:
            raise ValueError(f"Conferir formato. Faltou {field}")
    if ("Audio:" in head) != has_audio or (has_audio and "Audio: aac" not in head):
        raise ValueError("Faixa de som incompatível")
    return dict(quadros=total, segundos=total/fps, largura=width, altura=height, fps=fps, audio=has_audio)


def render(config, target):
    conf = json.loads(config.read_text("utf-8-sig"))
    w, h, fps = [conf.get(x) for x in ("largura", "altura", "fps")]
    if not all(map(positive, (w, h, fps))) or w % 2 or h % 2:
        raise ValueError("Informe FPS inteiro positivo e dimensões inteiras positivas e pares")
    sound = conf.get("som")
    if sound not in ("silencio", "direto", "mixagem"):
        raise ValueError("Selecione silencio, direto ou mixagem")
    clips = conf.get("planos")
    if not isinstance(clips, list) or not clips:
        raise ValueError("A montagem requer planos")
    if target.suffix.lower() != ".mp4" or target.exists():
        raise ValueError("Use um novo caminho .mp4")
    target.parent.mkdir(parents=True, exist_ok=True)

    def resolve(name):
        if not isinstance(name, str) or not name:
            raise ValueError("Indique o caminho do arquivo")
        p = (config.parent / name).resolve(strict=True)
        if not p.is_file():
            raise ValueError("Esperava um arquivo local")
        return p

    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        root, total, pieces = Path(tmp), 0, []
        for i, shot in enumerate(clips):
            n, start = shot.get("quadros"), shot.get("inicio", 0)
            if not positive(n) or type(start) not in (float, int) or start < 0:
                raise ValueError(f"Plano {i+1} exige quadros positivos e início não negativo")
            video = resolve(shot.get("arquivo"))
            total += n
            length = n / fps
            filt = (f"fps={fps},trim=end_frame={n},setpts=PTS-STARTPTS,"
                    f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                    f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p")
            dest = root / f"p{i:05}.mov"
            cmd = ["-ss", start, "-i", video, "-map", "0:v:0", "-vf", filt, "-c:v", "libx264",
                   "-video_track_timescale", fps * 1000,
                   "-crf", 17, "-preset", "veryfast", "-threads", 4]
            if sound == "direto":
                cmd += ["-map", "0:a:0", "-af", f"aresample=48000:async=1:first_pts=0,apad,atrim=duration={length}",
                        "-ac", 2, "-c:a", "pcm_s16le"]
            else:
                cmd += ["-an"]
            progress, _ = ff([*cmd, "-progress", "pipe:1", dest])
            frames = re.findall(r"^frame=\s*(\d+)", progress, re.M)
            if not frames or int(frames[-1]) != n:
                raise ValueError(f"Plano {i+1} curto demais para {n} quadros. Confira o ponto de entrada.")
            pieces.append(f"file '{dest.name}'\nduration {length:.10f}\n")
        manifest = root / "concat.txt"
        manifest.write_text("".join(pieces), encoding="ascii")
        temp = root / "montagem.mp4"
        cmd = ["-f", "concat", "-safe", 1, "-i", manifest]
        if sound == "mixagem":
            source = resolve(conf.get("mixagem"))
            # Recusar cortes acidentais e uma mixagem mais curta do que o filme.
            sample, _ = ff(["-i", source, "-map", "0:a:0", "-progress", "pipe:1", "-f", "null", "-"])
            times = re.findall(r"^out_time_us=(\d+)", sample, re.M)
            if not times or abs(int(times[-1])/1e6-total/fps) > max(.025, 1/fps):
                raise ValueError("Mixagem com duração diferente. Ajuste o master antes da exportação.")
            cmd += ["-i", source]
        cmd += ["-map", "0:v:0", "-c:v", "copy", "-video_track_timescale", fps * 1000]
        if sound != "silencio":
            cmd += ["-map", "0:a:0" if sound == "direto" else "1:a:0",
                    "-c:a", "aac", "-ar", 48000, "-b:a", "192k"]
        else:
            cmd += ["-an"]
        ff([*cmd, "-movflags", "+faststart", temp])
        result = verify(temp, w, h, fps, total, sound != "silencio")
        if target.exists():
            raise FileExistsError(target)
        temp.rename(target)
        return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ficha", type=Path)
    p.add_argument("destino", type=Path)
    args = p.parse_args()
    try:
        print(json.dumps(render(args.ficha, args.destino), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError) as err:
        raise SystemExit(str(err))
