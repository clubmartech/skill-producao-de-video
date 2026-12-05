#!/usr/bin/env python3
"""Transcrição local com tempo POR PALAVRA (Whisper large-v3-turbo via faster-whisper), sem enviar nada para fora.

  python3 transcrever.py gravacao.mp4 [--saida pasta] [--inicio 120 --duracao 90] [--modelo turbo|small]

Gera, ao lado (ou em --saida): <nome>.palavras.json (segmentos + palavras com início, fim e confiança),
<nome>.srt (legenda por frase, 2–6 palavras por bloco, cortada em vírgula ou vão ≥ 0,15 s) e <nome>.txt.
É o "relógio de palavras" de que dependem: corte de fala na pausa, legenda queimada, camera-3d-captions,
âncora de efeito na palavra dita. Palavra com confiança < 0,5 sai listada no fim: confira no ouvido.

Ambiente: o venv apontado por `WHISPER_VENV` (padrão `~/.local/share/video-skills/venv-whisper`; Python 3.12 + faster-whisper;
modelo em ~/.cache/huggingface, ~1,6 GB, baixado na primeira execução). Se o python atual não tem faster_whisper, o script
se reexecuta nesse ambiente. Recriar: python3.12 -m venv <pasta> && <pasta>/bin/pip install faster-whisper
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

VENV = os.path.join(os.path.expanduser(os.environ.get("WHISPER_VENV", "~/.local/share/video-skills/venv-whisper")), "bin", "python")
MODELOS = {"turbo": "mobiuslabsgmbh/faster-whisper-large-v3-turbo", "small": "small"}

try:
    from faster_whisper import WhisperModel
except ImportError:
    # compara o ambiente (sys.prefix), não o binário: o python do venv é link para o mesmo binário do sistema
    if os.path.exists(VENV) and os.path.realpath(sys.prefix) != os.path.realpath(os.path.dirname(os.path.dirname(VENV))):
        os.execv(VENV, [VENV] + sys.argv)
    sys.exit("faster-whisper ausente e ambiente não encontrado em " + VENV)


def ts(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")


def blocos(palavras, maxp=6):
    """Junta palavras em blocos de 2–6, cortando em pontuação, vírgula ou vão ≥ 0,15 s."""
    out, cur = [], []
    for i, w in enumerate(palavras):
        cur.append(w)
        prox = palavras[i + 1] if i + 1 < len(palavras) else None
        vao = (prox["inicio"] - w["fim"]) if prox else 1
        fecha = w["palavra"].rstrip().endswith((".", "?", "!", ",", ";", ":")) or vao >= 0.15
        if prox is None or len(cur) >= maxp or (fecha and len(cur) >= 2):
            out.append(cur)
            cur = []
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--saida")
    ap.add_argument("--inicio", type=float, default=0.0)
    ap.add_argument("--duracao", type=float)
    ap.add_argument("--modelo", default="turbo", choices=MODELOS)
    ap.add_argument("--idioma", default=os.environ.get("IDIOMA_FALA", "pt"), help="código do idioma falado (pt, en, es…); padrão: IDIOMA_FALA ou pt")
    a = ap.parse_args()
    nome = os.path.splitext(os.path.basename(a.arquivo))[0]
    pasta = a.saida or os.path.dirname(os.path.abspath(a.arquivo))
    os.makedirs(pasta, exist_ok=True)
    env = {**os.environ, "PATH": "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")}
    with tempfile.TemporaryDirectory() as tmp:
        wav = os.path.join(tmp, "a.wav")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(a.inicio), "-i", a.arquivo] + \
              (["-t", str(a.duracao)] if a.duracao else []) + ["-vn", "-ac", "1", "-ar", "16000", wav]
        subprocess.run(cmd, check=True, env=env)
        modelo = WhisperModel(MODELOS[a.modelo], device="cpu", compute_type="int8")
        import wave
        import numpy as np
        with wave.open(wav) as wf:  # decodifica aqui: o PyAV de algumas versões quebra o decode_audio do faster-whisper
            audio = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768.0
        segs, info = modelo.transcribe(audio, language=a.idioma, word_timestamps=True, vad_filter=True,
                                       vad_parameters={"min_silence_duration_ms": 300})
        segmentos, palavras = [], []
        for s in segs:
            ws = [{"palavra": w.word.strip(), "inicio": round(w.start + a.inicio, 3), "fim": round(w.end + a.inicio, 3),
                   "confianca": round(w.probability, 3)} for w in (s.words or [])]
            segmentos.append({"inicio": round(s.start + a.inicio, 3), "fim": round(s.end + a.inicio, 3),
                              "texto": s.text.strip(), "palavras": ws})
            palavras += ws
    base = os.path.join(pasta, nome)
    json.dump({"fonte": os.path.abspath(a.arquivo), "idioma": info.language, "modelo": MODELOS[a.modelo],
               "segmentos": segmentos}, open(base + ".palavras.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(base + ".srt", "w", encoding="utf-8") as f:
        for i, b in enumerate(blocos(palavras), 1):
            f.write(f"{i}\n{ts(b[0]['inicio'])} --> {ts(b[-1]['fim'])}\n{' '.join(w['palavra'] for w in b)}\n\n")
    open(base + ".txt", "w", encoding="utf-8").write("\n".join(s["texto"] for s in segmentos) + "\n")
    duvida = [w for w in palavras if w["confianca"] < 0.5]
    print(f"OK · {len(palavras)} palavras em {len(segmentos)} segmentos → {base}.palavras.json · .srt · .txt")
    if duvida:
        print("Confira no ouvido (confiança < 0,5): " + ", ".join(f"{w['palavra']}@{w['inicio']:.2f}s" for w in duvida[:30]))


if __name__ == "__main__":
    main()
