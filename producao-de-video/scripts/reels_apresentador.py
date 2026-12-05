"""Seleciona receitas de Reels e confere colisões nos quadros anotados."""

import argparse
import json
import math
from pathlib import Path

CATALOGO = Path(__file__).resolve().parents[1] / "references/estilos-reels-apresentador.json"


def numero(valor):
    return type(valor) in (int, float) and math.isfinite(valor)


def caixa(valor):
    if not isinstance(valor, list) or len(valor) != 4 or not all(map(numero, valor)):
        raise ValueError("caixa deve conter quatro números finitos")
    x, y, w, h = valor
    if min(x, y) < 0 or min(w, h) <= 0 or x + w > 1 + 1e-9 or y + h > 1 + 1e-9:
        raise ValueError("caixa fora das coordenadas normalizadas")
    return x, y, x + w, y + h


def intersecao(a, b):
    return all(min(a[i + 2], b[i + 2]) - max(a[i], b[i]) > 1e-9 for i in (0, 1))


def conferir(quadros):
    if not isinstance(quadros, list) or not quadros:
        raise ValueError("informe pelo menos um quadro")
    alertas = []
    ultimo = -1
    for quadro in quadros:
        if not isinstance(quadro, dict):
            raise ValueError("quadro deve ser um objeto")
        t, overlays = quadro.get("tempo"), quadro.get("overlays")
        if not numero(t) or t < 0 or t <= ultimo or not isinstance(overlays, list):
            raise ValueError("tempo deve ser crescente e overlays deve ser uma lista")
        ultimo = t
        rosto = quadro.get("rosto")
        face = None if rosto is None or rosto == [] else caixa(rosto)
        ids = set()
        for overlay in overlays:
            if not isinstance(overlay, dict):
                raise ValueError("overlay deve ser um objeto")
            nome = overlay.get("id")
            if not isinstance(nome, str) or not nome.strip() or nome in ids:
                raise ValueError("overlay precisa de id único no quadro")
            ids.add(nome)
            area = caixa(overlay.get("caixa"))
            if rosto is None or (face is not None and intersecao(face, area)):
                alertas.append({"tempo": t, "overlay": nome,
                                "status": "rosto-nao-medido" if rosto is None else "colisao"})
    return {"quadros": len(quadros), "alertas": alertas}, bool(alertas)


def selecionar(objetivo, midia):
    estilos = json.loads(CATALOGO.read_text(encoding="utf-8"))
    filtrados = [item for item in estilos if objetivo is None or objetivo == item["objetivo"]]
    if not filtrados:
        raise ValueError("objetivo desconhecido; liste os estilos")
    resultado = []
    for item in filtrados:
        faltam = sorted(set(item["requisitos"]) - set(midia))
        resultado.append(dict(item, elegivel=not faltam, falta=faltam))
    return resultado, objetivo is not None and not any(item["elegivel"] for item in resultado)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    comandos = parser.add_subparsers(dest="comando", required=True)
    estilos = comandos.add_parser("estilos")
    estilos.add_argument("--objetivo")
    estilos.add_argument("--midia", action="append", default=[])
    comandos.add_parser("conferir").add_argument("quadros", type=Path)
    args = parser.parse_args()
    try:
        if args.comando == "estilos":
            resultado, bloqueia = selecionar(args.objetivo, args.midia)
        else:
            resultado, bloqueia = conferir(json.loads(args.quadros.read_text(encoding="utf-8")))
    except (ValueError, OSError, OverflowError) as erro:
        parser.exit(2, f"Entrada inválida: {erro}\n")
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return int(bloqueia)


if __name__ == "__main__":
    raise SystemExit(main())
