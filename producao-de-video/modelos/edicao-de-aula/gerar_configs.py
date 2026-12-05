#!/usr/bin/env python3
"""Lote do `edicao-de-aula`: do índice da série de aulas + decisões do responsável → grade nova e um config.json por aula.

  python3 gerar_configs.py --indice indice-de-aulas.csv --decisoes decisoes-curso.json --transc PASTA --trabalho PASTA [--gravacoes PASTA] [--modulo 1]

- Índice (CSV UTF-8, uma linha por aula): colunas `codigo` (letra + número do módulo + resto, ex.: M01A02), `titulo` e
  `gravacao_original` (arquivo(s) de gravação, sem extensão, separados por `;` quando há mais de um). As gravações (.mp4) são
  procuradas em `--gravacoes` (padrão: GRAVACOES_DIR ou `$ATIVOS_DIR/gravacoes`; `ATIVOS_DIR` padrão `$PROJETO_RAIZ/ativos`).
- Decisões (JSON): "juntar" (aula interrompida em duas gravações → uma aula com "partes", título novo e "ate" por
  parte, número ou "antes:frase"), "descartar" (largada falsa), "fonte" (qual arquivo vale quando o índice aponta
  mais de um), "erros_gravacao" (erro de gravação mantido em preto e branco, por frase) e "cortar_texto" (corte por frase). Guarde esse JSON junto do projeto de edição; ele é o registro das decisões.
- Saída em --trabalho: `grade.json` (código antigo → novo, título, próxima aula, fontes) e `cfg-MNN-ANN.json` por
  aula. A transcrição de cada gravação é esperada em --transc como `<código antigo>.palavras.json`
  (`transcrever.py --saida`); o script lista as que faltam. A despedida em câmera cheia é medida pelo editor.
Juntar e descartar mudam a grade da série: só com decisão do responsável registrada no JSON.
"""
import argparse
import csv
import glob
import json
import os
import re
import sys

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))


def pasta_gravacoes():
    raiz = os.environ.get("PROJETO_RAIZ") or os.getcwd()
    return os.environ.get("GRAVACOES_DIR") or os.path.join(os.environ.get("ATIVOS_DIR") or os.path.join(raiz, "ativos"), "gravacoes")


def webcam_padrao():
    """Retângulo da câmera na gravação (x, y, largura, altura): WEBCAM_BOX="x,y,w,h"; o padrão é só um exemplo de layout de OBS 1080p."""
    if os.environ.get("WEBCAM_BOX"):
        return [int(v) for v in os.environ["WEBCAM_BOX"].split(",")]
    return [1552, 325, 325, 432]


def numero_modulo(codigo):
    m = re.match(r"\D*(\d+)", codigo)
    if not m:
        sys.exit(f"código de aula sem número de módulo: {codigo!r} (esperado, por exemplo, M01A02)")
    return int(m.group(1))


