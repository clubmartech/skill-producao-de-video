#!/usr/bin/env python3
"""Autoverificação de um vídeo renderizado: o passo "conferir e corrigir" do fluxo, repetível.

  python3 verificar_video.py video.mp4 --formato 1080x1920 --duracao 30 [--em 3.95,20.4] [--fim-parado 3]
                             [--quadros pasta] [--folha folha.jpg] [--sem-audio] [--alvo -14] [--html index.html]

Confere (BLOQUEIA = exit 1):
  BLOQUEIA  resolução ou duração diferente do pedido · sem trilha de áudio quando devia ter
  AVISA     abertura vazia (preto nos primeiros quadros) · quadro preto no meio · trecho congelado fora do
            cartão final · segundo com bitrate 3× a mediana (grão/ruído sem correlação entre quadros) ·
            silêncio no meio do áudio · loudness/pico/pouso dos golpes (usa acervo-de-midia/scripts/checar_audio.py) ·
            SINCRONIA: corte de imagem a mais de ±100 ms do ataque de som mais próximo, salto de volume > +6 dB (susto;
            isento a ±120 ms de um golpe declarado em --em ou --sfx) ·
            ANTI-SLIDES (com --html): cenas que só entram/saem por opacidade, 3 níveis de texto numa cena, zoom < 1,08,
            uma transição só para todos os cortes (ver references/regras-de-movimento.md) ·
            RITMO: mais de 4 s sem nada novo na tela, trecho parado > 2 s, quadro chapado (uma cor só) no meio ·
            FIM: imagem parada > 1,4 s no final (cartão resolvido = 0,6–1,4 s), último plano > 25 % do vídeo ·
            EFEITOS (com --sfx SFX_MAP.json): a imagem de cada golpe tem de ler junto do som (±45 ms; avisa > 80 ms)
            e todo golpe precisa de movimento na tela (ver references/critica-com-nota.md)
Com --folha gera também a FOLHA DO CELULAR (1 quadro/s a 360 px de largura; no 9:16 com as zonas da interface do
Instagram/TikTok em vermelho: 14 % do topo, 20 % da base, 12 % da direita): o que precisa ser lido tem de ler ali.
Gera uma FOLHA de contato (grade de quadros nos tempos pedidos e em intervalos) para você OLHAR cada quadro:
medida não substitui o olho. Depois de corrigir, rode de novo.
Precisa de ffmpeg e ffprobe (brew install ffmpeg).
"""
import argparse
import json
import os
import re
import subprocess
import sys

os.environ["PATH"] = "/opt/homebrew/bin:/usr/local/bin:" + os.environ.get("PATH", "")
AQUI = os.path.dirname(os.path.abspath(__file__))
CHECAR = os.path.join(AQUI, "..", "..", "acervo-de-midia", "scripts", "checar_audio.py")


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout, r.stderr


def sonda(arq):
    out, _ = sh(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate,duration:format=duration",
                 "-of", "json", arq])
    d = json.loads(out or "{}")
    v = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in d.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float(d.get("format", {}).get("duration", 0) or 0)
    return v, a, dur


def intervalos(texto, ini, fim):
    a = [float(x) for x in re.findall(ini, texto)]
    b = [float(x) for x in re.findall(fim, texto)]
    return list(zip(a, b[: len(a)]))


