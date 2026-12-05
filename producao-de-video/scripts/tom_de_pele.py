#!/usr/bin/env python3
"""Leva a pele de qualquer gravação de câmera ao TOM DE REFERÊNCIA aprovado pelo responsável do projeto ("este é o tom de
pele ideal para todos os frames gravados por câmera"). Cada sessão de gravação tem luz diferente (uma alaranjada, outra rosada,
outra pálida): um filtro fixo não serve. O script mede a pele da gravação (vários quadros, só pixels de pele) e monta curvas R/G/B que
levam os quantis da pele aos quantis da referência.

  python3 tom_de_pele.py gravacao.mp4 [--crop 325:432:1552:325] [--rosto 0.15:0.10:0.70:0.65] [--quadros 8] [--json saida.json]
  python3 tom_de_pele.py --conferir antes.png depois.png      (ΔE da pele de cada um × referência)

Como módulo: `filtro(video, crop)` devolve a cadeia ffmpeg (curves + nitidez) para aplicar NO RECORTE da câmera.
Referência: um quadro aprovado da câmera de quem aparece (recorte do rosto, PNG) em `TOM_REF_IMG` (padrão:
`$ATIVOS_DIR/tom-de-pele/referencia.png`; `ATIVOS_DIR` padrão `$PROJETO_RAIZ/ativos`). Os números medidos nele são guardados ao
lado, em `referencia.json`. Sem quadro seu, o script usa os números de partida de `../references/tom-de-pele-referencia.json`
(tom médio-quente, sem foto de ninguém) — serve para testar, mas o resultado só é fiel à SUA referência quando você fornece o quadro.
Sem numpy: amostra reduzida (80 px de largura), Python puro.
"""
import argparse
import json
import math
import os
import subprocess
import sys

sys.dont_write_bytecode = True
os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
AQUI = os.path.dirname(os.path.abspath(__file__))
_RAIZ = os.environ.get("PROJETO_RAIZ") or os.getcwd()
_ATIVOS = os.environ.get("ATIVOS_DIR") or os.path.join(_RAIZ, "ativos")
REF_IMG = os.environ.get("TOM_REF_IMG") or os.path.join(_ATIVOS, "tom-de-pele", "referencia.png")
REF_JSON = os.path.splitext(REF_IMG)[0] + ".json"                                   # medida da SUA referência (cache)
REF_JSON_PADRAO = os.path.join(AQUI, "..", "references", "tom-de-pele-referencia.json")  # números de partida, sem imagem
QS = (0.05, 0.25, 0.5, 0.75, 0.95)
W = 80
NITIDEZ = "unsharp=5:5:0.6"


def _rgb(arq, t=None, crop=None, rosto=None, extra=None):
    """quadro reduzido a W px de largura, só a caixa do rosto; devolve lista de (r,g,b) 0–255. `extra`: filtro aplicado antes."""
    vf = (f"crop={crop}," if crop else "") + (f"{extra}," if extra else "") + f"scale={W}:-2,format=rgb24"
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{t:.2f}"] if t is not None else []) + ["-i", arq, "-frames:v", "1", "-vf", vf, "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    h = len(raw) // (3 * W)
    x0, y0, x1, y1 = rosto
    px = []
    for y in range(int(y0 * h), int(y1 * h)):
        for x in range(int(x0 * W), int(x1 * W)):
            i = 3 * (y * W + x)
            px.append((raw[i], raw[i + 1], raw[i + 2]))
    return px


def pele(px):
    """pixels de pele: YCbCr clássico (fundo azul-violeta ou roxo tem Cb alto e fica fora), sem sombra profunda nem estouro."""
    out = []
    for r, g, b in px:
        y = 0.299 * r + 0.587 * g + 0.114 * b
        cb = 128 - 0.168736 * r - 0.331264 * g + 0.5 * b
        cr = 128 + 0.5 * r - 0.418688 * g - 0.081312 * b
        if 45 < y < 240 and 77 <= cb <= 127 and 135 <= cr <= 180 and r > g > b * 0.9:
            out.append((r, g, b))
    return out


def saturacao(px):
    return sum((max(p) - min(p)) / max(1, max(p)) for p in px) / len(px)


