# Generates soft SFX + warm minimal music (no external assets)
import numpy as np, wave
SR=44100
def save(n,x):
    x=np.clip(x,-1,1); w=wave.open(f"audio/{n}.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    s=(np.stack([x,x],1)*32767).astype(np.int16); w.writeframes(s.tobytes()); w.close()
rng=np.random.default_rng(7)
def t(d): return np.arange(int(SR*d))/SR
def lp(x,a):
    y=np.zeros_like(x); p=0
    for i,v in enumerate(x): p+=a*(v-p); y[i]=p
    return y
# soft whoosh: filtered noise swell
d=0.55; n=rng.standard_normal(len(t(d))); env=np.sin(np.pi*np.linspace(0,1,len(n)))**2
w=lp(n,0.08)-lp(n,0.01); save("whoosh",w*env*1.6)
# paper slide (card in)
d=0.35; n=rng.standard_normal(len(t(d))); env=np.exp(-t(d)*9)*np.minimum(1,t(d)*60)
save("paper",(n-lp(n,0.25))*env*0.35)
# marker scribble: bandpassed noise with stroke modulation
d=0.5; tt=t(d); n=rng.standard_normal(len(tt)); b=lp(n,0.35)-lp(n,0.06)
mod=0.55+0.45*np.abs(np.sin(2*np.pi*7*tt)); env=np.minimum(1,tt*30)*np.minimum(1,(d-tt)*12)
save("marker",b*mod*env*0.7)
# soft tick (check)
tt=t(0.12); save("tick",(np.sin(2*np.pi*1500*tt)*0.5+np.sin(2*np.pi*2250*tt)*0.2)*np.exp(-tt*55)*0.6)
# chime end
tt=t(1.2); c=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f,a,k in [(1046.5,.4,3),(1318.5,.3,3.5),(1568,.25,4),(2093,.12,5)])
save("chime",c*np.minimum(1,tt*200)*0.55)
# music: warm pad + soft pluck, 84 bpm, F maj7 - Am7 - Dm9 - C, 10.5s
D=10.5; tt=t(D); m=np.zeros_like(tt); beat=60/84
chords=[[174.6,220,261.6,329.6],[220,261.6,329.6,392],[146.8,220,261.6,329.6],[130.8,196,261.6,329.6]]
bar=beat*4*0.75
for i in range(int(D/bar)+1):
    s=i*bar; ch=chords[i%4]; idx=(tt>=s)&(tt<s+bar+0.4)
    lt=tt[idx]-s; env=np.minimum(1,lt/0.35)*np.minimum(1,np.maximum(0,(bar+0.4-lt))/0.4)
    for f in ch: m[idx]+=0.06*env*(np.sin(2*np.pi*f*lt)+0.3*np.sin(2*np.pi*f*2.003*lt))
for j in range(int(D/(beat/2))):
    s=j*beat/2; ch=chords[int(s/bar)%4]; f=ch[[0,2,1,3,2,1,3,2][j%8]]*2
    idx=(tt>=s)&(tt<s+0.6); lt=tt[idx]-s; m[idx]+=0.05*np.sin(2*np.pi*f*lt)*np.exp(-lt*7)
m=lp(m,0.25); fade=np.minimum(1,tt/0.4)*np.minimum(1,(D-tt)/0.35)
save("music",m*fade*1.4)
