#!/usr/bin/env python3
"""Leva a identidade da marca (marca.json) para as composições HTML de um projeto de vídeo.

Os modelos em `modelos/` não trazem cor, fonte nem logo escritos à mão: tudo vem de variáveis CSS
(`--marca-primaria`, `--marca-clara`, `--fonte-titulo`…) declaradas num bloco marcado no começo do <style>:

    /*MARCA:BEGIN*/ :root{ ... } /*MARCA:END*/

Este script lê o `marca.json` e reescreve só esse bloco (pode rodar quantas vezes quiser; é idempotente). Copia também o
logo para `assets/` e gera as faixas de borda em SVG a partir da cor primária, se ainda não existirem.

  python3 aplicar_marca.py PASTA_DO_PROJETO [--marca caminho/marca.json] [--ver]

Onde está o marca.json (nesta ordem): --marca · MARCA_CONFIG · $PROJETO_RAIZ/marca.json (sem PROJETO_RAIZ, o diretório atual).
Sem arquivo, vale a paleta neutra do contrato (abaixo) e o aviso sai no stderr: o vídeo renderiza, só não é "da sua marca".

Formato do marca.json:
  {"nome": "Empresa Exemplo", "site": "https://exemplo.com",
   "cores": {"primaria": "#2563EB", "secundaria": "#0F172A", "destaque": "#F59E0B", "fundo": "#FFFFFF", "texto": "#111827",
             "apoio": ["#06B6D4", "#10B981", "#8B5CF6", "#EC4899", "#F97316", "#64748B"]},   <- "apoio" é opcional
   "fontes": {"titulo": "Inter", "texto": "Inter"},
   "logo": {"claro": "logo-claro.svg", "escuro": "logo-escuro.svg"}}      <- caminhos relativos ao marca.json
`logo.claro` = versão para fundo claro; `logo.escuro` = versão para fundo escuro (o vídeo é escuro por padrão e usa `escuro`).
`logo.simbolo` (opcional) = marca quadrada, usada em máscaras e no holograma da abertura; sem ele vale o logo escuro.
Fontes: se existir um arquivo (.woff2/.woff/.ttf/.otf) cujo nome comece com o nome da fonte, ao lado do marca.json, em
`$ATIVOS_DIR/fontes/` ou na pasta `assets/` do projeto, ele é copiado para `assets/` e declarado com @font-face; senão, o
navegador usa a fonte instalada na máquina (ou a genérica). Fonte de licença incerta: não coloque no projeto.
"""
import argparse
import colorsys
import glob
import json
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True

PADRAO = {
    "nome": "Empresa Exemplo", "site": "https://exemplo.com",
    "cores": {"primaria": "#2563EB", "secundaria": "#0F172A", "destaque": "#F59E0B", "fundo": "#FFFFFF", "texto": "#111827"},
    "fontes": {"titulo": "Inter", "texto": "Inter"},
    "logo": {"claro": "logo-claro.svg", "escuro": "logo-escuro.svg"},
}
BEGIN, END = "/*MARCA:BEGIN*/", "/*MARCA:END*/"


def hex2rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb2hex(r, g, b):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(v))) for v in (r, g, b))


def mistura(h, com, k):
    """k de 0 a 1: quanto da cor `com` entra na cor `h`."""
    a, b = hex2rgb(h), hex2rgb(com)
    return rgb2hex(*(x + (y - x) * k for x, y in zip(a, b)))


def luminancia(h):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (f(v) for v in hex2rgb(h))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def gira_matiz(h, graus):
    r, g, b = (v / 255 for v in hex2rgb(h))
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb((hh + graus / 360) % 1, min(max(ll, 0.45), 0.62), min(max(ss, 0.55), 0.9))
    return rgb2hex(r * 255, g * 255, b * 255)


def triplo(h):
    return "%d,%d,%d" % hex2rgb(h)


def achar_marca(arg):
    for c in (arg, os.environ.get("MARCA_CONFIG"),
              os.path.join(os.environ.get("PROJETO_RAIZ") or os.getcwd(), "marca.json")):
        if c and os.path.exists(c):
            return os.path.abspath(c)
    return None


def carregar(arg):
    caminho = achar_marca(arg)
    marca = json.loads(json.dumps(PADRAO))
    if not caminho:
        print("aviso: marca.json não encontrado (--marca, MARCA_CONFIG ou $PROJETO_RAIZ/marca.json); usando a paleta neutra padrão", file=sys.stderr)
        return marca, None
    d = json.load(open(caminho, encoding="utf-8"))
    for k in ("cores", "fontes", "logo"):
        marca[k].update(d.get(k) or {})
    marca["nome"], marca["site"] = d.get("nome", marca["nome"]), d.get("site", marca["site"])
    if (d.get("cores") or {}).get("apoio"):
        marca["cores"]["apoio"] = d["cores"]["apoio"]
    return marca, caminho


