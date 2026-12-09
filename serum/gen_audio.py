import numpy as np, soundfile as sf
SR=44100; rng=np.random.default_rng(7)
def t(d): return np.arange(int(SR*d))/SR
def env(n,a=0.005,r=None):
    e=np.ones(n); na=max(1,int(a*SR)); e[:na]=np.linspace(0,1,na)
    if r: nr=int(r*SR); e[-nr:]*=np.linspace(1,0,nr)
    return e
def lp(x,k): # simple one-pole lowpass
    y=np.zeros_like(x); a=k
    for i in range(1,len(x)): y[i]=y[i-1]+a*(x[i]-y[i-1])
    return y
def norm(x,p=0.9): return x/(np.abs(x).max()+1e-9)*p
def save(n,x): sf.write(f"audio/{n}.wav",np.stack([x,x],1).astype(np.float32),SR)
def noise(d): return rng.standard_normal(int(SR*d))
# whoosh: filtered noise swell
def whoosh(d=0.45,bright=0.25):
    n=noise(d); x=lp(n,bright)-lp(n,0.02); tt=t(d)
    e=np.sin(np.pi*np.clip(tt/d,0,1))**2
    return norm(x*e,0.8)
save("whoosh",whoosh(0.45)); save("swish",whoosh(0.25,0.4))
# hit/thump
tt=t(0.5); f=55+90*np.exp(-tt*25); hit=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*7)+0.3*lp(noise(0.5),0.3)*np.exp(-tt*40)
save("hit",norm(hit,0.95))
# boom (reveal)
tt=t(1.4); f=42+60*np.exp(-tt*12); boom=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.8)
shim=sum(np.sin(2*np.pi*fr*tt)*np.exp(-tt*(2.5+i)) for i,fr in enumerate([1568,2093,2637,3136]))*0.12
save("boom",norm(boom+shim+0.2*lp(noise(1.4),0.2)*np.exp(-tt*9),0.95))
# pop
tt=t(0.12); f=900-500*tt/0.12; pop=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*35); save("pop",norm(pop,0.8))
# tick / click
tt=t(0.03); save("tick",norm(np.sin(2*np.pi*2400*tt)*np.exp(-tt*200),0.7))
tt=t(0.06); save("click",norm((np.sin(2*np.pi*1800*tt)+0.5*noise(0.06))*np.exp(-tt*120),0.8))
# chime
tt=t(1.2); ch=np.zeros(len(tt))
for i,fr in enumerate([1318.5,1568,2093]):
    d=int(i*0.07*SR); s=np.sin(2*np.pi*fr*tt[:len(tt)-d])*np.exp(-tt[:len(tt)-d]*3.5); ch[d:]+=s
save("chime",norm(ch,0.6))
# error buzz (serba tak kena)
tt=t(0.35); bz=np.sign(np.sin(2*np.pi*140*tt))*0.5+np.sin(2*np.pi*147*tt)*0.5; bz=lp(bz,0.15)*env(len(tt),0.005,0.08)
save("buzz",norm(bz,0.6))
# riser
d=0.6; tt=t(d); f=300+1500*(tt/d)**2; rs=np.sin(2*np.pi*np.cumsum(f)/SR)*(tt/d)**2*0.4+lp(noise(d),0.3)*(tt/d)**3*0.6
save("riser",norm(rs,0.6))

# sparkle (shimmer for product/glow)
tt=t(0.9); sp=np.zeros(len(tt))
for i,fr in enumerate([2637,3136,3520,4186,3136]):
    d=int(i*0.045*SR); sp[d:]+=np.sin(2*np.pi*fr*tt[:len(tt)-d])*np.exp(-tt[:len(tt)-d]*6)
save("sparkle",norm(sp,0.5))
# soft drop (droplet)
tt=t(0.18); f=500+1400*(tt/0.18); dr=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*28); save("drop",norm(dr,0.7))

BPM=92; B=60/BPM; DUR=26.6; N=int(SR*DUR); m=np.zeros(N)
def mid(n): return 440*2**((n-69)/12)
chords=[[48,52,55,59],[45,48,52,55],[41,45,48,52],[43,47,50,55]]
bar=4*B
for k in range(int(DUR/bar)+1):
    c=chords[k%4]; s0=int(k*bar*SR); n=min(int(bar*SR),N-s0)
    if n<=0: break
    tt=np.arange(n)/SR
    for p in c:
        fr=mid(p+12)
        tone=(np.sin(2*np.pi*fr*tt)+0.3*np.sin(2*np.pi*2*fr*tt)+0.08*np.sin(2*np.pi*3*fr*tt))
        m[s0:s0+n]+=tone*np.exp(-tt*0.5)*0.055*(1+0.12*np.sin(2*np.pi*4*tt))
    fr=mid(c[0]-12); m[s0:s0+n]+=np.sin(2*np.pi*fr*tt)*0.12*np.exp(-tt*0.35)
    # pluck arp
    for j,p in enumerate([c[0]+24,c[2]+24,c[1]+24,c[3]+24]*2):
        s1=s0+int(j*B/2*SR); nn=min(int(0.4*SR),N-s1)
        if nn>0:
            t2=np.arange(nn)/SR; m[s1:s1+nn]+=np.sin(2*np.pi*mid(p)*t2)*np.exp(-t2*9)*0.035
for b in range(int(DUR/B)+1):
    s0=int(b*B*SR)
    if s0>=N: break
    if b%2==0:
        n=min(int(0.3*SR),N-s0); tt=np.arange(n)/SR; f=50+70*np.exp(-tt*30)
        m[s0:s0+n]+=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*9)*0.3
    else:
        n=min(int(0.15*SR),N-s0); tt=np.arange(n)/SR
        m[s0:s0+n]+=lp(rng.standard_normal(n),0.35)*np.exp(-tt*25)*0.1
    for h in (0,0.5):
        s1=int((b+h)*B*SR); n=min(int(0.04*SR),N-s1)
        if n>0:
            nz=rng.standard_normal(n); nz=nz-lp(nz,0.5); m[s1:s1+n]+=nz*np.exp(-np.arange(n)/SR*90)*0.04
g=np.ones(N)
def dip(p):  # silence before punch P
    a,b_=int((p-0.42)*SR),int((p-0.34)*SR); g[a:b_]=np.minimum(g[a:b_],np.linspace(1,0,b_-a)); g[b_:int(p*SR)]=0
dip(10.86); dip(24.10)
fe=int(0.3*SR); g[-fe:]*=np.linspace(1,0,fe)
sf.write("audio/music.wav",np.stack([norm(m*g,0.8)]*2,1).astype(np.float32),SR)
print("ok")
