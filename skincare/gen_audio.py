"""Original SFX + music bed (generated here, royalty-free) and the final mix -> audio/mix.wav"""
import numpy as np, soundfile as sf, json, subprocess
SR=48000; TOTAL=17.27; N=int(SR*TOTAL); rng=np.random.default_rng(11)
def t(d): return np.arange(int(SR*d))/SR
def lp(x,k):
    y=np.empty_like(x); acc=0.0
    for i,v in enumerate(x): acc+=k*(v-acc); y[i]=acc
    return y
def norm(x,p=0.9): return x/(np.abs(x).max()+1e-9)*p
def noise(d): return rng.standard_normal(int(SR*d))
def whoosh(d=0.45,b=0.22):
    n=noise(d); x=lp(n,b)-lp(n,0.02); e=np.sin(np.pi*np.clip(t(d)/d,0,1))**2; return norm(x*e,0.8)
S={}
S["whoosh"]=whoosh(0.5); S["swish"]=whoosh(0.28,0.35)
tt=t(0.45); f=60+80*np.exp(-tt*28); S["hit"]=norm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*8)+0.15*lp(noise(0.45),0.3)*np.exp(-tt*40),0.9)
tt=t(1.2); f=45+50*np.exp(-tt*12); S["boom"]=norm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*3.2),0.9)
tt=t(0.1); f=1100-600*tt/0.1; S["pop"]=norm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*40),0.8)
tt=t(0.03); S["tick"]=norm(np.sin(2*np.pi*2600*tt)*np.exp(-tt*220),0.7)
tt=t(0.06); S["click"]=norm((np.sin(2*np.pi*1900*tt)+0.4*noise(0.06))*np.exp(-tt*130),0.8)
tt=t(1.4); ch=np.zeros(len(tt))
for i,fr in enumerate([1318.5,1760,2217.5,2637]):
    d=int(i*0.06*SR); ch[d:]+=np.sin(2*np.pi*fr*tt[:len(tt)-d])*np.exp(-tt[:len(tt)-d]*3.2)
S["chime"]=norm(ch,0.6)
tt=t(0.5); sp=np.zeros(len(tt))
for i,fr in enumerate([3520,4186,4699,5274]):
    d=int(i*0.05*SR); sp[d:]+=np.sin(2*np.pi*fr*tt[:len(tt)-d])*np.exp(-tt[:len(tt)-d]*9)
S["sparkle"]=norm(sp,0.5)
d=0.6; tt=t(d); f=300+1400*(tt/d)**2
S["riser"]=norm(np.sin(2*np.pi*np.cumsum(f)/SR)*(tt/d)**2*0.4+lp(noise(d),0.3)*(tt/d)**3*0.6,0.6)
SFX=json.load(open("sfx.json"))
sfx=np.zeros(N)
for name,at,vol in SFX:
    x=S[name]; i=int(at*SR); n=min(len(x),N-i); sfx[i:i+n]+=x[:n]*vol
# ---- music: warm, airy, 100 bpm. Cmaj9 - Am9 - Fmaj7 - G6
B=60/100; bar=4*B; m=np.zeros(N)
def mid(n): return 440*2**((n-69)/12)
chords=[[48,55,62,64,71],[45,52,59,60,67],[41,48,55,57,64],[43,50,57,59,64]]
for k in range(int(TOTAL/bar)+2):
    c=chords[k%4]; s0=int(k*bar*SR)
    if s0>=N: break
    n=min(int(bar*SR*1.1),N-s0); tt=np.arange(n)/SR
    pad=sum(np.sin(2*np.pi*mid(p+12)*tt+0.3*np.sin(2*np.pi*0.3*tt)) for p in c[1:])
    m[s0:s0+n]+=pad*0.018*np.minimum(1,tt/0.4)*np.exp(-tt*0.25)
    m[s0:s0+n]+=np.sin(2*np.pi*mid(c[0]-12)*tt)*0.10*np.exp(-tt*0.5)
    for j in range(8):  # pluck arpeggio, 8th notes
        s1=s0+int(j*B/2*SR); n1=min(int(0.6*SR),N-s1)
        if n1<=0: break
        p=c[[1,2,3,4,3,2,4,3][j]]+12; tt1=np.arange(n1)/SR; fr=mid(p)
        m[s1:s1+n1]+=(np.sin(2*np.pi*fr*tt1)+0.3*np.sin(4*np.pi*fr*tt1))*np.exp(-tt1*7)*0.05
for b in range(int(TOTAL/B)+1):
    s0=int(b*B*SR)
    if s0>=N or b<4: continue
    if b%2==0:
        n=min(int(0.3*SR),N-s0); tt=np.arange(n)/SR; f=48+60*np.exp(-tt*30)
        m[s0:s0+n]+=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*10)*0.22
    s1=int((b+0.5)*B*SR); n=min(int(0.035*SR),N-s1)
    if n>0:
        nz=rng.standard_normal(n); nz=nz-lp(nz,0.5); m[s1:s1+n]+=nz*np.exp(-np.arange(n)/SR*100)*0.03
m=norm(m,0.8)
# ---- duck music under voice
voice,_=sf.read("audio/voice.wav"); amb,_=sf.read("audio/ambient.wav")
win=int(0.05*SR); env=np.sqrt(np.convolve(voice**2,np.ones(win)/win,"same"))
speak=(env>0.01).astype(float)
k=int(0.15*SR); speak=np.convolve(speak,np.ones(k)/k,"same").clip(0,1)
g=1-0.55*speak                       # ~ -7 dB while speaking
fi=int(0.25*SR); g[:fi]*=np.linspace(0.3,1,fi)
fo=int(0.35*SR); g[-fo:]*=np.linspace(1,0.2,fo)
mix=voice*1.0+amb*0.25+m*0.20*g+sfx*0.16
mix=np.stack([mix,mix],1)
sf.write("work/premix.wav",mix.astype(np.float32),SR)
# loudnorm two-pass to -14 LUFS, TP -1.5
r=subprocess.run(["ffmpeg","-hide_banner","-i","work/premix.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-"],capture_output=True,text=True).stderr
j=json.loads(r[r.rindex("{"):r.rindex("}")+1])
af=f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(["ffmpeg","-v","error","-y","-i","work/premix.wav","-af",af,"-ar","48000","audio/mix.wav"],check=True)
print("mix ok", j["input_i"])
