#!/usr/bin/env python3
"""Monta o PADRÃO DE SONS por tipo de vídeo a partir das escolhas do responsável numa página/lista de seleção de sons.

  python3 padronizar_sons.py --escolhas PASTA_COM_JSONS --externos externos.json --saida "SFX Padrão"
  python3 padronizar_sons.py --aula-v2 "SFX Padrão"     # só (re)monta o estilo alternativo de aula com um pacote de sons (lista AULA_V2)

Variáveis: `SFX_FONTES` = pasta dos pacotes de som baixados (padrão `$ATIVOS_DIR/sfx-fontes`); `SFX_PACOTE_V2` = pasta do pacote
usado pelo estilo "aula-v2" (padrão `$SFX_FONTES/pacote-v2`; o exemplo da lista AULA_V2 usa nomes do pacote gratuito Mixkit, troque
pelos arquivos do seu).

Entrada
  --escolhas   uma pasta com um .json por uso (exportado da página: ArtifactData list --out_dir). Cada um traz
               {selecionados:[id,...], tipos:{id:["aula","video","reels"]}, ajuste_ms}. id = "atual/pop", "alt/whoosh-ar", "ext/click1".
  --externos   externos.json da página (id → origem do arquivo original, relativa à pasta de fontes baixadas)
Saída (em --saida)
  <id>.wav            cada som escolhido, tratado: 48 kHz estéreo, pico em −3 dBFS, no máximo 4 s com fade de saída
  sons-por-uso.json   por uso e por tipo de vídeo (aula · video · reels): lista ordenada de sons; arquivo e instante do PICO
                      de cada som; nomes antigos que cada uso substitui (mixers dos modelos leem este arquivo)

Regras do padrão
  - som marcado com um tipo vale só para esse tipo; o 1º da lista é o principal, os demais são variações (rodízio)
  - som sem nenhuma marca de tipo vale para todos os tipos, mas só se o uso não tiver nenhum som marcado
  - uso sem nenhuma seleção cai no som antigo (mixer mantém o nome de sempre)
"""
import argparse
import glob
import json
import os
import re
import subprocess
import sys

sys.dont_write_bytecode = True
os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
TIPOS = ("aula", "video", "reels")
_RAIZ = os.environ.get("PROJETO_RAIZ") or os.getcwd()
_ATIVOS = os.environ.get("ATIVOS_DIR") or os.path.join(_RAIZ, "ativos")
FONTES = os.environ.get("SFX_FONTES") or os.path.join(_ATIVOS, "sfx-fontes")  # onde os pacotes baixados ficam (fora da nuvem, se ela sincroniza tudo)

# nomes antigos (usados nos mapas EV dos mixers) que cada uso substitui
ANTIGOS = {
    "item-surge": ["pop", "encaixe"], "pill-pousa": ["pouso-leve"], "cartao-peso": ["pouso"], "clique": ["click"],
    "digitacao": ["tick"], "cta": ["sucesso"], "troca-cena": ["whoosh-curto", "entrada-whoosh", "swish-agudo"],
    "capitulo": ["whoosh-longo"], "linha": ["conexao"], "titulo": ["impacto-curto"], "assinatura": ["impacto", "sub-drop"],
    "antes": ["riser-curto", "riser", "varredura-reversa"], "espaco": ["boom-espacial"], "brilho": ["brilho"],
    "ambiente": ["drone-cosmico", "pad-swell"], "glitch": ["glitch", "zap"], "decodificacao": [], "hud": [], "holograma": [],
    "neon": [], "lampada": [],
}


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(" ".join(cmd[:6]) + "\n" + r.stderr[-800:])
    return r


def nome(i):
    return i.split("/", 1)[1]


def achar(i, externos, kit):
    d, n = i.split("/", 1)
    if d in ("atual", "alt"):
        p = os.path.join(kit, n + ".wav")
        if not os.path.exists(p):
            sys.exit(f"som sintetizado ausente: {p} (rode sfx_sintetizados.py --so {n})")
        return p
    orig = externos[n if n in externos else i]["orig"] if (n in externos or i in externos) else None
    if not orig:
        sys.exit(f"sem origem para {i}")
    for base in (FONTES, os.path.join(FONTES, "acervo", "SFX Externos")):
        p = os.path.join(base, orig)
        if os.path.exists(p):
            return p
    achados = glob.glob(os.path.join(FONTES, "**", os.path.basename(orig)), recursive=True)
    if achados:
        return achados[0]
    sys.exit(f"original não encontrado: {orig}")