def quantis(px):
    res = []
    for c in range(3):
        v = sorted(p[c] for p in px)
        res.append([v[min(len(v) - 1, int(q * len(v)))] for q in QS])
    return res


def lab(r, g, b):
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    R, G, B = lin(r), lin(g), lin(b)
    X = (0.4124 * R + 0.3576 * G + 0.1805 * B) / 0.95047
    Y = 0.2126 * R + 0.7152 * G + 0.0722 * B
    Z = (0.0193 * R + 0.1192 * G + 0.9505 * B) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(Y) - 16, 500 * (f(X) - f(Y)), 200 * (f(Y) - f(Z))


def media_lab(px):
    n = len(px)
    m = [sum(p[c] for p in px) / n for c in range(3)]
    return lab(*m)


def referencia():
    if os.path.exists(REF_JSON):
        return json.load(open(REF_JSON, encoding="utf-8"))
    if os.path.exists(REF_IMG):
        px = pele(_rgb(REF_IMG, rosto=(0.15, 0.10, 0.85, 0.65)))  # o quadro é um recorte da webcam: mesma caixa usada na medição
        ref = dict(quantis=quantis(px), lab=[round(v, 2) for v in media_lab(px)], sat=round(saturacao(px), 3), pixels=len(px))
        json.dump(ref, open(REF_JSON, "w", encoding="utf-8"), indent=1)
        return ref
    print(f"aviso: sem quadro de referência em {REF_IMG} (TOM_REF_IMG); usando os números de partida do skill", file=sys.stderr)
    return json.load(open(REF_JSON_PADRAO, encoding="utf-8"))


def duracao(v):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v], capture_output=True, text=True).stdout)


def medir(video, crop, rosto, n):
    d = duracao(video)
    px = []
    for k in range(n):
        px += pele(_rgb(video, d * (k + 0.5) / n, crop, rosto))
    return px


def curvas(src_q, ref_q):
    """pontos (entrada→saída) por canal: quantis da pele de origem → da referência; 0→0 e 1→1; inclinação limitada."""
    canais = []
    for c in range(3):
        pts = [(0.0, 0.0)]
        for a, b in zip(src_q[c], ref_q[c]):
            a, b = a / 255, b / 255
            if a <= pts[-1][0] + 0.02 or a >= 0.98:  # quantil saturado (255) colidia com o ponto 1/1 e o ffmpeg recusava a curva (caso medido)
                continue
            b = max(b, pts[-1][1] + 0.01)
            b = min(b, pts[-1][1] + 2.2 * (a - pts[-1][0]))  # nada de degrau: no máx. 2,2× de ganho local
            pts.append((round(a, 4), round(b, 4)))
        pts.append((1.0, 1.0) if pts[-1][1] < 0.99 else (1.0, max(pts[-1][1], 0.995)))
        canais.append(" ".join(f"{a}/{b}" for a, b in pts))
    return canais


def filtro(video, crop="325:432:1552:325", rosto=(0.15, 0.10, 0.85, 0.65), n=8, relatorio=True):
    ref = referencia()
    px = medir(video, crop, rosto, n)
    if len(px) < 300:
        if relatorio:
            print(f"tom de pele: só {len(px)} px de pele em {os.path.basename(video)} — sem câmera ou sem rosto; vai a nitidez só")
        return NITIDEZ
    r, g, b = curvas(quantis(px), ref["quantis"])
    vf = f"curves=r='{r}':g='{g}':b='{b}',{NITIDEZ}"
    if relatorio:
        L0 = media_lab(px)
        print(f"tom de pele: {os.path.basename(video)} · pele L {L0[0]:.0f} a {L0[1]:.0f} b {L0[2]:.0f} → referência "
              f"L {ref['lab'][0]:.0f} a {ref['lab'][1]:.0f} b {ref['lab'][2]:.0f} (ΔE antes {de(L0, ref['lab']):.1f})")
    return vf


def _aplica(pts, v):
    """curva por pontos 'a/b a/b' aplicada a um valor 0–255 (linear entre pontos; o ffmpeg usa spline, diferença pequena)."""
    p = [tuple(map(float, s.split("/"))) for s in pts.split()]
    x = v / 255
    for (a0, b0), (a1, b1) in zip(p, p[1:]):
        if x <= a1:
            return 255 * (b0 + (b1 - b0) * (x - a0) / max(1e-6, a1 - a0))
    return 255 * p[-1][1]


