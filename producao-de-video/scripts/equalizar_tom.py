#!/usr/bin/env python3
"""SUBSTITUÍDO por tom_de_pele.py: com um quadro de referência do tom de pele aprovado pelo responsável pelo projeto, levar
ao tom cru da gravação-base e pôr uma cor viva fixa por cima errava 6–14 ΔE nas gravações medidas. O `conferir` daqui segue útil.

Equilíbrio de tom entre filmagens: as gravações de câmera têm iluminação diferente entre si e ao longo delas — numa
gravação o começo pode sair bem mais quente (R/B do rosto 1,86) que o resto (1,44). Antes da cor viva, cada trecho é
levado a uma REFERÊNCIA FIXA (o rosto da gravação-base na versão aprovada, variável `TOM_REF="R,G,B,C"`), para todo
vídeo do projeto chegar ao mesmo tom, seja qual for a gravação.

Uso nos montadores (aula, short, apresentador):
    import equalizar_tom as eqt
    filtros = eqt.filtros_para_trechos([(fonte, ini, fim), ...], webcam=(x, y, w, h))   # um filtro por trecho
    vf = f"crop=...,{filtros[i]},{VIVO}"        # SEMPRE antes da cor viva
Conferência (2ª passada, depois de pronto):
    python3 equalizar_tom.py conferir video.mp4 --crop W:H:X:Y --intervalos 0-4,4-16,...   (alvo: calor e luz a ≤ 3% entre trechos)
Medição avulsa de uma gravação:
    python3 equalizar_tom.py medir gravacao.mp4 10 60 120 [--webcam 1552,325,325,432]

Mede o MIOLO do rosto (46% × 40% centrais da webcam), no trecho inteiro (amostra de 3 s distorce: mão e gesto).
Ganhos limitados (canal 0,8–1,25; contraste 0,9–1,15). Em aula com muitos trechos, o ganho é suavizado entre os
vizinhos da mesma gravação (média de 5), para a cor não "piscar" a cada corte.
"""
import argparse
import os
import statistics as st
import subprocess
import sys

sys.dont_write_bytecode = True
os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")

# Referência do rosto aprovado (média R, G, B e desvio de luz C do miolo do rosto). Meça a SUA com `medir` na gravação-base
# aprovada e informe em TOM_REF="R,G,B,C"; os valores abaixo são só um ponto de partida de tom médio-quente.
REF = dict(zip("RGBC", (float(v) for v in os.environ["TOM_REF"].split(",")))) if os.environ.get("TOM_REF") else dict(R=165.2, G=110.7, B=97.6, C=44.2)
# Retângulo da câmera dentro da gravação (x, y, largura, altura), em pixels; WEBCAM_BOX="x,y,w,h" ou --webcam.
WEBCAM = tuple(int(v) for v in os.environ["WEBCAM_BOX"].split(",")) if os.environ.get("WEBCAM_BOX") else (1552, 325, 325, 432)


def _miolo(webcam):
    x, y, w, h = webcam
    mw, mh = int(w * .46), int(h * .40)
    return f"crop={w}:{h}:{x}:{y},crop={mw}:{mh}:{(w - mw) // 2}:{int(h * .26)}"


def _pixels(arq, t0, dur, crop):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{t0:.3f}", "-t", f"{max(.5, dur):.3f}"] if t0 is not None else []) + \
          ["-i", arq, "-vf", f"{crop},fps=2,scale=60:68", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return [raw[i:i + 3] for i in range(0, len(raw) - 2, 3)]


def medir(arq, t0, t1, webcam=WEBCAM, crop=None):
    px = _pixels(arq, t0, t1 - t0, crop or _miolo(webcam))
    if not px:
        return None
    Y = [.2126 * p[0] + .7152 * p[1] + .0722 * p[2] for p in px]
    return dict(R=st.mean(p[0] for p in px), G=st.mean(p[1] for p in px), B=st.mean(p[2] for p in px), Y=st.mean(Y), C=st.pstdev(Y))


def _lim(v, a, b):
    return max(a, min(b, v))


