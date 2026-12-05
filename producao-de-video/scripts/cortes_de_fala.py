#!/usr/bin/env python3
"""Núcleo dos estilos `edicao-de-aula` e `shorts-reels`: da transcrição com tempo por palavra (transcrever.py)
para a lista de trechos a manter, o mapa de tempo e os blocos de legenda.

  python3 cortes_de_fala.py aula.palavras.json --de 0 --ate 300 --estilo aula|short [--saida plano.json]

O que corta (e por quê):
  • pausa maior que `vao_max` → encolhe para `vao_resto` (aula 0,60→0,22 s; short 0,30→0,08 s). A pausa é
    MEDIDA NO ÁUDIO (`--fonte`, silencedetect 7 dB abaixo da loudness do trecho): o Whisper estica a palavra
    por cima da pausa e o vão entre palavras quase some (teste: 5 cortes pelas palavras × 70+ pelo áudio).
  • hesitação escondida (palavra curta esticada): DESLIGADA — encurtar a palavra cortava sílaba.
  • toda borda de corte é conferida no áudio (`ajustar_bordas`): se ainda há voz nos 30 ms da borda, o trecho
    estende até a voz acabar (+60 ms de cauda). E todo trecho tem duração de quadros inteiros (30 fps) — sem isso
    vídeo e áudio de cada trecho diferem até 33 ms e o erro soma a cada corte (boca fora de sincronia).
  • retomada com palavras no meio: só é APONTADA em `revisar` (cortava paralelismo de fala — conteúdo real).
  • repetição colada de 1 a 8 palavras ("que que", "a gente a gente") → fica a última (gaguejo/falsa largada).
  • palavra solta de preenchimento ("né", "tipo", "beleza?") no início ou fim de frase → sai (só no short).
O que NÃO corta: pausa curta (respiro), pausa antes de revelação marcada à mão, palavra com sentido.
Cada corte recebe fade de áudio de 10 ms na montagem (sem estalo). Confira sempre ouvindo trechos do resultado.

Glossário da transcrição (opcional): o Whisper erra nome próprio, marca e termo técnico, e a legenda nunca deve mostrar
o erro. Aponte um JSON em `GLOSSARIO_TRANSCRICAO` (padrão: `$ATIVOS_DIR/glossario-transcricao.json`) assim:
  {"palavras": {"errado": "Certo"}, "frases": [["regex do erro", "texto certo"]],
   "preenchimento": ["tipo", ...], "confirmacao": ["né", ...], "hesitacao": ["eh", ...]}
As três últimas listas trocam os padrões abaixo (feitos para fala em português; ajuste ao idioma e aos cacoetes de quem fala).
"""
import argparse
import json
import re
import sys

sys.dont_write_bytecode = True

ESTILOS = {
    # cauda/cabeca: quanto da pausa fica DEPOIS da última sílaba e ANTES da próxima (a cauda é maior: o fim da palavra decai devagar)
    # aula: só o necessário — pausa só sai acima de 0,9 s
    # confirma/hesit_iso: "né?"/"beleza?" e "eh" ISOLADOS entre duas pausas medidas saem;
    # colados à fala ficam (cortá-los come sílaba). legenda_limpa: a legenda sai sem "né", "eh" e repetição; o áudio não muda.
    "aula": dict(vao_max=0.90, cauda=0.30, cabeca=0.12, pad=0.12, preench=False, hesit=None, confirma=True, hesit_iso=True, legenda_limpa=True),
    "short": dict(vao_max=0.30, cauda=0.12, cabeca=0.05, pad=0.08, preench=True, hesit=None, confirma=False, hesit_iso=False, legenda_limpa=True),
}
def _glossario():
    """Lê o glossário do projeto (nomes, marcas e termos que a transcrição erra; cacoetes de fala do idioma)."""
    import os
    raiz = os.environ.get("PROJETO_RAIZ") or os.getcwd()
    ativos = os.environ.get("ATIVOS_DIR") or os.path.join(raiz, "ativos")
    caminho = os.environ.get("GLOSSARIO_TRANSCRICAO") or os.path.join(ativos, "glossario-transcricao.json")
    if os.path.exists(caminho):
        try:
            return json.load(open(caminho, encoding="utf-8"))
        except (OSError, ValueError) as e:
            print(f"aviso: glossário {caminho} ilegível ({e}); seguindo sem ele", file=sys.stderr)
    return {}


