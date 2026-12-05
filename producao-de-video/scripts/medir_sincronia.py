#!/usr/bin/env python3
"""Mede a sincronia boca × voz de um vídeo com rosto (gravação de aula, aula editada, short).

  python3 medir_sincronia.py video.mp4 --boca x,y,w,h [--de 0 --dur 60] [--janelas 3]

Como: a cada quadro (30 fps), mede quanto a REGIÃO DA BOCA mudou em relação ao quadro anterior (movimento) e a
energia da voz no mesmo instante; procura o deslocamento (−0,5 a +0,5 s) em que as duas curvas mais se parecem.
  atraso > 0  → o vídeo está ATRASADO em relação ao áudio (a boca mexe depois do som)
  atraso < 0  → o vídeo está ADIANTADO
Até ±45 ms o olho não percebe; acima de ~80 ms a boca "não bate". Com --janelas N mede N trechos seguidos: se o
atraso cresce de um trecho para o outro, é deriva acumulada (corte que soma erro), não atraso fixo da câmera.
`--boca` em pixels do vídeo medido: na gravação de aula a webcam fica em 1552,325,325,432 e a boca em
~1640,560,150,110; no rosto do short (810×1080, em 135,620) a boca fica em ~300,1260,480,260 do quadro final.
Só biblioteca padrão + ffmpeg.
"""
import argparse
import array
import math
import os
import subprocess
import sys

sys.dont_write_bytecode = True
os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
FPS = 30


def movimento(arq, boca, de, dur):
    x, y, w, h = boca
    W, H = 48, 32
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(de), "-t", str(dur), "-i", arq, "-vf",
                          f"fps={FPS},crop={w}:{h}:{x}:{y},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    n = len(raw) // (W * H)
    out, prev = [], None
    for i in range(n):
        f = raw[i * W * H:(i + 1) * W * H]
        out.append(0.0 if prev is None else sum(abs(a - b) for a, b in zip(f, prev)) / (W * H))
        prev = f
    return out


def energia(arq, de, dur):
    sr = 16000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(de), "-t", str(dur), "-i", arq, "-vn", "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True).stdout
    a = array.array("h", raw)
    hop = sr // FPS
    out = []
    for i in range(len(a) // hop):
        s = a[i * hop:(i + 1) * hop]
        out.append(math.sqrt(sum(v * v for v in s) / len(s)) if s else 0.0)
    return out  # envelope da voz: boca aberta ↔ som


def corr(a, b):
    n = min(len(a), len(b))
    if n < 10:
        return 0.0
    a, b = a[:n], b[:n]
    ma, mb = sum(a) / n, sum(b) / n
    sa = math.sqrt(sum((x - ma) ** 2 for x in a)) or 1
    sb = math.sqrt(sum((x - mb) ** 2 for x in b)) or 1
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def suave(v, k=3):
    return [sum(v[max(0, i - k):i + k + 1]) / len(v[max(0, i - k):i + k + 1]) for i in range(len(v))]


def atraso(mov, ene, max_lag=15):
    mov, ene = suave(mov), suave(ene)
    melhor = (-9, 0)
    for lag in range(-max_lag, max_lag + 1):  # lag > 0: o movimento vem depois da energia
        c = corr(mov[lag:], ene) if lag >= 0 else corr(mov, ene[-lag:])
        if c > melhor[0]:
            melhor = (c, lag)
    return melhor[1] / FPS, melhor[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--boca", required=True)
    ap.add_argument("--de", type=float, default=0)
    ap.add_argument("--dur", type=float, default=60)
    ap.add_argument("--janelas", type=int, default=1)
    a = ap.parse_args()
    boca = [int(v) for v in a.boca.split(",")]
    res = []
    for k in range(a.janelas):
        de = a.de + k * a.dur
        lag, c = atraso(movimento(a.video, boca, de, a.dur), energia(a.video, de, a.dur))
        res.append(lag)
        nota = "ok" if abs(lag) <= 0.045 else ("perceptível" if abs(lag) < 0.08 else "DESSINCRONIZADO")
        print(f"{de:7.1f}–{de + a.dur:7.1f} s  atraso do vídeo {lag * 1000:+5.0f} ms  (correlação {c:.2f})  {nota}")
    if len(res) > 1:
        print(f"deriva entre o primeiro e o último trecho: {(res[-1] - res[0]) * 1000:+.0f} ms")


if __name__ == "__main__":
    main()
