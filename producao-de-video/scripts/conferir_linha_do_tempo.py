#!/usr/bin/env python3
"""Prova de sincronia de um vídeo montado por cortes: o quadro no meio de cada trecho do vídeo editado tem de ser
o MESMO quadro da gravação no ponto que o plano manda. Se for, a imagem está no lugar; o áudio é cortado nos mesmos
pontos com precisão de amostra — logo, boca e voz batem.

  python3 conferir_linha_do_tempo.py plano.json editado.mp4 gravacao.mp4|auto   (auto = aula em várias partes) [--crop 325:432:1552:325] [--desloc 0] [--cada 3]

  --crop   região comparada (padrão: a webcam da gravação de aula; para o short, use o rosto.mp4 com --crop 810:1080:0:0
           e compare com a gravação usando o crop da webcam: o script reduz as duas para 40×52 e compara a forma).
  --desloc segundos antes do conteúdo no editado (ex.: o cartão de abertura da aula editada, 3,6 s; use 0 no base.mp4).
Erro de 0–1 quadro = ok. Erro que cresce ao longo do vídeo = deriva (trecho com duração que não é de quadros inteiros).
"""
import argparse
import json
import math
import os
import subprocess
import sys

sys.dont_write_bytecode = True
os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")


def quadros(arq, t0, n, crop):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t0):.4f}", "-i", arq, "-vf", f"fps=30,crop={crop},scale=40:52,format=gray",
                          "-frames:v", str(n), "-f", "rawvideo", "-"], capture_output=True).stdout
    L = 40 * 52
    return [raw[i * L:(i + 1) * L] for i in range(len(raw) // L)]


def cor(a, b):
    n = len(a)
    ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a)) or 1
    sb = math.sqrt(sum((y - mb) ** 2 for y in b)) or 1
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plano")
    ap.add_argument("editado")
    ap.add_argument("gravacao")
    ap.add_argument("--crop", default="325:432:1552:325")
    ap.add_argument("--crop-editado")
    ap.add_argument("--desloc", type=float, default=0)
    ap.add_argument("--cada", type=int, default=1)
    a = ap.parse_args()
    p = json.load(open(a.plano, encoding="utf-8"))
    erros = []
    for k in range(0, len(p["trechos"]), a.cada):
        t = p["trechos"][k]
        dur = t["origem_fim"] - t["origem_ini"]
        if dur < 1.0:
            continue
        off = min(0.6, dur / 2)
        alvo = quadros(a.editado, a.desloc + t["saida_ini"] + off, 1, a.crop_editado or a.crop)
        src = quadros(t.get("fonte") if a.gravacao == "auto" else a.gravacao, t["origem_ini"] + off - 10 / 30, 21, a.crop)  # "auto": cada trecho na sua gravação (aula em partes)
        if not alvo:  # o editado acaba antes deste trecho: falha, não "pula"
            erros.append(99)
            print(f"trecho {k:3d} (saída {t['saida_ini']:7.1f} s): O EDITADO ACABA ANTES — vídeo curto")
            continue
        if len(src) < 21:
            continue
        sc = [cor(alvo[0], f) for f in src]
        best = max(range(len(sc)), key=lambda i: sc[i]) - 10
        if max(sc) < 0.9:  # quadro que não existe na gravação (imagem congelada, trecho errado): não é "0 quadro de erro"
            best = 99
        erros.append(best)
        print(f"trecho {k:3d} (saída {t['saida_ini']:7.1f} s): " + (f"{best:+d} quadro(s) ({best * 1000 / 30:+.0f} ms)" if best != 99 else "QUADRO NÃO ENCONTRADO na gravação") + f" · semelhança {max(sc):.3f}")
    if not erros:
        sys.exit("nenhum trecho comparável")
    pior = max(abs(x) for x in erros)
    print(f"\nerro máximo: {pior} quadro(s) — " + ("OK (sincronia garantida)" if pior <= 1 else "FALHA: imagem fora do lugar; refaça os trechos"))
    sys.exit(0 if pior <= 1 else 1)


if __name__ == "__main__":
    main()
