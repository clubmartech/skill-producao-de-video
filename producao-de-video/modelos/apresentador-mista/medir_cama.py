import subprocess,re
def I(f,a="",b=""):
    af="ebur128" if not a else f"atrim={a}:{b},ebur128"
    e=subprocess.run(["ffmpeg","-hide_banner","-nostats","-loglevel","verbose","-i",f,"-af",af,"-f","null","-"],capture_output=True,text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS",e)[-1])
fala=[(5.4,14.3),(14.6,31.0),(41.0,48.3),(48.6,59.3)]
v=[I("tmp/voz-ref.wav",a,b) for a,b in fala]; m=[I("tmp/mus-solo.wav",a,b) for a,b in fala]
for (a,b),x,y in zip(fala,v,m): print(f"  {a:5.1f}-{b:5.1f}s voz {x:6.1f}  música {y:6.1f}  → música {y-x:+.1f} LU abaixo/acima da voz")
