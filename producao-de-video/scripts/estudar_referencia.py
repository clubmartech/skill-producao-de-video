#!/usr/bin/env python3
"""Estuda o ESTILO de edição de um vídeo de referência (arquivo local) para escrever o cartão de estilo.

Complementa `analisar_referencia.py` (YouTube sem baixar, 1 quadro/s): aqui o vídeo está no disco, então dá para
medir cortes, ver o movimento quadro a quadro e tirar as cores reais. Método em `references/estilo-de-referencia.md`.

  python3 estudar_referencia.py preparar VIDEO_OU_URL --pasta P [--de 2:10] [--segundos 60]
  python3 estudar_referencia.py cortes   --pasta P [--limiar 0.3]
  python3 estudar_referencia.py mosaico  --pasta P [--de 3 --ate 4.5 --fps 12]
  python3 estudar_referencia.py quadros  --pasta P --em 3.9,7.2
  python3 estudar_referencia.py cores    --pasta P [--de 0 --ate 60]

`preparar` corta até 60 s (padrão: o primeiro minuto, onde costuma estar o gancho) em `P/estudo/trecho.mp4`.
URL só com yt-dlp instalado e quando o usuário pediu o download; Instagram e TikTok costumam bloquear: peça o arquivo.
Todo tempo impresso é em segundos DENTRO do trecho; com `--de`, some o início antes de citar o momento ao usuário.

Material de terceiros: estuda-se o estilo (ideias, medidas), nunca se reaproveita quadro, filmagem, logo, pessoa ou fala.
A pasta P fica em `descarte/` do projeto, nunca em `aprovado/`. Precisa de ffmpeg/ffprobe. Só biblioteca padrão.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
MAX_SEG = 60


def sai(msg):
    sys.exit("estudar_referencia: " + msg)


def roda(*a, binario=False):
    r = subprocess.run(list(a), capture_output=True, text=not binario)
    return r


def ff(*a):
    r = roda("ffmpeg", "-v", "error", "-y", *a)
    if r.returncode:
        sai("ffmpeg falhou:\n" + r.stderr[-800:])


def segundos(v):
    if v is None:
        return None
    v = str(v).strip()
    if ":" in v:
        p = [float(x) for x in v.split(":")]
        return p[0] * 60 + p[1] if len(p) == 2 else p[0] * 3600 + p[1] * 60 + p[2]
    return float(v)


def sondar(arq):
    r = roda("ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
             "stream=width,height,r_frame_rate:format=duration", "-of", "json", arq)
    if r.returncode:
        sai(f"não consegui ler {arq}")
    j = json.loads(r.stdout)
    s, fmt = j["streams"][0], j["format"]
    n, d = (int(x) for x in s["r_frame_rate"].split("/"))
    return {"largura": s["width"], "altura": s["height"], "fps": round(n / d, 3), "duracao": float(fmt["duration"])}


def info(pasta):
    p = os.path.join(pasta, "estudo", "info.json")
    if not os.path.exists(p):
        sai("rode primeiro: preparar VIDEO --pasta " + pasta)
    return json.load(open(p))


def janela(a, inf):
    de = segundos(a.de) or 0.0
    ate = segundos(a.ate) if a.ate is not None else inf["segundos"]
    ate = min(ate, inf["segundos"])
    if ate <= de:
        sai(f"intervalo vazio: {de}–{ate} (o trecho tem {inf['segundos']:.1f} s)")
    return de, ate


def preparar(a):
    pasta = a.pasta
    os.makedirs(os.path.join(pasta, "estudo"), exist_ok=True)
    fonte = a.video
    if re.match(r"https?://", fonte):
        if not shutil.which("yt-dlp"):
            sai("link precisa de yt-dlp (brew install yt-dlp). Ou peça ao usuário o arquivo do vídeo.")
        os.makedirs(os.path.join(pasta, "referencia"), exist_ok=True)
        saida = os.path.join(pasta, "referencia", "fonte.%(ext)s")
        r = subprocess.run(["yt-dlp", "--no-playlist", "-f", "bv*[height<=1080]+ba/b[height<=1080]/bv*+ba/b",
                            "--merge-output-format", "mp4", "-o", saida, fonte])
        if r.returncode:
            sai("o download falhou (Instagram e TikTok costumam bloquear). Peça o arquivo ao usuário.")
        fonte = os.path.join(pasta, "referencia", "fonte.mp4")
    if not os.path.exists(fonte):
        sai("arquivo não encontrado: " + fonte)
    s = sondar(fonte)
    de = segundos(a.de) or 0.0
    if de >= s["duracao"]:
        sai(f"--de {de} passa do fim do vídeo ({s['duracao']:.1f} s)")
    seg = min(float(a.segundos), MAX_SEG, s["duracao"] - de)
    # trecho de estudo: altura máx. 720, fps original, sem áudio re-encodado à toa
    alt = min(720, s["altura"])
    trecho = os.path.join(pasta, "estudo", "trecho.mp4")
    ff("-ss", str(de), "-i", fonte, "-t", str(seg), "-vf", f"scale=-2:{alt}:flags=lanczos,setsar=1,format=yuv420p",
       "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", trecho)
    inf = {"fonte": os.path.abspath(fonte), "de": de, "segundos": round(seg, 3), **s,
           "formato": "vertical" if s["altura"] > s["largura"] * 1.1 else "horizontal" if s["largura"] > s["altura"] * 1.1 else "quadrado"}
    json.dump(inf, open(os.path.join(pasta, "estudo", "info.json"), "w"), ensure_ascii=False, indent=1)
    print(f"Trecho pronto: {seg:.1f} s a partir de {de:.1f} s · {s['largura']}x{s['altura']} {inf['formato']} · {s['fps']} fps")
    print("Próximo: cortes, mosaico (1 fps), cores.")


def cortes(a):
    inf = info(a.pasta)
    trecho = os.path.join(a.pasta, "estudo", "trecho.mp4")
    r = roda("ffmpeg", "-hide_banner", "-i", trecho, "-vf", f"select='gt(scene,{a.limiar})',showinfo", "-an", "-f", "null", "-")
    t = sorted({round(float(x), 3) for x in re.findall(r"pts_time:([\d.]+)", r.stderr)})
    dur = inf["segundos"]
    bordas = [0.0] + t + [dur]
    planos = [round(b - a_, 3) for a_, b in zip(bordas, bordas[1:]) if b - a_ > 0]
    res = {"limiar": a.limiar, "cortes": t, "n_cortes": len(t), "cortes_por_minuto": round(len(t) / dur * 60, 1),
           "plano_medio_s": round(sum(planos) / len(planos), 2), "plano_mais_longo_s": max(planos),
           "plano_mais_curto_s": min(planos)}
    json.dump(res, open(os.path.join(a.pasta, "estudo", "cortes.json"), "w"), indent=1)
    print(f"{len(t)} cortes em {dur:.1f} s → {res['cortes_por_minuto']}/min · plano médio {res['plano_medio_s']} s · "
          f"mais longo {res['plano_mais_longo_s']} s · mais curto {res['plano_mais_curto_s']} s")
    if t:
        print("Cortes em: " + ", ".join(f"{x:.2f}" for x in t[:40]) + (" …" if len(t) > 40 else ""))
    if len(t) < 3:
        print("Poucos cortes: se o mosaico mostra trocas, elas são suaves (deslize, fusão). Tente --limiar 0.15.")


def mosaico(a):
    inf = info(a.pasta)
    de, ate = janela(a, inf)
    fps = float(a.fps)
    n = max(1, math.floor((ate - de) * fps + 1e-6))
    cols, linhas = (6, 5) if fps <= 2 else (6, 4)
    por = cols * linhas
    larg = 320 if inf["formato"] != "vertical" else 200
    nome = f"mosaico_{de:g}-{ate:g}_{fps:g}fps"
    folhas = math.ceil(n / por)
    passo = 1 / fps
    print(f"{n} quadros ({passo:.3f} s cada) em {folhas} folha(s), da esquerda para a direita, de cima para baixo:")
    for i in range(folhas):
        k = min(por, n - i * por)  # a última folha só tem as linhas que usa: célula vazia não parece quadro preto
        t0 = de + i * por * passo
        t1 = min(ate, t0 + k * passo)
        out = os.path.join(a.pasta, "estudo", f"{nome}_{i + 1:02d}.jpg")
        ff("-ss", f"{t0:.4f}", "-i", os.path.join(a.pasta, "estudo", "trecho.mp4"), "-t", f"{k * passo:.4f}",
           "-vf", f"fps={fps},scale={larg}:-2,tile={cols}x{math.ceil(k / cols)}:padding=4:margin=4:color=0x202020",
           "-frames:v", "1", "-q:v", "3", out)
        print(f"  {out}  →  {t0:.2f}–{t1:.2f} s ({k} quadros)")
    if fps >= 8:
        print(f"Para medir: conte os quadros da entrada × {passo:.3f} s. Anote tudo em segundos.")


def quadros(a):
    inf = info(a.pasta)
    os.makedirs(os.path.join(a.pasta, "estudo", "quadros"), exist_ok=True)
    for v in a.em.split(","):
        t = segundos(v)
        if t is None or t < 0 or t > inf["segundos"]:
            sai(f"tempo fora do trecho: {v}")
        out = os.path.join(a.pasta, "estudo", "quadros", f"quadro_{t:07.3f}.png")
        # do arquivo original, na resolução cheia: é aqui que se mede tipo, margem e raio
        ff("-ss", str(inf["de"] + t), "-i", inf["fonte"], "-frames:v", "1", out)
        print(f"{out}  ({inf['largura']}x{inf['altura']})")


def cores(a):
    inf = info(a.pasta)
    de, ate = janela(a, inf)
    w = 96
    h = max(2, round(w * inf["altura"] / inf["largura"] / 2) * 2)
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(de), "-i", os.path.join(a.pasta, "estudo", "trecho.mp4"),
                        "-t", str(ate - de), "-vf", f"fps=2,scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    if r.returncode or not r.stdout:
        sai("ffmpeg não leu o trecho")
    px = r.stdout
    total = len(px) // 3
    baldes = {}
    for i in range(0, len(px), 3):
        k = (px[i] >> 4, px[i + 1] >> 4, px[i + 2] >> 4)
        b = baldes.get(k)
        if b is None:
            baldes[k] = [px[i], px[i + 1], px[i + 2], 1]
        else:
            b[0] += px[i]; b[1] += px[i + 1]; b[2] += px[i + 2]; b[3] += 1
    cores_ = [(c[0] / c[3], c[1] / c[3], c[2] / c[3], c[3]) for c in baldes.values()]
    cores_.sort(key=lambda c: -c[3])
    junt = []  # funde tons vizinhos (distância < 36) no mais frequente
    for c in cores_:
        for j in junt:
            if math.dist(c[:3], j[:3]) < 36:
                j[4] += c[3]
                break
        else:
            junt.append([c[0], c[1], c[2], c[3], c[3]])

    def hexa(c):
        return "#%02x%02x%02x" % tuple(round(x) for x in c[:3])

    def sat(c):
        mx, mn = max(c[:3]), min(c[:3])
        return 0 if mx == 0 else (mx - mn) / mx

    def item(c):
        return {"hex": hexa(c), "parte_pct": round(c[4] / total * 100, 1), "saturacao": round(sat(c), 2),
                "luz": round(sum(c[:3]) / 765, 2)}

    junt.sort(key=lambda c: -c[4])
    dominantes = [item(c) for c in junt[:8]]
    acentos = [item(c) for c in sorted(junt, key=lambda c: -sat(c) * min(1, c[4] / total / 0.002))
               if sat(c) > 0.45 and max(c[:3]) > 90 and c[4] / total >= 0.002][:5]
    res = {"janela_s": [de, ate], "dominantes": dominantes, "acentos": acentos,
           "aviso": "pele, sala e filmagem também contam: leia contra o mosaico e dê papel a cada hex"}
    json.dump(res, open(os.path.join(a.pasta, "estudo", "cores.json"), "w"), indent=1)
    print("Dominantes:  " + "  ".join(f"{d['hex']} {d['parte_pct']}%" for d in dominantes))
    print("Acentos:     " + ("  ".join(f"{d['hex']} {d['parte_pct']}%" for d in acentos) or "nenhum saturado acima de 0,2%"))
    print("Dê papel a cada um (fundo, texto, acento) olhando o mosaico; o acento costuma ser pequeno e saturado.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("preparar"); p.add_argument("video"); p.add_argument("--pasta", required=True)
    p.add_argument("--de"); p.add_argument("--segundos", default=MAX_SEG)
    p = sub.add_parser("cortes"); p.add_argument("--pasta", required=True); p.add_argument("--limiar", type=float, default=0.3)
    p = sub.add_parser("mosaico"); p.add_argument("--pasta", required=True); p.add_argument("--de"); p.add_argument("--ate")
    p.add_argument("--fps", default=1)
    p = sub.add_parser("quadros"); p.add_argument("--pasta", required=True); p.add_argument("--em", required=True)
    p = sub.add_parser("cores"); p.add_argument("--pasta", required=True); p.add_argument("--de"); p.add_argument("--ate")
    a = ap.parse_args()
    {"preparar": preparar, "cortes": cortes, "mosaico": mosaico, "quadros": quadros, "cores": cores}[a.cmd](a)


if __name__ == "__main__":
    main()
