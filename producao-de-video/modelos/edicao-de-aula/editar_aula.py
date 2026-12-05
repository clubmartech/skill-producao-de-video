#!/usr/bin/env python3
"""Estilo `edicao-de-aula`: da gravação bruta da aula (slide + webcam no canto) à aula editada, 16:9.
(Serve a curso, treinamento, webinar gravado ou qualquer série de aulas: o "módulo" é só o grupo de aulas.)

  python3 editar_aula.py config.json

config.json (a aula INTEIRA, de qualquer duração; "de"/"ate" só se quiser um trecho):
  {"fonte": "aula.mp4", "palavras": "aula.palavras.json", "saida": "pasta",
   — ou, para aula interrompida e gravada em mais de um arquivo (detectar_partes.py aponta os casos):
   "partes": [{"fonte": "parte1.mp4", "palavras": "parte1.palavras.json"}, {"fonte": "parte2.mp4", "palavras": "parte2.palavras.json"}],
   "modulo": 2, "aula": 5, "titulo": "Leitura de funil, jornada e comportamento do usuário",
   "proxima": "Otimização das operações: da execução à estratégia",
   "apresentador": "Nome Sobrenome", "cargo": "Cargo · Empresa",     ← crachá sob a câmera (padrão: nome da marca no marca.json)
   "nome_modulo": "Fundamentos", "cor": "#2563EB",                    ← opcionais: nome do módulo no cartão e cor do módulo (padrão: cor primária da marca)
   "webcam": [1552, 325, 325, 432],      ← retângulo da câmera na gravação (padrão: WEBCAM_BOX ou este exemplo de OBS 1080p)
   "sons": "aula-v2"}   ← opcional: estilo de som alternativo (mix_v2); sem a chave, o som de sempre (mix)

Identidade: cor, fonte e logo vêm do `marca.json` (MARCA_CONFIG ou $PROJETO_RAIZ/marca.json) via aplicar_marca.py. Cor por módulo e
cor por sigla são opcionais, num `cores-por-modulo.json` (CORES_POR_MODULO ou `$ATIVOS_DIR/cores-por-modulo.json`):
  {"modulos": {"1": ["Nome do módulo 1", "#2563EB"]}, "siglas": {"sql": {"cor": "#F59E0B"}}}

Etapas (cada uma grava um arquivo na pasta de saída, para conferir):
  1. plano.json  — cortes_de_fala.py estilo "aula" (só o necessário): pausas > 0,9 s ficam com 0,3 s de cauda e
                   0,12 s antes da próxima fala; ar morto do começo e do fim sai; retomada (frase recomeçada) e
                   repetição imediata saem; toda borda conferida no áudio. Partes emendadas com dissolução de 0,5 s.
  2. base.mp4 + voz.wav — cada trecho é recodificado a 30 fps com a COR VIVA só na webcam (o slide fica
                   intacto) e emendado com microdissolução de 0,13 s (vídeo e áudio): o pulo do corte some.
  3. assets/mix.wav — voz a −16 LUFS como régua, cama `trilha_sintetizada.py aula` (leve e animada, maior)
                   medida e posta 24 LU abaixo da voz; sobe 10 dB na abertura e no fim.
  4. index.html  — HyperFrames: cartão de abertura na cor do módulo com o holograma do símbolo da marca, zoom out no rosto ao entrar a gravação,
                   nome (apresentador · cargo), legenda em caixa escura, barra de
                   progresso na cor do módulo, cartão "Próxima aula". Depois: lint, check, render, verificar.
Precisa de ffmpeg, Node (npx hyperframes) e do ambiente do Whisper (só para transcrever antes).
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
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(AQUI)), "scripts"))  # producao-de-video/scripts
import cortes_de_fala as cf  # noqa: E402
import aplicar_marca as am  # noqa: E402  (marca.json → variáveis CSS, logo, símbolo e fonte em assets/)

XF = 4 / 30   # microdissolução em cada corte: 4 quadros exatos
XFP = 15 / 30  # emenda entre partes de uma aula interrompida: 0,5 s
INTRO, OUTRO = 3.6, 4.0
CAUDA = 1.0   # respiro depois da última palavra da aula
VIVO = "unsharp=5:5:0.8"  # a cor saiu daqui: tom_de_pele.py leva cada trecho à referência aprovada; a cor fixa errava 6–14 ΔE nas gravações medidas


def raiz():
    """Raiz do projeto do usuário: PROJETO_RAIZ (padrão: diretório atual)."""
    return os.environ.get("PROJETO_RAIZ") or os.getcwd()


def gerador_trilha():
    """trilha_sintetizada.py da skill `acervo-de-midia` (pasta irmã desta skill, ou ACERVO_MIDIA_SCRIPTS)."""
    g = os.path.join(os.environ.get("ACERVO_MIDIA_SCRIPTS", os.path.join(AQUI, "..", "..", "..", "acervo-de-midia", "scripts")), "trilha_sintetizada.py")
    if not os.path.exists(g):
        sys.exit(f"gerador de trilha não encontrado: {g} (instale a skill acervo-de-midia ou aponte ACERVO_MIDIA_SCRIPTS)")
    return g


def sh(cmd, **k):
    r = subprocess.run(cmd, capture_output=True, text=True, **k)
    if r.returncode:
        sys.exit("falhou: " + " ".join(cmd[:6]) + "\n" + r.stderr[-1500:])
    return r


def lufs(f):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "verbose", "-i", f, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])


def base(cfg, p, out):
    x, y, w, h = cfg.get("webcam", [1552, 325, 325, 432])
    seg_dir = os.path.join(out, "_trechos")
    os.makedirs(seg_dir, exist_ok=True)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
    import tom_de_pele as eqt  # cada trecho levado ao tom de pele de referência aprovada, sem piscar entre cortes
    # gravação que troca para a câmera em TELA CHEIA (caso medido: despedida a partir de 782,53 s): ali a cor vai no quadro inteiro;
    # o recorte da webcam em cima do fundo virava um retângulo de outra cor
    cheia = [bool(t.get("tela_cheia")) or t.get("cena") == "camera" for t in p["trechos"]]
    nada = [t.get("cena") == "sem_rosto" for t in p["trechos"]]   # vídeo de terceiros / sem rosto: cor intocada
    EQ = [None] * len(p["trechos"])
    idx = [i for i, c in enumerate(cheia) if not c and not nada[i]]
    for i, f in zip(idx, eqt.filtros_para_trechos([(p["trechos"][i]["fonte"], p["trechos"][i]["origem_ini"], p["trechos"][i]["origem_fim"]) for i in idx], webcam=(x, y, w, h))):
        EQ[i] = f + ("," + cfg["extra_webcam"] if cfg.get("extra_webcam") else "")  # resíduo medido em 21 quadros do base (caso medido: L +2, a −1,7)
    idx = [i for i, c in enumerate(cheia) if c]
    if idx:
        tc = cfg.get("tela_cheia") or dict(rosto=[0.38, 0.18, 0.62, 0.75])
        for i, f in zip(idx, eqt.filtros_para_trechos([(p["trechos"][i]["fonte"], p["trechos"][i]["origem_ini"], p["trechos"][i]["origem_fim"]) for i in idx], webcam=(0, 0, 1920, 1080), rosto=tuple(tc["rosto"]), sat_max=1.0)):  # quadro inteiro: sem saturação extra (parede estourava)
            EQ[i] = f + ("," + tc["extra"] if tc.get("extra") else "")  # resíduo medido no quadro renderizado (a 2ª passada do tom_de_pele limita o ganho a ±8%)
    segs, durs = [], []
    for i, t in enumerate(p["trechos"]):
        vf = f"split=2[a][b];[b]crop={w}:{h}:{x}:{y},{EQ[i]},{VIVO}[c];[a][c]overlay={x}:{y},fps=30,format=yuv420p"
        if cheia[i]:
            vf = f"{EQ[i]},fps=30,format=yuv420p"  # câmera nativa 1080p: sem nitidez (o unsharp no quadro inteiro triplicava o bitrate — grão)
        if nada[i]:
            vf = "fps=30,format=yuv420p"
        if t.get("pb"):  # erro de gravação mantido : o quadro inteiro em preto e branco, como blooper
            vf = vf.replace(",fps=30,format=yuv420p", ",hue=s=0,fps=30,format=yuv420p")
        d = t["origem_fim"] - t["origem_ini"] + t.get("xf_depois", 0) + t.get("cauda", 0)
        f = os.path.join(seg_dir, f"t{i:03d}-{t.get('cena', 'layout')}{'-pb' if t.get('pb') else ''}-{t['origem_ini']:.2f}.mkv")
        nq = round(d * 30)  # quadros exatos: vídeo e áudio do trecho com a mesma duração (sincronia)
        # trecho em cache só vale inteiro: um lote interrompido no meio do corte deixava o arquivo truncado, que era reaproveitado
        # e encurtava a base inteira (caso medido: t004 com 149,4 de 150,5 s → base de 501 s para 3.280 s de voz)
        if os.path.exists(f):
            dc = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()
            if not dc or float(dc) < nq / 30 - 0.05:
                print(f"   trecho em cache incompleto ({dc or '?'} de {nq / 30:.2f} s), refeito: {os.path.basename(f)}")
                os.replace(f, f + ".incompleto")
        if not os.path.exists(f):
            tmp = f[:-4] + ".parcial.mkv"   # grava ao lado e só renomeia no fim: interrupção nunca deixa trecho com o nome final
            # tpad: a emenda entre partes pode passar do fim do arquivo (a parte 1 acaba na última palavra); sem ele o trecho
            # fica curto, o xfade espera um quadro que não vem e o vídeo inteiro para ali (aconteceu: uma aula parou em 468 s)
            sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{t['origem_ini']:.4f}", "-i", t["fonte"], "-filter_complex", vf + f",tpad=stop_mode=clone:stop_duration=2,trim=end_frame={nq}",
                "-af", f"atrim=0:{nq / 30:.6f},apad=whole_dur={nq / 30:.6f}", "-t", f"{nq / 30:.6f}",  # -t, não -frames:v: este encerra o arquivo e corta o áudio do trecho que passa do fim
                "-c:v", "libx264", "-crf", "15", "-preset", "veryfast", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", tmp])
            os.replace(tmp, f)
        segs.append(f)
        durs.append(d)
    ins = sum([["-i", f] for f in segs], [])
    fv, fa, off = [], [], 0.0
    lv, la = "[0:v]", "[0:a]"
    for k in range(1, len(segs)):
        xf = p["trechos"][k - 1]["xf_depois"]
        off += durs[k - 1] - xf
        fv.append(f"{lv}[{k}:v]xfade=transition=fade:duration={xf:.6f}:offset={off:.4f}[v{k}]")
        fa.append(f"{la}[{k}:a]acrossfade=d={xf:.6f}:c1=tri:c2=tri[a{k}]")
        lv, la = f"[v{k}]", f"[a{k}]"
    n = len(segs) - 1
    voz = "highpass=f=80,afftdn=nf=-28,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2"
    graph = ";".join(fv + fa + [f"{la}{voz}[aout]"]) if n else f"[0:v]null[v{n}];[0:a]{voz}[aout]"
    sh(["ffmpeg", "-v", "error", "-y"] + ins + ["-filter_complex", graph,
        "-map", f"[v{n}]" if n else "[v0]", "-an", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", os.path.join(out, "assets", "base.mp4"),
        "-map", "[aout]", "-vn", "-ar", "48000", os.path.join(out, "voz.wav")])

def mix(cfg, D, out, extras=()):
    """extras: instantes (s, na linha do tempo final) das trocas de cena — whoosh suave, −24 dB."""
    trilha = os.path.join(out, "cama.wav")
    tot = INTRO + D + OUTRO
    sh([sys.executable, gerador_trilha(), "aula", "--duracao", f"{tot:.1f}", "--saida", trilha])
    Im, _ = lufs(trilha)
    gm = (-16.0 - 24.0) - Im  # cama 24 LU abaixo da voz durante a aula (mais baixa e menos sombria)
    Iv, _ = lufs(os.path.join(out, "voz.wav"))
    gv = -16.0 - Iv
    # som padrão por uso, tipo "aula": fonte <pasta de áudio>/SFX Padrão/sons-por-uso.json (sons_padrao.py)
    import sons_padrao
    P = sons_padrao.Padrao("aula")
    aj = os.path.join(out, "SFX_AJUSTES.json")      # correção medida no render (sincronizar_efeitos.py); chave "nome@instante"
    ev = P.aplicar_ajustes([("whoosh-curto", INTRO), ("pouso-leve", INTRO + 1.0), ("whoosh-curto", INTRO + D), ("holograma", INTRO - 3.45)], aj)   # "holograma" = uso, não nome de arquivo
    sw1, sp1, sh1 = P.resolver(ev[0][0]), P.resolver(ev[1][0]), P.resolver(ev[3][0])
    sw2 = sw1                                  # as duas passagens de cena usam o mesmo som (um só arquivo no filtro)
    env = f"if(lt(t,{INTRO}),3.2,if(lt(t,{INTRO + D}),1.0,3.2))"  # +10 dB na abertura e no fim
    ms = lambda t: int(t * 1000)
    fc = [f"[0:a]adelay={ms(INTRO)}|{ms(INTRO)},volume={gv:.2f}dB,apad,atrim=0:{tot:.3f},asplit=2[voz][k]",
          f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{tot:.3f},afade=t=in:d=0.8,afade=t=out:st={tot - 2.5:.2f}:d=2.5,"
          f"volume='{env}':eval=frame,volume={gm:.2f}dB[m]",
          "[m][k]sidechaincompress=threshold=0.05:ratio=2:attack=20:release=500[md]",
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,asplit={2 + len(extras)}[s1][s2]" + "".join(f"[x{i}]" for i in range(len(extras))),
          f"[s1]volume=-16dB,adelay={ms(max(0, ev[0][1] - sw1['pico']))}|{ms(max(0, ev[0][1] - sw1['pico']))}[w1]",
          f"[s2]volume=-16dB,adelay={ms(max(0, ev[2][1] - sw2['pico']))}|{ms(max(0, ev[2][1] - sw2['pico']))}[w2]",
          f"[3:a]aresample=48000,aformat=channel_layouts=stereo,volume=-18dB,adelay={ms(max(0, ev[1][1] - sp1['pico']))}|{ms(max(0, ev[1][1] - sp1['pico']))}[p1]",
          f"[4:a]aresample=48000,aformat=channel_layouts=stereo,volume=-24dB,adelay={ms(max(0, ev[3][1] - sh1['pico']))}|{ms(max(0, ev[3][1] - sh1['pico']))}[h1]",  # holograma do símbolo da marca projetando (0,15 s)
          ] + [f"[x{i}]volume=-24dB,adelay={ms(max(0, t - sw1['pico']))}|{ms(max(0, t - sw1['pico']))}[y{i}]" for i, t in enumerate(extras)] + [
          "[voz][md][w1][p1][w2][h1]" + "".join(f"[y{i}]" for i in range(len(extras))) + f"amix=inputs={6 + len(extras)}:normalize=0[raw]"]
    sh(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "voz.wav"), "-i", trilha, "-i", sw1["caminho"], "-i", sp1["caminho"], "-i", sh1["caminho"],
        "-filter_complex", ";".join(fc), "-map", "[raw]", "-ar", "48000", os.path.join(out, "raw.wav")])
    I, _ = lufs(os.path.join(out, "raw.wav"))
    g = -14.0 - I
    for _ in range(6):  # o limitador come ganho em aula com muito pico: 3 passadas pararam em -14,5 (caso medido)
        sh(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "raw.wav"), "-af", f"volume={g:.2f}dB,alimiter=limit=0.7:attack=3:release=60:level=0",
            "-ar", "48000", os.path.join(out, "assets", "mix.wav")])
        I, tp = lufs(os.path.join(out, "assets", "mix.wav"))
        if abs(I + 14) < 0.3:
            break
        g += -14.0 - I
    print(f"mix: {I} LUFS, pico real {tp} dBFS")


def mix_v2(cfg, D, out, trocas_t, destaques_t):
    """Estilo de som "aula-v2" (config "sons": "aula-v2"): sons de pacote externo do tipo aula-v2 de sons-por-uso.json (padronizar_sons.py --aula-v2).
    Mesma voz, cama e loudness de mix(); muda o que soa e onde:
      abertura   whoosh de ar na entrada da gravação e na saída (−16 dB)      pill-pousa  nome pousa (−18 dB)
      holograma  símbolo projetando na abertura (−22 dB)                        troca-cena  cada troca de slide, rodízio de 3 (−24 dB)
      destaque   moldura assentando na palavra, rodízio de 2 (−28 dB, NOVO)   cta         "Próxima aula" entra (−21 dB, NOVO)
    O PICO de cada som cai no instante visual; SFX_AJUSTES.json corrige como em mix()."""
    trilha = os.path.join(out, "cama.wav")
    tot = INTRO + D + OUTRO
    sh([sys.executable, gerador_trilha(), "aula", "--duracao", f"{tot:.1f}", "--saida", trilha])
    Im, _ = lufs(trilha)
    gm = (-16.0 - 24.0) - Im
    Iv, _ = lufs(os.path.join(out, "voz.wav"))
    gv = -16.0 - Iv
    import sons_padrao
    P = sons_padrao.Padrao("aula-v2")
    ev = [("holograma", INTRO - 3.45, -22), ("abertura", INTRO, -16), ("pill-pousa", INTRO + 1.0, -18)]
    ev += [("troca-cena", t, -24) for t in trocas_t]
    ev += [("destaque", t, -28) for t in destaques_t]
    # sem som de saída (whoosh + sino no fim foram reprovados; o whoosh ainda cobria a última palavra)
    ev = sorted(P.aplicar_ajustes(ev, os.path.join(out, "SFX_AJUSTES.json")), key=lambda e: e[1])
    sons = [(P.resolver(n), t, g) for n, t, g in ev]
    arqs = sorted({s["caminho"] for s, _, _ in sons})
    idx = {a: 2 + i for i, a in enumerate(arqs)}
    usos_arq = {a: [k for k, (s, _, _) in enumerate(sons) if s["caminho"] == a] for a in arqs}
    ms = lambda t: int(max(0.0, t) * 1000)
    env = f"if(lt(t,{INTRO}),3.2,if(lt(t,{INTRO + D}),1.0,3.2))"
    fc = [f"[0:a]adelay={ms(INTRO)}|{ms(INTRO)},volume={gv:.2f}dB,apad,atrim=0:{tot:.3f},asplit=2[voz][k]",
          f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{tot:.3f},afade=t=in:d=0.8,afade=t=out:st={tot - 2.5:.2f}:d=2.5,"
          f"volume='{env}':eval=frame,volume={gm:.2f}dB[m]",
          "[m][k]sidechaincompress=threshold=0.05:ratio=2:attack=20:release=500[md]"]
    for a in arqs:
        ks = usos_arq[a]
        fc.append(f"[{idx[a]}:a]aresample=48000,aformat=channel_layouts=stereo,asplit={len(ks)}" + "".join(f"[a{k}]" for k in ks))
    for k, (s, t, g) in enumerate(sons):
        d0 = ms(t - s["pico"])
        fc.append(f"[a{k}]volume={g}dB,adelay={d0}|{d0}[e{k}]")
    fc.append("[voz][md]" + "".join(f"[e{k}]" for k in range(len(sons))) + f"amix=inputs={2 + len(sons)}:normalize=0,atrim=0:{tot:.3f}[raw]")
    script = os.path.join(out, "mix_v2.filtro")
    open(script, "w").write(";\n".join(fc))
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "voz.wav"), "-i", trilha]
    for a in arqs:
        cmd += ["-i", a]
    # filtro em arquivo (centenas de eventos): "-/filter_complex" é a sintaxe do ffmpeg 7+
    sh(cmd + ["-/filter_complex", script, "-map", "[raw]", "-ar", "48000", os.path.join(out, "raw.wav")])
    I, _ = lufs(os.path.join(out, "raw.wav"))
    g = -14.0 - I
    for _ in range(6):  # o limitador come ganho em aula com muito pico: 3 passadas pararam em -14,5 (caso medido)
        sh(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(out, "raw.wav"), "-af", f"volume={g:.2f}dB,alimiter=limit=0.7:attack=3:release=60:level=0",
            "-ar", "48000", os.path.join(out, "assets", "mix.wav")])
        I, tp = lufs(os.path.join(out, "assets", "mix.wav"))
        if abs(I + 14) < 0.3:
            break
        g += -14.0 - I
    cont = {}
    for s, _, _ in sons:
        cont[s["uso"]] = cont.get(s["uso"], 0) + 1
    json.dump([{"uso": s["uso"], "som": s["nome"], "t": round(t, 3), "db": g_} for s, t, g_ in sons],
              open(os.path.join(out, "sons_v2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"mix (sons aula-v2): {I} LUFS, pico real {tp} dBFS · eventos: " + ", ".join(f"{u} {n}" for u, n in sorted(cont.items())))


def ydif(video, crop, de=0.0, dur=None):
    """diferença média de um quadro para o anterior (0–255), por quadro, numa cópia de 160 px em cinza da região `crop`."""
    cmd = ["ffmpeg", "-hide_banner", "-v", "error", "-ss", f"{de:.3f}"] + (["-t", f"{dur:.3f}"] if dur else []) + ["-i", video, "-an", "-vf",
           f"crop={crop},scale=160:-2,format=gray,signalstats,metadata=print:key=lavfi.signalstats.YDIF:file=-", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True).stdout
    v, t = [], None
    for lin in r.splitlines():
        m = re.search(r"pts_time:([\d.]+)", lin)
        if m:
            t = de + float(m.group(1)); continue
        m = re.search(r"YDIF=([\d.]+)", lin)
        if m and t is not None:
            v.append((t, float(m.group(1))))
    return v


def quadro(video, t, arq, crop=None):
    sh(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.3f}", "-i", video, "-frames:v", "1"] + (["-vf", f"crop={crop}"] if crop else []) + [arq])


def cenas(cfg, p, out):
    """O que dá ritmo à aula (a crítica deu 6 em Leitura, Movimento e Ritmo):
    • TROCAS de slide medidas no vídeo (salto grande na área do slide): quadro do slide antigo e do novo JÁ COMPLETO
      (0,3 s depois: um elemento animado do slide chegava um quadro atrasado) → máscara + empurrão + assentamento no modelo.
    • DESTAQUES do config: {"palavra", "depois" (s da aula editada), "rect": [x,y,w,h] no quadro 1920×1080, "dur"} — a moldura
      entra NA palavra dita (nunca antes) e o palco empurra 1,0→1,03; a cada 20–30 s, para nenhum trecho ficar parado.
    • TELA CHEIA: o cartão da webcam cresce até a tela inteira depois da transição do OBS.
    • último quadro da aula, para o cartão de fim sair dele em vez de cortar para o preto."""
    base_mp4 = os.path.join(out, "assets", "base.mp4")
    D = p["duracao"]
    ax, ay, aw, ah = cfg.get("area_slide", [124, 120, 1420, 840])
    crop = f"{aw}:{ah}:{ax}:{ay}"
    tc0 = next((t["saida_ini"] for t in p["trechos"] if t.get("tela_cheia")), None)
    # salto entre quadros a 0,4 s de distância (5 qps, 64×38 em cinza): quadro a quadro, o h264 dá "pulsos" de 5–7 em todo GOP
    # e a detecção pegava 388 falsas trocas; a 0,4 s só a troca de slide passa de 8 (caso medido: 10,8 a 197)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", base_mp4, "-an", "-vf", f"crop={crop},fps=5,scale=64:38,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    L = 64 * 38
    fr = [raw[i * L:(i + 1) * L] for i in range(len(raw) // L)]
    fora = [(t_["saida_ini"] - 0.6, t_["saida_ini"] + t_["origem_fim"] - t_["origem_ini"] + t_.get("cauda", 0) + 0.6) for t_ in p["trechos"] if t_.get("cena", "layout") != "layout"]
    trocas = []
    for i in range(2, len(fr)):
        if any(a_ <= i / 5 <= z_ for a_, z_ in fora):   # câmera cheia ou vídeo de terceiros: não há slide para empurrar
            continue
        t = i / 5
        if sum(abs(a - b) for a, b in zip(fr[i - 2], fr[i])) / L > 8 and 0.5 < t < D - 1.0 and (tc0 is None or t < tc0 - 0.5) \
                and (not trocas or t - trocas[-1] > 1.5):
            v = ydif(base_mp4, crop, t - 0.7, 0.8)   # o quadro exato: o maior salto na janela
            trocas.append(round(max(v, key=lambda x: x[1])[0], 3) if v else round(t - 0.2, 3))
    import glob
    velhos = glob.glob(os.path.join(out, "assets", "troca-*.png"))
    if velhos:  # quadros de uma rodada anterior: vão para _descartados (nada se apaga em definitivo)
        os.makedirs(os.path.join(out, "_descartados"), exist_ok=True)
        for f in velhos:
            shutil.move(f, os.path.join(out, "_descartados", os.path.basename(f)))
    # slide novo JÁ COMPLETO, medido no vídeo (): um elemento animado do slide chegava ~0,45 s depois da troca e o quadro fixo de
    # +0,3 s entrava sem ele. Fim da animação = início da 1ª janela de 0,8 s (24 quadros) sem mudança (< 0,15 a 128×76); slide que
    # nunca para (pills rolando) fica em +0,63 s, o fim do empurrão. O quadro novo segura até lá e só então dá lugar ao vídeo.
    assenta = []
    for T in trocas:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{T - 0.1:.3f}", "-t", "2.2", "-i", base_mp4, "-an", "-vf",
                              f"crop={crop},fps=30,scale=128:76,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
        L2 = 128 * 76
        q = [raw[i * L2:(i + 1) * L2] for i in range(len(raw) // L2)]
        d = [0.0] + [sum(abs(a - b) for a, b in zip(q[i - 1], q[i])) / L2 for i in range(1, len(q))]
        m = max(range(min(len(d), 10)), key=lambda i: d[i]) if d else 0
        S = T + 0.63
        for j in range(m + 1, len(d) - 24):   # 0,8 s quietos: o foguete chegava 0,45 s depois e uma janela de 0,3 s parava antes dele
            if T - 0.1 + j / 30 > T + 1.6:
                break
            if all(x < 0.15 for x in d[j:j + 24]):
                S = T - 0.1 + j / 30
                break
        assenta.append(round(max(S, T + 0.3), 3))
    bordas = cfg.get("bordas_suaves", [])
    lim = [0.0] + trocas + [D]
    slide_de = lambda t: max(i for i in range(len(lim) - 1) if lim[i] <= t)   # índice do slide (entre duas trocas) no instante t
    def assa(arq, i_slide):   # degradê das pills "assado" no quadro fixo do slide a que a borda pertence (pelo meio do intervalo)
        for b in bordas:
            if slide_de((b["de"] + b["ate"]) / 2) == i_slide:
                x, y, w, h = b["rect"]; Lb = b.get("largura", 200)
                x0, y0 = x - ax, y - ay
                f = (f"if(between(Y,{y0},{y0 + h})*between(X,{x0},{x0 + Lb}),clip(((X-{x0})/{Lb}-0.18)/0.82,0,1),1)*"
                     f"if(between(Y,{y0},{y0 + h})*between(X,{x0 + w - Lb},{x0 + w}),clip((({x0 + w}-X)/{Lb}-0.18)/0.82,0,1),1)")
                sh(["ffmpeg", "-v", "error", "-y", "-i", arq, "-vf", f"format=rgb24,geq=r='r(X,Y)*{f}':g='g(X,Y)*{f}':b='b(X,Y)*{f}'", arq + ".png"])
                shutil.move(arq + ".png", arq)
    for k, T in enumerate(trocas):
        quadro(base_mp4, T - 0.17, os.path.join(out, "assets", f"troca-{k}-a.png"), crop)   # antes da microdissolução do corte
        quadro(base_mp4, assenta[k], os.path.join(out, "assets", f"troca-{k}-b.png"), crop)   # slide novo já completo
        assa(os.path.join(out, "assets", f"troca-{k}-a.png"), k)       # slide que sai (k) 
        assa(os.path.join(out, "assets", f"troca-{k}-b.png"), k + 1)   # slide que entra
    # bordas ao vivo: nunca durante um empurrão (o degradê fixo ficava sobre o slide que entrava: faixas cinza em 17,2 s)
    janelas = [(T - 0.1, max(S, T + 0.6) + 0.04) for T, S in zip(trocas, assenta)]
    bordas_vivas = []
    for kb, b in enumerate(bordas):
        segs = [(b["de"], b["ate"])]
        for a_, z_ in janelas:
            segs = [p_ for s0, s1 in segs for p_ in ([(s0, s1)] if z_ <= s0 or a_ >= s1 else [(s0, a_), (z_, s1)])]
        bordas_vivas += [(round(s0, 3), round(s1, 3), kb) for s0, s1 in segs if s1 - s0 > 0.2]
    tc = None
    if tc0 is not None:
        x, y, w, h = cfg.get("webcam", [1552, 325, 325, 432])
        vv = [t for t, d in ydif(base_mp4, "1920:1080:0:0", tc0 - 0.2, 2.5) if d > 5]
        fim_obs = max([t for t in vv if t < tc0 + 1.5], default=tc0)
        quadro(base_mp4, tc0 - 1 / 30, os.path.join(out, "assets", "tela-cheia-antes.png"))
        k = h / 1080.0
        cx0 = (1920 - w / k) / 2   # a webcam da aula é o centro da câmera, na altura do cartão
        tc = dict(ini=round(INTRO + tc0 - 0.03, 3), cresce=round(INTRO + fim_obs + 1 / 30, 3), dur=0.65, k=round(k, 5),
                  tx=round(x - k * cx0, 2), ty=float(y), cam=[round(cx0, 2), 0, round(w / k, 2), 1080])
    # último quadro: -ss perto do fim às vezes não devolve quadro nenhum (sem erro); -sseof + -update grava o último decodificado
    sh(["ffmpeg", "-v", "error", "-y", "-sseof", "-0.5", "-i", base_mp4, "-update", "1", os.path.join(out, "assets", "fim.png")])
    for f in ["fim.png"] + [f"troca-{k}-{x}.png" for k in range(len(trocas)) for x in "ab"] + (["tela-cheia-antes.png"] if tc else []):
        if not os.path.exists(os.path.join(out, "assets", f)):
            sys.exit(f"PARE: quadro {f} não foi extraído")
    # destaques: palavra dita → instante (texto e moldura nunca antes da palavra)
    norm = lambda s_: re.sub(r"[^\wà-ú]", "", s_.lower())
    ds = []
    for d in cfg.get("destaques", []):
        alvo = norm(d["palavra"])
        w_ = next((w for w in p["palavras"] if w["inicio"] >= d.get("depois", 0) and norm(w["palavra"]).startswith(alvo)), None)
        if not w_:
            print(f"   ⚠ destaque sem palavra: «{d['palavra']}» depois de {d.get('depois', 0)} s")
            continue
        ds.append(dict(d, t=w_["inicio"]))
    ds.sort(key=lambda d: d["t"])
    final = []
    for i, d in enumerate(ds):
        prox = [x["t"] for x in ds[i + 1:]] + [T for T in trocas if T > d["t"]] + ([tc0] if tc0 else []) + [D]
        dur = min(d.get("dur", 4.5), min(prox) - d["t"] - 0.9)
        if any(abs(d["t"] - T) < 0.9 for T in trocas) or dur < 1.2:
            print(f"   ⚠ destaque «{d['palavra']}» em {d['t']:.1f} s descartado (colado numa troca ou no próximo)")
            continue
        final.append(dict(d, dur=round(dur, 2)))
    kf = []
    for T in trocas:
        kf += [(T, 0.25, 1.0, 1.025, "o2"), (T + 0.25, 0.55, 1.025, 1.0, "o3")]
    for d in final:
        kf += [(d["t"], 0.6, 1.0, 1.03, "o3"), (d["t"] + d["dur"], 0.7, 1.03, 1.0, "io")]
    kf = sorted([(round(INTRO + a, 3), b, c, e, f) for a, b, c, e, f in kf])
    marcos = sorted([0.0] + trocas + [d["t"] for d in final] + [d["t"] + d["dur"] for d in final] + ([tc0] if tc0 else []) + [D])
    gap = max((b - a, a) for a, b in zip(marcos, marcos[1:]))
    print(f"cenas: {len(trocas)} trocas de slide {trocas} · {len(final)} destaques · maior trecho sem movimento novo {gap[0]:.1f} s (a partir de {gap[1]:.1f} s da aula)"
          + (f" · tela cheia: cresce em {tc['cresce']:.2f} s" if tc else ""))
    c = dict(trocas=trocas, assenta=assenta, bordas_vivas=bordas_vivas, destaques=final, palco=kf, tela_cheia=tc, area=[ax, ay, aw, ah])
    json.dump(c, open(os.path.join(out, "cenas.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return c


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def titulo_misto(t, siglas):
    """Título da aula em branco com as palavras-chave na cor clara da marca.
    *palavra* no config marca à mão; sem marca, pinta as siglas do arquivo de cores por sigla (opcional); sem sigla, o trecho antes dos dois-pontos
    (até 3 palavras) ou a última palavra."""
    vl = lambda x: f'<span class="vl">{x}</span>'
    t = re.sub(r"(?<![\w*])(\S{1,2}|[×x]) ", lambda m: m.group(1) + "\u00a0", t)   # palavra de 1–2 letras presa à seguinte: nada de "o" no fim da linha
    if "*" in t:
        return re.sub(r"\*([^*]+)\*", lambda m: vl(esc(m.group(1))), esc(t))
    ws = t.split(" ")
    marcados = [i for i, w in enumerate(ws) if re.sub(r"[^\w/-]", "", w).lower() in siglas]
    if not marcados:
        if ":" in t and len(t.split(":")[0].split()) <= 3:
            a, b = t.split(":", 1)
            return vl(esc(a)) + ":" + esc(b)
        marcados = [len(ws) - 1]
    def so_palavra(w):  # a pontuação fica fora do destaque
        m = re.match(r"^(\W*)(.*?)(\W*)$", w)
        return esc(m.group(1)) + vl(esc(m.group(2))) + esc(m.group(3))
    return " ".join(so_palavra(w) if i in marcados else esc(w) for i, w in enumerate(ws))


def compor(cfg, p, out, c=None):
    marca, _ = am.carregar(None)
    ativos = os.environ.get("ATIVOS_DIR") or os.path.join(raiz(), "ativos")
    arq_cores = os.environ.get("CORES_POR_MODULO") or os.path.join(ativos, "cores-por-modulo.json")
    cores = json.load(open(arq_cores, encoding="utf-8")) if os.path.exists(arq_cores) else {"modulos": {}, "siglas": {}}
    mod = str(cfg["modulo"])
    # Módulo sem tema próprio (ex.: a introdução, módulo 0): cor primária da marca
    nome_mod, cor = cores["modulos"].get(mod, ("Boas-vindas e contexto" if mod == "0" else f"Módulo {mod}", marca["cores"]["primaria"]))
    nome_mod, cor = cfg.get("nome_modulo", nome_mod), cfg.get("cor", cor)
    siglas = {k.lower(): v["cor"] for k, v in cores.get("siglas", {}).items()}
    D = p["duracao"]
    T = open(os.path.join(AQUI, "modelo.html"), encoding="utf-8").read()
    caps = []
    # trechos em câmera cheia (abertura, comentário, despedida) no tempo de saída: legenda centrada e crachá fora deles
    cams = [(t["saida_ini"], t["saida_ini"] + t["origem_fim"] - t["origem_ini"] + t.get("cauda", 0)) for t in p["trechos"] if t.get("cena") == "camera" or t.get("tela_cheia")]
    if c and c.get("tela_cheia"):
        cams.append((c["tela_cheia"]["cresce"] - INTRO, D))
    lay0 = next((t["saida_ini"] for t in p["trechos"] if not (t.get("cena") == "camera" or t.get("tela_cheia"))), 0.0)
    for i, b in enumerate(p["legenda"]):
        def pinta(w):
            k = re.sub(r"[^\w/-]", "", w["palavra"]).lower()
            return f'<span style="color:{siglas[k]}">{esc(w["palavra"])}</span>' if k in siglas else esc(w["palavra"])
        txt = " ".join(pinta(w) for w in b["palavras"])
        cam = any(a <= b["ini"] < z for a, z in cams)
        caps.append(f'<div class="cap{" cam" if cam else ""}" id="c{i}">{txt}</div>')
    js = json.dumps([[round(INTRO + b["ini"], 3), round(INTRO + b["fim"], 3)] for b in p["legenda"]])
    x, y, w, h = cfg.get("webcam", [1552, 325, 325, 432])
    rep = {"__D__": f"{D:.3f}", "__TOT__": f"{INTRO + D + OUTRO:.3f}", "__INTRO__": str(INTRO), "__FIMV__": f"{INTRO + D:.3f}", "__OUTRO__": str(OUTRO),
           "__COR__": cor, "__APRESENTADOR__": esc(cfg.get("apresentador", marca["nome"])), "__CARGO__": esc(cfg.get("cargo", "")), "__MOD__": mod, "__NOMEMOD__": esc(nome_mod), "__TITULO__": titulo_misto(cfg["titulo"], siglas),
           # aula longa dividida: "parte": {"n": 2, "de": 3}; o cartão final de uma parte que não é a última diz
           # "Continua na parte N" e "proxima" traz o nome da parte seguinte
           "__AULA__": str(cfg["aula"]) + (f' · Parte {cfg["parte"]["n"]} de {cfg["parte"]["de"]}' if cfg.get("parte") else ""),
           "__ROTULO_PROX__": esc(cfg.get("rotulo_proxima") or (f'Continua na parte {cfg["parte"]["n"] + 1}'
                                  if cfg.get("parte") and cfg["parte"]["n"] < cfg["parte"]["de"] else ("Próxima aula" if cfg.get("proxima") else ""))),
           "__PROXIMA__": titulo_misto(cfg.get("proxima", ""), siglas) if cfg.get("proxima") else "", "__CAPS__": "\n      ".join(caps), "__CAPT__": js, "__LT0__": f"{INTRO + max(1.4, lay0 + 1.0):.3f}",
           "__WX__": str(960 if p["trechos"][0].get("cena") == "camera" else x + w / 2), "__WY__": str(500 if p["trechos"][0].get("cena") == "camera" else y + h / 2)}
    c = c or dict(trocas=[], destaques=[], palco=[], tela_cheia=None, area=[124, 120, 1420, 840])
    # cartão contextual: nota do responsável sobre a fala (slide desatualizado, nome que o apresentador esqueceu), no alto da
    # coluna da webcam, no estilo do crachá; entra logo depois da frase-âncora
    cts = p.get("cartoes", [])
    rep["__CART__"] = json.dumps([[round(INTRO + k["t"], 3), k["dur"]] for k in cts])
    rep["__CART_HTML__"] = "\n        ".join(f'<div class="cart abs" id="k{i}"><div class="cartRot">{esc(k.get("rotulo", "Nota"))}</div>'
                                            f'<div class="cartTxt">{esc(k["texto"])}</div></div>' for i, k in enumerate(cts))
    ax, ay, aw, ah = c["area"]
    st = f"left:{ax}px;top:{ay}px;width:{aw}px;height:{ah}px"
    rep.update({"__AX__": str(ax), "__AY__": str(ay), "__AR__": str(1920 - ax - aw), "__AB__": str(1080 - ay - ah), "__AW__": str(aw),
                "__CX__": str(cfg.get("centro_slide", [841, 540])[0]), "__CY__": str(cfg.get("centro_slide", [841, 540])[1]),
                "__PALCO__": json.dumps([list(k) for k in c["palco"]]),
                "__TROCAS__": json.dumps([[round(INTRO + T, 3), k, round(INTRO + max(c.get("assenta", [T + .6] * 99)[k], T + .6), 3)] for k, T in enumerate(c["trocas"])]),
                "__TROCAS_HTML__": "\n      ".join(f'<img id="ta{k}" class="abs troca" src="assets/troca-{k}-a.png" style="{st}" />'
                                                   f'<img id="tb{k}" class="abs troca" src="assets/troca-{k}-b.png" style="{st}" />' for k in range(len(c["trocas"]))),
                "__DEST__": json.dumps([[round(INTRO + d["t"], 3), d["dur"]] for d in c["destaques"]]),
                "__DEST_HTML__": "\n      ".join(f'<div class="dst" id="d{k}" style="left:{d["rect"][0]}px;top:{d["rect"][1]}px;width:{d["rect"][2]}px;height:{d["rect"][3]}px"></div>'
                                                  for k, d in enumerate(c["destaques"])),
                "__TC__": json.dumps(c["tela_cheia"]),
                "__TC_HTML__": '<img id="tcStill" class="abs" src="assets/tela-cheia-antes.png" style="left:0;top:0;width:1920px;height:1080px;opacity:0" />' if c["tela_cheia"] else "",
                "__BORDAS_JS__": json.dumps([[round(INTRO + a, 3), round(INTRO + z, 3), k] for a, z, k in c.get("bordas_vivas", [])]),
                "__BORDAS__": "\n      ".join(
                    f'<div class="abs borda palco bs{k}" style="opacity:0;left:{b["rect"][0]}px;top:{b["rect"][1]}px;width:{b.get("largura", 200)}px;height:{b["rect"][3]}px;background:linear-gradient(90deg,{b.get("cor", "#000")} 18%,transparent)"></div>'
                    f'<div class="abs borda palco bs{k}" style="opacity:0;left:{b["rect"][0] + b["rect"][2] - b.get("largura", 200)}px;top:{b["rect"][1]}px;width:{b.get("largura", 200)}px;height:{b["rect"][3]}px;background:linear-gradient(270deg,{b.get("cor", "#000")} 18%,transparent)"></div>'
                    for k, b in enumerate(cfg.get("bordas_suaves", [])))})
    for k, v in rep.items():
        T = T.replace(k, v)
    T = T.replace("Módulo 0 · Aula", "Introdução · Aula")
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(T)
    for f in ("hyperframes.json", "package.json"):
        shutil.copy(os.path.join(os.path.dirname(AQUI), "apresentador-mista", f), os.path.join(out, f))
    am.aplicar(out, None)   # marca.json → bloco de variáveis, logo, símbolo, fonte e faixas em assets/


def achar_frase(ws, frase, min_ratio=0.75):
    """Índice da 1ª palavra da janela que mais se parece com `frase` (o Whisper escreve diferente do VTT: "Segindo" ×
    "Seguindo"). Devolve (i_inicio, i_fim) ou None se nada passar de `min_ratio`."""
    import difflib
    alvo = [cf._norm(x) for x in frase.split()]
    n = len(alvo)
    norm = [cf._norm(w["palavra"]) for w in ws]
    best = (0, None)
    for i in range(len(ws) - n + 1):
        r = difflib.SequenceMatcher(None, " ".join(norm[i:i + n]), " ".join(alvo)).ratio()
        if r > best[0]:
            best = (r, i)
    return (best[1], best[1] + n - 1) if best[0] >= min_ratio else None


def resolver_cartoes(pt, ws):
    """"cartoes" [{"apos": frase dita, "texto", "dur"?, "rotulo"?}] → instante na gravação (fim da frase + 0,3 s)."""
    res = []
    for c in pt.get("cartoes", []):
        a = achar_frase(ws, c["apos"])
        if not a:
            sys.exit(f"PARE: frase do cartão não encontrada na transcrição: {c['apos']}")
        res.append(dict(c, _t=round(ws[a[1]]["fim"] + 0.3, 3)))
        print(f"   cartão após «{' '.join(w['palavra'] for w in ws[a[0]:a[1] + 1])}» ({res[-1]['_t']:.2f} s da gravação): {c['texto']}")
    pt["_cartoes"] = res


def posicionar_cartoes(partes, trechos):
    """Tempo da gravação → tempo da aula editada; se a frase caiu num corte, o cartão entra no próximo trecho mantido."""
    res = []
    for j, pt in enumerate(partes):
        for c in pt.get("_cartoes", []):
            m = next((m for m in trechos if m["parte"] == j and m["origem_ini"] <= c["_t"] < m["origem_fim"]), None) \
                or next((m for m in trechos if m["parte"] == j and m["origem_ini"] >= c["_t"]), None)
            if not m:
                sys.exit(f"PARE: cartão depois do fim da parte {j + 1}: {c['texto']}")
            t = m["saida_ini"] + max(0.0, c["_t"] - m["origem_ini"])
            res.append(dict(t=round(t, 3), dur=c.get("dur", 8), texto=c["texto"], rotulo=c.get("rotulo", "Nota"), cena=m.get("cena")))
            aviso = "" if m.get("cena") in (None, "layout") else f" ⚠ cena {m.get('cena')}: o cartão cobre a câmera"
            print(f"cartão em {t:.2f} s da aula editada ({c['dur'] if 'dur' in c else 8} s){aviso}")
    return res


def resolver_textos(pt, ws):
    """"cortar_texto" [{"de", "ate_depois_de" | "ate_antes_de", "motivo"}] e "ate_texto" ("antes:frase") → tempos da gravação."""
    cortes = list(pt.get("cortar", []))
    for c in pt.get("cortar_texto", []):
        a = achar_frase(ws, c["de"])
        b = achar_frase(ws, c.get("ate_depois_de") or c.get("ate_antes_de"))
        if not a or not b or b[0] < a[0]:
            sys.exit(f"PARE: corte por texto não encontrado na transcrição: {c}")
        fim = ws[b[1] + 1]["inicio"] - 0.02 if c.get("ate_depois_de") and b[1] + 1 < len(ws) else ws[b[0]]["inicio"] - 0.02
        cortes.append([ws[a[0]]["inicio"] - 0.02, fim, c.get("motivo", "corte manual")])
        print(f"   corte por texto: {ws[a[0]]['inicio']:.2f}–{fim:.2f} s · «{' '.join(w['palavra'] for w in ws[a[0]:a[0] + 8])}…» → {c.get('motivo')}")
    if cortes:
        pt["cortar"] = cortes
    pb = list(pt.get("pb", []))
    for c in pt.get("erros", []):   # erro de gravação MANTIDO em preto e branco: {"de", "ate_depois_de"|"ate_antes_de", "motivo"}
        a = achar_frase(ws, c["de"])
        b = achar_frase(ws, c.get("ate_depois_de") or c.get("ate_antes_de"))
        if not a or not b or b[0] < a[0]:
            sys.exit(f"PARE: erro de gravação não encontrado na transcrição: {c}")
        ini = ws[a[0]]["inicio"] - 0.1
        fim = ws[b[1]]["fim"] + 0.1 if c.get("ate_depois_de") else ws[b[0]]["inicio"] - 0.1
        pb.append([round(ini, 3), round(fim, 3), c.get("motivo", "erro de gravação")])
        print(f"   erro de gravação em P&B: {ini:.2f}–{fim:.2f} s · «{' '.join(w['palavra'] for w in ws[a[0]:a[0] + 8])}…»")
    if pb:
        pt["pb"] = pb
    if isinstance(pt.get("ate"), str) and pt["ate"].startswith("antes:"):
        a = achar_frase(ws, pt["ate"][6:])
        if not a:
            sys.exit(f"PARE: \"ate\" por texto não encontrado: {pt['ate']}")
        pt["ate"] = round(ws[a[0]]["inicio"] - 0.05, 3)
        print(f"   fim da parte por texto: {pt['ate']:.2f} s (antes de «{' '.join(w['palavra'] for w in ws[a[0]:a[0] + 6])}»)")


def _feat(raw, W=192):
    """(borda acima da webcam, faixa à direita da webcam, pele na webcam, pele no centro) num quadro 192×108 RGB."""
    px = lambda x, y: raw[(y * W + x) * 3:(y * W + x) * 3 + 3]
    def reg(x0, x1, y0, y1):
        return [px(x, y) for x in range(x0, x1) for y in range(y0, y1)]
    lum = lambda r: sum(.3 * q[0] + .59 * q[1] + .11 * q[2] for q in r) / len(r)
    def pele(r):
        n = 0
        for R_, G_, B_ in r:
            cb = 128 - .168736 * R_ - .331264 * G_ + .5 * B_; cr = 128 + .5 * R_ - .418688 * G_ - .081312 * B_
            n += 135 < cr < 175 and 85 < cb < 130 and R_ > 60
        return n / len(r)
    return lum(reg(156, 187, 15, 30)), lum(reg(188, 191, 33, 75)), pele(reg(155, 187, 32, 75)), pele(reg(73, 119, 19, 81))


def _tipo(f):
    borda, faixa, pele, pele_c = f
    if borda > 25 and faixa > 25:
        return "camera"        # a parede aparece onde o layout é preto: câmera em tela cheia (abertura, comentário, despedida)
    # Parede escura (caso medido: borda 22 · faixa 30, layout mede 3 · 4): o canto da webcam não está preto e não tem
    # rosto, mas há rosto no centro → câmera cheia. Antes virava "sem_rosto", o bloco curto sumia no layout e a cor da webcam
    # era corrigida só no retângulo do canto, por cima da câmera cheia (um quadrado de outra cor na parede).
    if borda > 12 and faixa > 12 and pele < 0.08 and pele_c >= 0.08:
        return "camera"
    return "layout" if pele >= 0.08 else "sem_rosto"   # sem rosto: vídeo de terceiros, slide largo, ele fora do quadro


def classificar_cenas(fonte, de, ate, min_dur=4.0):
    """Cenas da gravação (câmera cheia e vídeo de terceiros também no MEIO da aula, não só no fim).
    Quadros-chave (~2 s) classificados; trocas que duram menos de `min_dur` são ruído (ele se mexe, a pele oscila); cada borda
    é refinada a 10 qps. Devolve [(ini, fim, tipo)] no tempo da gravação. `tipo`: layout | camera | sem_rosto."""
    W, H = 192, 108
    raw = subprocess.run(["ffmpeg", "-v", "error", "-skip_frame", "nokey", "-ss", f"{de:.3f}", "-t", f"{ate - de:.3f}", "-i", fonte,
                          "-fps_mode", "passthrough", "-an", "-vf", f"scale={W}:{H},format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    ts = subprocess.run(["ffprobe", "-v", "error", "-skip_frame", "nokey", "-select_streams", "v", "-read_intervals", f"{de}%{ate}",
                         "-show_entries", "frame=pts_time", "-of", "csv=p=0", fonte], capture_output=True, text=True).stdout.split()
    ts = [float(x.strip(",")) for x in ts if x.strip(",")]
    # o ffprobe começa no quadro-chave ANTERIOR a `de`; o ffmpeg (-ss antes do -i) já o descarta. Sem este filtro as listas
    # ficavam deslocadas de um quadro e a câmera cheia da abertura (caso medido: 1,9–5,8 s) virava bloco curto e sumia ()
    ts = [t for t in ts if t >= de - 1e-3]
    L = W * H * 3
    n = min(len(raw) // L, len(ts))
    seq = [(ts[i], _tipo(_feat(raw[i * L:(i + 1) * L]))) for i in range(n) if de <= ts[i] <= ate]
    if not seq:
        return [(de, ate, "layout")]
    blocos = []
    for t, k in seq:
        if blocos and blocos[-1][2] == k:
            blocos[-1][1] = t
        else:
            blocos.append([t, t, k])
    # bloco curto some no vizinho (sem_rosto de 2 s = ele virou o rosto; não é cena)
    mud = True
    while mud and len(blocos) > 1:
        mud = False
        for i, b in enumerate(blocos):
            # câmera nunca some no vizinho, por curta que seja (1 quadro-chave = ~2 s de abertura em câmera cheia): virar layout
            # aplica a cor da webcam no retângulo do canto por cima da câmera ()
            if b[1] - b[0] + 2 < min_dur and b[2] != "camera":
                viz = blocos[i - 1] if i else blocos[i + 1]
                viz[0], viz[1] = min(viz[0], b[0]), max(viz[1], b[1]); blocos.pop(i); mud = True
                break
        for i in range(len(blocos) - 1, 0, -1):
            if blocos[i][2] == blocos[i - 1][2]:
                blocos[i - 1][1] = blocos[i][1]; blocos.pop(i)
    # borda exata: 10 qps entre o último quadro-chave de uma cena e o primeiro da seguinte
    out, ini = [], de
    for b0, b1 in zip(blocos, blocos[1:]):
        a, z = b0[1], b1[0]
        r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{z - a + 0.2:.3f}", "-i", fonte, "-an", "-vf",
                            f"fps=10,scale={W}:{H},format=rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
        T = z
        for i in range(len(r) // L):
            if _tipo(_feat(r[i * L:(i + 1) * L])) == b1[2]:
                T = a + i / 10; break
        out.append((ini, round(T, 3), b0[2])); ini = round(T, 3)
    out.append((ini, ate, blocos[-1][2]))
    return out


def achar_tela_cheia(fonte, janela=90):
    """Início da despedida em câmera cheia: no fim do arquivo, a área do slide troca de slide claro (ou escuro) para a
    câmera (luminância média 55–125, estável). Devolve o 1º quadro da transição do OBS, na grade de 30 qps, ou None."""
    d = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", fonte]).stdout)
    s = max(0.0, d - janela)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s:.3f}", "-i", fonte, "-an", "-vf", "fps=30,crop=1300:700:150:200,scale=32:18,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True).stdout
    L = 32 * 18
    ys = [sum(raw[i * L:(i + 1) * L]) / L for i in range(len(raw) // L)]

    def parado(i):
        return all(abs(ys[j] - ys[j - 1]) <= 0.35 for j in range(i - 5, i + 1))

    def recua(k):
        """de k (já câmera) para trás, só enquanto a imagem está EM TRANSIÇÃO; para no 1º trecho estável de 0,2 s"""
        i, lim, viu = k, max(6, k - 105), False   # viu: já passou por um quadro mudando (câmera parada também é estável)
        while i > lim:
            viu = viu or abs(ys[i] - ys[i - 1]) > 0.35
            if viu and parado(i):
                return i + 1
            i -= 1
        return None

    # 1º a geometria (): a classificação de cenas acha a câmera pela parede no canto e o rosto no centro, e não se
    # engana com gesto. O brilho médio sozinho errava 2–27 s: as mãos na frente da câmera mudam a média em > 20 (uma aula,
    # uma aula, uma aula) e uma troca de slide pouco antes da despedida parecia a transição (caso medido: webcam crescendo sobre o
    # layout, câmera cheia 3,9 s depois)
    cams = classificar_cenas(fonte, s, d)
    if cams and cams[-1][2] == "camera" and d - cams[-1][0] > 3 and len(ys) >= 60:
        k0 = min(len(ys) - 1, max(7, round((cams[-1][0] - s) * 30)))
        k = recua(k0)
        return round(s + (k if k else k0) / 30, 3)
    if len(ys) < 60 or not 55 < sum(ys[-30:]) / 30 < 125:
        return None
    alvo, k = sum(ys[-30:]) / 30, len(ys) - 1
    while k > 0 and abs(ys[k - 1] - alvo) < 20:
        k -= 1
    # sem câmera na classificação (despedida curta, < 3 s, uma aula): o método antigo do brilho — recua até o slide parado
    # de antes; a transição pode levar 0,3 s (corte do OBS) ou 2,4 s (fade, uma aula)
    antes = sorted(ys[max(0, k - 150):max(1, k - 90)])
    base = antes[len(antes) // 2]
    while k > 0 and abs(ys[k - 1] - base) > 8:
        k -= 1
    return round(s + k / 30, 3) if k > 0 else None


def escrever_mapa(cfg, p, out):
    """mapa_de_corte.md: origem → editado → motivo (o que a revisão humana e o conferir_linha_do_tempo leem)."""
    mot = p.get("motivos", [])
    L = [f"# Mapa de corte — Módulo {cfg['modulo']} · Aula {cfg['aula']}", "",
         f"Editado = base.mp4; no MP4 final some +{INTRO:.2f} s do cartão de abertura. Duração editada: {p['duracao']:.3f} s.", "",
         "| # | Parte | Origem in → out (s) | Editado in → out (s) |", "| --- | --- | --- | --- |"]
    for k, t in enumerate(p["trechos"], 1):
        fim = t["saida_ini"] + t["origem_fim"] - t["origem_ini"]
        L.append(f"| {k} | {t.get('parte', 0) + 1} | {t['origem_ini']:.3f} → {t['origem_fim']:.3f} | {t['saida_ini']:.3f} → {fim:.3f}{' · P&B' if t.get('pb') else ''}{' · ' + t['cena'] if t.get('cena', 'layout') != 'layout' else ''} |")
    L += ["", "## Cortes com motivo (além das pausas longas e do ar morto)", "", "| Parte | Origem (s) | Motivo |", "| --- | --- | --- |"]
    L += [f"| {m['parte']} | {m['ini']:.2f} → {m['fim']:.2f} | {m['motivo']} |" for m in mot] or ["| — | — | nenhum |"]
    if p.get("revisar"):
        L += ["", "## Apontado para ouvir (não cortado)", ""] + [f"- parte {r['parte']}, {r['t']} s: «{r['trecho']}»" for r in p["revisar"]]
    L += ["", f"Removido: {p['removido']}"]
    open(os.path.join(out, "mapa_de_corte.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")


def main():
    cfg = json.load(open(sys.argv[1], encoding="utf-8"))
    out = cfg["saida"]
    os.makedirs(os.path.join(out, "assets"), exist_ok=True)
    partes = cfg.get("partes") or [dict(fonte=cfg["fonte"], palavras=cfg["palavras"], de=cfg.get("de", 0), ate=cfg.get("ate"),
                                        cortar=cfg.get("cortar", []), cortar_texto=cfg.get("cortar_texto", []),
                                        erros=cfg.get("erros", []), pb=cfg.get("pb", []), cartoes=cfg.get("cartoes", []))]
    p = dict(estilo="aula", trechos=[], palavras=[], partes=[], removido={}, revisar=[])
    t0, orig = 0.0, 0.0
    for j, pt in enumerate(partes):
        resolver_textos(pt, cf.palavras(pt["palavras"], pt.get("de", 0) or 0))  # cortes e fim de parte escritos como frase
        resolver_cartoes(pt, cf.palavras(pt["palavras"], pt.get("de", 0) or 0))
        ws = cf.palavras(pt["palavras"], pt.get("de", 0) or 0, pt.get("ate") or 1e9)
        if pt.get("ate"):  # corte manual: palavra que o Whisper esticou por cima do ponto ("Deixa" em uma aula) não vira legenda muda
            ws = [w for w in ws if w["fim"] <= pt["ate"] + 0.3]
        for i, w in enumerate(ws):
            w["_i"] = i
        dur_fonte = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", pt["fonte"]]).stdout)
        # NÃO corte margem do fim do arquivo: há gravação parada no meio da última palavra ("…próxima aula" até 0,2 s
        # do fim). O limite é o último quadro inteiro do arquivo.
        ate = min(pt.get("ate") or dur_fonte, ws[-1]["fim"] + 1.5, dur_fonte - 1 / 30)
        sil, _ = cf.silencios(pt["fonte"], pt.get("de", 0) or 0, ate)
        sil = sorted(sil + [tuple(x) for x in pt.get("pausas_extra", cfg.get("pausas_extra", []))])  # hesitação sonora entre dois silêncios medidos (caso medido)
        pj = cf.plano(ws, "aula", sil, pt.get("de", 0) or 0, ate, fonte=pt["fonte"],
                      cortar=pt.get("cortar", cfg.get("cortar") if len(partes) == 1 else None))  # erro de gravação, aparte (caso medido)
        for m in pj.get("motivos", []):
            p.setdefault("motivos", []).append(dict(m, parte=j + 1))
        ult = j == len(partes) - 1
        # a aula não pode começar nem terminar antes da hora: confere a 1ª e a última palavra contra os trechos mantidos
        v0, v1 = cf.voz_extremos(pt["fonte"], pt.get("de", 0) or 0, ate)   # voz medida no áudio, não no Whisper
        ini_ok = pj["trechos"][0]["origem_ini"] <= v0 + 0.01
        fim_ok = pj["trechos"][-1]["origem_fim"] >= v1 - 0.02
        for r in pj.get("revisar", []):
            print(f"   revisar (possível retomada, NÃO cortada) parte {j + 1} aos {r['t']} s: «{r['trecho']}»")
        print(f"parte {j + 1}: voz de {v0:.2f} a {v1:.2f} s (arquivo {dur_fonte:.2f} s) · mantido de "
              f"{pj['trechos'][0]['origem_ini']:.2f} a {pj['trechos'][-1]['origem_fim']:.2f} s · "
              + ("início e fim inteiros" if ini_ok and fim_ok else "⚠ " + ("INÍCIO CORTADO " if not ini_ok else "") + ("FIM CORTADO" if not fim_ok else "")))
        if not ult:  # fim de parte interrompida costuma ter preparação (caso medido: "deixa eu pegar aqui" + áudio do YouTube vazando)
            cauda = " ".join(w["palavra"] for w in ws if w["inicio"] > ate - 12)
            print(f"   revisar EMENDA: fim da parte {j + 1} (últimos 12 s): «{cauda}» — se for preparação, ponha \"ate\" antes dela")
        for k, m in enumerate(pj["trechos"]):
            fim_parte = k == len(pj["trechos"]) - 1
            p["trechos"].append(dict(m, saida_ini=round(m["saida_ini"] + t0, 4), fonte=pt["fonte"], parte=j,
                                     xf_depois=0 if (ult and fim_parte) else (XFP if fim_parte else XF)))
        for w in pj["palavras"]:
            p["palavras"].append(dict(w, inicio=round(w["inicio"] + t0, 3), fim=round(w["fim"] + t0, 3)))
        p["revisar"] += [dict(r, parte=j + 1) for r in pj.get("revisar", [])]
        p["partes"].append(dict(fonte=pt["fonte"], saida_ini=round(t0, 3), duracao=pj["duracao"], removido=pj["removido"]))
        for kk, vv in pj["removido"].items():
            p["removido"][kk] = p["removido"].get(kk, 0) + vv
        t0 += pj["duracao"]
        orig += ws[-1]["fim"] - ws[0]["inicio"]
    if "tela_cheia" not in cfg:  # despedida em câmera cheia: medida no fim da última parte (quase todas as aulas terminam assim)
        tc = achar_tela_cheia(partes[-1]["fonte"])
        if tc:
            cfg["tela_cheia"] = dict(desde=tc, rosto=[0.38, 0.18, 0.62, 0.75])
            print(f"tela cheia detectada a partir de {tc:.3f} s da última parte")
    if cfg.get("tela_cheia") and len(partes) > 1:  # o tempo é da última parte; o plano soma as partes pelo arquivo
        cfg["tela_cheia"]["_fonte"] = partes[-1]["fonte"]
    if cfg.get("tela_cheia"):  # divide o trecho na troca de cena; emenda de conteúdo contíguo (cross-fade de sinais iguais = sem emenda)
        T = cfg["tela_cheia"]["desde"]
        novos = []
        for m in p["trechos"]:
            if cfg["tela_cheia"].get("_fonte") and m["fonte"] != cfg["tela_cheia"]["_fonte"]:
                novos.append(m); continue
            if m["origem_ini"] < T < m["origem_fim"]:
                a = dict(m, origem_fim=round(T, 4), xf_depois=XF)
                b = dict(m, origem_ini=round(T, 4), saida_ini=round(m["saida_ini"] + T - m["origem_ini"], 4), tela_cheia=True)
                novos += [a, b]
            else:
                novos.append(dict(m, tela_cheia=m["origem_ini"] >= T) if m["origem_ini"] >= T else m)
        p["trechos"] = novos
    for j, pt in enumerate(partes):  # erro de gravação mantido: o trecho se divide nas bordas e o miolo sai em P&B
        for ini, fim, mot in pt.get("pb", []):
            novos = []
            for m in p["trechos"]:
                if m["parte"] != j or m["origem_fim"] <= ini or m["origem_ini"] >= fim:
                    novos.append(m); continue
                cortes_ = [x for x in (ini, fim) if m["origem_ini"] < x < m["origem_fim"]]
                bordas = [m["origem_ini"]] + cortes_ + [m["origem_fim"]]
                for k, (x0, x1) in enumerate(zip(bordas, bordas[1:])):
                    q = dict(m, origem_ini=round(x0, 4), origem_fim=round(x1, 4), saida_ini=round(m["saida_ini"] + x0 - m["origem_ini"], 4),
                             xf_depois=m["xf_depois"] if k == len(bordas) - 2 else XF)
                    if ini <= x0 and x1 <= fim:
                        q["pb"] = mot
                    novos.append(q)
            p["trechos"] = novos
            p.setdefault("motivos", []).append(dict(ini=ini, fim=fim, motivo=f"mantido em P&B: {mot}", parte=j + 1))
    for j, pt in enumerate(partes):  # cenas: câmera cheia ou vídeo de terceiros no meio da aula mudam a cor e as trocas
        orig_ts = [m for m in p["trechos"] if m["parte"] == j]
        if not orig_ts:
            continue
        cs = classificar_cenas(pt["fonte"], orig_ts[0]["origem_ini"], orig_ts[-1]["origem_fim"])
        p.setdefault("cenas_fonte", []).append(dict(parte=j + 1, cenas=cs))
        if any(c[2] != "layout" for c in cs):
            print(f"   cenas da parte {j + 1}: " + " · ".join(f"{c[2]} {c[0]:.1f}–{c[1]:.1f}" for c in cs if c[2] != "layout"))
        novos = []
        for m in p["trechos"]:
            if m["parte"] != j:
                novos.append(m); continue
            bordas = sorted({m["origem_ini"], m["origem_fim"]} | {c[0] for c in cs if m["origem_ini"] < c[0] < m["origem_fim"]})
            for k, (x0, x1) in enumerate(zip(bordas, bordas[1:])):
                q = dict(m, origem_ini=round(x0, 4), origem_fim=round(x1, 4), saida_ini=round(m["saida_ini"] + x0 - m["origem_ini"], 4),
                         xf_depois=m["xf_depois"] if k == len(bordas) - 2 else XF)
                meio = (x0 + x1) / 2
                q["cena"] = next((c[2] for c in cs if c[0] <= meio < c[1]), cs[-1][2])
                if q.get("tela_cheia"):
                    q["cena"] = "camera"
                novos.append(q)
        p["trechos"] = novos
    # o OBS para logo depois do "tchau" (0–0,4 s de sobra em quase todas as gravações): a última palavra emendava no cartão
    # "Próxima aula". A cauda segura o último quadro e o silêncio por CAUDA s antes do encerramento 
    p["trechos"][-1]["cauda"] = CAUDA
    p["cartoes"] = posicionar_cartoes(partes, p["trechos"])
    p["duracao"] = round(t0 + CAUDA, 3)
    p["legenda"] = cf.blocos(p["palavras"], maxp=6, minp=2, limpa=cf.ESTILOS["aula"].get("legenda_limpa", False))
    json.dump(p, open(os.path.join(out, "plano.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    escrever_mapa(cfg, p, out)
    print(f"partes: {len(partes)} · plano: {orig:.1f} s → {p['duracao']:.1f} s ({100 * (1 - p['duracao'] / orig):.0f}% menor) · {p['removido']}")
    if "--so-plano" in sys.argv:
        return
    if "--sem-base" in sys.argv and os.path.exists(os.path.join(out, "assets", "base.mp4")) and os.path.exists(os.path.join(out, "voz.wav")):
        print("base.mp4 e voz.wav reaproveitados (--sem-base)")
    else:
        base(cfg, p, out)
    dv = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(out, "assets", "base.mp4")]).stdout)
    da = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", os.path.join(out, "voz.wav")]).stdout)
    tol = max(0.034, 0.008 * len(p["trechos"]))
    print(f"sincronia: vídeo {dv:.3f} s × voz {da:.3f} s → diferença {1000 * (dv - da):+.0f} ms (tolerância ±{1000 * tol:.0f} ms para {len(p['trechos'])} trechos)")
    if abs(dv - da) > tol or abs(dv - p["duracao"]) > 0.15:
        sys.exit(f"PARE: vídeo base com {dv:.1f} s, voz {da:.1f} s, plano {p['duracao']:.1f} s — algum trecho saiu curto; apague {out}/_trechos e refaça")
    c = cenas(cfg, p, out)
    extras = [INTRO + T for T in c["trocas"]] + ([c["tela_cheia"]["cresce"]] if c["tela_cheia"] else [])
    if cfg.get("sons") == "aula-v2":   # estilo de som alternativo (pacote externo), em revisão; sem a chave, o som de sempre
        mix_v2(cfg, p["duracao"], out, extras, sorted([INTRO + d["t"] for d in c["destaques"]] + [INTRO + k["t"] for k in p["cartoes"]]))
    else:
        mix(cfg, p["duracao"], out, extras)
    compor(cfg, p, out, c)
    print("pronto para render:", out)


if __name__ == "__main__":
    main()
