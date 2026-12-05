#!/usr/bin/env python3
"""Estilo `shorts-reels`: um corte vertical (1080×1920, 30–50 s) tirado de uma gravação de aula, palestra ou entrevista.

  python3 montar_short.py config.json

config.json (tempos em segundos da GRAVAÇÃO; a ordem das janelas é a ordem do short — pode reordenar):
  {"fonte": "aula.mp4", "palavras": "aula.palavras.json", "saida": "pasta",
   "janelas": [[114.9, 120.0], [125.9, 152.9]],
   "titulo": "Sua empresa confia nos dados?",            # gancho de frase (topo, primeiros segundos)
   "cartoes": [{"janela": 0, "palavra": "baixa", "texto": "Maturidade de dados: baixa"}],   # carimbo no meio
   "pills": [{"janela": 1, "palavra": "marketing", "texto": "Marketing"}],                  # pill que entra na palavra
   "painel": {"janelas": [1, 2], "crop": [168, 126, 1347, 594],                              # recorte do slide
              "marcas": [{"janela": 1, "palavra": "caótica", "caixa": [x, y, w, h]}]},       # caixa em coordenadas do recorte
   "destaques": {"desenvolvedor": "#9B8AFF"},             # palavra → cor (opcional; ou um arquivo `destaques-por-tema.json`, ver abaixo)
   "trilha": "cidade", "cta": "Aula completa em exemplo.com", "webcam": [1552, 325, 325, 432],
   "identidade": {...}}                                    # OPCIONAL: sem ela, valem o marca.json e os padrões abaixo

A marca (cores, fontes, logo) vem do `marca.json` (MARCA_CONFIG ou $PROJETO_RAIZ/marca.json): `aplicar_marca.py` roda no fim
e copia logo e fonte para `assets/`. O som e a trilha vêm da pasta de áudio do projeto (AUDIO_DIR ou $ATIVOS_DIR/audio) e do
gerador de trilha da skill `acervo-de-midia` (variável ACERVO_MIDIA_SCRIPTS, pasta com `trilha_sintetizada.py`).

identidade (opcional):
  {"assinatura": "logo" | "tipografica",           # logo = o logo abre no CTA (padrão); tipografica = CTA de cta-tipografico.html (texto, sem logo)
   "cor": "#2563EB",                                # cor do acento (padrão: cores.primaria do marca.json)
   "destaques_por_tema": "caminho.json",            # opcional: {"palavra": "#cor"} aplicado à legenda (siglas, termos do assunto)
   "fonte": ["Manrope", "Manrope.woff2"], "fonte_marca": ["Fraunces", "Fraunces.ttf"],
   "fundo": "listras-logo" | "marca-texto" | "vazio", "marca_texto": "nome.",
   "layout": "cartao" | "aberto", "estilo": "aberto" | "demo" | "cinetico" | "duelo" | "bastidor",   # estilos do layout aberto                    # aberto = modelo-aberto.html: câmera em tela cheia, chip, anotação, índice, HUD
   "rosto_px": [1080, 1920], "nitidez": "unsharp=…",
   "rosto_modo": "estender", "rosto_y": 200,         # câmera nítida em largura total; o próprio ambiente, desfocado, completa o 9:16  # tamanho da faixa do rosto e filtro de nitidez (aberto amplia mais)
   "sfx_ganho_db": 0,                                 # soma ao ganho de todos os efeitos (ex.: -4 = mais discreto); a voz não muda
   "cta_botao": "...", "cta_usuario": "...", "legenda_entrelinha": 1.05,   # fonte mais alta pede entrelinha maior (check de sobreposição)
   "assets": {"Manrope.woff2": "/caminho/absoluto", ...}}   # o que vai para assets/ além do que o marca.json já copia

O que faz:
  1. Para cada janela: pausas medidas no áudio (>0,28 s viram 0,08 s), hesitação, repetição e preenchimento
     ("né", "tipo", "beleza?") saem — cortes_de_fala.py estilo "short". Janelas emendadas na ordem dada.
  2. Duas faixas de vídeo por trecho: o ROSTO (webcam recortada, cor viva, 810×1080) e o PAINEL (o slide recortado,
     1080×476). Áudio com fade de 8 ms em cada corte.
  3. Mix: voz −16 LUFS; trilha `trilha_sintetizada.py <trilha>` ~−12 LU sob a voz; efeitos no grupo que abaixa sob a
     fala: impacto no cartão, pop em cada palavra destacada (máx. 1 a cada 0,6 s), whoosh na entrada e saída do
     painel, riser antes do último cartão; no CTA brilho na onda do mosaico e pouso quando o logo abre. −14 LUFS no fim.
  4. index.html (modelo.html): zoom out no rosto no 1º quadro, gancho de frase no topo, legenda palavra a palavra
     com a palavra-chave na cor do tema, punch-in alternado no rosto a cada corte (esconde o pulo), painel que
     entra e sai, caixas de destaque no slide, cartões-carimbo, barra de progresso, CTA final (logo que abre → texto → botão).
"""
import json
import os
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "scripts"))
import cortes_de_fala as cf  # noqa: E402
import tom_de_pele as eqt  # noqa: E402  (tom de pele de referência aprovado do projeto)
import aplicar_marca as am  # noqa: E402  (marca.json → variáveis CSS, logo e fonte em assets/)

