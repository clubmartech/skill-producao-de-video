#!/usr/bin/env python3
"""Analisa o ESTILO de vídeos do YouTube sem baixar o vídeo: título, canal, duração, descrição e um mosaico
com 1 quadro por segundo (os storyboards de pré-visualização que o próprio YouTube serve).

  python3 analisar_referencia.py URL_OU_ID [URL_OU_ID ...] --saida pasta

Por vídeo gera:  <id>.mosaico.jpg  (todos os quadros, em ordem, ~160 px cada)  e  meta.json (títulos e descrições).
Depois OLHE cada mosaico (leia da esquerda para a direita, de cima para baixo: o tempo corre assim).

O QUE ESTE MÉTODO NÃO VÊ — diga sempre ao usuário: áudio e música, fala (a legenda pública costuma vir vazia),
resolução real, e o que acontece entre dois quadros (a transição é inferida). Serve para paleta, composição,
tipografia, estrutura de atos e ritmo de troca de cena; não serve para sincronia fina nem para som.
Material de terceiros: analisa-se o ESTILO (ideias), nunca se copia peça, logo, imagem ou trecho.
Precisa de ffmpeg/ffprobe (brew install ffmpeg). Só biblioteca padrão do Python.
"""
import argparse
import html
import json
import math
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

sys.dont_write_bytecode = True
os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
UA = {"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en;q=0.8"}


def vid(s):
    m = re.search(r"(?:v=|youtu\.be/|shorts/)([\w-]{11})", s)
    return m.group(1) if m else s.strip()


def get(u, binario=False):
    d = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
    return d if binario else d.decode("utf-8", "replace")


def ff(*a):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


def analisar(i, pasta):
    h = get("https://www.youtube.com/watch?v=" + i)
    t = re.search(r"<title>(.*?) - YouTube</title>", h)
    m = {"id": i, "titulo": html.unescape(t.group(1)) if t else "?"}
    for chave, rx in (("canal", r'"author":"([^"]+)"'), ("seg", r'"lengthSeconds":"(\d+)"'), ("views", r'"viewCount":"(\d+)"')):
        r = re.search(rx, h)
        m[chave] = (int(r.group(1)) if chave in ("seg", "views") else r.group(1)) if r else None
    r = re.search(r'"shortDescription":"(.*?)","isCrawlable"', h, re.S)
    m["desc"] = json.loads('"' + r.group(1) + '"')[:600] if r else ""
    sp = re.search(r'"playerStoryboardSpecRenderer":\{"spec":"(.*?)"', h)
    if not sp:
        m["erro"] = "sem storyboard público"
        return m
    spec = json.loads('"' + sp.group(1) + '"').split("|")
    base, niveis = spec[0], [p.split("#") for p in spec[1:]]
    k = len(niveis) - 1
    w, hh, n, cols, rows, _, nome, sig = int(niveis[k][0]), int(niveis[k][1]), int(niveis[k][2]), int(niveis[k][3]), int(niveis[k][4]), niveis[k][5], niveis[k][6], niveis[k][7]
    por_folha = cols * rows
    folhas = math.ceil(n / por_folha)
    TW = 160  # largura final de cada quadro no mosaico
    th = round(TW * hh / w)
    arqs = []
    for s in range(folhas):
        url = base.replace("$L", str(k)).replace("$N", nome).replace("$M", str(s)) + "&sigh=" + urllib.parse.quote(sig)
        bruto = os.path.join(pasta, f"_{i}_{s}.jpg")
        open(bruto, "wb").write(get(url, True))
        q = min(por_folha, n - s * por_folha)
        linhas = math.ceil(q / cols)
        out = os.path.join(pasta, f"_{i}_{s}_n.jpg")
        # reduz a folha para tiles de TW px e completa com preto até a grade cheia
        ff("-i", bruto, "-vf", f"scale={cols * TW}:{linhas * th},pad={cols * TW}:{rows * th}:0:0:black,setsar=1", out)
        os.remove(bruto)
        arqs.append(out)
    por_linha = max(1, 1600 // (cols * TW))  # quantas folhas lado a lado (~1600 px de largura)
    linhas_img = []
    for r0 in range(0, len(arqs), por_linha):
        grp = arqs[r0:r0 + por_linha]
        lin = os.path.join(pasta, f"_{i}_l{r0}.jpg")
        ff(*sum([["-i", g] for g in grp], []), "-filter_complex", f"hstack=inputs={len(grp)}" if len(grp) > 1 else "null", lin)
        linhas_img.append(lin)
    final = os.path.join(pasta, f"{i}.mosaico.jpg")
    if len(linhas_img) == 1:
        os.replace(linhas_img[0], final)
    else:  # linhas de larguras diferentes: completa a última com preto antes de empilhar
        W = max(int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=width", "-of", "csv=p=0", l], capture_output=True, text=True).stdout.split()[0]) for l in linhas_img)
        pads = []
        for l in linhas_img:
            p = l.replace(".jpg", "_p.jpg")
            ff("-i", l, "-vf", f"pad={W}:ih:0:0:black", p)
            pads.append(p)
        ff(*sum([["-i", p] for p in pads], []), "-filter_complex", f"vstack=inputs={len(pads)}", final)
        for p in pads:
            os.remove(p)
    for f in arqs + linhas_img:
        if os.path.exists(f):
            os.remove(f)
    m["mosaico"] = final
    m["quadros"] = n
    m["quadro_px"] = f"{TW}x{th}"
    return m


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("videos", nargs="+")
    ap.add_argument("--saida", required=True)
    a = ap.parse_args()
    os.makedirs(a.saida, exist_ok=True)
    todos = []
    for v in a.videos:
        i = vid(v)
        try:
            m = analisar(i, a.saida)
        except Exception as e:
            m = {"id": i, "erro": str(e)[:100]}
        todos.append(m)
        dur = f"{m['seg'] // 60}:{m['seg'] % 60:02d}" if m.get("seg") else "?"
        print(f"{i} | {dur:>5} | {str(m.get('canal', '?'))[:22]:<22} | {m.get('titulo', m.get('erro'))[:70]}" + (f"\n    → {m['mosaico']}" if m.get("mosaico") else ""))
    json.dump(todos, open(os.path.join(a.saida, "meta.json"), "w"), ensure_ascii=False, indent=1)
    print("\nOLHE cada mosaico. Limites: sem áudio, sem fala, ~160 px por quadro, transição inferida.")


if __name__ == "__main__":
    main()