_G = _glossario()
# nomes que a transcrição erra (a legenda nunca mostra o erro); chave em minúsculas, sem acento de pontuação
CORRECOES = {str(k).lower(): v for k, v in _G.get("palavras", {}).items()}
# erros de mais de uma palavra: aplicados no texto do bloco de legenda
CORRECOES_FRASE = [(r"\bj[áa] ?viz ?script\b", "JavaScript"), (r"\bjava ?script\b", "JavaScript"), (r"\be ?-mail\b", "e-mail")] + \
                  [tuple(x) for x in _G.get("frases", [])]
PREENCH = set(_G.get("preenchimento", ["né", "né?", "tipo", "beleza", "beleza?", "então", "assim", "ok", "tá"]))
CONFIRMA = set(_G.get("confirmacao", ["né", "beleza", "tá", "certo", "ok"]))      # muleta de confirmação: sai só se isolada entre duas pausas
LIMPA = set(_G.get("hesitacao", ["né", "eh", "éh", "ehh", "ãh", "hum", "hmm", "uhm"]))  # fora da legenda limpa


def silencios(fonte, de=0.0, ate=1e9, d_min=0.30):
    """Pausas medidas no ÁUDIO (o Whisper estica a palavra por cima da pausa e esconde o vão).
    Limiar relativo: 7 dB abaixo da loudness integrada do trecho."""
    import os, subprocess
    os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
    base = ["ffmpeg", "-hide_banner", "-nostats", "-ss", str(de), "-t", str(ate - de), "-i", fonte, "-vn"]
    e = subprocess.run(base + ["-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
    e = subprocess.run(base + ["-af", f"silencedetect=noise={I - 7:.1f}dB:d={d_min}", "-f", "null", "-"], capture_output=True, text=True).stderr
    ini = [float(x) + de for x in re.findall(r"silence_start: (-?[\d.]+)", e)]
    fim = [float(x) + de for x in re.findall(r"silence_end: ([\d.]+)", e)]
    return [(a, b) for a, b in zip(ini, fim) if b > a], I


def ajustar_bordas(trechos, fonte, de, ate, passo=0.01):
    """Nenhum corte pode cair em cima de voz: mede a energia nos 30 ms de cada borda e, se ainda há fala,
    estende o trecho (fim para frente, início para trás) até a voz acabar, sem invadir o trecho vizinho."""
    import array, math, os, subprocess
    os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
    sr = 16000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(de), "-t", str(ate - de + 1), "-i", fonte, "-vn", "-ac", "1", "-ar", str(sr),
                          "-f", "s16le", "-"], capture_output=True).stdout
    a = array.array("h", raw)
    hop = int(sr * passo)
    db = []
    for i in range(len(a) // hop):
        s = a[i * hop:(i + 1) * hop]
        db.append(20 * math.log10(max(1, math.sqrt(sum(v * v for v in s) / len(s))) / 32768))
    fala = sorted(db)[int(len(db) * 0.85)]       # nível típico de fala
    limiar = fala - 22                           # abaixo disso é respiro/ruído de fundo
    def voz(t0, t1):
        i0, i1 = max(0, int((t0 - de) / passo)), min(len(db), int((t1 - de) / passo))
        return any(db[i] > limiar for i in range(i0, i1))
    out, n = [list(x) for x in trechos], 0
    for k, (x, y) in enumerate(out):
        lim_fim = out[k + 1][0] if k + 1 < len(out) else ate
        y0 = y
        while voz(y - 0.03, y) and y + passo < lim_fim and y - y0 < 0.5:
            y += passo
        if y > y0:
            y = min(y + 0.06, lim_fim); n += 1
        lim_ini = out[k - 1][1] if k else de
        x0 = x
        while voz(x, x + 0.03) and x - passo > lim_ini and x0 - x < 0.4:
            x -= passo
        if x < x0:
            x = max(x - 0.04, lim_ini); n += 1
        out[k] = [x, y]
    return out, n


def voz_extremos(fonte, de, ate, passo=0.01):
    """Primeiro e último instante com voz no trecho (mesmo limiar de ajustar_bordas) — para conferir que a aula não
    começa nem termina antes da hora. O Whisper marca a 1ª palavra até 0,3 s antes do som e estica a última até o fim."""
    import array, math, os, subprocess
    os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(de), "-t", str(ate - de), "-i", fonte, "-vn", "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    a, hop = array.array("h", raw), int(16000 * passo)
    db = [20 * math.log10(max(1, math.sqrt(sum(v * v for v in a[i * hop:(i + 1) * hop]) / hop)) / 32768) for i in range(len(a) // hop)]
    lim = sorted(db)[int(len(db) * 0.85)] - 22
    on = [i for i, v in enumerate(db) if v > lim]
    return (de + on[0] * passo, de + (on[-1] + 1) * passo) if on else (de, ate)


def palavras(arq, de=0.0, ate=1e9):
    d = json.load(open(arq, encoding="utf-8"))
    ws = [w for s in d["segmentos"] for w in s["palavras"] if de <= w["inicio"] < ate]
    ws.sort(key=lambda w: w["inicio"])
    out = []
    for w in ws:  # o turbo às vezes duplica a palavra com 10 ms de diferença
        if out and abs(w["inicio"] - out[-1]["inicio"]) < 0.05 and w["palavra"] == out[-1]["palavra"]:
            continue
        w = dict(w)
        nu = re.sub(r"[^\wà-ú]", "", w["palavra"].lower())
        if nu in CORRECOES:
            w["palavra"] = re.sub(r"[\wà-úÀ-Ú]+", CORRECOES[nu], w["palavra"], count=1)
        out.append(w)
    return out


def _norm(p):
    return re.sub(r"[^\wà-ú]", "", p.lower())


def achar_retomadas(ws, n_min=5, n_max=8, janela=12.0):
    """Possível retomada (frase recomeçada com palavras no meio). NÃO corta: no teste as três achadas eram paralelismo
    de fala ("se pode impactar o time de mídia, se pode impactar o time de vendas"). Devolve pares (i, j) para revisão."""
    out, _ = tirar_retomadas(ws, n_min, n_max, janela, pares=True)
    return out


def tirar_retomadas(ws, n_min=5, n_max=8, janela=12.0, pares=False):
    """Erro de gravação: a frase é começada, interrompida e recomeçada ("então o funil ele… então o funil ele é…").
    Se uma sequência de 5–8 palavras se repete em até 12 s, sai do início da 1ª tentativa até o início da 2ª."""
    norm = [_norm(w["palavra"]) for w in ws]
    tira, i, achados = set(), 0, []
    while i < len(ws):
        achou = False
        for n in range(n_max, n_min - 1, -1):
            if i + n > len(ws) or not all(norm[i:i + n]):
                continue
            for j in range(i + 1, len(ws) - n + 1):
                if ws[j]["inicio"] - ws[i]["inicio"] > janela:
                    break
                if j >= i + n and norm[j:j + n] == norm[i:i + n] and j - i <= 25:
                    (achados.append((i, j)) if pares else tira.update(range(i, j))); i = j; achou = True
                    break
            if achou:
                break
        if not achou:
            i += 1
    if pares:
        return achados, 0
    return [w for k, w in enumerate(ws) if k not in tira], len(tira)


def tirar_repeticoes(ws):
    """Remove a 1ª ocorrência de uma sequência de 1–3 palavras repetida logo em seguida."""
    marcados = [False] * len(ws)
    for n in (8, 7, 6, 5, 4, 3, 2, 1):  # repetição COLADA (gaguejo, frase dita duas vezes seguidas): corta
        i = 0
        while i + 2 * n <= len(ws):
            a = [_norm(w["palavra"]) for w in ws[i:i + n]]
            b = [_norm(w["palavra"]) for w in ws[i + n:i + 2 * n]]
            fim_de_frase = ws[i + n - 1]["palavra"].rstrip().endswith((".", "?", "!", ",", ";", ":"))  # "…para ele. Ele…" é conteúdo
            natural = n == 1 and a[0] in {"que"}  # "por que que", "o que que": fala natural, não gaguejo (caso medido: o corte caía no meio da fala)
            if a == b and all(a) and not fim_de_frase and not natural and ws[i + n]["inicio"] - ws[i + n - 1]["fim"] < 1.2:
                for k in range(i, i + n):
                    marcados[k] = True
                i += n
            else:
                i += 1
    return [w for w, m in zip(ws, marcados) if not m], sum(marcados)


def tirar_preenchimento(ws):
    out, n = [], 0
    for i, w in enumerate(ws):
        p = _norm(w["palavra"])
        ini = i == 0 or w["inicio"] - ws[i - 1]["fim"] > 0.25 or ws[i - 1]["palavra"].rstrip().endswith((".", "?", "!", ","))
        fim = w["palavra"].rstrip().endswith((".", "?", "!", ",")) or (i + 1 < len(ws) and ws[i + 1]["inicio"] - w["fim"] > 0.25)
        if p in {_norm(x) for x in PREENCH} and (ini or fim):
            n += 1
            continue
        out.append(w)
    return out, n


def isolados_entre_pausas(ws, sil, cabeca=0.12, tol=0.15):
    """Muleta de confirmação ("né?", "beleza?") e hesitação ("eh", que o Whisper não escreve) ISOLADAS: voz curta entre
    duas pausas medidas no áudio. O corte vai do fim da 1ª pausa até `cabeca` antes da fala seguinte: as duas pausas
    viram uma (a fala não emenda) e nenhuma borda cai em voz. Devolve (cortes, palavras que saem, nº confirmações, nº hesitações)."""
    cortes, sai, nc, nh = [], set(), 0, 0
    for (a1, b1), (a2, b2) in zip(sil, sil[1:]):
        voz = a2 - b1
        if not 0.12 <= voz <= 1.0 or b2 - a2 < 0.25:
            continue
        # o corte começa DENTRO da 1ª pausa: na borda exata ainda há som subindo e ajustar_bordas devolveria a palavra
        ini = max(a1 + 0.08, b1 - 0.15)
        dentro = [w for w in ws if w["inicio"] < a2 - 0.03 and w["fim"] > b1 + 0.03]
        if not dentro:                                    # voz sem palavra: "eh" que o Whisper apagou
            cortes.append((ini, b2 - cabeca, "hesitação")); nh += 1
        elif len(dentro) == 1 and _norm(dentro[0]["palavra"]) in CONFIRMA \
                and abs(dentro[0]["inicio"] - b1) < tol + 0.15 and dentro[0]["fim"] - 0.35 < a2:
            cortes.append((ini, b2 - cabeca, f"confirmação «{dentro[0]['palavra']}»")); sai.add(id(dentro[0])); nc += 1
    return cortes, sai, nc, nh


def plano(ws, estilo="aula", sil=None, de=None, ate=None, fonte=None, cortar=None):
    """Trechos a manter. `sil` = pausas do áudio (silencios()); sem elas, usa os vãos entre palavras.
    `cortar`: cortes manuais [[ini, fim, motivo], …] no tempo da gravação (erro de gravação, aparte, gaguejo conferido)."""
    e = ESTILOS[estilo]
    todas = list(ws)
    revisar = [dict(t=round(ws[i]["inicio"], 2), trecho=" ".join(w["palavra"] for w in ws[i:j + 6]))
               for i, j in achar_retomadas(ws)]          # só aponta: quem decide é gente
    nret = 0
    ws, nrep = tirar_repeticoes(ws)
    npre = 0
    if e["preench"]:
        ws, npre = tirar_preenchimento(ws)
    manter = {id(w) for w in ws}   # (b) abaixo corta só repetição/preenchimento; os cortes por pausa não passam por ali
    tira, motivos = [], []
    nconf = nhiso = 0
    if sil is not None and (e.get("confirma") or e.get("hesit_iso")):
        cs, sai, _, _ = isolados_entre_pausas(ws, sil, e["cabeca"])
        cs = [c for c in cs if (e.get("hesit_iso") if c[2] == "hesitação" else e.get("confirma"))]
        nconf = sum(1 for c in cs if c[2] != "hesitação"); nhiso = len(cs) - nconf
        tira += [(a, b) for a, b, _ in cs]; motivos += cs
        if e.get("confirma"):
            ws = [w for w in ws if id(w) not in sai]
    for c in cortar or []:                                 # manual: as palavras dentro saem da legenda
        a, b = float(c[0]), float(c[1])
        tira.append((a, b)); motivos.append((a, b, c[2] if len(c) > 2 else "corte manual"))
        ws = [w for w in ws if not (w["inicio"] >= a - 0.05 and w["fim"] <= b + 0.15)]
    de = todas[0]["inicio"] - e["pad"] if de is None else de
    ate = todas[-1]["fim"] + e["pad"] if ate is None else ate
    # (a) pausa longa: fica só `vao_resto` dela, dividido entre o fim da frase e o começo da próxima
    v0 = voz_extremos(fonte, de, ate)[0] if fonte else todas[0]["inicio"]  # a 1ª voz medida pode vir antes da 1ª palavra
    pausas = sil if sil is not None else [(a["fim"], b["inicio"]) for a, b in zip(todas, todas[1:])]
    for a, b in pausas:
        if b - a > e["vao_max"]:
            # palavra falada baixo dentro do "silêncio" medido (um "E" inicial ficava abaixo do limiar e era cortado):
            # o corte para antes dela
            dentro = [w["inicio"] for w in todas if a + e["cauda"] < w["inicio"] < b - e["cabeca"]]
            fim = min(dentro) - e["cabeca"] if dentro else b - e["cabeca"]
            if a < v0 < fim + e["cabeca"]:
                fim = v0 - e["cabeca"]
            if fim - (a + e["cauda"]) > 0.3:
                tira.append((a + e["cauda"], fim))
    # (b) palavra que saiu (repetição, falsa largada, preenchimento): do início dela até o início da próxima que fica
    for i, w in enumerate(todas):
        if id(w) not in manter:
            prox = next((x for x in todas[i + 1:] if id(x) in manter), None)
            tira.append((w["inicio"] - 0.02, (prox["inicio"] - 0.02) if prox else w["fim"]))
    # (d) hesitação escondida: palavra curta esticada (o Whisper engole o "éé" e alonga a palavra vizinha)
    nhes = 0
    for i, w in enumerate(ws):
        if e["hesit"] and len(_norm(w["palavra"])) <= 4 and w["fim"] - w["inicio"] > e["hesit"]:
            prox = ws[i + 1]["inicio"] if i + 1 < len(ws) else w["fim"]
            tira.append((w["inicio"] + 0.32, prox - 0.04)); nhes += 1
    # (c) antes da primeira e depois da última palavra
    tira.append((de, min(todas[0]["inicio"], v0) - e["pad"]))
    tira.append((todas[-1]["fim"] + e["pad"] + 0.3, ate))
    tira = sorted((a, b) for a, b in tira if b - a > 0.04)
    junt = []
    for a, b in tira:
        if junt and a <= junt[-1][1] + 0.05:
            junt[-1][1] = max(junt[-1][1], b)
        else:
            junt.append([a, b])
    trechos, cur = [], de
    for a, b in junt:
        if a - cur > 0.25:  # trecho mínimo: 0,25 s (menor que isso vira estalo)
            trechos.append([cur, a])
        cur = max(cur, b)
    if ate - cur > 0.25:
        trechos.append([cur, ate])
    nbordas = 0
    if fonte:
        trechos, nbordas = ajustar_bordas(trechos, fonte, de, ate)
    # duração em QUADROS inteiros (30 fps): vídeo e áudio do trecho ficam exatamente do mesmo tamanho.
    # Sem isso cada corte erra até 33 ms e o erro soma: a boca sai de sincronia depois de 20–30 cortes.
    import math as _m
    trechos = [[x, x + _m.ceil((y - x) * 30 - 1e-6) / 30] for x, y in trechos]
    mapa, t = [], 0.0
    for x, y in trechos:
        mapa.append(dict(origem_ini=round(x, 3), origem_fim=round(y, 3), saida_ini=round(t, 3)))
        t += y - x
    def novo(tt):
        for m in mapa:
            if m["origem_ini"] - 1e-6 <= tt <= m["origem_fim"] + 1e-6:
                return round(m["saida_ini"] + tt - m["origem_ini"], 3)
        return None
    pal = []
    for w in ws:
        ni, nf = novo(w["inicio"]), novo(min(w["fim"], w["inicio"] + 1.2))
        if ni is None:  # o Whisper adianta o início da palavra para antes da borda medida no áudio (caso "Então,"): a legenda não pode perdê-la
            m = next((m for m in mapa if w["inicio"] < m["origem_ini"] < w["fim"]), None)
            if m:
                ni = m["saida_ini"]
        if ni is not None:
            pal.append(dict(palavra=w["palavra"], inicio=ni, fim=nf if nf is not None else ni + 0.3, confianca=w.get("confianca", 1)))
    corte_pausa = sum(b - a for a, b in junt)
    return dict(estilo=estilo, duracao=round(t, 3), trechos=mapa, palavras=pal, revisar=revisar,
                motivos=[dict(ini=round(a, 3), fim=round(b, 3), motivo=m) for a, b, m in sorted(motivos)],
                removido=dict(retomadas=nret, repeticoes=nrep, preenchimento=npre, hesitacoes=nhes, confirmacoes_isoladas=nconf,
                              hesitacoes_isoladas=nhiso, cortes_manuais=len(cortar or []), bordas_estendidas=nbordas,
                              cortes=len(mapa) - 1, segundos_tirados=round(corte_pausa, 1)))


def limpar(pal):
    """Legenda limpa: sem "né"/"eh" e sem a palavra repetida colada. Só o texto muda;
    a pontuação da palavra que sai passa para a anterior ("negócio, né?" → "negócio?")."""
    out = []
    for w in pal:
        n = _norm(w["palavra"])
        if n in LIMPA or (out and n and n == _norm(out[-1]["palavra"]) and n not in {"que"}):
            if out and w["palavra"].rstrip()[-1:] in "?.!" and out[-1]["palavra"].rstrip()[-1:] not in "?.!":
                out[-1] = dict(out[-1], palavra=out[-1]["palavra"].rstrip(",;") + w["palavra"].rstrip()[-1])
            continue
        out.append(w)
    for i, w in enumerate(out):          # inicial maiúscula se a anterior fechou frase
        if i and out[i - 1]["palavra"].rstrip()[-1:] in "?.!" and w["palavra"][:1].islower():
            out[i] = dict(w, palavra=w["palavra"][:1].upper() + w["palavra"][1:])
    return out


def corrigir_texto(s):
    for pad, novo in CORRECOES_FRASE:
        s = re.sub(pad, novo, s, flags=re.I)
    return s


def blocos(pal, maxp=6, minp=2, dur_min=0.55, limpa=False):
    """Legenda: 2–6 palavras por bloco, quebrando em pontuação ou vão ≥ 0,15 s; sem sobrepor blocos."""
    if limpa:
        pal = limpar(pal)
    # o Whisper parte no hífen ("bem" + "-vindo", "e" + "-mail", "-commerce", "-chave"): a legenda mostrava "bem -vindo"
    # (caso medido). A palavra que começa com hífen se cola à anterior.
    junta = []
    for w in pal:
        if junta and w["palavra"].strip().startswith("-") and len(w["palavra"].strip()) > 1:
            junta[-1] = dict(junta[-1], palavra=junta[-1]["palavra"].rstrip() + w["palavra"].strip(), fim=w["fim"])
        else:
            junta.append(w)
    pal = junta
    ler = lambda n: 0.5 + 0.3 * n   # tempo mínimo de leitura de um bloco de n palavras (piso do verificar_video)
    out, cur = [], []
    for i, w in enumerate(pal):
        cur.append(w)
        prox = pal[i + 1] if i + 1 < len(pal) else None
        vao = (prox["inicio"] - w["fim"]) if prox else 9
        fim_frase = w["palavra"].rstrip().endswith((".", "?", "!"))
        fecha = fim_frase or w["palavra"].rstrip().endswith((",", ";", ":")) or vao >= 0.15
        # vírgula ou vão curto não fecham um bloco que ficaria na tela menos que o tempo de leitura (fala rápida: 0,65 s
        # com 3 palavras); o bloco cresce até 6 palavras. Fim de frase e pausa longa fecham sempre.
        curto = prox is not None and (prox["inicio"] - cur[0]["inicio"]) < ler(len(cur)) and not fim_frase and vao < 0.6
        if prox is None or len(cur) >= maxp or (fecha and len(cur) >= minp and not curto):
            out.append(dict(ini=cur[0]["inicio"], fim=max(cur[-1]["fim"], cur[0]["inicio"] + dur_min),
                            texto=corrigir_texto(" ".join(x["palavra"] for x in cur)), palavras=cur))
            if out[-1]["texto"] != " ".join(x["palavra"] for x in cur):   # termo de mais de uma palavra corrigido: refaz a lista do bloco
                out[-1]["palavras"] = [dict(cur[0], palavra=p_) for p_ in out[-1]["texto"].split()]
            cur = []
    for a, b in zip(out, out[1:]):  # nunca dois blocos ao mesmo tempo
        # segura o bloco até o tempo de leitura e, em pausa curta (< 0,6 s), até o próximo entrar: sem piscar o vazio
        alvo = max(a["fim"], a["ini"] + ler(len(a["palavras"])))
        if b["ini"] - a["fim"] < 0.6:
            alvo = b["ini"]
        a["fim"] = min(alvo, b["ini"] - 0.02)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("palavras")
    ap.add_argument("--de", type=float, default=0)
    ap.add_argument("--ate", type=float, default=1e9)
    ap.add_argument("--estilo", default="aula", choices=ESTILOS)
    ap.add_argument("--saida")
    ap.add_argument("--fonte", help="vídeo/áudio de origem: as pausas passam a ser medidas no áudio")
    a = ap.parse_args()
    ws = palavras(a.palavras, a.de, a.ate)
    for i, w in enumerate(ws):
        w["_i"] = i
    sil = silencios(a.fonte, a.de, min(a.ate, ws[-1]["fim"] + 1))[0] if a.fonte else None
    p = plano(ws, a.estilo, sil, a.de if a.fonte else None, min(a.ate, ws[-1]["fim"] + 1) if a.fonte else None)
    p["legenda"] = blocos(p["palavras"], maxp=6 if a.estilo == "aula" else 3, minp=2 if a.estilo == "aula" else 1)
    orig = (ws[-1]["fim"] - ws[0]["inicio"]) if ws else 0
    print(f"{a.estilo}: {orig:.1f} s de fala → {p['duracao']:.1f} s · {p['removido']['cortes']} cortes · "
          f"{p['removido']['repeticoes']} repetições · {p['removido']['preenchimento']} preenchimentos · {len(p['legenda'])} blocos de legenda")
    if a.saida:
        json.dump(p, open(a.saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
