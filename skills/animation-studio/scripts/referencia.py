"""Amostras visuais locais de uma referência ou de pares referência/prova."""
import argparse
from html import escape
import json
import math
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

MAX_FRAMES = 300
FF = os.environ.get("FFMPEG", "ffmpeg")
SCALE = ("scale='if(gte(dar,1),480,max(2,trunc(240*dar)*2))':"
         "'if(gte(dar,1),max(2,trunc(240/dar)*2),480)',setsar=1")


def seconds(value, *, zero=True):
    if not math.isfinite(value) or value < 0 or (not zero and value == 0):
        raise ValueError("Confira os tempos em segundos e o passo de amostragem.")
    return format(value, ".9f")


def sample(src, folder, prefix, start, window=None, step=2, limit=.28):
    """Use o tempo de apresentação do quadro, inclusive em vídeo com FPS variável."""
    if not src.is_file():
        raise ValueError(f"Forneça um arquivo local existente. Verifique {src}")
    start_s = seconds(start)
    if window is None:
        # Um único quadro para o instante de uma comparação.
        filters = ["trim=end_frame=1", SCALE, "select='gte(scene,0)'"]
    else:
        end = seconds(window, zero=False)
        stride = seconds(step, zero=False)
        if not 0 < limit <= 1:
            raise ValueError("Use um limiar maior que zero e até 1.")
        # O primeiro segundo recebe amostras extras para inspecionar o gancho.
        pick = (f"isnan(prev_selected_t)+gte(scene,{limit:.9f})"
                f"+gt(floor(t/{stride}),floor(prev_selected_t/{stride}))"
                "+lt(t,1.01)*gt(floor(t*4),floor(prev_selected_t*4))")
        filters = [f"trim=end={end}", SCALE, f"select='{pick}'"]
    filters.append("metadata=mode=print:key=lavfi.scene_score:file=-")
    command = [
        FF, "-nostdin", "-v", "error", "-n", "-xerror", "-protocol_whitelist", "file,pipe",
        "-ss", start_s, "-i", str(src.resolve()), "-map", "0:V:0", "-an", "-sn",
        "-vf", ",".join(filters), "-fps_mode", "passthrough",
        "-frames:v", str(MAX_FRAMES + 1), "-q:v", "3", prefix + "-%04d.jpg",
    ]
    result = subprocess.run(command, cwd=folder, capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    if result.returncode:
        raise ValueError("Falha ao ler o vídeo. " + result.stderr[-500:])
    files = sorted(folder.glob(prefix + "-*.jpg"))
    if not files:
        raise ValueError(f"Sem quadro em {start_s} s de {src.name}. Reveja o intervalo.")
    if len(files) > MAX_FRAMES:
        raise ValueError("Mais de 300 amostras. Reduza o intervalo ou aumente o passo e o limiar.")
    values = re.findall(r"pts_time:(\S+)\s+lavfi\.scene_score=(\S+)", result.stdout)
    if len(files) != len(values):
        raise ValueError("Tempos e imagens não conferem. Verifique a versão do FFmpeg.")
    frames = []
    for file, (pts, score) in zip(files, values):
        frame = {"imagem": file.name, "tempo": round(start + float(pts), 6)}
        if window is not None:
            frame.update(variacao=float(score), candidato=float(score) >= limit)
        frames.append(frame)
    return frames


def analyze(args, folder):
    frames = sample(args.video, folder, "ref", args.inicio, args.duracao, args.passo, args.limiar)
    return {"modo": "analisar", "fonte": args.video.name, "inicio": args.inicio,
            "duracao_solicitada": args.duracao, "passo": args.passo,
            "limiar": args.limiar, "quadros": frames}


def compare(args, folder):
    seconds(args.janela, zero=False)
    pairs = []
    for n, (a, b) in enumerate(args.par, 1):
        pair = {}
        for role, src, target in (("referencia", args.video, a), ("prova", args.prova, b)):
            seconds(target)
            frames = []
            for j, instant in enumerate((target-args.janela, target, target+args.janela)):
                if instant < 0:
                    raise ValueError("A janela começa antes do vídeo. Reduza --janela ou ajuste --par.")
                frame, = sample(src, folder, f"{role}-{n:03}-{j}", instant)
                frames.append(frame)
            pair[role] = {"alvo": target, "quadros": frames}
        pairs.append(pair)
    return {"modo": "comparar", "fonte": args.video.name, "prova": args.prova.name,
            "janela": args.janela, "pares": pairs}


def gallery(report):
    html = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Animation Studio · Referências</title>
<style>
body{max-width:1150px;margin:auto;padding:3vw;background:#f6f7f1;color:#082f30;
font:16px/1.45 system-ui,sans-serif;overflow-wrap:anywhere}h1,h2{line-height:1.15}
section{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(min(180px,100%),1fr))}
.trio{grid-template-columns:repeat(3,minmax(0,1fr))}a{color:inherit;text-decoration:none}
img{width:100%;height:clamp(140px,28vw,355px);object-fit:contain;background:#092c2e;border-radius:10px}
b{display:block;font-size:small}em{color:#92401e;font-size:small}
</style><body><b>ANIMATION STUDIO</b>"""]

    def row(frames, names=()):
        html.append('<section class="trio">' if names else '<section>')
        for i, frame in enumerate(frames):
            name = names[i] if names else f"Q{i+1:03}"
            stamp = f"{frame['tempo']:.3f} s"
            url = frame["imagem"]
            hint = "<em>Variação alta</em>" if frame.get("candidato") else ""
            html.append(f'<a href="{url}"><img loading="lazy" src="{url}" alt="{name}">'
                        f'<b>{name} · {stamp}</b>{hint}</a>')
        html.append("</section>")

    source = escape(report["fonte"])
    if report["modo"] == "analisar":
        frames = report["quadros"]
        html += [f'<h1>{source}</h1><p>{len(frames)} amostras de {frames[0]["tempo"]:.3f} a '
                 f'{frames[-1]["tempo"]:.3f} s. As variações podem ser cortes, flashes ou movimento. '
                 'Confirme no vídeo com som. Clique para ampliar.</p>']
        row(frames)
    else:
        html += ["<h1>Referência e prova</h1><p>Compare a preparação, a ação e a reação. "
                 "Confira o movimento e o som nos originais.</p>"]
        for i, pair in enumerate(report["pares"], 1):
            html.append(f"<h2>Momento {i}</h2>")
            for key, label in (("referencia", "Referência · "+source),
                               ("prova", "Prova · "+escape(report["prova"]))):
                html.append(f"<p>{label}</p>")
                row(pair[key]["quadros"], ("Antes", "Ação", "Depois"))
    return "\n".join(html + ["</body></html>"])


def build(args):
    out = args.saida.absolute()
    if out.exists():
        raise ValueError("Escolha uma pasta de saída nova para preservar os arquivos existentes.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as temp:
        staging = Path(temp) / "amostras"
        staging.mkdir()
        report = args.run(args, staging)
        (staging / "mapa.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), "utf8")
        (staging / "index.html").write_text(gallery(report), "utf8")
        staging.rename(out)
    return out / "index.html"


def parse(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(required=True)
    scan = modes.add_parser("analisar", help="Inspecionar um trecho local, por padrão os primeiros 60 s")
    scan.set_defaults(run=analyze)
    scan.add_argument("video", type=Path)
    scan.add_argument("saida", type=Path)
    scan.add_argument("--inicio", type=float, default=0)
    scan.add_argument("--duracao", type=float, default=60)
    scan.add_argument("--passo", type=float, default=2)
    scan.add_argument("--limiar", type=float, default=.28)
    check = modes.add_parser("comparar", help="Alinhar duas ações em tempos diferentes")
    check.set_defaults(run=compare)
    check.add_argument("video", type=Path)
    check.add_argument("prova", type=Path)
    check.add_argument("saida", type=Path)
    check.add_argument("--par", type=float, nargs=2, action="append", required=True,
                       metavar=("SEG_REF", "SEG_PROVA"))
    check.add_argument("--janela", type=float, default=.35, help="Segundos antes e depois de cada alvo")
    return cli.parse_args(argv)


if __name__ == "__main__":
    try:
        print(build(parse()))
    except (ValueError, OSError) as error:
        raise SystemExit(str(error))
