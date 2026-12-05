#!/usr/bin/env python3
"""Biblioteca de efeitos do projeto (pasta `efeitos/` dos ativos, com `Em avaliação/`, `Aprovados/` e um `README.md`): promove um efeito aprovado pelo responsável e mantém o índice.

  python3 promover_efeito.py 07            → move "Em avaliação/07 - …" para "Aprovados/", marca o MANUAL.md e refaz o índice
  python3 promover_efeito.py --indice      → só refaz o índice do README.md (depois de apagar pastas, por exemplo)
  python3 promover_efeito.py --conferir    → lista pastas sem previa.mp4 ou MANUAL.md (manual é obrigatório)

A pasta vem de `EFEITOS_DIR` ou, na falta, de `$ATIVOS_DIR/efeitos` (`ATIVOS_DIR` padrão: `$PROJETO_RAIZ/ativos`; sem
`PROJETO_RAIZ`, o diretório atual). Não apaga nada.
"""
import datetime
import os
import re
import shutil
import sys

sys.dont_write_bytecode = True


def pasta_efeitos():
    if os.environ.get("EFEITOS_DIR"):
        return os.environ["EFEITOS_DIR"]
    raiz = os.environ.get("PROJETO_RAIZ") or os.getcwd()
    return os.path.join(os.environ.get("ATIVOS_DIR") or os.path.join(raiz, "ativos"), "efeitos")


BASE = pasta_efeitos()
AVAL, APROV = os.path.join(BASE, "Em avaliação"), os.path.join(BASE, "Aprovados")


def pastas(onde):
    return sorted(p for p in os.listdir(onde) if os.path.isdir(os.path.join(onde, p)) and re.match(r"\d+ - ", p)) if os.path.isdir(onde) else []


def titulo(onde, p):
    m = os.path.join(onde, p, "MANUAL.md")
    if os.path.exists(m):
        for lin in open(m, encoding="utf-8"):
            if lin.startswith("# "):
                return re.sub(r"^\d+\s*·\s*", "", lin[2:].strip())
    return p


def indice():
    linhas = ["| Nº | Efeito | Situação | Pasta |", "| --- | --- | --- | --- |"]
    for onde, sit in ((APROV, "**aprovado**"), (AVAL, "em avaliação")):
        for p in pastas(onde):
            rel = os.path.relpath(os.path.join(onde, p), BASE).replace(" ", "%20")
            linhas.append(f"| {p.split(' - ')[0]} | {titulo(onde, p)} | {sit} | [{p}]({rel}/MANUAL.md) |")
    readme = os.path.join(BASE, "README.md")
    s = open(readme, encoding="utf-8").read()
    novo = "<!-- INDICE: gerado por promover_efeito.py --indice; não edite à mão -->\n" + "\n".join(linhas) + "\n<!-- /INDICE -->"
    s = re.sub(r"<!-- INDICE:.*?<!-- /INDICE -->", lambda _: novo, s, flags=re.S)
    open(readme, "w", encoding="utf-8").write(s)
    print(f"índice: {len(pastas(APROV))} aprovados · {len(pastas(AVAL))} em avaliação")


def conferir():
    faltas = 0
    for onde in (AVAL, APROV):
        for p in pastas(onde):
            for arq in ("MANUAL.md", "previa.mp4"):
                if not os.path.exists(os.path.join(onde, p, arq)):
                    print(f"  falta {arq}: {os.path.relpath(os.path.join(onde, p), BASE)}")
                    faltas += 1
    print("tudo com manual e prévia" if not faltas else f"{faltas} falta(s)")
    return faltas


def promover(num):
    alvo = [p for p in pastas(AVAL) if p.split(" - ")[0].lstrip("0") == num.lstrip("0")]
    if not alvo:
        sys.exit(f"nenhum efeito {num} em 'Em avaliação' (já aprovado? apagado?)")
    p = alvo[0]
    destino = os.path.join(APROV, p)
    if os.path.exists(destino):
        sys.exit(f"já existe em Aprovados: {p}")
    shutil.move(os.path.join(AVAL, p), destino)
    m = os.path.join(destino, "MANUAL.md")
    if os.path.exists(m):
        s = open(m, encoding="utf-8").read()
        hoje = datetime.date.today().isoformat()
        s = re.sub(r"\*\*Status:\*\*[^\n]*", f"**Status:** aprovado em {hoje}", s, count=1)
        open(m, "w", encoding="utf-8").write(s)
    print(f"aprovado: {p}")
    indice()


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    a = sys.argv[1]
    if a == "--indice":
        indice()
    elif a == "--conferir":
        sys.exit(1 if conferir() else 0)
    else:
        for n in sys.argv[1:]:
            promover(n)