CTA = 3.8  # assinatura do CTA + texto legível ~1,7 s não cabia em 3,2 s
VIVO = "unsharp=5:5:0.8"  # a cor saiu daqui: tom_de_pele.py leva cada trecho à referência aprovada; a cor fixa errava 6–14 ΔE nas gravações medidas


def raiz():
    """Raiz do projeto do usuário: PROJETO_RAIZ (padrão: diretório atual)."""
    return os.environ.get("PROJETO_RAIZ") or os.getcwd()


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("falhou: " + " ".join(cmd[:8]) + "\n" + r.stderr[-1500:])
    return r


def lufs(f):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "verbose", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])


def norm(p):
    return re.sub(r"[^\wà-ú%/-]", "", p.lower())


def planejar(cfg):
    trechos, pal, ancoras, t = [], [], [], 0.0
    for j, (a, b) in enumerate(cfg["janelas"]):
        ws = cf.palavras(cfg["palavras"], a, b)
        for i, w in enumerate(ws):
            w["_i"] = i
        sil, _ = cf.silencios(cfg["fonte"], a, b + 0.6)
        p = cf.plano(ws, "short", sil, a, min(b + 0.4, ws[-1]["fim"] + 0.3), fonte=cfg["fonte"])
        for m in p["trechos"]:
            trechos.append(dict(m, saida_ini=round(m["saida_ini"] + t, 3), janela=j))
        for w in p["palavras"]:
            pal.append(dict(w, inicio=round(w["inicio"] + t, 3), fim=round(w["fim"] + t, 3), janela=j))
        ancoras.append((t, t + p["duracao"]))
        t += p["duracao"]
    return dict(duracao=round(t, 3), trechos=trechos, palavras=pal, janelas_saida=ancoras)


def achar(p, janela, palavra):
    alvo = norm(palavra)
    for w in p["palavras"]:
        if w["janela"] == janela and norm(w["palavra"]).startswith(alvo):
            return w["inicio"]
    sys.exit(f"palavra-âncora não achada: '{palavra}' na janela {janela}")