def ganhos(m):
    return dict(rr=_lim(REF["R"] / m["R"], .8, 1.25), gg=_lim(REF["G"] / m["G"], .8, 1.25),
                bb=_lim(REF["B"] / m["B"], .8, 1.25), c=_lim(REF["C"] / max(m["C"], 1), .9, 1.15))


def filtro(g):
    return f"colorchannelmixer=rr={g['rr']:.3f}:gg={g['gg']:.3f}:bb={g['bb']:.3f},eq=contrast={g['c']:.3f}"


def filtros_para_trechos(trechos, webcam=WEBCAM, suavizar=2, relatorio=True):
    """trechos = [(fonte, ini, fim), ...] na ordem do vídeo. Devolve um filtro ffmpeg por trecho."""
    gs = []
    for fonte, a, b in trechos:
        m = medir(fonte, a, b, webcam)
        gs.append(ganhos(m) if m else dict(rr=1, gg=1, bb=1, c=1))
    if suavizar and len(gs) > 4:
        sua = []
        for i, (fonte, _, _) in enumerate(trechos):
            # só vizinhos da MESMA gravação e PERTO no tempo da fonte (≤ 60 s): trechos de minutos distantes têm
            # luz diferente, e a média entre eles reprovou o teste de reels (calor 2,58–3,92, 11 de 14 fora de 3%)
            viz = [gs[j] for j in range(max(0, i - suavizar), min(len(gs), i + suavizar + 1))
                   if trechos[j][0] == fonte and abs(trechos[j][1] - trechos[i][1]) <= 60]
            sua.append({k: st.mean(v[k] for v in viz) for k in gs[i]})
        gs = sua
    if relatorio:
        rb = [g["bb"] / g["rr"] for g in gs]
        print(f"equalizar_tom: {len(gs)} trechos · ganho R {min(g['rr'] for g in gs):.2f}–{max(g['rr'] for g in gs):.2f} · "
              f"B {min(g['bb'] for g in gs):.2f}–{max(g['bb'] for g in gs):.2f} · contraste {min(g['c'] for g in gs):.2f}–{max(g['c'] for g in gs):.2f}")
    return [filtro(g) for g in gs]


def conferir(arq, intervalos, crop):
    """2ª passada: calor (R/B) e luz do rosto em cada intervalo do vídeo pronto; avisa quem destoa > 3% da média."""
    med = []
    for a, b in intervalos:
        m = medir(arq, a, b, crop=crop)
        if m:
            med.append((a, b, m["R"] / m["B"], m["Y"]))
    qa, ya = st.mean(x[2] for x in med), st.mean(x[3] for x in med)
    fora = [(a, b, q, y) for a, b, q, y in med if abs(q / qa - 1) > .03 or abs(y / ya - 1) > .03]
    for a, b, q, y in med:
        print(f"  {a:7.2f}–{b:7.2f}s  calor {q:.2f}  luz {y:.0f}" + ("   ← destoa" if (a, b, q, y) in fora else ""))
    print(f"calor {min(x[2] for x in med):.2f}–{max(x[2] for x in med):.2f} · luz {min(x[3] for x in med):.0f}–{max(x[3] for x in med):.0f} · "
          + ("EQUILIBRADO (≤ 3%)" if not fora else f"{len(fora)} trecho(s) fora de 3%"))
    return not fora


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("medir"); m.add_argument("arquivo"); m.add_argument("tempos", nargs="+", type=float)
    m.add_argument("--webcam", default="1552,325,325,432")
    c = sub.add_parser("conferir"); c.add_argument("arquivo"); c.add_argument("--crop", required=True); c.add_argument("--intervalos", required=True)
    a = ap.parse_args()
    if a.cmd == "medir":
        wc = tuple(int(v) for v in a.webcam.split(","))
        for t in a.tempos:
            r = medir(a.arquivo, t, t + 3, wc)
            print(f"{t:7.1f}s  calor R/B {r['R'] / r['B']:.2f}  luz {r['Y']:.0f}  contraste {r['C']:.0f}")
    else:
        iv = [tuple(float(x) for x in p.split("-")) for p in a.intervalos.split(",")]
        sys.exit(0 if conferir(a.arquivo, iv, "crop=" + a.crop) else 1)
