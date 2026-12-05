import subprocess, os, re, json
os.environ["PATH"]="/opt/homebrew/bin:"+os.environ["PATH"]
# Pasta dos scripts da skill (sons_padrao.py etc.): VIDEO_SCRIPTS, ou ../../scripts a partir deste arquivo.
_SCRIPTS = os.environ.get("VIDEO_SCRIPTS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts")
import sys
sys.path.insert(0, _SCRIPTS)
import sons_padrao
# Pasta de áudio do projeto: AUDIO_DIR, ou $ATIVOS_DIR/audio (ver sons_padrao.pasta_de_audio). O kit sintetizado fica em "SFX Sintetizados".
K = os.path.join(sons_padrao.pasta_de_audio(), "SFX Sintetizados") + "/"
PICO={"boom-espacial":0.42,"brilho":0.02,"click":0,"conexao":0.07,"drone-cosmico":4.61,"encaixe":0.05,"entrada-whoosh":0.29,
 "impacto":0.02,"impacto-curto":0.02,"pop":0,"pouso":0,"pouso-leve":0,"riser-curto":0.76,"swish-agudo":0.07,"tick":0,
 "varredura-reversa":1.15,"whoosh-curto":0.12,"whoosh-longo":0.36,"sucesso":0.12,"zap":0.04,"pad-swell":1.32,"sub-drop":0}
# (arquivo, instante visual em s, ganho dB, motivo)
EV=[("swish-agudo",0.55,-18,"zoom out do rosto"),("pouso-leve",1.35,-14,"pill pousa"),("pouso-leve",1.53,-15,"pill"),("pouso-leve",1.71,-14,"pill"),("pouso-leve",1.89,-16,"pill"),
    ("pouso-leve",2.07,-15,"pill"),("pouso-leve",2.25,-16,"pill"),("swish-agudo",2.50,-16,"pills tremem no 'mas'"),
    ("encaixe",4.25,-5,"grade se alinha na palavra-chave"),("whoosh-curto",5.22,-18,"corte para tela cheia"),
    ("entrada-whoosh",9.30,-11,"cartão chega"),("pouso",9.30,-6,"cartão pousa"),
    ("pop",11.18,-14,"item 1 da lista"),("pop",12.08,-14,"item 2 da lista"),("pop",12.94,-14,"item 3 da lista"),
    ("whoosh-curto",14.50,-12,"corte para a janela"),("zap",16.45,-14,"gap abre"),
    ("tick",21.40,-15,"barra cheia"),("tick",22.95,-15,"barra curta"),
    ("click",26.98,-11,"item"),("click",27.90,-11,"item"),("click",29.08,-11,"item"),("click",30.08,-11,"item"),
    ("varredura-reversa",31.27,-13,"túnel"),("brilho",34.07,-13,"palavra de destaque"),
    ("whoosh-longo",34.96,-17,"corte para galáxia"),("drone-cosmico",38.5,-15,"universo"),
    ("whoosh-curto",40.84,-13,"volta à mesa"),("conexao",41.70,-18,"linha"),("conexao",42.50,-19,"linha"),("conexao",43.30,-18,"linha"),("conexao",44.10,-19,"linha"),
    ("riser-curto",45.06,-11,"antes do desbloquear"),("impacto",45.06,-9,"desbloqueio"),("sub-drop",45.06,-8,"grave do desbloqueio"),("boom-espacial",34.96,-14,"abre o universo"),("sucesso",45.10,-13,"mapa acende"),
    ("whoosh-curto",48.49,-13,"doca entra"),("tick",51.12,-16,"item 1 do contador"),("tick",52.55,-16,"item 2 do contador"),("tick",55.25,-16,"item 3 do contador"),("tick",58.15,-16,"item 4 do contador"),
    ("whoosh-longo",60.20,-12,"feixes cruzam o logo (cartão final = F + 0,8)"),("sucesso",60.80,-17,"CTA final (F + 1,4) — uso \"cta\": único tonal permitido")]
DUR=64.0
# Modelos irmãos (ex.: apresentador-mista-9x16) usam ESTE mixer sem copiá-lo: um mix.json na pasta do projeto troca
# EV, DUR, tipo de som ("video" | "reels") e envelope da música. Sem mix.json, vale o que está acima.
_CFG = json.load(open("mix.json", encoding="utf-8")) if os.path.exists("mix.json") else {}
if _CFG:
    EV = [tuple(e) for e in _CFG["EV"]]; DUR = float(_CFG["DUR"])