def faixas(cfg, p, out):
    x, y, w, h = cfg.get("webcam", [1552, 325, 325, 432])
    px, py, pw, ph = cfg.get("painel", {}).get("crop", [168, 126, 1347, 594])
    tmp = os.path.join(out, "_trechos")
    os.makedirs(tmp, exist_ok=True)
    lr, lp, la = [], [], []
    RW, RH = (cfg.get("identidade") or {}).get("rosto_px", [810, 1080])   # layout aberto: 1080×1920 (câmera em tela cheia)
    NIT = (cfg.get("identidade") or {}).get("nitidez", VIVO)
    ID = cfg.get("identidade") or {}
    estender = ID.get("rosto_modo") == "estender"   # aberto: câmera nítida em largura total + o próprio ambiente desfocado acima e abaixo
    if estender:
        FH = round(1080 * (h - 8) / (w - 8) / 2) * 2
        Y0 = int(ID.get("rosto_y", 200))
        mk = os.path.join(tmp, "mascara.png")   # borda suave em cima e embaixo: sem costura entre o nítido e o desfocado
        if not os.path.exists(mk):
            sh(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=white:s=1080x{FH}", "-vf",
                "format=gray,geq=lum='255*min(1\\,min(Y/150\\,(H-1-Y)/150))'", "-frames:v", "1", mk])
    EQ = eqt.filtros_para_trechos([(cfg["fonte"], t["origem_ini"], t["origem_fim"]) for t in p["trechos"]], webcam=(x, y, w, h))
    for i, t in enumerate(p["trechos"]):
        d = t["origem_fim"] - t["origem_ini"]
        nq = round(d * 30)  # quadros exatos: as três faixas do trecho com a mesma duração (sincronia)
        d = nq / 30
        r, q, a = (os.path.join(tmp, f"{k}{i:03d}.mkv") for k in ("r", "p", "a"))
        if not os.path.exists(r):
            rv = (f"[f]crop={w - 8}:{h - 8}:{x + 4}:{y + 4},{EQ[i]},hqdn3d=2:1.5:3:3,scale={RW}:{RH}:flags=lanczos,{NIT},fps=30,format=yuv420p[rv];"
                  if not estender else
                  f"[f]crop={w - 8}:{h - 8}:{x + 4}:{y + 4},{EQ[i]},hqdn3d=2:1.5:3:3,split=2[fa][fb];"
                  f"[fa]scale=1080:{FH}:flags=lanczos,{NIT},format=rgba[fg0];[1:v]format=gray,scale=1080:{FH}[mk];[fg0][mk]alphamerge[fg];"
                  f"[fb]scale=-2:1920:flags=bicubic,crop=1080:1920,boxblur=40:2,eq=brightness=-0.10:saturation=0.9[bg];"
                  f"[bg][fg]overlay=0:{Y0}:shortest=1,fps=30,format=yuv420p[rv];")
            sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{t['origem_ini']:.4f}", "-t", f"{d + 0.2:.3f}", "-i", cfg["fonte"]]
               + (["-loop", "1", "-i", mk] if estender else []) + ["-filter_complex",
                f"[0:v]split=2[f][s];" + rv +
                f"[s]crop={pw}:{ph}:{px}:{py},scale=1080:-2:flags=lanczos,fps=30,format=yuv420p[pv];"
                f"[0:a]atrim=0:{d:.6f},apad=whole_dur={d:.6f},afade=t=in:d=0.008,afade=t=out:st={max(0, d - 0.012):.3f}:d=0.012[av]",
                "-map", "[rv]", "-frames:v", str(nq), "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", r,
                "-map", "[pv]", "-frames:v", str(nq), "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", q,
                "-map", "[av]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", a])
        lr.append(r); lp.append(q); la.append(a)
    for nome, lista, ext in (("rosto", lr, "mp4"), ("painel", lp, "mp4"), ("voz", la, "wav")):
        lst = os.path.join(tmp, f"{nome}.txt")
        open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in lista))
        dst = os.path.join(out, "assets", f"{nome}.{ext}") if ext == "mp4" else os.path.join(out, "voz.wav")
        if ext == "mp4":
            sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30", dst])
        else:
            sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst,
                "-af", "highpass=f=80,afftdn=nf=-28,equalizer=f=3200:t=q:w=1.2:g=2.5,acompressor=threshold=-20dB:ratio=3.5:attack=6:release=100:makeup=2",
                "-ar", "48000", dst])


