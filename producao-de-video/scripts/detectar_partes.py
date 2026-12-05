#!/usr/bin/env python3
"""Acha, numa série de gravações de aula ou treinamento, as aulas que NÃO são um arquivo = uma aula: gravação
interrompida que continua no arquivo seguinte, largada falsa (começou, parou, recomeçou) e transcrição truncada.
Não altera nada: só relata.

  python3 detectar_partes.py --indice indice-de-aulas.csv [--gravacoes PASTA] [--modulo "Módulo 3"] [--json saida.json]

Sinais (cada caso traz a evidência para o humano confirmar):
  CONTINUAÇÃO  a gravação A termina sem fechamento ("nos vemos", "até a próxima", "até já"…) E a seguinte (mesmo módulo,
               gravada até 40 min depois) começa sem abertura ("nessa aula", "seja bem-vindo"…). Típico: ele parou para
               mostrar um vídeo e retomou. → juntar com `editar_aula.py` usando "partes".
  LARGADA FALSA gravação de menos de 90 s seguida, em até 10 min, de outra que começa com a mesma frase. → descartar a curta.
  TRUNCADA     a duração da transcrição do índice é menos de 60% da duração estimada do vídeo (tamanho do arquivo). →
               retranscrever com `transcrever.py` antes de editar (o editor sempre retranscreve).
Fonte: um CSV de índice (UTF-8) com as colunas `codigo`, `modulo`, `duracao` (HH:MM:SS da transcrição),
`transcricao_txt` (arquivo .txt, relativo à pasta do CSV) e `gravacao_original` (`pasta/arquivo.mp4`, relativo à pasta de
gravações; o nome do arquivo traz a data e a hora `AAAA-MM-DD HH-MM-SS`). A pasta de gravações vem de `--gravacoes`, da
variável `GRAVACOES_DIR` ou, na falta, de `$ATIVOS_DIR/gravacoes` (padrão `$PROJETO_RAIZ/ativos/gravacoes`).
"""
import argparse
import csv
import json
import os
import re
import sys
from datetime import datetime

sys.dont_write_bytecode = True
FECHA = r"nos vemos|até a próxima|até já|até mais|próxima aula|tchau|valeu|um abraço|obrigad|encerr|finaliz|vejo vocês"
ABRE = r"nessa aula|nesta aula|seja (muito )?bem|bem-vind|olá|fala,? pessoal|e aí,? pessoal|vamos falar|a gente vai falar|hoje (a gente|eu)"
MB_POR_MIN = float(os.environ.get("MB_POR_MIN", "4.53"))  # tamanho médio por minuto da SUA gravação (medido: 96 MB em 21,2 min); ajuste à câmera/bitrate


def pasta_gravacoes():
    raiz = os.environ.get("PROJETO_RAIZ") or os.getcwd()
    ativos = os.environ.get("ATIVOS_DIR") or os.path.join(raiz, "ativos")
    return os.environ.get("GRAVACOES_DIR") or os.path.join(ativos, "gravacoes")


def seg(d):
    h, m, s = map(int, d.split(":"))
    return h * 3600 + m * 60 + s


