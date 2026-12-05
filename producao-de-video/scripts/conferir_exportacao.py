#!/usr/bin/env python3
"""Confere se o MP4 final está no formato que Instagram/TikTok aceitam sem recodificar
(o que costuma lavar a cor ou trocar o codec sozinho). É o complemento de `verificar_video.py`:
aquele mede ritmo, som e sincronia; este mede só o **contêiner e a imagem crua** — codec,
espaço de cor, faixas e se o arquivo decodifica inteiro sem erro. Nenhum dos dois cobre o outro.

  python3 conferir_exportacao.py video.mp4 --duracao 30 --fps 30 [--resolucao 1080x1920]

BLOQUEIA (exit 1): vídeo não é h264 · pix_fmt não é yuv420p · faixas de áudio != 1 (nem 0) ·
                    decodificação completa com erro
AVISA: faixa de cor não é bt709 (raro em captura de tela/navegador, mas lava a cor se vier errado) ·
       intervalo de cor não é limitado/tv (o mesmo efeito lavado, mais comum ainda) ·
       contagem de quadros fora de duração×fps em mais de 1 quadro · sem `faststart`
       (o arquivo só termina de ficar pronto para tocar depois de baixar tudo)

Gatilho: a folha de contato e o verificador de ritmo/som não leem o cabeçalho do contêiner —
um vídeo pode passar nos dois e ainda chegar lavado ou com áudio cortado no feed, porque o
`npx hyperframes render` não garante por padrão nenhum destes valores (checado na época da escrita:
nenhuma doc do hyperframes-cli ou hyperframes menciona yuv420p/bt709/color-range). Os números aqui são os do projeto.

Precisa de ffmpeg e ffprobe (brew install ffmpeg).
"""
import argparse
import json
import math
import os
import subprocess
import sys

os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout, r.stderr, r.returncode


def ffprobe_json(caminho):
    saida, erro, cod = sh([
        "ffprobe", "-v", "error", "-print_format", "json",
        "-show_format", "-show_streams", caminho,
    ])
    if cod != 0:
        print(f"BLOQUEIA  ffprobe falhou: {erro.strip()}")
        sys.exit(1)
    return json.loads(saida)