# Som padrão por uso e por tipo de vídeo (escolha do responsável): o nome antigo do EV vira o som do uso para o tipo "video"
# (rodízio entre os sons marcados), alinhado pelo PICO. Fonte: <pasta de áudio>/SFX Padrão/sons-por-uso.json (padronizar_sons.py).
# Sincronia: o instante de cada golpe é corrigido pelo que foi MEDIDO no render (proj/SFX_AJUSTES.json, de sincronizar_efeitos.py).
_P = sons_padrao.Padrao(_CFG.get("tipo", "video"))
EV = _P.aplicar_ajustes(EV, "proj/SFX_AJUSTES.json")
_S = [_P.resolver(f) for f,_,_,_ in EV]                    # um som por evento (rodízio por uso)
MUS=sys.argv[1] if len(sys.argv)>1 else "tmp/trilha-fala.wav"
MUSDB=float(sys.argv[2]) if len(sys.argv)>2 else -13.0
ins=["tmp/voz.wav",MUS]+[s["caminho"] for s in _S]
fc=[]
# música: laço de 20 s (96 BPM = 32 tempos), envelope por cena; abaixa sob a voz por sidechain
env="if(lt(t,34.96),1.0,if(lt(t,40.84),1.4,if(lt(t,44.6),1.0,if(lt(t,45.06),0.3,if(lt(t,59.4),1.0,3.0)))))"
env = _CFG.get("env", env)
fc.append(f"[1:a]atrim=0:{DUR},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.6,afade=t=out:st={DUR-2.2}:d=2.2,volume='{env}':eval=frame,volume={MUSDB}dB[mus]")
fc.append(f"[0:a]apad=whole_dur={DUR},asplit=3[voz][chave][chave2]")  # apad: voz mais curta que DUR cortava a mix no fim da fala (o sidechain encerra a saída) — achado no teste 9:16  # a voz já chega a -16 LUFS (montar_midia.py)
fc.append("[mus][chave]sidechaincompress=threshold=0.04:ratio=3:attack=15:release=350,asplit=2[musd][mussolo]")
mapa=[]
for i,(f,t,g,why) in enumerate(EV):
    s=_S[i]; st=max(0.0,t-s["pico"]); ms=int(st*1000)
    g2 = g + _P.ganho_extra_db(s)
    lp = ",lowpass=f=1800" if f in ("impacto","boom-espacial") and not s["uso"] else ""
    fc.append(f"[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.002{lp},volume={g2}dB,adelay={ms}|{ms}[s{i}]")
    mapa.append(dict(arquivo=f,som=s["nome"],uso=s["uso"],instante=t,instante_original=_P.original(f,t),inicio=round(st,3),ganho_db=g2,motivo=why))
fc.append("".join(f"[s{i}]" for i in range(len(EV)))+f"amix=inputs={len(EV)}:normalize=0,atrim=0:{DUR},equalizer=f=3200:t=o:w=1.6:g=-6[sfxeq]")
fc.append("[sfxeq][chave2]sidechaincompress=threshold=0.05:ratio=6:attack=5:release=250:makeup=1,asplit=2[sfx][sfxsolo]")
fc.append("[voz][musd][sfx]amix=inputs=3:normalize=0[raw]")
cmd=["ffmpeg","-v","error","-y"]+sum([["-i",x] for x in ins],[])+["-filter_complex",";".join(fc),"-map","[raw]","-ar","48000","tmp/raw.wav","-map","[sfxsolo]","-ar","48000","tmp/sfx-solo.wav","-map","[mussolo]","-ar","48000","tmp/mus-solo.wav"]
subprocess.run(cmd,check=True)
json.dump(mapa,open("proj/SFX_MAP.json","w"),ensure_ascii=False,indent=1)
def medir(f):
    e=subprocess.run(["ffmpeg","-hide_banner","-nostats","-loglevel","verbose","-i",f,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    I=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",e)[-1]); tp=float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS",e)[-1]); return I,tp
I0,_=medir("tmp/raw.wav"); g=-14.0-I0
for k in range(4):
    subprocess.run(["ffmpeg","-v","error","-y","-i","tmp/raw.wav","-af",f"volume={g:.2f}dB,alimiter=limit=0.7:attack=3:release=60:level=0","-ar","48000","proj/assets/mix.wav"],check=True)
    I,tp=medir("proj/assets/mix.wav"); print(f"volta {k}: {I} LUFS, pico real {tp}")
    if abs(I+14)<0.3 and tp<=-1.2: break
    g+= -14.0-I