def tratar(src, dst):
    ffm = ["ffmpeg", "-v", "error", "-y", "-i", src, "-t", "4", "-af", "afade=t=out:st=3.7:d=0.3,aformat=sample_rates=48000:channel_layouts=stereo", dst + ".tmp.wav"]
    sh(ffm)
    mx = sh(["ffmpeg", "-hide_banner", "-i", dst + ".tmp.wav", "-af", "volumedetect", "-f", "null", "-"]).stderr
    pico_db = float(re.findall(r"max_volume: (-?[\d.]+)", mx)[0])
    sh(["ffmpeg", "-v", "error", "-y", "-i", dst + ".tmp.wav", "-af", f"volume={-3.0 - pico_db:.2f}dB", dst])
    os.remove(dst + ".tmp.wav")


def instante_do_pico(arq):
    import array
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
    x = array.array("h", raw); w = 80
    e = [sum(abs(v) for v in x[i:i + w]) for i in range(0, max(1, len(x) - w), w)]
    return round(e.index(max(e)) * 0.01, 2), round(len(x) / 8000, 2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--escolhas", required=True)
    ap.add_argument("--externos", required=True)
    ap.add_argument("--saida", required=True)
    ap.add_argument("--kit", help="pasta SFX Sintetizados (padrão: ao lado da saída)")
    a = ap.parse_args()
    kit = a.kit or os.path.join(os.path.dirname(os.path.abspath(a.saida)), "SFX Sintetizados")
    externos = {}
    for lst in json.load(open(a.externos)).values():
        for s in lst:
            externos[s["arq"]] = s
            externos[s["arq"].split("/", 1)[1]] = s
    os.makedirs(a.saida, exist_ok=True)
    usos, ids = {}, set()
    for f in sorted(glob.glob(os.path.join(a.escolhas, "*.json"))):
        d = json.load(open(f)); d = d.get("data", d)
        uso = os.path.basename(f)[:-5]
        sel = d.get("selecionados") or ([d["escolha"]] if d.get("escolha") else [])
        tp = d.get("tipos", {})
        por_tipo = {}
        for t in TIPOS:
            marcados = [s for s in sel if t in (tp.get(s) or [])]
            livres = [s for s in sel if not tp.get(s)]
            lst = marcados or livres or sel          # marcados do tipo → sem marca → qualquer selecionado
            por_tipo[t] = [nome(s) for s in lst]
        ids.update(sel)
        usos[uso] = {"antigos": ANTIGOS.get(uso, []), "por_tipo": por_tipo, "selecionados": [nome(s) for s in sel],
                     "ajuste_ms_do_dono": d.get("ajuste_ms", 0), "nota": d.get("nota", "")}
    pico, origem = {}, {}
    for i in sorted(ids):
        dst = os.path.join(a.saida, nome(i) + ".wav")
        src = achar(i, externos, kit)
        tratar(src, dst)
        pico[nome(i)], dur = instante_do_pico(dst)
        origem[nome(i)] = {"id_na_pagina": i, "original": os.path.relpath(src, os.path.expanduser("~")) if src.startswith(os.path.expanduser("~")) else src,
                           "duracao_s": min(dur, 4.0)}
        print(f"OK  {nome(i)}.wav  pico em {pico[nome(i)]:.2f} s")
    substitui = {}
    for uso, u in usos.items():
        for antigo in u["antigos"]:
            if u["selecionados"]:
                substitui[antigo] = uso
    saida = {"_leia": "Padrão de sons por tipo de vídeo (aula · video · reels), escolhido pelo responsável do projeto numa página de seleção de sons. "
                      "Os mixers dos modelos usam scripts/sons_padrao.py: o evento com nome antigo vira o uso (substitui), o uso vira a lista do tipo do vídeo, "
                      "e o som é alinhado pelo PICO ao instante do efeito. Refaça com padronizar_sons.py quando as escolhas mudarem.",
             "tipos": list(TIPOS), "substitui_uso": substitui, "usos": usos, "pico": pico, "origem": origem}
    json.dump(saida, open(os.path.join(a.saida, "sons-por-uso.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(ids)} sons · {len(usos)} usos → {a.saida}")
    aula_v2(a.saida)   # o estilo aula-v2 não vem da página: é remontado a cada refação para não se perder


# ── Estilo de som alternativo "aula-v2" ────────────────────────────────────────────────────────────────────────────────
# Sons de um pacote externo (exemplo: Mixkit, licença Mixkit Free: uso comercial sem crédito, sem revender avulso; confira
# a licença do SEU pacote). Escolha feita por medição (ataque limpo, cauda curta, pouco agudo nos eventos frequentes);
# a aula liga o estilo com "sons": "aula-v2" no config. Usos novos: "abertura" (whoosh da entrada e da saída da gravação)
# e "destaque" (moldura que assenta na palavra). Usos que não aparecem aqui caem no tipo "aula" (sons_padrao.py).
PACOTE_V2 = os.environ.get("SFX_PACOTE_V2") or os.path.join(FONTES, "pacote-v2")
AULA_V2 = {
    "abertura": ["01-transicoes-whoosh-swoosh/air-woosh-1489.wav"],
    "troca-cena": ["01-transicoes-whoosh-swoosh/fast-small-sweep-transition-166.wav",
                   "01-transicoes-whoosh-swoosh/fast-air-sweep-transition-168.wav",
                   "01-transicoes-whoosh-swoosh/cinematic-wind-swoosh-1471.wav"],
    "pill-pousa": ["02-pop-clique-interface/long-pop-2358.wav"],
    "destaque": ["02-pop-clique-interface/select-click-1109.wav",
                 "03-notificacao-ding-sino/interface-option-select-2573.wav"],
    "holograma": ["03-notificacao-ding-sino/software-interface-start-2574.wav"],
    "cta": ["03-notificacao-ding-sino/bell-notification-933.wav"],
}


def aula_v2(saida):
    """Trata os sons de AULA_V2 (48 kHz, pico −3 dBFS, ≤ 4 s) e grava por_tipo["aula-v2"] no sons-por-uso.json de `saida`.
    O WAV tratado pode morar noutra pasta (de ativos de áudio) e entra em `saida` como link, como os demais."""
    saida = os.path.abspath(saida)
    pacote = PACOTE_V2
    real = os.path.realpath(os.path.join(saida, "pouso-leve.wav"))   # descobre a pasta real dos sons tratados
    destino = os.path.dirname(real) if os.path.islink(os.path.join(saida, "pouso-leve.wav")) else saida
    arq = os.path.join(saida, "sons-por-uso.json")
    d = json.load(open(arq, encoding="utf-8"))
    if "aula-v2" not in d["tipos"]:
        d["tipos"].append("aula-v2")
    for uso, lst in AULA_V2.items():
        nomes = []
        for rel in lst:
            n = "mixkit-" + re.sub(r"-\d+$", "", os.path.basename(rel)[:-4])
            dst = os.path.join(destino, n + ".wav")
            if not os.path.exists(dst):
                tratar(os.path.join(pacote, rel), dst)
            lnk = os.path.join(saida, n + ".wav")
            if destino != saida and not os.path.lexists(lnk):
                os.symlink(os.path.relpath(dst, saida), lnk)
            d["pico"][n], dur = instante_do_pico(dst)
            d["origem"][n] = {"id_na_pagina": None, "original": os.path.join(os.path.basename(pacote), rel), "duracao_s": min(dur, 4.0),
                              "licenca": "Mixkit Free License (https://mixkit.co/license/)"}
            nomes.append(n)
        u = d["usos"].setdefault(uso, {"antigos": [], "por_tipo": {}, "selecionados": [], "ajuste_ms_do_dono": 0, "nota": ""})
        u["por_tipo"]["aula-v2"] = nomes
        if not u["selecionados"]:
            u["selecionados"] = list(nomes)
        print(f"aula-v2  {uso:11s} → {', '.join(nomes)}")
    d["_leia_aula_v2"] = ("Tipo aula-v2: sons de pacote externo para revisão, montados por padronizar_sons.py --aula-v2 (lista AULA_V2). "
                          "Uso sem por_tipo['aula-v2'] cai no tipo 'aula'.")
    tmp = arq + ".tmp"
    json.dump(d, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.replace(tmp, arq)


if __name__ == "__main__":
    if "--aula-v2" in sys.argv:          # python3 padronizar_sons.py --aula-v2 "<pasta SFX Padrão>"
        aula_v2(sys.argv[sys.argv.index("--aula-v2") + 1])
    else:
        main()
