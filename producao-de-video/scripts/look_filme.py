#!/usr/bin/env python3
"""Looks de filme para vídeo e imagem, traduzidos para filtros do ffmpeg.

Os valores dos presets são pontos de partida próprios, que aproximam o caráter de
cada filme, não a ciência dele. A tradução para ffmpeg também é aproximada:
confira o resultado no quadro, não no número.

Ordem de uso: corrija primeiro (tom de pele, exposição, balanço de branco) e só
depois aplique o look. Um look sobre uma dominante de cor só a congela.

Uso:
  look_filme.py --listar
  look_filme.py --filtro kodak-2383 [--intensidade 0.7]   # imprime a cadeia -vf
  look_filme.py kodak-2383 entrada.jpg saida.jpg [--intensidade 0.7]
  look_filme.py --folha entrada.jpg folha.jpg            # todos os looks lado a lado
Como módulo: filtro(nome, intensidade=1.0) devolve a cadeia ffmpeg.
"""
import math
import subprocess
import sys

NEUTRO = {"contrast": 1.0, "saturation": 1.0, "vibrance": 0.0, "temperature": 6500, "tint": 0,
          "blacks": 0.0, "whites": 0.0, "shadows": 0.0, "highlights": 0.0}

# Pontos de partida do caráter de cada look; ajuste a olho no quadro.
PRESETS = {
    "kodak-2383": ("Kodak 2383, cópia de cinema: quente, contrastado, pretos densos, sombra azul-esverdeada, altas âmbar",
        {"contrast": 1.2, "saturation": 1.1, "vibrance": 0.08, "temperature": 6750, "blacks": -0.08, "whites": 0.04,
         "shadowsHue": 190, "shadowsAmount": 0.10, "highsHue": 42, "highsAmount": 0.10,
         "masterCurve": [[0, 0.025], [0.25, 0.22], [0.75, 0.82], [1, 0.97]]}),
    "kodak-2389": ("Kodak 2389, cópia de baixo contraste: limpo, neutro, saída suave das altas",
        {"contrast": 1.06, "saturation": 1.02, "temperature": 6560, "blacks": -0.03, "highsHue": 44, "highsAmount": 0.05,
         "masterCurve": [[0, 0.02], [0.3, 0.29], [0.7, 0.71], [1, 0.985]]}),
    "fuji-eterna": ("Fuji Eterna (3513): suave, verde pastel, pretos leitosos; o preto levantado é a assinatura",
        {"contrast": 1.04, "saturation": 0.93, "vibrance": 0.1, "temperature": 6350, "blacks": 0.07, "shadows": 0.09,
         "highlights": -0.13, "whites": -0.03, "midsHue": 125, "midsAmount": 0.07, "shadowsHue": 180, "shadowsAmount": 0.09,
         "masterCurve": [[0, 0.055], [0.25, 0.265], [0.8, 0.81], [1, 0.945]]}),
    "kodak-portra": ("Kodak Portra, negativo quente: suave e favorável à pele; confira se cresceu o laranja, não o vermelho",
        {"contrast": 1.04, "saturation": 1.0, "vibrance": 0.13, "temperature": 6850, "tint": -2, "blacks": 0.05,
         "highlights": -0.09, "highsHue": 36, "highsAmount": 0.07,
         "hueCurves": [{"targetHue": 30, "satScale": 1.07, "hueShift": -3}]}),
    "bleach-bypass": ("Bleach bypass: dessaturado, contraste alto, metálico (saturação de 0.4 a 0.7 conforme a intensidade)",
        {"contrast": 1.3, "saturation": 0.6, "temperature": 6350, "tint": 4, "blacks": -0.12, "whites": 0.08,
         "masterCurve": [[0, 0.0], [0.2, 0.14], [0.8, 0.89], [1, 1.0]]}),
    "teal-orange": ("Teal & orange: sombras frias, pele quente; laranja contido para o rosto não estourar",
        {"contrast": 1.15, "saturation": 1.08, "vibrance": 0.12, "shadowsHue": 205, "shadowsAmount": 0.18,
         "highsHue": 32, "highsAmount": 0.13, "hueCurves": [{"targetHue": 30, "satScale": 1.12}]}),
    "vintage": ("Vintage desbotado: pretos leitosos, pouca saturação, amarelado de tempo; o preto nunca chega a 0",
        {"contrast": 0.96, "saturation": 0.82, "temperature": 6650, "tint": 3, "blacks": 0.11, "highlights": -0.09,
         "masterCurve": [[0, 0.09], [0.5, 0.51], [1, 0.93]]}),
}

# Constantes da tradução, calibradas a olho em 02/12/2026 (folha de teste).
K_RODA = 0.6        # quanto do *Amount vira deslocamento no colorbalance
K_PONTO = 0.25      # blacks/whites → deslocamento do ponto da curva
K_CONTRASTE = 0.15  # contraste → abertura da curva em S (pontas fixas, nada é cortado)
K_ZONA = 0.08       # shadows/highlights → deslocamento em 0.25/0.75


def _mix(a, b, k):
    return a + (b - a) * k


def _pts(pontos):
    return " ".join(f"{max(0, min(1, x)):.3f}/{max(0, min(1, y)):.3f}" for x, y in pontos)