def mixar(cfg, p, ev, out):
    D = p["duracao"]
    tot = D + CTA
    trilha = os.path.join(out, "trilha.wav")
    gerador = os.path.join(os.environ.get("ACERVO_MIDIA_SCRIPTS", os.path.join(AQUI, "..", "..", "..", "acervo-de-midia", "scripts")), "trilha_sintetizada.py")
    if not os.path.exists(gerador):
        sys.exit(f"gerador de trilha não encontrado: {gerador} (instale a skill acervo-de-midia ou aponte ACERVO_MIDIA_SCRIPTS)")
    sh([sys.executable, gerador, cfg.get("trilha", "cidade"), "--saida", trilha])
    # som padrão por uso, tipo "reels"; instante corrigido pelo medido no render (SFX_AJUSTES.json)
    import sons_padrao
    P = sons_padrao.Padrao("reels")
    ev = P.aplicar_ajustes(ev, os.path.join(out, "SFX_AJUSTES.json"))
    S = [P.resolver(f) for f, _, _ in ev]          # um som por evento (rodízio entre os do tipo)
    ajuste = (cfg.get("identidade") or {}).get("sfx_ganho_db", 0)   # perfil que pede efeitos mais discretos (0 = padrão)
    Iv, _ = lufs(os.path.join(out, "voz.wav"))
    ins = ["-i", os.path.join(out, "voz.wav"), "-i", trilha] + sum([["-i", s["caminho"]] for s in S], [])
    ms = lambda t: max(0, int(t * 1000))
    fc = [f"[0:a]volume={-16 - Iv:.2f}dB,apad,atrim=0:{tot:.3f},asplit=3[voz][k1][k2]",
          f"[1:a]aloop=loop=3:size=882000,aresample=48000,aformat=channel_layouts=stereo,atrim=0:{tot:.3f},afade=t=in:d=0.3,afade=t=out:st={tot - 1.6:.2f}:d=1.6,"
          f"volume='if(lt(t,{D:.2f}),1.0,1.8)':eval=frame,volume=-9dB[m]",
          "[m][k1]sidechaincompress=threshold=0.05:ratio=4:attack=12:release=300[md]"]
    for i, (f, t, g) in enumerate(ev):
        fc.append(f"[{i + 2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g + ajuste}dB,adelay={ms(t - S[i]['pico'])}|{ms(t - S[i]['pico'])}[s{i}]")
    fc.append("".join(f"[s{i}]" for i in range(len(ev))) + f"amix=inputs={len(ev)}:normalize=0,atrim=0:{tot:.3f},equalizer=f=3200:t=o:w=1.6:g=-6[sx]")
    fc.append("[sx][k2]sidechaincompress=threshold=0.05:ratio=5:attack=5:release=220[sfx]")
    fc.append("[voz][md][sfx]amix=inputs=3:normalize=0[raw]")
    sh(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[raw]", "-ar", "48000", os.path.join(out, "raw.wav")])
    I, _ = lufs(os.path.join(out, "raw.wav"))
    g = -14.0 - I
    for _ in range(3):
        sh(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "raw.wav"), "-af", f"volume={g:.2f}dB,alimiter=limit=0.7:attack=3:release=60:level=0",
            "-ar", "48000", os.path.join(out, "assets", "mix.wav")])
        I, tp = lufs(os.path.join(out, "assets", "mix.wav"))
        if abs(I + 14) < 0.3:
            break
        g += -14.0 - I
    print(f"mix: {I} LUFS, pico real {tp} dBFS")


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


MARCADOR = r"[ \t]*(?:/\*|//|<!--) CTA:{n}:{p}(?: \*/| -->)?\n"


def assinatura(T, ID):
    """Troca o CTA com logo pelo de cta-tipografico.html (texto, sem logo) e devolve o modelo sem marcadores."""
    modo = ID.get("assinatura", "logo")
    if modo == "tipografica":
        F = open(os.path.join(AQUI, "cta-tipografico.html"), encoding="utf-8").read()
        partes = dict(re.findall(r"<!-- CTA:(CSS|HTML|JS) -->\n(.*?)(?=<!-- CTA:|\Z)", F, re.S))
        for n in ("CSS", "HTML", "JS"):
            m = re.search(MARCADOR.format(n=n, p="INICIO") + r"(.*?)" + MARCADOR.format(n=n, p="FIM"), T, re.S)
            if not m or n not in partes:
                sys.exit(f"modelo.html ou cta-tipografico.html sem a região CTA:{n}")
            T = T[:m.start()] + partes[n] + T[m.end():]
    elif modo != "logo":
        sys.exit("identidade.assinatura: use logo ou tipografica")
    return re.sub(MARCADOR.format(n="(?:CSS|HTML|JS)", p="(?:INICIO|FIM)"), "", T)


def marca_html(txt, cor):
    return esc(txt[:-1]) + f'<span class="ponto" style="color:{cor}">.</span>' if txt.endswith(".") else esc(txt)


FUNDO_LOGO = ('        <img class="abs" src="assets/faixa-listras-esq.svg" style="left:0;top:460px;width:80px;height:1000px;opacity:.85" />\n'
              '        <img id="logo" class="abs" src="assets/logo-escuro.svg" style="left:830px;top:120px;width:190px" />\n')