def _pl(ts, gs):
    """expressão ffmpeg linear por partes em t (t do trecho começa em 0 com -ss antes do -i)."""
    e = f"{gs[-1]:.4f}"
    for k in range(len(ts) - 2, -1, -1):
        t0, t1, g0, g1 = ts[k], ts[k + 1], gs[k], gs[k + 1]
        e = f"if(lt(t\\,{t1:.2f})\\,{g0:.4f}+({g1 - g0:.4f})*(t-{t0:.2f})/{t1 - t0:.2f}\\,{e})"
    return f"if(lt(t\\,{ts[0]:.2f})\\,{gs[0]:.4f}\\,{e})"


def deriva(fonte, ini, fim, cv, ref, crop, rosto, passo=10.0):
    """gama por canal que varia no tempo (eq eval=frame): mede a pele a cada ~10 s DEPOIS da curva do trecho e corrige o
    que sobra até a mediana da referência; suaviza (média de 3) e interpola entre as medidas — sem degrau."""
    n = max(3, min(40, int((fim - ini) / passo) + 1))
    ts, gs = [], [[], [], []]
    for k in range(n):
        tk = (fim - ini) * (k + 0.5) / n
        px = pele(_rgb(fonte, ini + tk, crop, rosto))
        if len(px) < 150:
            continue
        ts.append(round(tk, 2))
        for c in range(3):
            m = sorted(_aplica(cv[c], p[c]) for p in px)[len(px) // 2]
            alvo = ref["quantis"][c][2]
            g = math.log(max(1, m) / 255) / math.log(max(1, alvo) / 255) if 1 < m < 254 and 1 < alvo < 254 else 1.0
            gs[c].append(max(0.8, min(1.25, g)))
    if len(ts) < 2:
        return "null"
    gs = [[sum(g[max(0, k - 1):k + 2]) / len(g[max(0, k - 1):k + 2]) for k in range(len(g))] for g in gs]
    # geq em RGB (canal puro; o eq trabalha em YUV e mexer no gama do R mudava o G). T = tempo do trecho.
    ex = [_pl(ts, g).replace("lt(t", "lt(T").replace("(t-", "(T-") for g in gs]
    return ("format=gbrp,geq=" + ":".join(f"{c}='255*pow({c}(X\\,Y)/255\\,1/({e}))'" for c, e in zip("rgb", ex)))


def ajuste(fonte, ini, fim, f, ref, crop, rosto, sat_max=1.25):
    """2ª passada (a 1ª versão deixava a pele "um pouco mais quente"): aplica o filtro de verdade em 3 quadros do trecho,
    mede a pele e corrige o resíduo — ganho por canal até a mediana da referência e saturação até a dela. As curvas
    sozinhas acertavam o matiz e deixavam a saturação ~10% baixa (spline do ffmpeg × aproximação linear)."""
    px = []
    for k in range(3):
        dt = (fim - ini) * (k + 0.5) / 3
        # o relógio T do geq começa em 0 no quadro buscado: desloca para o tempo do quadro dentro do trecho
        px += pele(_rgb(fonte, ini + dt, crop, rosto, extra=f.replace("(T", f"({dt:.2f}+T")))
    if len(px) < 150:
        return ""
    q = quantis(px)
    gan = [max(0.92, min(1.08, ref["quantis"][c][2] / max(1, q[c][2]))) for c in range(3)]
    sat = max(0.85, min(sat_max, ref.get("sat", saturacao(px)) / max(0.05, saturacao(px))))
    return f",colorchannelmixer=rr={gan[0]:.3f}:gg={gan[1]:.3f}:bb={gan[2]:.3f},eq=saturation={sat:.3f}"


def filtros_para_trechos(trechos, webcam=(1552, 325, 325, 432), rosto=(0.15, 0.10, 0.85, 0.65), vizinhos=2, sat_max=1.25, min_medir=1.5):
    """um filtro `curves` por trecho [(fonte, ini, fim), ...], na mesma API do antigo equalizar_tom (que esta substitui:
    ele levava ao tom cru da gravação-base e a cor viva fixa por cima errava 6–14 ΔE nas gravações medidas). A luz muda DENTRO da
    gravação (o começo pode sair mais quente), então mede cada trecho — e suaviza com os vizinhos da mesma fonte, para a cor
    não piscar a cada corte. Aplicar no recorte da câmera, antes de reduzir ruído/escalar; nitidez à parte (NITIDEZ)."""
    ref = referencia()
    x, y, w, h = webcam
    crop = f"{w}:{h}:{x}:{y}"
    cache, meds = {}, []
    for fonte, ini, fim in trechos:
        # trecho curto não é medido, só herda dos vizinhos: na transição do OBS para a câmera cheia (0,2 s) o quadro ainda é o
        # slide, o texto claro passava por "pele" e a média com ele escurecia o verde de 0,40 para 0,17 — rosto laranja e
        # parede colorida estourada na despedida
        if fim - ini < min_medir and len(trechos) > 1:
            meds.append(None)
            continue
        n = max(2, min(6, int((fim - ini) / 15) + 1))
        px = []
        for k in range(n):
            tk = round(ini + (fim - ini) * (k + 0.5) / n, 1)
            if (fonte, tk) not in cache:
                cache[(fonte, tk)] = pele(_rgb(fonte, tk, crop, rosto))
            px += cache[(fonte, tk)]
        meds.append(quantis(px) if len(px) >= 150 else None)
    out = []
    for i, (fonte, _, _) in enumerate(trechos):
        viz = [meds[j] for j in range(max(0, i - vizinhos), min(len(trechos), i + vizinhos + 1))
               if trechos[j][0] == fonte and meds[j] is not None]
        if not viz:
            out.append("null")
            continue
        q = [[sum(v[c][k] for v in viz) / len(viz) for k in range(len(QS))] for c in range(3)]
        cv = curvas(q, ref["quantis"])
        f = f"curves=r='{cv[0]}':g='{cv[1]}':b='{cv[2]}'"
        fonte_i, ini, fim = trechos[i]
        if fim - ini > 25:  # a luz anda DENTRO do trecho longo (caso medido: ΔE 0,9 → 9,6 no mesmo trecho de 5 min)
            f += "," + deriva(fonte_i, ini, fim, cv, ref, crop, rosto)
        out.append(f + ajuste(fonte_i, ini, fim, f, ref, crop, rosto, sat_max) if fim - ini >= min_medir else None)
    for i, (fonte, ini, fim) in enumerate(trechos):   # trecho curto usa o filtro inteiro do vizinho longo mais próximo: sem salto de cor
        if out[i] is None:
            js = sorted((abs(j - i), j) for j in range(len(trechos)) if out[j] not in (None, "null") and trechos[j][0] == fonte)
            out[i] = out[js[0][1]] if js else "null"
    sem = sum(f == "null" for f in out)
    print(f"tom de pele: {len(trechos)} trechos levados à referência aprovada" + (f" · {sem} sem rosto (ficam como estão)" if sem else ""))
    return out


def de(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video", nargs="?")
    ap.add_argument("--crop", default="325:432:1552:325")
    ap.add_argument("--rosto", default="0.15:0.10:0.85:0.65")
    ap.add_argument("--quadros", type=int, default=8)
    ap.add_argument("--json")
    ap.add_argument("--conferir", nargs="+", help="imagens (recorte da câmera) para medir ΔE da pele × referência")
    a = ap.parse_args()
    ref = referencia()
    if a.conferir:
        for f in a.conferir:
            px = pele(_rgb(f, rosto=tuple(map(float, a.rosto.split(":")))))
            L = media_lab(px) if px else (0, 0, 0)
            print(f"{os.path.basename(f)}: {len(px)} px de pele · L {L[0]:.1f} a {L[1]:.1f} b {L[2]:.1f} · ΔE × referência {de(L, ref['lab']):.1f}")
        return
    vf = filtro(a.video, a.crop, tuple(map(float, a.rosto.split(":"))), a.quadros)
    print(vf)
    if a.json:
        json.dump(dict(video=a.video, filtro=vf), open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
