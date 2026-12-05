#!/usr/bin/env python3
"""Destaques automáticos: a palavra que ele DIZ e que está ESCRITA no slide naquele instante ganha a moldura.

  python3 propor_destaques.py config.json [--intervalo 24] [--aplicar]

Lê da pasta de saída do editor (`editar_aula.py` já rodado): `plano.json` (palavras no tempo da aula editada, trechos com
cena) e `assets/base.mp4`. Para cada palavra com conteúdo (5+ letras, fora da lista de palavras vazias) dita numa cena de
layout, lê o slide no quadro daquele instante com o OCR do macOS (Vision, `ocr.swift`, compilado uma vez em
~/.local/share/video-skills/ocr, ou o caminho de `OCR_BIN`) e, se a palavra estiver escrita, a linha dela vira candidata. Escolhe um destaque a
cada ~`intervalo` s (regra de ritmo de aula gravada: um movimento a cada 20–30 s; troca de slide conta como
movimento), sem repetir a mesma linha em seguida. `--aplicar` grava em "destaques" no config; depois:
`editar_aula.py config.json --sem-base` refaz só cenas, mixagem e composição.
Regras do modelo valem: a moldura entra NA palavra (o editor busca a palavra a partir de "depois"); a 0,9 s de uma troca
ela é descartada pelo próprio editor.
"""
import json
import os
import re
import subprocess
import sys
import unicodedata

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
OCR = os.path.expanduser(os.environ.get("OCR_BIN", "~/.local/share/video-skills/ocr"))
AREA = (124, 120, 1420, 840)   # área do slide no quadro 1920×1080 (igual a "area_slide" do editor)
VAZIAS = set("""sobre quando porque então entre também ainda depois antes sempre muito pouco mesmo outra outro outras outros
essas esses essa esse aquela aquele isso isto aquilo nosso nossa vocês você gente coisa coisas forma formas dentro através
assim aqui agora onde qual quais quanto tanto todas todos toda todo cada algum alguma alguns algumas nenhum nenhuma
fazer feito sendo estar estão estava tinha temos podem pode poder deve devem vamos vai vão olhar falar falando estamos
pessoa pessoas exemplo momento parte partes ponto pontos lugar tipo tipos jeito próprio própria certo certa maior menor
melhor primeiro primeira segundo segunda último última grande grandes beleza""".split())


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if not unicodedata.combining(c)))


def ocr_bin():
    if not os.path.exists(OCR):
        os.makedirs(os.path.dirname(OCR), exist_ok=True)
        r = subprocess.run(["swiftc", "-O", os.path.join(AQUI, "ocr.swift"), "-o", OCR], capture_output=True, text=True)
        if r.returncode:
            sys.exit("PARE: não compilou o OCR (swiftc): " + r.stderr[-500:])
    return OCR


def ler_slide(base, t, tmp):
    x, y, w, h = AREA
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", base, "-frames:v", "1", "-vf", f"crop={w}:{h}:{x}:{y}", tmp], check=True)
    # O OCR do macOS (Vision) trava esporadicamente (1 leitura em centenas; 07/11): limite curto, nova tentativa e, se
    # insistir, o quadro fica sem leitura em vez de derrubar a etapa inteira.
    out = ""
    for _ in range(3):
        try:
            out = subprocess.run([ocr_bin(), tmp], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=15).stdout
            break
        except subprocess.TimeoutExpired:
            print(f"   aviso: OCR travou em {t:.1f} s, tentando de novo", flush=True)
    try:
        return [dict(b, x=b["x"] + x, y=b["y"] + y) for b in json.loads(out)]
    except json.JSONDecodeError:
        return []


def main():
    cfgp = sys.argv[1]
    intervalo = float(sys.argv[sys.argv.index("--intervalo") + 1]) if "--intervalo" in sys.argv else 24.0
    cfg = json.load(open(cfgp, encoding="utf-8"))
    out = cfg["saida"]
    p = json.load(open(os.path.join(out, "plano.json"), encoding="utf-8"))
    base = os.path.join(out, "assets", "base.mp4")
    tmp = os.path.join(out, "_ocr.png")
    layout = [(t["saida_ini"], t["saida_ini"] + t["origem_fim"] - t["origem_ini"]) for t in p["trechos"]
              if t.get("cena", "layout") == "layout" and not t.get("tela_cheia") and not t.get("pb")]
    trocas = json.load(open(os.path.join(out, "cenas.json"), encoding="utf-8")).get("trocas", []) if os.path.exists(os.path.join(out, "cenas.json")) else []
    cand = [w for w in p["palavras"] if len(norm(w["palavra"])) >= 5 and norm(w["palavra"]) not in {norm(v) for v in VAZIAS}
            and any(a + 1 <= w["inicio"] <= b - 1 for a, b in layout)]
    cache, escolhidos, ult_linha = {}, [], None
    marcos = sorted([0.0] + trocas)
    t_ult = 0.0
    i = 0
    print(f"{len(cand)} palavras candidatas · {len(trocas)} trocas de slide · alvo: um movimento a cada ~{intervalo:.0f} s")
    while i < len(cand):
        w = cand[i]
        prox_troca = next((T for T in trocas if T > t_ult + 0.5), None)
        if prox_troca is not None and prox_troca < t_ult + intervalo and w["inicio"] > prox_troca:
            t_ult = prox_troca          # a troca de slide já é o movimento desse intervalo
            continue
        if w["inicio"] < t_ult + intervalo * 0.8:
            i += 1; continue
        chave = round(w["inicio"] * 2) / 2   # meio segundo de cache: palavras próximas leem o mesmo quadro
        if chave not in cache:
            cache[chave] = ler_slide(base, w["inicio"] + 0.15, tmp)
        alvo = norm(w["palavra"])
        linha = next((b for b in cache[chave] if any(norm(x).startswith(alvo[:max(5, len(alvo) - 2)]) or alvo.startswith(norm(x)) and len(norm(x)) >= 5
                                                    for x in b["texto"].split())), None)
        repete_ok = w["inicio"] - t_ult > intervalo * 1.5   # vão longo: a mesma linha de novo é melhor que tela parada
        if linha and (linha["texto"] != ult_linha or repete_ok) and linha["w"] < 0.9 * AREA[2]:
            pad = 14
            rect = [round(linha["x"] - pad), round(linha["y"] - pad), round(linha["w"] + 2 * pad), round(linha["h"] + 2 * pad)]
            escolhidos.append(dict(palavra=re.sub(r"[^\wÀ-ú-]", "", w["palavra"]), depois=round(max(0, w["inicio"] - 0.4), 2), rect=rect,
                                   dur=4.5, _linha=linha["texto"]))
            ult_linha, t_ult = linha["texto"], w["inicio"]
            print(f"   {w['inicio']:7.1f} s  «{w['palavra']}» → «{linha['texto']}»")
        i += 1
    if os.path.exists(tmp):
        os.replace(tmp, os.path.join(out, "_ocr-ultimo.png"))
    marcos = sorted([0.0] + trocas + [d["depois"] for d in escolhidos] + [p["duracao"]])
    gap = max((b - a, a) for a, b in zip(marcos, marcos[1:]))
    print(f"{len(escolhidos)} destaques · maior trecho sem movimento: {gap[0]:.1f} s (a partir de {gap[1]:.1f} s)")
    if "--aplicar" in sys.argv:
        cfg["destaques"] = escolhidos
        json.dump(cfg, open(cfgp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("gravado em", cfgp)


if __name__ == "__main__":
    main()
