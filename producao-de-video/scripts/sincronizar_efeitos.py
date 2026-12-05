#!/usr/bin/env python3
"""Sincronia dos efeitos sonoros, medida no vídeo renderizado e corrigida só no áudio (nada de re-renderizar a imagem).

  python3 sincronizar_efeitos.py video.mp4 MAPA.json [--ajustes SFX_AJUSTES.json] [--aplicar] [--limite 0.30]

  MAPA.json  = SFX_MAP.json (apresentador-mista: lista de {arquivo, instante, instante_original}) ou plano.json (reels/aula: eventos_sfx)
  Mede, para cada golpe, quanto a imagem fica atrasada (+) ou adiantada (−) em relação ao PICO do som. Com --aplicar, grava em
  SFX_AJUSTES.json {"nome@instante_original": deslocamento_em_s} o que falta para o som cair no instante da imagem; o mixer do modelo lê
  esse arquivo na próxima mixagem (sons_padrao.aplicar_ajustes). Depois: rode só o mixer e remonte o MP4 com o mix.wav novo.

Regras: só corrige golpes com desvio entre 45 ms e --limite (acima disso o golpe provavelmente não é daquela imagem: revise à mão);
whoosh/riser/varredura, que sobem até o instante, ficam de fora; golpe sem movimento no bloco é listado e não corrigido; o ajuste é
acumulativo (rodar de novo mede só o que sobrou). Voz continua mandando: texto entra na palavra, então quem se move é o som.
"""
import argparse
import json
import os
import shutil
import sys

sys.dont_write_bytecode = True
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import verificar_video as vv  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("mapa")
    ap.add_argument("--ajustes")
    ap.add_argument("--aplicar", action="store_true")
    ap.add_argument("--limite", type=float, default=0.30)
    a = ap.parse_args()
    arq_aj = a.ajustes or os.path.join(os.path.dirname(os.path.abspath(a.mapa)), "SFX_AJUSTES.json")
    ajustes = json.load(open(arq_aj, encoding="utf-8")) if os.path.exists(arq_aj) else {}
    d = json.load(open(a.mapa, encoding="utf-8"))
    lista = d if isinstance(d, list) else d.get("eventos_sfx", [])
    ev, orig = [], {}
    for x in lista:
        if isinstance(x, dict):
            nome, t, why = x["arquivo"], x["instante"], x.get("motivo", "")
            t0 = x.get("instante_original", t)           # o mixer já gravou o instante original no mapa
        else:
            nome, t0, why = x[0], x[1], ""
            t = round(t0 + ajustes.get(f"{nome}@{t0:.2f}", 0.0), 3)   # o plano guarda o original; o som já foi ajustado
        ev.append((nome, t, why)); orig[(nome, t)] = t0
    v, _, dur = vv.sonda(a.video)
    num, den = v["r_frame_rate"].split("/")
    q = vv.medir_blocos(a.video, float(num) / float(den))
    res = vv.medir_efeitos(q, ev)
    novos, ok, fora, sem = {}, 0, [], []
    for r in res:
        if r["ms"] is None:
            sem.append(r); continue
        if abs(r["ms"]) <= 45:
            ok += 1; continue
        if abs(r["ms"]) / 1000 > a.limite:
            fora.append(r); continue
        t0 = orig[(r["nome"], r["t"])]
        chave = f"{r['nome']}@{t0:.2f}"
        novos[chave] = round(ajustes.get(chave, 0.0) + r["ms"] / 1000, 3)
        print(f"  {r['t']:7.2f}s {r['nome']:<22} imagem {r['ms']:+4d} ms → som {novos[chave] * 1000:+.0f} ms (acumulado)")
    print(f"\nSincronia: {ok} golpes a ±45 ms · {len(novos)} a corrigir · {len(fora)} longe demais (> {a.limite * 1000:.0f} ms, revisar à mão) · {len(sem)} sem movimento na tela")
    for r in fora:
        print(f"  revisar: {r['t']:.2f}s {r['nome']} {r['ms']:+d} ms")
    for r in sem:
        print(f"  sem imagem: {r['t']:.2f}s {r['nome']} {r['motivo']}")
    if a.aplicar and novos:
        if os.path.exists(arq_aj):
            shutil.copy(arq_aj, arq_aj + ".bak")
        ajustes.update(novos)
        json.dump(ajustes, open(arq_aj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"\nGravado: {arq_aj}. Rode o mixer de novo e remonte o MP4 com o mix.wav novo; depois confira com verificar_video.py --sfx.")
    elif novos:
        print("\n(sem --aplicar: nada foi gravado)")


if __name__ == "__main__":
    main()