FORMATO = {"woff2": "woff2", "woff": "woff", "ttf": "truetype", "otf": "opentype"}


def _quebra(texto, n):
    linhas, atual = [], ""
    for w in texto.split():
        if atual and len(atual) + 1 + len(w) > n:
            linhas.append(atual)
            atual = w
        else:
            atual = (atual + " " + w).strip()
    return linhas + ([atual] if atual else [])


def placeholders_aberto(cfg, p, cart, pills, pj, painel, cor):
    """Peças do modelo-aberto.html por estilo (identidade.estilo): aberto · demo · cinetico · duelo · bastidor.
    Mesmos dados (título, cartões, temas, texto atrás); muda o componente que cada um vira."""
    import html as H
    q = lambda s: H.escape(s, quote=True)
    ID = cfg.get("identidade") or {}
    estilo = ID.get("estilo", "aberto")
    titulo = cfg.get("titulo", "")
    tit = titulo.split()
    t2 = cfg.get("titulo_italico") or " ".join(tit[-2:])
    t1 = titulo[:len(titulo) - len(t2)].strip() if not cfg.get("titulo_italico") else titulo
    autor = ID.get("marca_texto", "")
    n = len(pills)
    if estilo == "demo":
        th = (f'<div id="titulo" class="prompt" data-texto="{q(titulo)}"><span class="ic">✦</span><span id="ptxt"></span><i id="caret"></i>'
              '<span class="env">↑</span></div>')
        notas = "".join(f'<div class="saida" id="k{i}" data-texto="{q(c["texto"])}"><div class="cab"><b>●</b> saída</div>'
                        f'<div class="txt" id="kt{i}"></div></div>' for i, c in enumerate(cart))
        indice = ('<div id="passos">' + "".join(f'<div class="ps" id="ix{i}"><b>PASSO {i + 1:02d} / {n:02d}</b><span>{esc(c["texto"])}</span></div>'
                                                 for i, c in enumerate(pills)) + "</div>") if pills else ""
    elif estilo == "cinetico":
        th = ('<div id="titulo" class="gig">' + "".join(f'<div class="l" data-layout-allow-overflow><span>{esc(l)}</span></div>' for l in _quebra(t1, 11))
              + "".join(f'<div class="l it" data-layout-allow-overflow><span>{esc(l)}</span></div>' for l in _quebra(t2, 15)) + "</div>")
        notas = "".join(f'<div class="slam" id="k{i}"><div class="slab"></div><div class="tx" data-layout-allow-overflow><span style="font-size:{min(104, int(930 / (len(c["texto"]) * .64)))}px">'
                        f'{esc(c["texto"])}</span></div></div>' for i, c in enumerate(cart))
        indice = ('<div id="queda">' + "".join(f'<div class="dp" id="ix{i}" style="top:{250 + i * 118}px">{esc(c["texto"])}</div>'
                                                for i, c in enumerate(pills)) + "</div>") if pills else ""
    elif estilo == "duelo":
        th = (f'<div id="titulo" class="duelo"><div class="vs"><b>A</b><i>×</i><b>B</b></div><br><div class="tt">{esc(titulo)}</div></div>')
        notas = "".join(f'<div class="veredito" id="k{i}"><div class="ic">✕</div><div class="tx">{esc(c["texto"])}<i class="risco"></i></div></div>'
                        for i, c in enumerate(cart))
        indice = ('<div id="lados">' + "".join(f'<div class="lado" id="ix{i}" style="left:{70 if i == 0 else 560}px"><b>{"AB"[i]}</b><span>{esc(c["texto"])}</span></div>'
                                                for i, c in enumerate(pills[:2])) + "</div>") if pills else ""
    elif estilo == "bastidor":
        th = ('<div id="titulo" class="diario"><div class="linha"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="44" fill="rgba(20,18,24,.7)" '
              'stroke="#F4F1EC" stroke-width="5"/>'
              f'<line id="ponteiro" x1="50" y1="50" x2="50" y2="16" stroke="{cor}" stroke-width="7" stroke-linecap="round"/>'
              f'<circle cx="50" cy="50" r="6" fill="#F4F1EC"/></svg><div class="tag">{esc(cfg.get("etiqueta", "BASTIDOR"))}</div></div>'
              f'<div class="tt">{esc(titulo)}</div></div>')
        notas = "".join(f'<div class="audio" id="k{i}"><div class="bolha"><div class="pl">▶</div><div class="onda">'
                        + "".join(f'<b style="height:{24 + (k * 37) % 56}px"></b>' for k in range(26))
                        + f'</div><div class="dur">0:0{2 + i}</div></div><div class="tx">“{esc(c["texto"])}”</div></div>' for i, c in enumerate(cart))
        indice = ('<div id="tags">' + "".join(f'<div class="tg" id="ix{i}" style="top:{250 + i * 112}px">{esc(c["texto"])}</div>'
                                               for i, c in enumerate(pills)) + "</div>") if pills else ""
    else:
        th = f'<div id="titulo"><div id="tit1">{esc(t1)}</div><div id="tit2">{esc(t2)}</div></div>'
        notas = "".join(f'<div class="nota" id="k{i}"><div class="cab"><div class="av">{esc(autor[:1])}<b>.</b></div>{esc(autor)}'
                        f'<div class="rot">anotação</div></div><div class="txt">{esc(c["texto"])}</div></div>' for i, c in enumerate(cart))
        indice = ('<div id="indice"><div class="h">TEMAS</div>' + "".join(f'<div class="it" id="ix{i}">{esc(c["texto"])}</div>' for i, c in enumerate(pills))
                  + "</div>") if pills else ""
    at = cfg.get("atras")
    atras = None
    if at:
        atras = dict(t=round(achar(p, at["janela"], at["palavra"]) - .05, 3), dur=float(at.get("dur", 2.2)))
    alta = round(painel["crop"][3] * 960 / painel["crop"][2]) if pj else 420
    return {"__ESTILO__": estilo, "__TITULOHTML__": th, "__NOTAS__": notas, "__INDICE__": indice,
            "__HUDTXT__": f'<span>{esc(cfg["hud"])}</span>' if cfg.get("hud") else "",
            "__ATRASTOP__": str(int(at.get("top", 380))) if at else "380", "__ATRASTXT__": esc(at.get("texto", "")) if at else "",
            "__ATRASCENA__": (f'<div class="scene clip" id="atrasC" data-start="{atras["t"]}" data-duration="{atras["dur"]:.3f}" data-track-index="2" '
                              f'style="pointer-events:none"><div id="atras" style="font-size:{int(at.get("tamanho", 210))}px">{esc(at.get("texto", ""))}</div></div>') if at else "",
            "__SUJEITOVID__": (f'<video id="sujeito" class="clip" src="assets/sujeito.webm" data-start="{atras["t"]}" data-duration="{atras["dur"]:.3f}" '
                               f'data-media-start="0" data-track-index="3" muted playsinline></video>') if at else "",
            "__PALTA__": str(alta),
            "_aberto": {"atras": atras, "rosto": cfg.get("rosto_saida")}}