def variaveis(marca):
    c = marca["cores"]
    p, s, d, fundo, texto = c["primaria"], c["secundaria"], c["destaque"], c["fundo"], c["texto"]
    apoio = list(c.get("apoio") or [])
    base = [gira_matiz(p, g) for g in (35, 95, 155, 205, 265, 320)]
    while len(apoio) < 6:
        apoio.append(base[len(apoio)])
    escuro = s if luminancia(s) < 0.06 else "#000000"
    v = {
        "--marca-primaria": p, "--marca-primaria-rgb": triplo(p),
        "--marca-clara": mistura(p, "#FFFFFF", 0.28), "--marca-clara-rgb": triplo(mistura(p, "#FFFFFF", 0.28)),
        "--marca-media": mistura(p, "#000000", 0.12),
        "--marca-escura": mistura(p, "#000000", 0.45), "--marca-escura-rgb": triplo(mistura(p, "#000000", 0.45)),
        "--marca-suave": mistura(p, "#FFFFFF", 0.92), "--marca-suave-2": mistura(p, "#FFFFFF", 0.78),
        "--marca-secundaria": s, "--marca-destaque": d, "--marca-destaque-rgb": triplo(d),
        "--marca-fundo": fundo, "--marca-fundo-rgb": triplo(fundo), "--marca-texto": texto, "--marca-texto-rgb": triplo(texto),
        "--marca-fundo-video": escuro, "--marca-fundo-video-rgb": triplo(escuro),
        "--marca-fundo-video-2": mistura(escuro, "#FFFFFF", 0.08),
        "--marca-alerta": "#E5484D",
    }
    for i, a in enumerate(apoio[:6], 1):
        v[f"--marca-apoio-{i}"] = a
        v[f"--marca-apoio-{i}-rgb"] = triplo(a)
    ft, fx = marca["fontes"].get("titulo") or "Inter", marca["fontes"].get("texto") or "Inter"
    pilha = ", system-ui, -apple-system, 'Segoe UI', sans-serif"
    v["--fonte-titulo"] = f"'{ft}'" + pilha
    v["--fonte-texto"] = f"'{fx}'" + pilha
    return v


def achar_fonte(nome, pastas):
    chave = re.sub(r"[^a-z0-9]", "", nome.lower())
    for pasta in pastas:
        for ext in ("woff2", "woff", "ttf", "otf"):
            for f in sorted(glob.glob(os.path.join(pasta, f"*.{ext}"))):
                if re.sub(r"[^a-z0-9]", "", os.path.basename(f).lower()).startswith(chave):
                    return f
    return None


def bloco(marca, fontes_css):
    linhas = [BEGIN, f"/* gerado por scripts/aplicar_marca.py a partir do marca.json de {marca['nome']} */"]
    linhas += fontes_css
    linhas.append(":root{")
    for k, val in variaveis(marca).items():
        linhas.append(f"  {k}: {val};")
    linhas.append("}")
    linhas.append(END)
    return "\n".join(linhas)


