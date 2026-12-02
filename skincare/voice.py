# Assemble voice + ambient tracks and word timings on the output timeline.
import numpy as np, soundfile as sf, json
SR=48000; TOTAL=17.27
vB,_=sf.read("work/vB.wav"); vA,_=sf.read("work/vA.wav")
V=[(0.00,2.45,0.0),(2.55,4.10,2.467),(4.10,4.74,5.467),(4.76,5.30,7.067),(5.30,6.40,8.167),(6.95,7.95,10.85),(8.05,10.03,12.10)]
out=np.zeros(int(SR*TOTAL))
def place(buf,src,s,e,t,fade=0.012):
    a=src[int(s*SR):int(e*SR)].copy(); n=int(fade*SR)
    a[:n]*=np.linspace(0,1,n); a[-n:]*=np.linspace(1,0,n)
    i=int(t*SR); buf[i:i+len(a)]+=a[:len(buf)-i]
for s,e,t in V: place(out,vB,s,e,t)
sf.write("audio/voice.wav",out.astype(np.float32),SR)
# ambient: clipA natural sound under product beats (b03-b06, b10)
amb=np.zeros_like(out)
for s,e,t in [(0.80,2.00,4.167),(2.10,3.70,5.367),(3.90,5.00,6.967),(6.00,8.0,14.067)]:
    place(amb,vA,s,e,t,0.05)
sf.write("audio/ambient.wav",amb.astype(np.float32),SR)
W=json.load(open("src/words_raw.json"))["clipB"]["words"]
FIX={"Cleanser,":(4.14,4.72),"lotion":(4.80,5.26),"dengan":(5.32,5.56),"soothing":(5.56,5.88),"balm.":(5.88,6.30),"Dermakit":(2.62,3.10)}
for w in W:
    if w["w"] in FIX: w["s"],w["e"]=FIX[w["w"]]
words=[]
for w in W:
    for s,e,t in V:
        if w["s"]>=s-0.05 and w["e"]<=e+0.08:
            words.append({"w":w["w"],"s":round(w["s"]-s+t,3),"e":round(min(w["e"],e)-s+t,3)}); break
    else: print("unplaced",w)
json.dump(words,open("words.json","w"),ensure_ascii=False,indent=0)
for w in words: print(w)