def maiuscula(t):
    t = t.strip()
    return t[:1].upper() + t[1:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--indice", required=True, help="CSV de índice das aulas")
    ap.add_argument("--gravacoes", help="pasta das gravações (padrão: GRAVACOES_DIR ou $ATIVOS_DIR/gravacoes)")
    ap.add_argument("--decisoes", required=True)
    ap.add_argument("--transc", required=True)
    ap.add_argument("--trabalho", required=True)
    ap.add_argument("--modulo", type=int, help="gera só os configs deste módulo (a grade sai inteira)")
    a = ap.parse_args()
    G = os.path.abspath(a.gravacoes or pasta_gravacoes())
    linhas = list(csv.DictReader(open(a.indice, encoding="utf-8")))
    dec = json.load(open(a.decisoes, encoding="utf-8"))
    mp4 = {os.path.basename(f)[:-4]: f for f in glob.glob(G + "/**/*.mp4", recursive=True) if not any(f"/{d}/" in f for d in os.environ.get("IGNORAR_PASTAS", "Antigos,antigos,_antigos,old").split(","))}

    def fonte(r):
        if r["codigo"] in dec.get("fonte", {}):
            return os.path.join(G, dec["fonte"][r["codigo"]]["arquivo"])
        cands = [c.strip().removesuffix(".vtt") for c in r["gravacao_original"].split(";")]
        ok = [c for c in cands if c in mp4 and not c.startswith("[NAO]")]
        if not ok:
            sys.exit(f"PARE: {r['codigo']} sem gravação utilizável ({cands}); registre a fonte em \"fonte\" nas decisões")
        return mp4[ok[0]]

    junta = {g["aulas"][0]: g for g in dec.get("juntar", [])}
    absorvidas = {c for g in dec.get("juntar", []) for c in g["aulas"][1:]}
    por_cod = {r["codigo"]: r for r in linhas}
    grade = []
    for r in linhas:
        c = r["codigo"]
        if c in absorvidas or c in dec.get("descartar", {}):
            continue
        g = junta.get(c)
        cods = g["aulas"] if g else [c]
        partes = []
        for cc in cods:
            pt = dict(codigo=cc, fonte=fonte(por_cod[cc]), palavras=os.path.join(a.transc, f"{cc}.palavras.json"))
            ate = (g or {}).get("ate", {}).get(cc)
            if ate is not None:
                pt["ate"] = ate
            if cc in dec.get("cortar_texto", {}):
                pt["cortar_texto"] = dec["cortar_texto"][cc]
            if cc in dec.get("cartoes", {}) and dec["cartoes"][cc].get("apos"):   # nota sobre a fala, ancorada numa frase
                pt["cartoes"] = [{k: v for k, v in dec["cartoes"][cc].items() if not k.startswith("_")}]
            if cc in dec.get("erros_gravacao", {}):   # mantido em preto e branco (blooper), não cortado
                pt["erros"] = dec["erros_gravacao"][cc]
            partes.append(pt)
        grade.append(dict(antigos=cods, modulo=numero_modulo(c), titulo=maiuscula(g["titulo"] if g else r["titulo"]), partes=partes))
    n = {}
    for i, e in enumerate(grade):
        n[e["modulo"]] = n.get(e["modulo"], 0) + 1
        e["aula"] = n[e["modulo"]]
        e["codigo"] = f"M{e['modulo']:02d}-A{e['aula']:02d}"
        e["proxima"] = grade[i + 1]["titulo"] if i + 1 < len(grade) else ""
    os.makedirs(a.trabalho, exist_ok=True)
    json.dump(grade, open(os.path.join(a.trabalho, "grade.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    falta = []
    for e in grade:
        if a.modulo is not None and e["modulo"] != a.modulo:
            continue
        cfg = dict(modulo=e["modulo"], aula=e["aula"], titulo=e["titulo"], proxima=e["proxima"], webcam=webcam_padrao(),
                   saida=os.path.join(a.trabalho, e["codigo"]), _antigos=e["antigos"])
        if len(e["partes"]) == 1:
            pt = e["partes"][0]
            cfg.update({k: v for k, v in pt.items() if k != "codigo"})
        else:
            cfg["partes"] = [{k: v for k, v in pt.items() if k != "codigo"} for pt in e["partes"]]
        json.dump(cfg, open(os.path.join(a.trabalho, f"cfg-{e['codigo']}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        falta += [(pt["codigo"], pt["fonte"]) for pt in e["partes"] if not os.path.exists(pt["palavras"])]
    print(f"grade: {len(linhas)} aulas no índice → {len(grade)} aulas ({len(absorvidas)} juntadas, {len(dec.get('descartar', {}))} descartadas)")
    mudou = [e for e in grade if e["codigo"] != e["antigos"][0] or len(e["antigos"]) > 1]
    for e in mudou:
        print(f"   {e['codigo']} ← {' + '.join(e['antigos'])} · {e['titulo']}")
    if falta:
        print(f"faltam {len(falta)} transcrições em {a.transc}:")
        for c, f in falta:
            print(f"   {c}\t{f}")


if __name__ == "__main__":
    main()