def _roda(hue, amount, k):
    """direção de cor do matiz (0 vermelho, 120 verde, 240 azul) → deslocamento r/g/b."""
    h = math.radians(hue)
    return [amount * k * K_RODA * math.cos(h - math.radians(c)) for c in (0, 120, 240)]


def filtro(nome, intensidade=1.0):
    p = dict(NEUTRO)
    p.update(PRESETS[nome][1])
    k = max(0.0, min(1.5, intensidade))
    v = {c: _mix(NEUTRO[c], p[c], k) for c in NEUTRO}
    cadeia = []

    # 1. curva de tom (toe e shoulder do filme)
    if "masterCurve" in p:
        curva = [(x, _mix(x, y, k)) for x, y in p["masterCurve"]]
        cadeia.append(f"curves=m='{_pts(curva)}'")

    # 2. pontos de preto/branco e zonas
    b, w, sh, hl = v["blacks"], v["whites"], v["shadows"], v["highlights"]
    if any(abs(t) > 1e-6 for t in (b, w, sh, hl)):
        ini = (0, b * K_PONTO) if b >= 0 else (-b * K_PONTO, 0)
        fim = (1 - w * K_PONTO, 1) if w >= 0 else (1, 1 + w * K_PONTO)
        cadeia.append(f"curves=m='{_pts([ini, (0.25, 0.25 + sh * K_ZONA), (0.75, 0.75 + hl * K_ZONA), fim])}'")

    # 3. contraste como curva em S com as pontas fixas (o eq=contrast do ffmpeg estica linear em torno de 0,5
    #    e esmaga as sombras de cena escura e de pele escura; medido na folha de 02/12/2026) e saturação
    d = (v["contrast"] - 1) * K_CONTRASTE
    if abs(d) > 1e-6:
        cadeia.append(f"curves=m='{_pts([(0, 0), (0.25, 0.25 - d), (0.5, 0.5), (0.75, 0.75 + d), (1, 1)])}'")
    cadeia.append(f"eq=saturation={v['saturation']:.3f}")
    if abs(v["vibrance"]) > 1e-6:
        cadeia.append(f"vibrance=intensity={v['vibrance']:.3f}")

    # 4. temperatura e tinta (aqui: maior = mais quente; no ffmpeg: menor = mais quente)
    if abs(v["temperature"] - 6500) > 1:
        cadeia.append(f"colortemperature=temperature={13000 - v['temperature']:.0f}")
    bal = {"s": [0, 0, 0], "m": [0, 0, 0], "h": [0, 0, 0]}
    if abs(v["tint"]) > 1e-6:  # +tinta = verde, −tinta = magenta
        bal["m"][1] += v["tint"] / 100 * 0.5
    for zona, chave in (("s", "shadows"), ("m", "mids"), ("h", "highs")):
        if f"{chave}Hue" in p:
            for i, d in enumerate(_roda(p[f"{chave}Hue"], p[f"{chave}Amount"], k)):
                bal[zona][i] += d
    partes = [f"{c}{z}={bal[z][i]:.3f}" for z in "smh" for i, c in enumerate("rgb") if abs(bal[z][i]) > 1e-4]
    if partes:
        cadeia.append("colorbalance=" + ":".join(partes))

    # 5. curva de matiz no laranja da pele (huesaturation trabalha por faixa: r+y cobre o laranja)
    for alvo in p.get("hueCurves", []):
        sat = (alvo.get("satScale", 1) - 1) * k
        hue = alvo.get("hueShift", 0) * k
        cadeia.append(f"huesaturation=hue={hue:.1f}:saturation={sat:.3f}:colors=r+y")
    return ",".join(cadeia)


def aplicar(nome, entrada, saida, intensidade=1.0):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", entrada, "-vf", filtro(nome, intensidade), saida], check=True)


def folha(entrada, saida):
    from PIL import Image, ImageDraw
    import tempfile, os
    with tempfile.TemporaryDirectory() as tmp:
        imgs = [("original", Image.open(entrada).convert("RGB"))]
        for nome in PRESETS:
            alvo = os.path.join(tmp, f"{nome}.png")
            aplicar(nome, entrada, alvo)
            imgs.append((nome, Image.open(alvo).convert("RGB")))
    larg = 480
    imgs = [(n, im.resize((larg, round(im.height * larg / im.width)))) for n, im in imgs]
    alt = imgs[0][1].height + 28
    cols = 4
    lin = math.ceil(len(imgs) / cols)
    tela = Image.new("RGB", (cols * larg, lin * alt), "white")
    d = ImageDraw.Draw(tela)
    for i, (n, im) in enumerate(imgs):
        x, y = (i % cols) * larg, (i // cols) * alt
        tela.paste(im, (x, y + 28))
        d.text((x + 8, y + 8), n, fill="black")
    tela.save(saida, quality=90)


def main(a):
    inten = 1.0
    if "--intensidade" in a:
        i = a.index("--intensidade")
        inten = float(a[i + 1])
        del a[i:i + 2]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
    elif a[0] == "--listar":
        for n, (desc, _) in PRESETS.items():
            print(f"{n:15} {desc}")
    elif a[0] == "--filtro":
        print(filtro(a[1], inten))
    elif a[0] == "--folha":
        folha(a[1], a[2])
    else:
        aplicar(a[0], a[1], a[2], inten)


if __name__ == "__main__":
    main(sys.argv[1:])
