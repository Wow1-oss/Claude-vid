import numpy as np, soundfile as sf
SR=44100; DUR=26.6
SFX=[(0.00,"whoosh",.5),(0.12,"pop",.35),(1.96,"hit",.6),(2.50,"swish",.5),(4.83,"click",.25),(5.84,"buzz",.22),
 (6.81,"pop",.45),(6.83,"swish",.25),(8.21,"pop",.4),(8.88,"sparkle",.45),(9.55,"click",.4),
 (10.86,"boom",.7),(11.0,"tick",.3),(11.2,"tick",.3),(11.4,"tick",.3),(11.95,"pop",.4),(12.1,"sparkle",.3),(13.45,"swish",.4),
 (15.74,"drop",.5),(16.56,"click",.25),(16.85,"drop",.5),(17.42,"whoosh",.45),(18.02,"pop",.4),(18.78,"pop",.4),(19.70,"swish",.35),
 (19.85,"hit",.5),(21.35,"whoosh",.4)]+[(21.75+k*0.24,"tick",.3) for k in range(6)]+[(23.38,"chime",.45),(23.88,"swish",.3),
 (24.08,"hit",.55),(24.72,"click",.45),(25.1,"riser",.25),(25.68,"pop",.45)]
out=np.zeros((int(SR*DUR),2))
for t,f,v in SFX:
    x,sr=sf.read(f"audio/{f}.wav",always_2d=True); i=int(t*SR); n=min(len(x),len(out)-i); out[i:i+n]+=x[:n]*v
sf.write("audio/sfx.wav",out.astype(np.float32),SR); print(len(SFX),"sfx")