def area_viva(arq, ini, fim, W=96, H=54, T=12):
    """Maior movimento LOCAL no intervalo: o quadro em cinza a 96×54 é dividido em blocos de 12 px e cada bloco recebe a
    mediana da diferença média entre quadros seguidos (15 qps); devolve o maior bloco. O freezedetect mede o quadro inteiro:
    numa aula, o slide parado ocupa > 90% da tela e a webcam falando (~7%) não passa do limite, o que gerava "CONGELADA"
    falso (caso medido: 37 avisos com a webcam se mexendo). Calibrado: quadro realmente parado 0,000 · slide sem
    webcam 0,014 · webcam com pouca fala 0,83–1,76."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{ini:.3f}", "-t", f"{max(0.2, fim - ini):.3f}", "-i", arq, "-an", "-vf",
                          f"fps=15,scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    L = W * H
    q = [raw[i * L:(i + 1) * L] for i in range(len(raw) // L)]
    if len(q) < 3:
        return 0.0
    melhor = 0.0
    for ty in range(0, H, T):
        for tx in range(0, W, T):
            ds = []
            for a, b in zip(q, q[1:]):
                s = n = 0
                for y in range(ty, min(H, ty + T)):
                    o = y * W
                    for x in range(tx, min(W, tx + T)):
                        s += abs(a[o + x] - b[o + x])
                        n += 1
                ds.append(s / n)
            ds.sort()
            melhor = max(melhor, ds[len(ds) // 2])
    return melhor


VIVA_MIN = 0.15   # bloco com movimento acima disto = a imagem não está congelada (rosto, mão, vídeo num canto)


def cortes_de_imagem(arq, limiar=0.22):
    _, err = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", arq, "-vf", f"select='gt(scene,{limiar})',showinfo", "-an", "-f", "null", "-"])
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", err)]


def _envelope(arq, filtro=None):
    import array, math
    cmd = ["ffmpeg", "-v", "error", "-i", arq, "-vn"] + (["-af", filtro] if filtro else []) + ["-ac", "1", "-ar", "8000", "-f", "s16le", "-"]
    a = array.array("h", subprocess.run(cmd, capture_output=True).stdout); w = 80
    return [math.sqrt(sum(x * x for x in a[i:i + w]) / w) + 1e-6 for i in range(0, len(a) - w, w)]


def ataques_de_som(arq):
    """Ataques (janelas de 10 ms): energia sobe ≥ 1,8× sobre os 60 ms anteriores, no som inteiro OU nos agudos
    (> 1,5 kHz, onde ficam palma, chimbal e consoante). Duas faixas porque grave sustentado esconde a batida."""
    cheio = _envelope(arq); agudo = _envelope(arq, "highpass=f=1500")
    at = []
    for env, piso in ((cheio, 0.02), (agudo, 0.02)):
        teto = max(env) * piso
        for i in range(6, len(env)):
            base = sum(env[i - 6:i]) / 6
            if env[i] > 1.8 * base and env[i] > teto:
                at.append(i * 0.01)
    at.sort(); limpo = []
    for t in at:
        if not limpo or t - limpo[-1] > 0.06:
            limpo.append(t)
    return limpo, cheio


def checar_sincronia(arq, dur, fim_parado, avisos, golpes=()):
    """golpes = instantes declarados em --em e --sfx: o salto de volume neles é o golpe pousando, não susto."""
    cortes = [c for c in cortes_de_imagem(arq) if 0.3 < c < dur - 0.3]
    ats, rms = ataques_de_som(arq)
    soltos = []
    for c in cortes:
        perto = min((abs(c - t) for t in ats), default=9)
        if perto > 0.10:
            soltos.append(f"{c:.2f}s ({perto * 1000:.0f} ms)" if perto < 9 else f"{c:.2f}s (sem ataque)")
    print(f"\nSincronia: {len(cortes)} cortes de imagem · {len(ats)} ataques de som · {len(cortes) - len(soltos)} cortes a ≤ 100 ms de um ataque")
    if len(cortes) >= 4 and len(soltos) > len(cortes) / 2:
        avisos.append("SINCRONIA: mais da metade dos cortes de imagem não cai a ±100 ms de um ataque de som: " + ", ".join(soltos[:8]))
    import math
    db = [20 * math.log10(x) for x in rms]
    piso = max(db) - 35  # abaixo do piso é silêncio/respiro
    sustos, isentos = [], []
    for c in cortes:  # o susto que importa é no corte: o som não pode pular quando a imagem troca
        i = int(c / 0.01)
        antes = [x for x in db[max(0, i - 100):i] if x > piso]
        depois = db[i:i + 50]
        if len(antes) >= 30 and depois and (sum(depois) / len(depois)) - (sum(antes) / len(antes)) > 6 and c < dur - fim_parado:
            if any(abs(c - g) <= 0.12 for g in golpes):
                isentos.append(c)
            else:
                sustos.append(c)
    if isentos:
        print("Susto isento (golpe declarado em --em/--sfx, a ±120 ms): " + ", ".join(f"{t:.2f}s" for t in isentos[:8]))
    if sustos:
        avisos.append("SUSTO: o som sobe > +6 dB no corte de imagem em " + ", ".join(f"{t:.2f}s" for t in sustos[:8]) + " (aceitável só no golpe-assinatura; o resto, suavize)")


def medir_quadros(arq):
    """Por quadro, numa cópia de 160 px em cinza: (tempo, diferença média para o quadro anterior, faixa de luz YMAX-YMIN).
    A diferença é a "energia de movimento" (0–255); faixa < 4 = quadro chapado."""
    _, err = sh(["ffmpeg", "-hide_banner", "-v", "error", "-i", arq, "-an", "-vf",
                 "scale=160:-2,format=gray,signalstats,metadata=print:file=/dev/stderr", "-f", "null", "-"])
    q, t, d = [], None, {}
    for lin in err.splitlines():
        m = re.search(r"pts_time:([\d.]+)", lin)
        if m:
            if t is not None:
                q.append((t, d.get("YDIF", 0.0), d.get("YMAX", 0.0) - d.get("YMIN", 0.0)))
            t, d = float(m.group(1)), {}
            continue
        m = re.search(r"signalstats\.(YDIF|YMAX|YMIN)=([\d.]+)", lin)
        if m:
            d[m.group(1)] = float(m.group(2))
    if t is not None:
        q.append((t, d.get("YDIF", 0.0), d.get("YMAX", 0.0) - d.get("YMIN", 0.0)))
    return q


def checar_ritmo(q, dur, fim_parado, avisos):
    """Algo novo a cada 2–4 s; nada parado > 2 s fora do cartão final; nenhum quadro chapado no meio."""
    if len(q) < 30:
        return
    e = [x[1] for x in q]
    med = sorted(e)[len(e) // 2]
    lim = max(1.0, 2.5 * med)
    corpo = dur - fim_parado
    ev = [q[i][0] for i in range(1, len(q) - 1) if e[i] > lim and e[i] >= e[i - 1] and e[i] >= e[i + 1] and q[i][0] < corpo]
    marcos = [0.0] + ev + [corpo]
    gap, ini = max((b - a, a) for a, b in zip(marcos, marcos[1:]))
    run = best = 0; fim_best = 0.0
    for t, x, _ in q:
        if t >= corpo:
            break
        run = run + 1 if x < 0.35 else 0
        if run > best:
            best, fim_best = run, t
    fps = len(q) / max(dur, 0.01)
    parado = best / fps
    chap, cur = [], None
    for t, _, faixa in q:
        if 0.3 < t < dur - 0.3 and faixa < 4:
            cur = [cur[0], t] if cur and t - cur[1] < 0.05 else [t, t]
            if not chap or chap[-1][0] != cur[0]:
                chap.append(cur)
            else:
                chap[-1] = cur
    chap = [c for c in chap if (c[1] - c[0]) * fps >= 1]
    print(f"\nRitmo: {len(ev)} eventos visuais · maior intervalo sem nada novo {gap:.1f} s (a partir de {ini:.1f} s) · "
          f"maior trecho parado {parado:.1f} s · {len(chap)} trecho(s) chapado(s)")
    if gap > 4:
        avisos.append(f"RITMO: {gap:.1f} s sem nada novo na tela a partir de {ini:.1f} s (regra: algo novo a cada 2–4 s)")
    if parado > 2:
        avisos.append(f"RITMO: imagem parada por {parado:.1f} s até {fim_best:.1f} s fora do cartão final — dê respiração (empurrão 1,03–1,08 ou deriva)")
    for a, b in chap[:4]:
        avisos.append(f"QUADRO CHAPADO (uma cor só) de {a:.2f} a {b:.2f} s — troca de cena sem cobertura?")


def checar_fim(q, cortes, dur, avisos, hold_max=1.4, final_max=0.25):
    """Fim do filme: quanto tempo a imagem fica parada no fim (cartão final) e quanto do vídeo é o último plano.
    Cartão final resolvido = 0,6–1,4 s parado; menos de 0,6 s termina em movimento (ok se for intencional); mais de 1,4 s
    é rodapé de site. O último plano (último corte até o fim) acima de 25 % do vídeo costuma ser CTA esticado."""
    if len(q) < 30 or dur <= 0:
        return
    fps = len(q) / dur
    n = 0
    for _, x, _ in reversed(q):
        if x >= 0.35:
            break
        n += 1
    hold = n / fps
    ultimo = max([c for c in cortes if c < dur - 0.2], default=None)
    plano = (dur - ultimo) if ultimo is not None else None
    txt = f"\nFim: parado nos últimos {hold:.2f} s"
    if plano is not None:
        txt += f" · último plano {plano:.1f} s ({100 * plano / dur:.0f} % do vídeo, a partir de {ultimo:.1f} s)"
    print(txt)
    if hold > hold_max:
        avisos.append(f"FIM: imagem parada {hold:.1f} s no final (cartão final resolvido = 0,6–1,4 s): encurte ou dê uma coisa viva")
    if plano is not None and plano / dur > final_max:
        avisos.append(f"FIM: o último plano ocupa {100 * plano / dur:.0f} % do vídeo ({plano:.1f} s, teto 25 %): CTA ou cartão esticado?")


CONSTROI = ("whoosh", "riser", "varredura", "swish", "entrada-whoosh", "boom", "pad", "drone",
            "longo-", "tech-laser", "tech-holograma", "tech-neon", "tech-interruptor", "tech-decodificacao", "digitacao", "espaco-")  # sobem até o instante: julgue no ouvido


def medir_blocos(arq, fps):
    """Diferença entre quadros vizinhos numa grade de 8×6 blocos (média por bloco, 0–255). Golpe pequeno (uma pill)
    some na média do quadro inteiro quando o rosto se mexe; no bloco dele, não."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-an", "-vf",
                          "scale=320:-2,format=gray,tblend=all_mode=difference,scale=8:6:flags=area",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    n = 48
    return [((k + 1) / fps, raw[k * n:(k + 1) * n]) for k in range(len(raw) // n)]


def medir_efeitos(blocos, ev):
    """ev = [(nome, instante_do_pico_do_som, motivo)]. Para cada golpe mede quando a imagem fica legível no bloco onde ele
    acontece: o bloco que mais sobe em [t-0,15; t+0,3]; a partir do vale antes do pico, o 1º quadro que passa de 50 % da subida.
    Devolve [dict(nome, t, ms, motivo)] com ms > 0 = imagem atrasada; ms=None quando não há movimento no bloco (golpe sem imagem).
    Sons que sobem até o instante (whoosh, riser, varredura...) não entram: julgue no ouvido."""
    res = []
    for f, t, why in ev:
        if any(f.startswith(c) for c in CONSTROI):
            continue
        jan = [(tq, b) for tq, b in blocos if t - 0.15 <= tq <= t + 0.3]
        if len(jan) < 4:
            continue
        melhor = None
        for k in range(48):
            serie = [(tq, b[k]) for tq, b in jan]
            alvo = [(tq, x) for tq, x in serie if tq >= t - 0.1]
            tp, pico = max(alvo, key=lambda y: y[1])
            antes = [(tq, x) for tq, x in serie if tq <= tp]
            base = min(x for _, x in antes)
            if melhor is None or pico - base > melhor[0]:
                tb = max(tq for tq, x in antes if x == base)
                on = next(tq for tq, x in serie if tq >= tb and x - base >= 0.5 * (pico - base))
                melhor = (pico - base, on)
        res.append(dict(nome=f, t=t, ms=None if melhor[0] < 4 else round((melhor[1] - t) * 1000), motivo=why))
    return res


def ler_eventos(mapa_arq):
    """SFX_MAP.json (lista de dicts, com 'instante' = pico do som) ou plano.json (eventos_sfx = [[nome, t, ganho]])."""
    d = json.load(open(mapa_arq, encoding="utf-8"))
    ev = d if isinstance(d, list) else d.get("eventos_sfx", [])
    return [(x["arquivo"], x["instante"], x.get("motivo", "")) if isinstance(x, dict) else (x[0], x[1], "") for x in ev]


def checar_efeitos(mapa_arq, blocos, avisos):
    ev = ler_eventos(mapa_arq)
    if not blocos or not ev:
        return
    todos = medir_efeitos(blocos, ev)
    linhas = [(r["ms"], r["t"], r["nome"], r["motivo"]) for r in todos if r["ms"] is not None]
    sem = [f"{r['t']:.2f}s {r['nome']} ({r['motivo']})" if r["motivo"] else f"{r['t']:.2f}s {r['nome']}" for r in todos if r["ms"] is None]
    if not linhas and not sem:
        return
    ok = sum(abs(ms) <= 45 for ms, *_ in linhas)
    media = sum(abs(ms) for ms, *_ in linhas) / max(1, len(linhas))
    print(f"\nEfeitos × imagem: {ok}/{len(linhas)} golpes com a imagem a ±45 ms do som · média {media:.0f} ms · {len(sem)} golpe(s) sem movimento visível")
    longe = sorted([x for x in linhas if abs(x[0]) > 80], key=lambda x: -abs(x[0]))
    if longe:
        avisos.append("EFEITOS: imagem fora do som (> 80 ms; + = imagem atrasada). Rode scripts/sincronizar_efeitos.py: ele mede e grava a correção "
                      "(SFX_AJUSTES.json) e o mixer a aplica, sem re-renderizar a imagem: "
                      + ", ".join(f"{t:.2f}s {f} {ms:+d} ms" for ms, t, f, _ in longe[:8]))
    if sem:
        avisos.append("EFEITOS: som sem nada acontecendo na tela: " + ", ".join(sem[:8]))


def folha_celular(arq, w, h, dur, saida):
    cols = 8 if h > w else 5
    n = max(1, int(dur))
    linhas = -(-n // cols)
    zonas = ("drawbox=x=0:y=0:w=iw:h=ih*0.14:color=red:t=3,drawbox=x=0:y=ih*0.80:w=iw:h=ih*0.20:color=red:t=3,"
             "drawbox=x=iw*0.88:y=ih*0.14:w=iw*0.12:h=ih*0.66:color=red:t=3," if h > w else "")
    sh(["ffmpeg", "-v", "error", "-y", "-i", arq, "-an", "-vf",
        f"fps=1,scale=360:-2,{zonas}tile={cols}x{linhas}:padding=6:color=0x141414", "-frames:v", "1", saida])
    if os.path.exists(saida):
        print(f"Folha do celular: {saida} (1 quadro/s a 360 px{'; zonas da interface contornadas em vermelho' if h > w else ''}) — "
              "o que precisa ser lido tem de ler aqui; no 9:16 nada importante dentro dos contornos vermelhos")


def checar_anti_slides(html, avisos):
    s = open(html, encoding="utf-8").read()
    cenas = re.findall(r'<div class="scene clip" id="([^"]+)"', s)
    tweens = re.findall(r'tl\.(?:to|from|fromTo)\(([^;]*?)\)\s*;', s, re.S)
    ignorar = {"duration", "ease", "immediateRender", "stagger", "yoyo", "repeat", "transformOrigin", "delay", "onUpdate", "IR"}
    so_opac, zoom_fraco = 0, 0
    for t in tweens:
        corpo = t.split(",", 1)[1] if "," in t else ""
        props = set(re.findall(r"([A-Za-z]+)\s*:", corpo)) - ignorar
        if props and props <= {"opacity"}:
            so_opac += 1
        m = re.search(r"scale\s*:\s*(1\.0\d*)", corpo)
        if m and 1.0 < float(m.group(1)) < 1.08 and not re.search(r"\b(x|y|repeat|yoyo)\s*:", corpo) and "breath" not in corpo:
            dur_m = re.search(r"duration\s*:\s*([\d.]+)", corpo)
            if dur_m and float(dur_m.group(1)) < 4:
                zoom_fraco += 1
    print(f"\nAnti-slides ({os.path.basename(html)}): {len(cenas)} cenas · {len(tweens)} tweens · {so_opac} só de opacidade · {zoom_fraco} zoom < 1,08")
    if len(cenas) >= 3 and tweens and so_opac / len(tweens) > 0.6:
        avisos.append(f"ANTI-SLIDES: {so_opac} de {len(tweens)} animações mexem só na opacidade — as cenas estão aparecendo e sumindo como slides; dê movimento (posição, escala, máscara, câmera)")
    if zoom_fraco >= 2:
        avisos.append(f"ANTI-SLIDES: {zoom_fraco} zooms abaixo de 1,08 em menos de 4 s — não se percebem; troque de plano (geral → médio → close) ou use ≥ 1,08")
    mecanismos = sum(bool(re.search(x, s)) for x in [r"clipPath", r"#wipe|barra", r"flash\(", r"filter:\s*\"blur", r"\bx:\s*-?\d{3,}"])
    if len(cenas) >= 4 and mecanismos <= 1:
        avisos.append("ANTI-SLIDES: uma transição só para todos os cortes — varie entre corte seco, máscara/wipe, clarão com desfoque e empurrão de câmera")
    for cid in cenas:
        ini = s.find(f'id="{cid}"'); fim = s.find('<div class="scene clip"', ini + 10)
        bloco = s[ini:fim if fim > 0 else len(s)]
        textos = [re.sub(r"<[^>]+>", " ", x) for x in re.findall(r">([^<>]{3,})<", bloco)]
        corpo = [t for t in textos if len(t.split()) >= 12]
        if 'class="lab' in bloco and 'class="big' in bloco and corpo:
            avisos.append(f"ANTI-SLIDES: cena #{cid} tem rótulo + título + texto corrido (3 níveis) — corte um nível")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--formato", help="LxA esperado, ex.: 1080x1920")
    ap.add_argument("--duracao", type=float)
    ap.add_argument("--em", help="tempos dos golpes para checar_audio e para a folha")
    ap.add_argument("--fim-parado", type=float, default=3.0, help="s finais em que quadro parado é aceitável (cartão final)")
    ap.add_argument("--folha", help="caminho do JPG da folha de contato")
    ap.add_argument("--quadros", help="pasta onde salvar os quadros individuais")
    ap.add_argument("--sem-audio", action="store_true")
    ap.add_argument("--alvo", type=float, default=-14.0)
    ap.add_argument("--html", help="index.html da composição, para o teste anti-slides")
    ap.add_argument("--sfx", help="SFX_MAP.json da mix (instante de cada efeito) para medir imagem × som por golpe")
    a = ap.parse_args()
    if not os.path.exists(a.arquivo):
        sys.exit("arquivo nao existe: " + a.arquivo)
    bloqueios, avisos = [], []
    v, au, dur = sonda(a.arquivo)
    if not v:
        sys.exit("sem trilha de vídeo")
    w, h = int(v["width"]), int(v["height"])
    num, den = v["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    print(f"Arquivo : {a.arquivo}\nVídeo   : {w}x{h} · {fps:g} fps · {dur:.2f} s · áudio {'sim' if au else 'NÃO'}")
    if a.formato and f"{w}x{h}" != a.formato:
        bloqueios.append(f"resolução {w}x{h}, pedido {a.formato}")
    if a.duracao and abs(dur - a.duracao) > 0.15:
        bloqueios.append(f"duração {dur:.2f} s, pedido {a.duracao:g} s (±0,15): confira data-duration e o total de quadros")
    if not a.sem_audio and not au:
        bloqueios.append("sem trilha de áudio (data-start/id do <audio> ausente? vídeo mudo na renderização)")

    _, err = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", a.arquivo, "-vf", "blackdetect=d=0.1:pix_th=0.06", "-an", "-f", "null", "-"])
    for ini, fim in intervalos(err, r"black_start:([\d.]+)", r"black_end:([\d.]+)"):
        if ini > 0.05 and fim < dur - 0.05:
            avisos.append(f"quadro PRETO de {ini:.2f} a {fim:.2f} s (buraco entre cenas? faltou cobrir a troca)")
        elif ini <= 0.05 and fim > 0.15:
            avisos.append(f"ABRE VAZIO: preto de 0 a {fim:.2f} s — o primeiro quadro precisa de âncora (objeto já em voo, texto, rosto)")
    out, _ = sh(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "packet=pts_time,size", "-of", "csv=p=0", a.arquivo])
    por_s = {}
    for lin in out.splitlines():
        try:
            t, b = lin.split(",")[:2]
            por_s[int(float(t))] = por_s.get(int(float(t)), 0) + int(b)
        except ValueError:
            pass
    if len(por_s) >= 4:
        med = sorted(por_s.values())[len(por_s) // 2]
        picos = [k for k, b in sorted(por_s.items()) if med and b > 3 * med and b * 8 > 8e6]
        if picos:
            avisos.append(f"BITRATE explode nos segundos {', '.join(map(str, picos))} (>3× a mediana de {med * 8 / 1e6:.1f} Mbps): "
                          "grão/ruído trocando por quadro? borre o grão e segure cada campo por 2 quadros")
    _, err = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", a.arquivo, "-vf", "freezedetect=n=-55dB:d=1.2", "-an", "-f", "null", "-"])
    so_local = []
    for ini, fim in intervalos(err, r"freeze_start:\s*([\d.]+)", r"freeze_end:\s*([\d.]+)"):
        if fim < dur - a.fim_parado:
            if area_viva(a.arquivo, ini, fim) >= VIVA_MIN:   # parte da tela se mexe (webcam falando sobre slide parado)
                so_local.append(ini)
                continue
            avisos.append(f"imagem CONGELADA de {ini:.2f} a {fim:.2f} s (nada se mexe: falta respiração/movimento)")
    if so_local:
        print(f"Parado só em parte da tela: {len(so_local)} trecho(s) com o resto do quadro imóvel e movimento local "
              f"(webcam, mão, vídeo num canto) — não contam como congelamento")
    if au and not a.sem_audio:
        _, err = sh(["ffmpeg", "-hide_banner", "-nostats", "-i", a.arquivo, "-vn", "-af", "silencedetect=noise=-50dB:d=0.6", "-f", "null", "-"])
        for ini, fim in intervalos(err, r"silence_start:\s*([\d.]+)", r"silence_end:\s*([\d.]+)"):
            if ini > 0.3 and fim < dur - 0.3:
                avisos.append(f"SILÊNCIO de {ini:.2f} a {fim:.2f} s no meio do áudio")

    if au and not a.sem_audio and os.path.exists(CHECAR):
        cmd = [sys.executable, CHECAR, a.arquivo, "--alvo", str(a.alvo)] + (["--em", a.em] if a.em else [])
        r = subprocess.run(cmd, capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
        print("\n--- áudio (checar_audio.py) ---\n" + r.stdout.split("Avisos:")[0].strip())
        for linha in r.stdout.split("Avisos:")[-1].splitlines():
            if linha.strip().startswith("!"):
                avisos.append("áudio: " + linha.strip()[2:])

    if au and not a.sem_audio:
        golpes = [float(x) for x in a.em.split(",") if x.strip()] if a.em else []
        if a.sfx and os.path.exists(a.sfx):
            golpes += [t for _, t, _ in ler_eventos(a.sfx)]
        checar_sincronia(a.arquivo, dur, a.fim_parado, avisos, golpes)
    if a.html and os.path.exists(a.html):
        checar_anti_slides(a.html, avisos)
    q = medir_quadros(a.arquivo)
    checar_ritmo(q, dur, a.fim_parado, avisos)
    checar_fim(q, cortes_de_imagem(a.arquivo), dur, avisos)
    if a.sfx and os.path.exists(a.sfx):
        checar_efeitos(a.sfx, medir_blocos(a.arquivo, fps), avisos)

    if a.folha or a.quadros:
        tempos = sorted({round(t, 2) for t in ([float(x) + 0.15 for x in a.em.split(",")] if a.em else []) +
                         [dur * i / 11 for i in range(1, 11)] + [max(0.1, dur - 0.4)]})
        pasta = a.quadros or os.path.join(os.path.dirname(os.path.abspath(a.folha)), "quadros-verificacao")
        os.makedirs(pasta, exist_ok=True)
        arqs = []
        for i, t in enumerate(tempos):
            f = os.path.join(pasta, f"q{i:02d}-{t:05.2f}s.jpg")
            sh(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", a.arquivo, "-frames:v", "1", "-vf", "scale=-2:360", f])
            if os.path.exists(f):
                arqs.append(f)
        if a.folha and arqs:
            cols = 6 if w >= h else 8
            linhas = []
            for k in range(0, len(arqs), cols):
                grupo = arqs[k:k + cols]
                if len(grupo) < cols:  # completa a linha com quadro cinza-escuro (repetir o último parecia "metade do vídeo no cartão final")
                    vazio = os.path.join(pasta, "_vazio.jpg")
                    if not os.path.exists(vazio):
                        sh(["ffmpeg", "-v", "error", "-y", "-i", grupo[-1], "-vf", "drawbox=x=0:y=0:w=iw:h=ih:color=0x141414:t=fill", vazio])
                    grupo = grupo + [vazio] * (cols - len(grupo))
                lin = os.path.join(pasta, f"_linha{k // cols}.jpg")
                sh(["ffmpeg", "-v", "error", "-y"] + sum([["-i", f] for f in grupo], []) + ["-filter_complex", f"hstack=inputs={len(grupo)}", lin])
                linhas.append(lin)
            if len(linhas) == 1:
                os.replace(linhas[0], a.folha)
            else:
                sh(["ffmpeg", "-v", "error", "-y"] + sum([["-i", f] for f in linhas], []) + ["-filter_complex", f"vstack=inputs={len(linhas)}", a.folha])
            for f in linhas:
                if os.path.exists(f):
                    os.remove(f)
            print(f"\nFolha de contato: {a.folha}  ({len(arqs)} quadros: {', '.join(f'{t:g}s' for t in tempos)}) — OLHE cada quadro"
                  if os.path.exists(a.folha) else "\n(folha não gerada)")
        if a.folha:
            folha_celular(a.arquivo, w, h, dur, os.path.splitext(a.folha)[0] + "-celular.jpg")

    print("\nBLOQUEIA:" + ("" if bloqueios else " nada"))
    for b in bloqueios:
        print("  ✗ " + b)
    print("AVISA:" + ("" if avisos else " nada"))
    for w_ in avisos:
        print("  ! " + w_)
    print("\nResultado:", "REPROVADO (corrija e rode de novo)" if bloqueios else ("aprovado com avisos — leia cada um" if avisos else "aprovado nos testes técnicos — falta olhar os quadros e ouvir"))
    sys.exit(1 if bloqueios else 0)


if __name__ == "__main__":
    main()