def faixas(pasta_assets, p, escura):
    """Faixas de borda de 124 px (listras diagonais e coluna geométrica) na cor da marca; só cria se faltar."""
    h = 1080
    listras = "".join(f'<polygon points="{-20},{y + 60} {144},{y - 100} {144},{y - 60} {-20},{y + 100}" fill="{p}"/>' for y in range(0, h + 200, 80))
    geo = "".join(f'<rect x="{(i % 2) * 62}" y="{i * 62}" width="62" height="62" fill="{p if i % 3 else escura}"/>' for i in range(0, h // 62 + 1))
    svgs = {
        "faixa-listras": f'<svg xmlns="http://www.w3.org/2000/svg" width="124" height="{h}" viewBox="0 0 124 {h}"><clipPath id="c"><rect width="124" height="{h}"/></clipPath><g clip-path="url(#c)">{listras}</g></svg>',
        "faixa-geo": f'<svg xmlns="http://www.w3.org/2000/svg" width="124" height="{h}" viewBox="0 0 124 {h}">{geo}</svg>',
    }
    feitos = []
    for nome, svg in svgs.items():
        for lado in ("esq", "dir"):
            alvo = os.path.join(pasta_assets, f"{nome}-{lado}.svg")
            if not os.path.exists(alvo):
                open(alvo, "w", encoding="utf-8").write(svg)
                feitos.append(os.path.basename(alvo))
    return feitos


def aplicar(proj, marca_arg=None, silencioso=False):
    """Aplica a marca numa pasta de projeto de vídeo. Devolve (marca, arquivos_copiados, faixas_geradas, n_html)."""
    marca, caminho = carregar(marca_arg)
    proj = os.path.abspath(proj)
    assets = os.path.join(proj, "assets")
    os.makedirs(assets, exist_ok=True)
    raiz = os.environ.get("PROJETO_RAIZ") or os.getcwd()
    ativos = os.environ.get("ATIVOS_DIR") or os.path.join(raiz, "ativos")
    pastas_fonte = [d for d in ((os.path.dirname(caminho) if caminho else None), os.path.join(ativos, "fontes"), assets) if d]
    fontes_css, copiadas = [], []
    for nome in dict.fromkeys([marca["fontes"].get("titulo") or "Inter", marca["fontes"].get("texto") or "Inter"]):
        f = achar_fonte(nome, pastas_fonte)
        if f:
            dst = os.path.join(assets, os.path.basename(f))
            if os.path.abspath(f) != os.path.abspath(dst):
                shutil.copy2(f, dst)
            fmt = {"woff2": "woff2", "woff": "woff", "ttf": "truetype", "otf": "opentype"}[f.rsplit(".", 1)[1].lower()]
            fontes_css.append(f"@font-face {{ font-family: '{nome}'; src: url('assets/{os.path.basename(f)}') format('{fmt}'); font-weight: 100 900; }}")
            copiadas.append(os.path.basename(f))
        elif not silencioso:
            print(f"aviso: arquivo da fonte '{nome}' não encontrado; vale a fonte instalada na máquina (ou a genérica)", file=sys.stderr)
    for chave, destino in (("escuro", "logo-escuro"), ("claro", "logo-claro")):
        rel = marca["logo"].get(chave)
        src = os.path.join(os.path.dirname(caminho), rel) if (caminho and rel) else None
        if src and os.path.exists(src):
            ext = os.path.splitext(src)[1]
            shutil.copy2(src, os.path.join(assets, destino + ext))
            copiadas.append(destino + ext)
        elif not silencioso and not glob.glob(os.path.join(assets, destino + ".*")):
            print(f"aviso: logo '{chave}' ({rel}) não encontrado ao lado do marca.json; coloque assets/{destino}.svg à mão", file=sys.stderr)
    # símbolo (marca quadrada) para máscaras e hologramas: logo.simbolo, ou o logo escuro como reserva
    rel = marca["logo"].get("simbolo")
    src = os.path.join(os.path.dirname(caminho), rel) if (caminho and rel) else None
    if src and os.path.exists(src):
        shutil.copy2(src, os.path.join(assets, "simbolo" + os.path.splitext(src)[1]))
    elif not os.path.exists(os.path.join(assets, "simbolo.svg")):
        for ext in (".svg", ".png"):
            esc_ = os.path.join(assets, "logo-escuro" + ext)
            if os.path.exists(esc_):
                shutil.copy2(esc_, os.path.join(assets, "simbolo" + ext))
                break
    novo = bloco(marca, fontes_css)
    n = 0
    for f in glob.glob(os.path.join(proj, "**", "*.html"), recursive=True):
        if any(x in f for x in ("node_modules", os.sep + "renders" + os.sep)):
            continue
        s = open(f, encoding="utf-8").read()
        if BEGIN in s and END in s:
            s2 = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), lambda _: novo, s, flags=re.S)
            if s2 != s:
                open(f, "w", encoding="utf-8").write(s2)
            n += 1
    feitas = faixas(assets, marca["cores"]["primaria"], mistura(marca["cores"]["primaria"], "#000000", 0.45))
    return marca, copiadas, feitas, n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("projeto", help="pasta do projeto de vídeo (com os .html)")
    ap.add_argument("--marca", help="caminho do marca.json")
    ap.add_argument("--ver", action="store_true", help="só mostra as variáveis, não grava nada")
    a = ap.parse_args()
    if a.ver:
        marca, _ = carregar(a.marca)
        for k, val in variaveis(marca).items():
            print(f"{k}: {val}")
        return
    marca, copiadas, feitas, n = aplicar(a.projeto, a.marca)
    print(f"marca '{marca['nome']}' aplicada em {n} HTML(s) de {os.path.abspath(a.projeto)}")
    if copiadas:
        print("copiados para assets/:", ", ".join(copiadas))
    if feitas:
        print("faixas geradas em assets/:", ", ".join(feitas))


if __name__ == "__main__":
    main()
