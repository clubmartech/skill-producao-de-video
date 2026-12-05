"""Montagem com cortes SÓ em silêncio real e frases completas.
O tempo de palavra do Whisper erra ~0,1 s nas bordas: cortar exatamente nele come o começo ou o fim de uma palavra
("também" virou "Tem"). Aqui cada borda é ajustada para o ponto de menor energia dentro da pausa vizinha; se não
houver pausa (energia alta), o script avisa e o corte deve mudar de lugar."""
import subprocess, os, re, array, math, json, statistics as stt
os.environ["PATH"]="/opt/homebrew/bin:"+os.environ["PATH"]
SRC="gravacao.mp4"  # a gravação bruta do apresentador (ajuste o nome); A="proj/assets"; T="tmp"
VIVO="unsharp=5:5:0.8"  # cor: tom_de_pele.py (referência aprovada do projeto)
CAM="crop=317:424:1556:329,hqdn3d=2:1.5:3:3,scale=650:864:flags=lanczos,"+VIVO
# trechos = frases completas (início da 1ª palavra, fim da última, pelo transcript)
FRASES=[(0.91,4.11),(56.83,68.35),(79.39,95.37),(300.74,308.38)]
RESPIRO=0.30; CARTAO=4.5  # respiro de 9 quadros
def sh(c): subprocess.run(c,check=True)
pcm=subprocess.run(["ffmpeg","-v","error","-i",SRC,"-vn","-ac","1","-ar","8000","-f","s16le","-"],capture_output=True).stdout
a=array.array("h",pcm); w=80
db=[20*math.log10(math.sqrt(sum(x*x for x in a[i:i+w])/w)+1e-6) for i in range(0,len(a)-w,w)]
fala=sorted(db)[int(len(db)*.7)]
def vale(t0,t1):
    i0,i1=max(0,int(t0*100)),int(t1*100)
    j=min(range(i0,i1-4),key=lambda j:sum(db[j:j+5]))
    return (j+2.5)/100, sum(db[j:j+5])/5
SEG=[]; o=0.0
for (ini,fim) in FRASES:
    s,es=vale(ini-0.45,ini+0.02); e,ee=vale(fim-0.02,fim+0.30)
    for nome,v in (("início",es),("fim",ee)):
        if v>fala-18: print(f"!! {nome} do trecho {ini:.2f}-{fim:.2f} não está em silêncio ({v:.0f} dB, fala {fala:.0f} dB): mude o corte")
    s=round(s*30)/30; e=s+round((e-s)*30)/30  # trecho com quadros inteiros (30 qps): sem isso imagem e som derivam a cada corte
    SEG.append((o,s,e)); print(f"trecho {ini:.2f}-{fim:.2f} → corte {s:.2f}-{e:.2f} (bordas {es:.0f}/{ee:.0f} dB; fala {fala:.0f} dB) · saída {o:.2f}")
    o+=(e-s)+RESPIRO
FIM_FALA=round(round((o-RESPIRO+0.4)*30)/30,3); DUR=round(FIM_FALA+CARTAO,2)
# ---------- tom de pele: cada trecho levado à referência aprovada, suavizado entre vizinhos ----------
import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
import tom_de_pele
EQ=tom_de_pele.filtros_para_trechos([(SRC,s0,e0) for (o,s0,e0) in SEG], webcam=(1556,329,317,424))
parts=[]
for i,(o,s,e) in enumerate(SEG):
    vl=(SEG[i+1][0] if i+1<len(SEG) else FIM_FALA)-o
    sh(["ffmpeg","-v","error","-y","-ss",str(s),"-t",str(vl),"-i",SRC,"-vf",CAM.replace("hqdn3d","%s,hqdn3d" % EQ[i],1)+",fps=30","-an","-c:v","libx264","-crf","14","-pix_fmt","yuv420p",f"{T}/c2_{i}.mp4"]); parts.append(f"{T}/c2_{i}.mp4")
