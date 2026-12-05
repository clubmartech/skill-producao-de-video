#!/usr/bin/env python3
"""Ponte cortes-de-video → shorts-reels: a skill acha e mede o trecho; o acabamento é o da marca do projeto.

  python3 de_cortes.py candidatos.json CANDIDATO_ID --fonte video.mp4 --saida pasta
                       (--palavras video.palavras.json | --transcricao transcricao.json)
                       [--rosto x,y,w,h]

Entrada
  candidatos.json  saída da skill cortes-de-video (lista, ou objeto com a chave "candidatos")
  CANDIDATO_ID     o id do candidato aprovado pelo responsável (ex.: c01)
  --palavras       transcrição de ../../scripts/transcrever.py (preferida: tempo por palavra medido)
  --transcricao    transcricao.json da cortes-de-video, só com granularidade "palavra"
Saída (em --saida)
  palavras.json    transcrição no formato de transcrever.py
  config.json      esqueleto do montar_short.py: janelas = intervalos do candidato na ordem dele,
                   título = ideia do candidato, cartões e pills vazios

Intervalo do candidato: "segmentos" ([{inicio_fonte_s, fim_fonte_s, ordem}]) quando houver montagem;
senão inicio_fonte_s/fim_fonte_s mais ajuste_inicio_s/ajuste_fim_s. As bordas servem de janela:
o montar_short.py refaz o corte pelo silêncio medido no áudio. Depois siga o README do modelo a partir do passo 2.
"""
import argparse
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")


def ler(p):
    if not os.path.exists(p):
        sys.exit(f"falta {p}")
    return json.load(open(p, encoding="utf-8"))


def tamanho(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", video], capture_output=True, text=True)
    w, h = r.stdout.strip().split(",")[:2]
    return int(w), int(h)


def janelas_do(c):
    if c.get("segmentos"):
        segs = sorted(c["segmentos"], key=lambda s: s.get("ordem", 0))
        js = [[s["inicio_fonte_s"], s["fim_fonte_s"]] for s in segs]
    else:
        js = [[c["inicio_fonte_s"] + c.get("ajuste_inicio_s", 0), c["fim_fonte_s"] + c.get("ajuste_fim_s", 0)]]
    for ini, fim in js:
        if not 0 <= ini < fim:
            sys.exit(f"{c['id']}: intervalo inválido [{ini}, {fim})")
    return [[round(i, 3), round(f, 3)] for i, f in js]


def de_transcricao(tr):
    if tr.get("granularidade") != "palavra":
        sys.exit("transcricao.json não tem tempo por palavra: rode ../../scripts/transcrever.py e passe --palavras")
    itens = tr.get("itens") or tr.get("palavras") or tr.get("lista") or []
    ws = [{"palavra": w["texto"].strip(), "inicio": round(w["inicio_s"], 3), "fim": round(w["fim_s"], 3),
           "confianca": w.get("confianca")} for w in itens if w.get("texto", "").strip()]
    if not ws:
        sys.exit("transcricao.json sem itens de palavra")
    return [{"inicio": ws[0]["inicio"], "fim": ws[-1]["fim"], "texto": " ".join(w["palavra"] for w in ws), "palavras": ws}]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("candidatos")
    ap.add_argument("candidato")
    ap.add_argument("--fonte", required=True)
    ap.add_argument("--saida", required=True)
    fonte_tr = ap.add_mutually_exclusive_group(required=True)
    fonte_tr.add_argument("--palavras")
    fonte_tr.add_argument("--transcricao")
    ap.add_argument("--rosto", help="x,y,w,h do rosto na gravação")
    a = ap.parse_args()

    dados = ler(a.candidatos)
    lista = dados.get("candidatos", []) if isinstance(dados, dict) else dados
    cands = {c["id"]: c for c in lista}
    if a.candidato not in cands:
        sys.exit(f"{a.candidato} não está em {a.candidatos} (há: {', '.join(cands) or 'nenhum'})")
    c = cands[a.candidato]
    if c.get("estado") not in (None, "aprovado"):
        print(f"atenção: {a.candidato} está como '{c.get('estado')}', não 'aprovado'")
    janelas = janelas_do(c)

    segmentos = ler(a.palavras)["segmentos"] if a.palavras else de_transcricao(ler(a.transcricao))
    if not any(s.get("palavras") for s in segmentos):
        sys.exit("transcrição sem tempo por palavra")

    os.makedirs(a.saida, exist_ok=True)
    pal = os.path.join(os.path.abspath(a.saida), "palavras.json")
    json.dump({"fonte": os.path.abspath(a.fonte), "origem": f"cortes-de-video {os.path.abspath(a.candidatos)}",
               "segmentos": segmentos}, open(pal, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    if a.rosto:
        rosto = [int(v) for v in a.rosto.split(",")]
    else:
        W, H = tamanho(a.fonte)
        w = int(H * 3 / 4)
        rosto = [(W - w) // 2, 0, w, H]
    cfg = {"fonte": os.path.abspath(a.fonte), "palavras": pal, "saida": os.path.abspath(a.saida),
           "janelas": janelas, "titulo": c.get("ideia", ""), "cartoes": [], "pills": [], "destaques": {},
           "trilha": "cidade", "cta": "Veja o conteúdo completo", "webcam": rosto,
           "_cortes_de_video": {"candidatos": os.path.abspath(a.candidatos), "id": a.candidato,
                                "notas": c.get("notas"), "justificativa": c.get("justificativa"),
                                "citacao": c.get("citacao"), "dependencias_visuais": c.get("dependencias_visuais")}}
    json.dump(cfg, open(os.path.join(a.saida, "config.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    dur = sum(f - i for i, f in janelas)
    print(f"{a.candidato}: {len(janelas)} janela(s), {dur:.1f} s antes do corte de pausas · rosto {rosto}")
    print(f"→ {a.saida}/config.json (revise título, cartões, pills e painel) · palavras.json "
          f"({sum(len(s['palavras']) for s in segmentos)} palavras)")


if __name__ == "__main__":
    main()