def quando(nome):
    m = re.search(r"(\d{4}-\d{2}-\d{2} \d{2}-\d{2}-\d{2})", nome)
    return datetime.strptime(m.group(1), "%Y-%m-%d %H-%M-%S") if m else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--indice", required=True, help="CSV de índice das aulas (colunas no cabeçalho do arquivo)")
    ap.add_argument("--gravacoes", help="pasta das gravações (padrão: GRAVACOES_DIR ou $ATIVOS_DIR/gravacoes)")
    ap.add_argument("--modulo", help="filtra por trecho do nome do módulo/grupo")
    ap.add_argument("--json")
    a = ap.parse_args()
    base = os.path.abspath(a.gravacoes or pasta_gravacoes())
    tdir = os.path.dirname(os.path.abspath(a.indice))
    aulas = list(csv.DictReader(open(a.indice, encoding="utf-8")))
    pastas = {d.strip(): d for d in os.listdir(base) if os.path.isdir(os.path.join(base, d))}
    casos = []
    for x in aulas:
        x["_txt"] = open(os.path.join(tdir, x["transcricao_txt"]), encoding="utf-8").read().strip() if os.path.exists(os.path.join(tdir, x["transcricao_txt"])) else ""
        g = x["gravacao_original"].split(";")[0].strip()
        pasta = pastas.get(g.split("/")[0].strip()) if "/" in g else None
        nome = os.path.splitext(os.path.basename(g))[0]
        x["_quando"] = quando(nome)
        x["_video"] = None
        for d in ([pasta] if pasta else list(pastas.values())):
            for ext in (".mp4", ".mkv"):
                f = os.path.join(base, d, nome + ext)
                if os.path.exists(f):
                    x["_video"] = f
                    break
            if x["_video"]:
                break
        x["_min_est"] = os.path.getsize(x["_video"]) / 1e6 / MB_POR_MIN if x["_video"] else None
    alvo = [x for x in aulas if not a.modulo or a.modulo.lower() in x["modulo"].lower()]
    for i, x in enumerate(alvo):
        dur_t = seg(x["duracao"]) / 60
        if x["_min_est"] and dur_t < 0.6 * x["_min_est"] and x["_min_est"] > 2:
            casos.append(dict(tipo="TRUNCADA", aula=x["codigo"], evidencia=f"transcrição {dur_t:.1f} min × vídeo ~{x['_min_est']:.0f} min"))
        if i + 1 >= len(alvo) or alvo[i + 1]["modulo"] != x["modulo"]:
            continue
        y = alvo[i + 1]
        gap = (y["_quando"] - x["_quando"]).total_seconds() / 60 - (x["_min_est"] or 0) if x["_quando"] and y["_quando"] else None
        ini_x, ini_y, fim_x = x["_txt"][:160].lower(), y["_txt"][:160].lower(), x["_txt"][-260:].lower()
        if x["_min_est"] is not None and x["_min_est"] < 1.5 and gap is not None and gap < 10:
            px, py = re.sub(r"\W+", " ", ini_x).split()[:8], re.sub(r"\W+", " ", ini_y).split()[:8]
            iguais = sum(1 for p in px if p in py)
            if iguais >= 4:
                casos.append(dict(tipo="LARGADA FALSA", aula=x["codigo"], junto_de=y["codigo"],
                                  evidencia=f"{x['codigo']} tem ~{x['_min_est'] * 60:.0f} s e {y['codigo']} começa {gap:.1f} min depois com a mesma frase: «{x['_txt'][:70]}…»"))
                continue
        if not re.search(FECHA, fim_x) and not re.search(ABRE, ini_y) and (gap is None or gap < 40):
            casos.append(dict(tipo="CONTINUAÇÃO", aula=x["codigo"], junto_de=y["codigo"],
                              evidencia=f"fim de {x['codigo']}: «…{x['_txt'][-80:]}» · início de {y['codigo']}: «{y['_txt'][:80]}…»"
                                        + (f" · intervalo ~{gap:.0f} min" if gap is not None else "")))
    for c in casos:
        print(f"{c['tipo']:13s} {c['aula']}" + (f" + {c['junto_de']}" if c.get("junto_de") else "") + f"\n              {c['evidencia']}")
    print(f"\n{sum(c['tipo'] == 'CONTINUAÇÃO' for c in casos)} continuações · {sum(c['tipo'] == 'LARGADA FALSA' for c in casos)} largadas falsas · "
          f"{sum(c['tipo'] == 'TRUNCADA' for c in casos)} transcrições truncadas — confirme antes de juntar (juntar muda a grade da série)")
    if a.json:
        json.dump(casos, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