def main():
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    ID = cfg.get("identidade") or {}
    out = cfg["saida"]
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    marca, _ = am.carregar(None)
    p = planejar(cfg)
    D = p["duracao"]
    cor = ID.get("cor") or marca["cores"]["primaria"]
    dest = {}
    if ID.get("destaques_por_tema"):   # {"sigla ou termo": "#cor"}: cores por assunto do projeto (opcional)
        dest.update({norm(k): v for k, v in json.load(open(ID["destaques_por_tema"], encoding="utf-8")).items()})
    dest.update({norm(k): v for k, v in cfg.get("destaques", {}).items()})
    # legenda: blocos de 1–3 palavras, cada palavra aparece quando é dita
    blocos = cf.blocos(p["palavras"], maxp=3, minp=1, dur_min=0.3)
    caps, cap_js, ev, ult_pop = [], [], [], -9
    for i, b in enumerate(blocos):
        spans = []
        for k, w in enumerate(b["palavras"]):
            c = dest.get(norm(w["palavra"]))
            spans.append(f'<span class="w{" hl" if c else ""}" id="w{i}_{k}"' + (f' style="color:{c}"' if c else "") + f'>{esc(w["palavra"])}</span>')
            if c and w["inicio"] - ult_pop > 0.6:
                ev.append(("pop", w["inicio"], -13)); ult_pop = w["inicio"]
        caps.append(f'<div class="cap" id="c{i}">{" ".join(spans)}</div>')
        cap_js.append([round(b["ini"], 3), round(b["fim"], 3), [round(w["inicio"], 3) for w in b["palavras"]]])
    # cortes (para o punch-in alternado)
    cortes = [round(t["saida_ini"], 3) for t in p["trechos"][1:]]
    cart = [dict(t=achar(p, c["janela"], c["palavra"]), texto=c["texto"]) for c in cfg.get("cartoes", [])]
    for k, c in enumerate(cart):
        ev.append(("impacto", c["t"], -11 if k < len(cart) - 1 else -8))
        if k == len(cart) - 1:
            ev.append(("riser-curto", c["t"], -14))
    pills = [dict(t=achar(p, c["janela"], c["palavra"]), texto=c["texto"], cor=c.get("cor", cor)) for c in cfg.get("pills", [])]
    for c in pills:
        ev.append(("swish-agudo", c["t"], -15))
    painel = cfg.get("painel")
    pj = {}
    if painel:
        js = painel["janelas"]
        a0, b0 = p["janelas_saida"][js[0]][0], p["janelas_saida"][js[-1]][1]
        F = 14  # folga em volta do texto marcado: a borda nunca encosta nem corta o conteúdo
        marcas = [dict(t=achar(p, m["janela"], m["palavra"]), caixa=[m["caixa"][0] - F, m["caixa"][1] - F, m["caixa"][2] + 2 * F, m["caixa"][3] + 2 * F],
                       cor=m.get("cor", cor)) for m in painel.get("marcas", [])]
        pj = dict(ini=round(a0, 3), fim=round(b0, 3), marcas=marcas, alt=round(painel["crop"][3] * 1080 / painel["crop"][2]))
        ev += [("whoosh-curto", a0, -14), ("whoosh-curto", b0, -15)] + [("pop", m["t"], -11) for m in marcas]
    ev += [("swish-agudo", 0.05, -14), ("brilho", D + 0.1, -18), ("pouso", D + 1.9, -11), ("cta-ding-curto", D + 2.17, -16)]  # CTA: brilho no início, pouso quando o logo assenta (golpe 0,1 s depois do início, regras-de-movimento)
    faixas(cfg, p, out)
    dv = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(out, "assets", "rosto.mp4")]).stdout)
    da = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(out, "voz.wav")]).stdout)
    print(f"sincronia: rosto {dv:.3f} s × voz {da:.3f} s → diferença {1000 * (dv - da):+.0f} ms (até ±34 ms = 1 quadro)")
    mixar(cfg, p, ev, out)
    aberto = ID.get("layout") == "aberto"
    if aberto:  # último quadro do rosto vira o fundo desfocado do CTA aberto
        sh(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.1", "-i", os.path.join(out, "assets", "rosto.mp4"), "-frames:v", "1", "-q:v", "3",
            os.path.join(out, "assets", "fim.jpg")])
    T = (open(os.path.join(AQUI, "modelo-aberto.html"), encoding="utf-8").read() if aberto
         else assinatura(open(os.path.join(AQUI, "modelo.html"), encoding="utf-8").read(), ID))
    fundo = ID.get("fundo", "listras-logo")
    T = T.replace("__FUNDO__", FUNDO_LOGO if fundo == "listras-logo" else "" if fundo == "vazio" else
                  '        <div class="abs" style="right:60px;top:118px;font-family:\'__FONTEMARCA__\',serif;font-size:58px;font-weight:600;'
                  f'letter-spacing:-.03em">{marca_html(ID.get("marca_texto", ""), cor)}</div>\n')
    raiz_p = raiz()
    ativos = os.environ.get("ATIVOS_DIR") or os.path.join(raiz_p, "ativos")
    _, mcam = am.carregar(None)
    pastas = [d for d in ((os.path.dirname(mcam) if mcam else None), os.path.join(ativos, "fontes"), os.path.join(out, "assets")) if d]

    def _fonte(nome):
        f = am.achar_fonte(nome, pastas)
        return [nome, os.path.basename(f)] if f else [nome, ""]
    fonte = ID.get("fonte") or _fonte(marca["fontes"].get("texto") or "Inter")
    fmarca = ID.get("fonte_marca") or (_fonte(marca["fontes"].get("titulo") or "Inter") if not ID.get("fonte") else fonte)
    fmt = lambda a: FORMATO.get(a.rsplit(".", 1)[-1].lower(), "woff2") if a else "woff2"
    rep = {"__FONTEMARCAARQ__": fmarca[1], "__FONTEMARCAFMT__": fmt(fmarca[1]), "__FONTEMARCA__": fmarca[0],
           "__FONTEARQ__": fonte[1], "__FONTEFMT__": fmt(fonte[1]), "__FONTE__": fonte[0],
           "__CTABTN__": esc(ID.get("cta_botao", "Saiba mais")), "__CTAUSER__": esc(ID.get("cta_usuario", marca.get("site", "").replace("https://", "").replace("http://", "").rstrip("/"))),
           "__CTAMARCA__": marca_html(ID.get("marca_texto", ""), cor),
           "__CAPLH__": str(ID.get("legenda_entrelinha", "1.05")),"__D__": f"{D:.3f}", "__TOT__": f"{D + CTA:.3f}", "__CTA__": str(CTA), "__COR__": cor, "__TITULO__": esc(cfg.get("titulo", "")),
           "__CTATXT__": esc(cfg.get("cta", "Veja o conteúdo completo")), "__CAPS__": "\n        ".join(caps),
           "__DADOS__": json.dumps(dict(caps=cap_js, cortes=cortes, cartoes=cart, pills=pills, painel=pj), ensure_ascii=False),
           "__CARTOES__": "".join(f'<div class="carimbo" id="k{i}">{esc(c["texto"])}</div>' for i, c in enumerate(cart)),
           "__PILLS__": "".join(f'<div class="pill" id="p{i}" style="box-shadow:inset 0 0 0 5px {c["cor"]}">{esc(c["texto"])}</div>' for i, c in enumerate(pills)),
           "__MARCAS__": "".join(f'<div class="marca" id="m{i}" style="left:{m["caixa"][0] * 1080 / painel["crop"][2]:.0f}px;top:{m["caixa"][1] * 1080 / painel["crop"][2]:.0f}px;'
                                 f'width:{m["caixa"][2] * 1080 / painel["crop"][2]:.0f}px;height:{m["caixa"][3] * 1080 / painel["crop"][2]:.0f}px;border-color:{m["cor"]}"></div>'
                                 for i, m in enumerate(pj.get("marcas", []))),
           "__PALT__": str(pj.get("alt", 476)),
           "__PAINELVID__": (f'<video id="painel" class="clip" src="assets/painel.mp4" data-start="{pj["ini"]}" data-duration="{pj["fim"] - pj["ini"]:.3f}" '
                             f'data-media-start="{pj["ini"]}" data-track-index="2" muted playsinline></video>') if pj else ""}
    if aberto:
        rep.update(placeholders_aberto(cfg, p, cart, pills, pj, painel, cor))
        dados = json.loads(rep["__DADOS__"])
        dados["aberto"] = rep.pop("_aberto")
        rep["__DADOS__"] = json.dumps(dados, ensure_ascii=False)
    for k, v in rep.items():
        T = T.replace(k, v)
    # sem arquivo da fonte, o @font-face sairia apontando para o nada: tira a linha e fica a fonte instalada (ou a genérica)
    T = re.sub(r'^[ \t]*@font-face \{ font-family: "[^"]*"; src: url\("assets/"\)[^\n]*\n', "", T, flags=re.M)
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(T)
    for src, dst in ([(s_, d_) for d_, s_ in ID["assets"].items()] if "assets" in ID else []):
        shutil.copy(src, os.path.join(out, "assets", dst))
    am.aplicar(out, None)   # marca.json → bloco de variáveis, logo e fonte em assets/
    for f in ("hyperframes.json", "package.json"):
        shutil.copy(os.path.join(os.path.dirname(AQUI), "apresentador-mista", f), os.path.join(out, f))
    plano = dict(p, eventos_sfx=ev)
    if aberto:
        plano["aberto"] = dados["aberto"]   # instantes do texto atrás do sujeito: o recorte do sujeito usa esta janela
    json.dump(plano, open(os.path.join(out, "plano.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"short: {D:.1f} s + CTA {CTA} s · {len(p['trechos']) - 1} cortes · {len(blocos)} blocos de legenda · {len(ev)} efeitos → {out}")


if __name__ == "__main__":
    main()
