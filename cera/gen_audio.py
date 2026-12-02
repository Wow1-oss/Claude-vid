import numpy as np, soundfile as sf
SR=44100; rng=np.random.default_rng(11)
def t(d): return np.arange(int(SR*d))/SR
def lp(x,k):
    y=np.zeros_like(x)
    for i in range(1,len(x)): y[i]=y[i-1]+k*(x[i]-y[i-1])
    return y
def norm(x,p=0.9): return x/(np.abs(x).max()+1e-9)*p
def save(n,x): sf.write(f"audio/{n}.wav",np.stack([x,x],1).astype(np.float32),SR)
# water drop: fast upward sine sweep
tt=t(0.18); f=600+1400*(tt/0.18)**0.5; save("drop",norm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*28),0.8))
# sparkle: high bell cluster
tt=t(0.9); sp=np.zeros(len(tt))
for i,fr in enumerate([2637,3136,3520,4186,3951]):
    d=int(i*0.045*SR); sp[d:]+=np.sin(2*np.pi*fr*tt[:len(tt)-d])*np.exp(-tt[:len(tt)-d]*6)
save("sparkle",norm(sp,0.5))
# music: soft pastel pop, 100 bpm, Cmaj7 Am7 Fmaj7 G6, marimba-ish plucks
BPM=100; B=60/BPM; DUR=10.0; N=int(SR*DUR); m=np.zeros(N)
def mid(n): return 440*2**((n-69)/12)
chords=[[48,52,55,59],[45,48,52,55],[41,45,48,52],[43,47,50,52]]
bar=4*B
def add(s0,x):
    n=min(len(x),N-s0)
    if n>0: m[s0:s0+n]+=x[:n]
for k in range(int(DUR/bar)+1):
    c=chords[k%4]; s0=int(k*bar*SR); tt=t(bar)
    for p in c:  # pad
        fr=mid(p+12); add(s0,(np.sin(2*np.pi*fr*tt)+0.2*np.sin(2*np.pi*2*fr*tt))*np.minimum(tt/0.25,1)*np.exp(-tt*0.35)*0.035)
    add(s0,np.sin(2*np.pi*mid(c[0]-12)*tt)*np.exp(-tt*0.5)*0.13)
    for e in range(8):  # pluck arpeggio 8ths
        p=c[[0,2,1,3,2,1,3,2][e]]+24; tp=t(0.35); fr=mid(p)
        add(s0+int(e*B/2*SR),(np.sin(2*np.pi*fr*tp)+0.3*np.sin(2*np.pi*4*fr*tp)*np.exp(-tp*30))*np.exp(-tp*9)*0.05)
for b in range(int(DUR/B)+1):
    s0=int(b*B*SR)
    if b%2==0:
        tt=t(0.28); f=52+60*np.exp(-tt*30); add(s0,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*10)*0.28)
    else:
        n=int(0.12*SR); add(s0,lp(rng.standard_normal(n),0.4)*np.exp(-np.arange(n)/SR*28)*0.09)
    for h in (0,0.5):
        n=int(0.035*SR); nz=rng.standard_normal(n); add(int((b+h)*B*SR),(nz-lp(nz,0.5))*np.exp(-np.arange(n)/SR*90)*0.04)
g=np.ones(N)
# intro filtered feel: low gain first 0.1s
g[:int(0.05*SR)]=np.linspace(0,1,int(0.05*SR))
# silence before punch "Ringan" P=8.28
P=8.28; a,b_=int((P-0.4)*SR),int((P-0.32)*SR); g[a:b_]=np.linspace(1,0,b_-a); g[b_:int(P*SR)]=0
fe=int(0.3*SR); g[-fe:]*=np.linspace(1,0,fe)
sf.write("audio/music.wav",np.stack([norm(m*g,0.8)]*2,1).astype(np.float32),SR)
print("ok")