def parse_fracao(s):
    if "/" in s:
        a, b = s.split("/")
        return float(a) / float(b) if float(b) else 0.0
    return float(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--duracao", type=float, required=True, help="duração pedida, em segundos")
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--resolucao", default=None, help="ex.: 1080x1920 — se omitido, não confere")
    args = ap.parse_args()

    if not os.path.exists(args.video):
        print(f"BLOQUEIA  arquivo não existe: {args.video}")
        sys.exit(1)

    info = ffprobe_json(args.video)
    video = next((s for s in info["streams"] if s.get("codec_type") == "video"), None)
    audios = [s for s in info["streams"] if s.get("codec_type") == "audio"]
    if not video:
        print("BLOQUEIA  nenhuma faixa de vídeo encontrada")
        sys.exit(1)

    bloqueia = []
    avisa = []

    # --- codec e pixel format ---
    codec = video.get("codec_name", "")
    if codec != "h264":
        bloqueia.append(f"codec é '{codec}', precisa ser h264 (hevc e vp9 não tocam em todo app do Instagram/TikTok)")
    pix_fmt = video.get("pix_fmt", "")
    if pix_fmt != "yuv420p":
        bloqueia.append(f"pix_fmt é '{pix_fmt}', precisa ser yuv420p (yuv444p/yuv422p lava a cor ou não decodifica em alguns players)")

    # --- espaço e intervalo de cor ---
    color_range = video.get("color_range", "")
    if color_range not in ("tv", "unknown", ""):
        avisa.append(f"color_range é '{color_range}', esperado 'tv' (limited) — 'pc'/'full' lava a cor no feed")
    color_space = video.get("color_space", "")
    color_primaries = video.get("color_primaries", "")
    color_trc = video.get("color_transfer", "")
    campos_bt709 = [color_space, color_primaries, color_trc]
    if any(c not in ("bt709", "unknown", "") for c in campos_bt709) and not all(c in ("bt709", "unknown", "") for c in campos_bt709):
        avisa.append(f"metadado de cor misto ({color_space}/{color_primaries}/{color_trc}), esperado bt709 nos três ou nenhum declarado")

    # --- resolução ---
    if args.resolucao:
        w, h = (int(x) for x in args.resolucao.lower().split("x"))
        vw, vh = video.get("width"), video.get("height")
        if (vw, vh) != (w, h):
            bloqueia.append(f"resolução é {vw}x{vh}, pedida {w}x{h}")

    # --- contagem de quadros × duração×fps ---
    fps_real = parse_fracao(video.get("avg_frame_rate", "0/1")) or parse_fracao(video.get("r_frame_rate", "0/1"))
    if fps_real and abs(fps_real - args.fps) > 0.05:
        avisa.append(f"fps real {fps_real:.3f} difere do pedido {args.fps}")
    nb = video.get("nb_frames")
    duracao_fmt = float(info["format"].get("duration", 0) or 0)
    quadros_esperados = round(args.duracao * args.fps)
    if nb and nb.isdigit():
        diff = abs(int(nb) - quadros_esperados)
        if diff > 1:
            avisa.append(f"{nb} quadros no contêiner, esperado ~{quadros_esperados} (duração×fps) — diferença de {diff}")
    elif duracao_fmt and abs(duracao_fmt - args.duracao) > 1.0 / args.fps:
        avisa.append(f"duração do contêiner {duracao_fmt:.3f}s difere de {args.duracao:.3f}s em mais de 1 quadro")

    # --- áudio: exatamente uma faixa, ou zero com aviso para adicionar silenciosa ---
    if len(audios) == 0:
        avisa.append("sem faixa de áudio — Instagram/TikTok aceitam, mas alguns players mostram ícone de 'sem som' estranho; considere um trilho mudo")
    elif len(audios) > 1:
        bloqueia.append(f"{len(audios)} faixas de áudio, precisa ser exatamente 1 (mistura antes de exportar)")

    # --- faststart: moov atom antes do mdat (o arquivo toca antes de baixar tudo) ---
    saida_ffprobe, _, _ = sh(["ffprobe", "-v", "trace", "-i", args.video])
    # heurística simples: se -movflags +faststart não foi usado, o ffmpeg -v error no decode completo
    # abaixo ainda funciona; aqui só avisamos com base no formato (mov,mp4) + checagem de 'moov' no início
    with open(args.video, "rb") as f:
        inicio = f.read(1 << 20)  # primeiro MB
    if b"moov" not in inicio and b"mdat" in inicio:
        avisa.append("moov não aparece no primeiro MB do arquivo — provável sem faststart (exporte com -movflags +faststart)")

    # --- decodificação completa sem erro ---
    _, erro_decode, cod_decode = sh(["ffmpeg", "-v", "error", "-i", args.video, "-f", "null", "-"])
    if cod_decode != 0 or erro_decode.strip():
        bloqueia.append(f"decodificação completa encontrou erro: {erro_decode.strip()[:300]}")

    print(f"Vídeo: {args.video}")
    print(f"  codec={codec} pix_fmt={pix_fmt} color_range={color_range or '(não declarado)'} "
          f"cor={color_space or '?'}/{color_primaries or '?'}/{color_trc or '?'} "
          f"resolução={video.get('width')}x{video.get('height')} fps={fps_real:.3f} "
          f"áudio={len(audios)} faixa(s) duração={duracao_fmt:.3f}s")
    print()
    if bloqueia:
        print("BLOQUEIA:")
        for m in bloqueia:
            print(f"  - {m}")
    if avisa:
        print("AVISA:")
        for m in avisa:
            print(f"  - {m}")
    if not bloqueia and not avisa:
        print("Tudo certo: pronto para o feed.")

    sys.exit(1 if bloqueia else 0)


if __name__ == "__main__":
    main()