# 2ª passada: a cor viva amplia diferenças pequenas. Mede cada trecho JÁ PRONTO (miolo do rosto) e corrige quem
# destoa da média em calor (R/B) ou luz mais de 3%; até 2 voltas.
def tom_pronto(arq):
    raw=subprocess.run(["ffmpeg","-v","error","-i",arq,"-vf","crop=300:340:175:260,fps=2,scale=60:68","-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    px=[raw[i:i+3] for i in range(0,len(raw),3)]
    R=stt.mean(p[0] for p in px); B=stt.mean(p[2] for p in px); Y=stt.mean(.2126*p[0]+.7152*p[1]+.0722*p[2] for p in px)
    return R/B, Y
for volta in range(2):
    med=[tom_pronto(p) for p in parts]; qa=stt.mean(m[0] for m in med); ya=stt.mean(m[1] for m in med)
    print(f"volta {volta}: calor R/B " + " · ".join(f"{m[0]:.2f}" for m in med) + "  | luz " + " · ".join(f"{m[1]:.0f}" for m in med))
    refaz=[i for i,m in enumerate(med) if abs(m[0]/qa-1)>.03 or abs(m[1]/ya-1)>.03]
    if not refaz: break
    for i in refaz:
        q,y=med[i]; k=(qa/q)**.5; l=ya/y   # metade da correção no R, metade no B; luz pelo ganho comum
        import re as _re
        rr,gg,bb=[float(x) for x in _re.findall(r"(?:rr|gg|bb)=([\d.]+)",EQ[i])]
        rr,gg,bb=rr*k*l,gg*l,bb/k*l
        EQ[i]=_re.sub(r"rr=[\d.]+:gg=[\d.]+:bb=[\d.]+",f"rr={rr:.3f}:gg={gg:.3f}:bb={bb:.3f}",EQ[i])
        o,s0,e0=SEG[i]; vl=(SEG[i+1][0] if i+1<len(SEG) else FIM_FALA)-o
        sh(["ffmpeg","-v","error","-y","-ss",str(s0),"-t",str(vl),"-i",SRC,"-vf",CAM.replace("hqdn3d","%s,hqdn3d" % EQ[i],1)+",fps=30","-an","-c:v","libx264","-crf","14","-pix_fmt","yuv420p",parts[i]])
open(f"{T}/lista2.txt","w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
sh(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i",f"{T}/lista2.txt","-c:v","libx264","-crf","16","-pix_fmt","yuv420p","-r","30",f"{A}/cam.mp4"])
fc=[f"[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={e-s-0.04:.3f}:d=0.04,adelay={int(o*1000)}|{int(o*1000)}[v{i}]" for i,(o,s,e) in enumerate(SEG)]
fc.append("".join(f"[v{i}]" for i in range(len(SEG)))+f"amix=inputs={len(SEG)}:normalize=0,apad,atrim=0:{DUR},highpass=f=80,afftdn=nf=-28,equalizer=f=3200:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2[out]")
sh(["ffmpeg","-v","error","-y","-i",SRC,"-filter_complex",";".join(fc),"-map","[out]","-ar","48000","-ac","2",f"{T}/voz-bruta.wav"])
e2=subprocess.run(["ffmpeg","-hide_banner","-nostats","-loglevel","verbose","-i",f"{T}/voz-bruta.wav","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr
I=float(re.findall(r"I:\s+(-?[\d.]+) LUFS",e2)[-1]); g=-16.0-I
sh(["ffmpeg","-v","error","-y","-i",f"{T}/voz-bruta.wav","-af",f"volume={g:.2f}dB","-ar","48000",f"{T}/voz.wav"])
json.dump({"SEG":SEG,"FIM_FALA":FIM_FALA,"DUR":DUR},open(f"{T}/montagem.json","w"))
print(f"voz {I} LUFS → {g:+.1f} dB · fim da fala {FIM_FALA} s · duração {DUR} s")
