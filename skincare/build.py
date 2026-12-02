"""Builds index.html (HyperFrames composition) for the Derma Series 3-in-1 Trial Kit UGC ad."""
import json

W = json.load(open("words.json"))
TOTAL = 17.27
VID_END = 16.067          # end card starts here
B = [0, 2.0, 3.867, 5.367, 6.967, 8.067, 9.5, 10.8, 12.1, 14.067, 16.067]  # beat starts

# ---------- captions ----------
CHUNKS = [3, 4, 3, 1, 1, 3, 2, 3]
EMPH = {"skincare", "Dermakit", "wajib.", "Cleanser,", "lotion", "soothing", "balm.", "Comel", "travel."}
assert sum(CHUNKS) == len(W)
caps_html, caps_js, groups, i = [], [], [], 0
for n in CHUNKS:
    groups.append(W[i:i + n]); i += n
for gi, g in enumerate(groups):
    s = max(0.0, g[0]["s"] - 0.04)
    nxt = groups[gi + 1][0]["s"] - 0.04 if gi + 1 < len(groups) else VID_END
    e = min(nxt, g[-1]["e"] + 0.45)
    spans = "".join(
        f'<span id="c{gi}w{wi}" class="w{" emph" if w["w"] in EMPH else ""}">{w["w"]}</span>'
        for wi, w in enumerate(g))
    caps_html.append(f'<div id="cap{gi}" class="cap f-plus-jakarta-sans">{spans}</div>')
    caps_js.append({"id": f"cap{gi}", "s": round(s, 3), "e": round(e, 3),
                    "w": [[f"c{gi}w{wi}", w["s"], w["w"] in EMPH] for wi, w in enumerate(g)]})

SPARK = lambda i: f'<svg class="spark" id="sp{i}" viewBox="0 0 40 40" width="44" height="44"><path d="M20 0C21 13 27 19 40 20C27 21 21 27 20 40C19 27 13 21 0 20C13 19 19 13 20 0Z" fill="#fff"/></svg>'
FINGER = ('<svg viewBox="0 0 64 80" width="120" height="150"><path d="M26 6c0-3.3 2.7-6 6-6s6 2.7 6 6v26l14 4c5 1.4 8 6.4 7 11.5L55 68c-1 5-5.4 9-10.6 9H30c-3.3 0-6.4-1.6-8.4-4.3L8 54c-2-2.7-1.4-6.5 1.3-8.4 2.4-1.7 5.7-1.4 7.7.7L26 55z" '
          'fill="#fff" stroke="#1f2a3a" stroke-width="3" stroke-linejoin="round"/></svg>')

html = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<link rel="stylesheet" href="fonts/fonts.css">
<script src="vendor/gsap.min.js"></script>
<style>
:root{{--ivory:#FAF6F0;--blue:#2D6CB5;--sand:#E7C3AC;--red:#D9342B;--ink:#1F2A3A}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"F Plus Jakarta Sans",sans-serif}}
#ground{{position:absolute;inset:0;background:var(--ivory)}}
#cam{{position:absolute;inset:0;transform-origin:50% 45%}}
#stage{{position:absolute;inset:0;overflow:hidden}}
#stage video{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
#light{{position:absolute;inset:0;mix-blend-mode:soft-light;opacity:.5;
  background:radial-gradient(560px 640px at var(--lx,540px) var(--ly,640px),rgba(255,234,210,.85),rgba(255,234,210,0) 70%)}}
#glow{{position:absolute;inset:0;mix-blend-mode:screen;opacity:0;
  background:radial-gradient(900px 800px at 50% 45%,rgba(255,214,170,.55),rgba(255,214,170,0) 70%)}}
#vig{{position:absolute;inset:0;background:radial-gradient(130% 95% at 50% 45%,rgba(0,0,0,0) 58%,rgba(40,22,10,.32) 100%)}}
/* hook words behind speaker */
.bt{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;opacity:0;white-space:nowrap;line-height:.86;
  color:var(--ivory);text-shadow:0 14px 50px rgba(70,40,20,.28)}}
#bt1{{top:150px;font-size:270px;letter-spacing:10px}}
#bt2{{top:160px;font-size:236px;letter-spacing:2px;color:var(--blue)}}
/* serif emotional word */
.serif{{position:absolute;opacity:0;white-space:nowrap;color:#fff;text-shadow:0 8px 40px rgba(60,30,10,.35)}}
#wajib{{left:560px;top:250px;font-size:190px}}
#comel{{left:0;right:0;margin:0 auto;width:fit-content;top:230px;font-size:230px;color:#fff}}
.spark{{position:absolute;opacity:0}}
/* captions */
#captions{{position:absolute;left:0;right:0;top:1400px;height:130px}}
.cap{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;max-width:900px;text-align:center;opacity:0;
  font-size:66px;line-height:1.15;color:#fff;letter-spacing:-.5px;
  text-shadow:0 3px 0 rgba(0,0,0,.25),0 0 22px rgba(0,0,0,.45),0 2px 3px rgba(0,0,0,.55)}}
.w{{display:inline-block;margin:0 9px;color:rgba(255,255,255,.6)}}
.w.emph{{background:var(--blue);padding:2px 16px 8px;border-radius:16px;text-shadow:none;box-shadow:0 10px 26px rgba(20,40,80,.35)}}
/* reveal pill */
#kitpill{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;top:1255px;opacity:0;
  padding:16px 34px;border-radius:44px;background:rgba(250,246,240,.94);color:var(--ink);font-size:38px;
  box-shadow:0 18px 40px rgba(30,20,10,.25)}}
#kitpill b{{color:var(--blue)}}
/* 3-in-1 counter */
#count{{position:absolute;left:60px;top:250px;opacity:0;display:flex;align-items:flex-end;gap:18px}}
#count .num{{font-size:300px;line-height:.8;color:#fff;text-shadow:0 10px 40px rgba(40,25,10,.35)}}
#count .lab{{font-size:118px;line-height:.85;color:#fff;padding-bottom:6px;text-shadow:0 10px 40px rgba(40,25,10,.35)}}
#count .sub{{position:absolute;left:6px;top:262px;white-space:nowrap;font-size:36px;color:var(--ink);background:rgba(250,246,240,.92);
  padding:10px 24px;border-radius:30px}}
/* feature cards */
.card{{position:absolute;left:50px;top:240px;width:600px;opacity:0;padding:26px 32px 28px;border-radius:30px;
  background:rgba(250,246,240,.93);box-shadow:0 22px 50px rgba(40,25,10,.25);color:var(--ink)}}
.card .k{{display:inline-block;font-size:26px;letter-spacing:1px;color:#fff;background:var(--blue);padding:6px 16px;border-radius:20px}}
.card .t{{font-size:58px;line-height:1.0;margin-top:14px}}
.card .d{{font-size:30px;margin-top:12px;color:#5b6472}}
.card .d b{{color:var(--blue)}}
.ring{{position:absolute;width:120px;height:120px;border-radius:50%;border:6px solid #fff;opacity:0;box-shadow:0 0 24px rgba(255,255,255,.6)}}
.ring2{{position:absolute;width:120px;height:120px;border-radius:50%;border:4px solid var(--sand);opacity:0}}
.dot{{position:absolute;width:26px;height:26px;border-radius:50%;background:#fff;opacity:0;box-shadow:0 0 0 6px rgba(45,108,181,.55)}}
svg.lead{{position:absolute;left:0;top:0;overflow:visible;opacity:0}}
/* swatch tags */
.tag{{position:absolute;opacity:0;padding:12px 24px;border-radius:30px;background:rgba(250,246,240,.94);color:var(--ink);font-size:34px;
  white-space:nowrap;box-shadow:0 14px 30px rgba(40,25,10,.22)}}
.tag i{{font-style:normal;color:var(--blue)}}
/* size gauge (comel) */
#gauge{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;top:520px;opacity:0;padding:14px 30px;border-radius:34px;
  background:rgba(250,246,240,.94);font-size:36px;color:var(--ink);box-shadow:0 14px 30px rgba(40,25,10,.22)}}
#gauge b{{color:var(--blue)}}
/* weight counter (travel) */
#weight{{position:absolute;left:50px;top:250px;opacity:0;padding:20px 30px 24px;border-radius:30px;background:rgba(250,246,240,.94);
  color:var(--ink);box-shadow:0 18px 40px rgba(40,25,10,.25)}}
#weight .n{{font-size:120px;line-height:.9;color:var(--blue)}}
#weight .u{{font-size:34px;margin-top:6px}}
#plane{{position:absolute;left:0;top:0;opacity:0}}
/* CTA card */
#cta{{position:absolute;left:70px;top:1040px;width:940px;height:330px;opacity:0;border-radius:36px;background:var(--ivory);
  display:flex;align-items:center;gap:30px;padding:28px;box-shadow:0 30px 70px rgba(30,20,10,.35)}}
#cta img{{flex:0 0 220px;width:220px;height:274px;object-fit:cover;border-radius:24px}}
#cta .brand{{font-size:26px;letter-spacing:2px;color:var(--red)}}
#cta .name{{font-size:46px;line-height:1.02;color:var(--ink);margin:8px 0 18px}}
.btn{{display:inline-block;padding:18px 40px;border-radius:40px;background:var(--red);color:#fff;font-size:36px;box-shadow:0 12px 26px rgba(217,52,43,.35)}}
#finger{{position:absolute;left:640px;top:1330px;opacity:0}}
#tapring{{position:absolute;left:520px;top:1250px;width:140px;height:140px;border-radius:50%;border:6px solid var(--red);opacity:0}}
/* end card */
#end{{position:absolute;inset:0;background:var(--ivory);opacity:0}}
#end .bg{{position:absolute;inset:0;background:radial-gradient(800px 700px at 50% 40%,#fff 0%,rgba(255,255,255,0) 70%)}}
#end .hero{{position:absolute;left:190px;top:250px;width:700px;height:900px;object-fit:cover;border-radius:44px;box-shadow:0 40px 90px rgba(60,40,20,.28)}}
#end .tagl{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;top:1195px;font-size:96px;color:var(--ink);white-space:nowrap}}
#end .tagl em{{color:var(--blue)}}
#end .nm{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;top:1325px;font-size:34px;letter-spacing:1px;color:#5b6472}}
#end .btn{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;top:1395px}}
#flash{{position:absolute;inset:0;background:#fff;opacity:0}}
#prog{{position:absolute;left:0;bottom:0;height:8px;width:1080px;background:var(--blue);transform-origin:0 50%;opacity:.9}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
  <div id="ground" class="clip" data-start="0" data-duration="{TOTAL}"></div>
  <div id="cam">
    <div id="stage">
      <video id="vid" class="clip" src="footage.mp4" muted data-start="0" data-duration="{VID_END}"></video>
      <div id="light"></div>
      <div id="glow"></div>
      <div id="bt1" class="bt f-big-shoulders-display">SEMUA</div>
      <div id="bt2" class="bt f-big-shoulders-display">SKINCARE?</div>
      <video id="cut" class="clip" src="cut_hook.webm" muted data-start="0" data-duration="2.0"></video>
      <div id="vig"></div>
    </div>
  </div>
  <div id="wajib" class="serif f-instrument-serif">wajib.</div>
  {SPARK(0)}{SPARK(1)}{SPARK(2)}
  <div id="count"><span class="num f-big-shoulders-display" id="cnum">1</span><span class="lab f-big-shoulders-display">-IN-1<br>KIT</span>
    <span class="sub f-plus-jakarta-sans">Untuk kulit kering ke sangat kering</span></div>
  <div id="card1" class="card"><span class="k f-plus-jakarta-sans">STEP 1 · CLEANSE</span>
    <div class="t f-big-shoulders-display">BARRIER BALANCE CLEANSER</div><div class="d f-plus-jakarta-sans"><b>10 ml</b> · low pH · non-stripping</div></div>
  <div id="card2" class="card"><span class="k f-plus-jakarta-sans">STEP 2 · MOISTURISE</span>
    <div class="t f-big-shoulders-display">MOISTURE RESTORE LOTION</div><div class="d f-plus-jakarta-sans"><b>10 ml</b> · daily barrier support</div></div>
  <div id="card3" class="card"><span class="k f-plus-jakarta-sans">STEP 3 · SOOTHE</span>
    <div class="t f-big-shoulders-display">RAPID RELIEF BALM</div><div class="d f-plus-jakarta-sans"><b>5 g</b> · soothes &amp; calms irritation</div></div>
  <div id="r1" class="ring" style="left:318px;top:996px"></div><div id="r1b" class="ring2" style="left:318px;top:996px"></div>
  <div id="r2" class="ring" style="left:300px;top:930px"></div><div id="r2b" class="ring2" style="left:300px;top:930px"></div>
  <div id="r3" class="ring" style="left:760px;top:860px"></div><div id="r3b" class="ring2" style="left:760px;top:860px"></div>
  <svg id="ld1" class="lead" width="1080" height="1920"><path id="lp1" d="M300 560 C 330 760, 360 860, 378 996" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/></svg>
  <svg id="ld2" class="lead" width="1080" height="1920"><path id="lp2" d="M300 560 C 300 700, 330 820, 360 930" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/></svg>
  <svg id="ld3" class="lead" width="1080" height="1920"><path id="lp3" d="M560 560 C 700 640, 790 740, 820 860" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round"/></svg>
  <div id="d1" class="dot" style="left:257px;top:947px"></div><div id="t1" class="tag f-plus-jakarta-sans" style="left:60px;top:840px"><i>Gel</i> · cleanse</div>
  <div id="d2" class="dot" style="left:527px;top:1081px"></div><div id="t2" class="tag f-plus-jakarta-sans" style="left:600px;top:930px"><i>Lotion</i> · moisturise</div>
  <div id="d3" class="dot" style="left:610px;top:1230px"></div><div id="t3" class="tag f-plus-jakarta-sans" style="left:660px;top:1240px"><i>Balm</i> · soothe</div>
  <div id="comel" class="serif f-instrument-serif">comel.</div>
  {SPARK(3)}{SPARK(4)}{SPARK(5)}
  <div id="gauge" class="f-plus-jakarta-sans">Kotak cuma <b>7 × 8.5 cm</b></div>
  <div id="weight"><div class="n f-big-shoulders-display"><span id="wnum">0</span> g</div><div class="u f-plus-jakarta-sans">satu kit, ringan untuk travel</div></div>
  <div id="captions">{''.join(caps_html)}</div>
  <div id="cta"><img src="img/box.jpg"><div class="info"><div class="brand f-plus-jakarta-sans">THE PASTELS SHOP</div>
    <div class="name f-big-shoulders-display">DERMA SERIES<br>3-IN-1 TRIAL KIT</div><span id="ctabtn" class="btn f-plus-jakarta-sans">Sesuai bawa travel!</span></div></div>
  <div id="tapring"></div>
  <div id="finger">{FINGER}</div>
  <div id="end" class="clip" data-start="{VID_END - 0.2}" data-duration="{round(TOTAL - VID_END + 0.2, 3)}">
    <div class="bg"></div><img class="hero" src="img/hero.jpg">
    <div class="tagl f-instrument-serif">Rutin barrier, <em>saiz travel.</em></div>
    <div class="nm f-plus-jakarta-sans">DERMA SERIES · 3-IN-1 TRIAL KIT</div>
    <span id="endbtn" class="btn f-plus-jakarta-sans">Sesuai bawa travel!</span>
  </div>
  <div id="flash"></div>
  <div id="prog"></div>
  <audio id="mix" class="clip" src="audio/mix.wav" data-start="0" data-duration="{TOTAL}" data-volume="1"></audio>
</div>
<script>
const FPS = 30, F = n => n / FPS;
const E = {{ land:"power3.out", soft:"power2.out", snap:"expo.out", settle:"back.out(1.15)", exit:"power2.in", throw:"power4.in", move:"power2.inOut" }};
const T = {json.dumps(TOTAL)}, B = {json.dumps(B)};
gsap.defaults({{ lazy:false }});
const tl = gsap.timeline({{ paused: true }});
tl.set({{}}, {{}}, T);

// ---------- camera: hook snap + punch-ins (>= 2s apart) ----------
tl.fromTo("#cam", {{scale:1.12}}, {{scale:1, duration:F(10), ease:E.snap}}, 0);
const punch = [[3.26,1.06],[5.37,1.05],[8.75,1.05],[10.92,1.06],[12.97,1.05]];
punch.forEach(([t,s])=>{{
  tl.to("#cam", {{scale:s, duration:F(7), ease:E.snap}}, t);
  tl.to("#cam", {{scale:1, duration:F(16), ease:E.move}}, t+0.75);
}});
// key light follows each shot
const lights = [[0,540,520],[2.0,420,800],[3.867,560,760],[5.367,560,1000],[6.967,400,900],[8.067,760,880],[9.5,480,1050],[10.8,560,1000],[12.1,560,800],[14.067,560,900]];
lights.forEach(([t,x,y])=>tl.set("#light", {{"--lx":x+"px","--ly":y+"px"}}, t));

// ---------- HOOK ----------
tl.fromTo("#flash", {{opacity:1}}, {{opacity:0, duration:F(8), ease:E.exit}}, 0);
tl.fromTo("#bt1", {{opacity:0, scale:1.8, y:-30}}, {{opacity:1, scale:1, y:0, duration:F(8), ease:E.snap}}, 0.98);
tl.to("#bt1", {{opacity:0, y:-80, duration:F(5), ease:E.throw}}, 1.42);
tl.fromTo("#bt2", {{opacity:0, scale:1.7}}, {{opacity:1, scale:1, duration:F(8), ease:E.snap}}, 1.50);
tl.to("#bt1", {{y:-14, duration:0.4, ease:"none"}}, 1.02);
tl.to("#bt2", {{opacity:0, y:-60, duration:F(5), ease:E.throw}}, 1.78);

// ---------- REVEAL ----------
tl.fromTo("#flash", {{opacity:.85}}, {{opacity:0, duration:F(9), ease:E.exit, immediateRender:false}}, 2.0);
tl.fromTo("#glow", {{opacity:.9}}, {{opacity:.25, duration:1.2, ease:E.soft}}, 2.0);
tl.to("#glow", {{opacity:0, duration:F(6), ease:E.exit}}, 3.70);
tl.fromTo("#wajib", {{opacity:0, scale:1.6, x:40}}, {{opacity:1, scale:1, x:0, duration:F(9), ease:E.snap}}, 3.24);
tl.to("#wajib", {{opacity:0, y:-40, duration:F(5), ease:E.exit}}, 3.58);
[[0,600,250],[1,960,300],[2,900,470]].forEach(([i,x,y],k)=>{{
  tl.set("#sp"+i, {{left:x, top:y}}, 0);
  tl.fromTo("#sp"+i, {{opacity:0, scale:.4, rotation:0}}, {{opacity:1, scale:1, rotation:90, duration:F(8), ease:E.land}}, 3.30+k*0.08);
  tl.to("#sp"+i, {{opacity:0, scale:.5, duration:F(5), ease:E.exit}}, 3.62+k*0.04);
}});

// ---------- 3-IN-1 counter ----------
tl.fromTo("#count", {{opacity:0, x:-120}}, {{opacity:1, x:0, duration:F(10), ease:E.land}}, 3.90);
[[4.15,"1"],[4.40,"2"],[4.65,"3"]].forEach(([t,v])=>{{
  tl.set("#cnum", {{textContent:v}}, t);
  tl.fromTo("#cnum", {{scale:1.25}}, {{scale:1, duration:F(6), ease:E.snap, immediateRender:false}}, t);
}});
tl.to("#count", {{opacity:0, x:-80, duration:F(6), ease:E.exit}}, 5.05);

// ---------- feature callouts ----------
function feature(card, ring, ringb, lead, path, t0, t1){{
  tl.fromTo(card, {{opacity:0, x:-140}}, {{opacity:1, x:0, duration:F(11), ease:E.land}}, t0);
  tl.set(lead, {{opacity:1}}, t0+0.15);
  const len = document.querySelector(path).getTotalLength();
  tl.fromTo(path, {{strokeDasharray:len, strokeDashoffset:len}}, {{strokeDashoffset:0, duration:F(10), ease:E.land}}, t0+0.15);
  tl.fromTo(ring, {{opacity:0, scale:1.8}}, {{opacity:1, scale:1, duration:F(8), ease:E.snap}}, t0+0.45);
  tl.fromTo(ringb, {{opacity:.9, scale:1}}, {{opacity:0, scale:1.9, duration:F(18), ease:E.soft, immediateRender:false}}, t0+0.6);
  tl.fromTo(ringb, {{opacity:.9, scale:1}}, {{opacity:0, scale:1.9, duration:F(18), ease:E.soft, immediateRender:false}}, t0+1.05);
  tl.to([card, ring, lead], {{opacity:0, duration:F(6), ease:E.exit}}, t1-F(10));
  tl.to(card, {{x:-80, duration:F(6), ease:E.exit}}, t1-F(10));
}}
feature("#card1","#r1","#r1b","#ld1","#lp1", 5.42, 6.967);
feature("#card2","#r2","#r2b","#ld2","#lp2", 7.02, 8.067);
feature("#card3","#r3","#r3b","#ld3","#lp3", 8.12, 9.5);

// ---------- swatch tags ----------
[["#d1","#t1",9.72,-1],["#d2","#t2",9.92,1],["#d3","#t3",10.12,1]].forEach(([d,tg,t,dir])=>{{
  tl.fromTo(d, {{opacity:0, scale:2.2}}, {{opacity:1, scale:1, duration:F(7), ease:E.snap}}, t);
  tl.fromTo(tg, {{opacity:0, x:120*dir}}, {{opacity:1, x:0, duration:F(10), ease:E.land}}, t+0.04);
  tl.to([d,tg], {{opacity:0, duration:F(6), ease:E.exit}}, 10.48);
}});

// ---------- comel + size gauge ----------
tl.fromTo("#comel", {{opacity:0, scale:1.7}}, {{opacity:1, scale:1, duration:F(9), ease:E.settle}}, 10.90);
[[3,240,250],[4,820,230],[5,760,440]].forEach(([i,x,y],k)=>{{
  tl.set("#sp"+i, {{left:x, top:y}}, 0);
  tl.fromTo("#sp"+i, {{opacity:0, scale:.4, rotation:0}}, {{opacity:1, scale:1.1, rotation:90, duration:F(8), ease:E.land}}, 10.95+k*0.09);
  tl.to("#sp"+i, {{opacity:0, scale:.5, duration:F(8), ease:E.exit}}, 11.55+k*0.06);
}});
tl.fromTo("#gauge", {{opacity:0, y:50}}, {{opacity:1, y:0, duration:F(10), ease:E.land}}, 11.25);
tl.to(["#comel","#gauge"], {{opacity:0, y:-40, duration:F(6), ease:E.exit}}, 11.78);

// ---------- weight counter ----------
tl.fromTo("#weight", {{opacity:0, x:-140}}, {{opacity:1, x:0, duration:F(11), ease:E.land}}, 12.40);
const wv = {{v:0}};
tl.to(wv, {{v:78, duration:0.72, ease:"power2.out", onUpdate:()=>{{document.getElementById("wnum").textContent="≈ "+Math.round(wv.v);}}}}, 12.52);
tl.to("#weight", {{opacity:0, x:-80, duration:F(6), ease:E.exit}}, 13.74);

// ---------- CTA ----------
tl.fromTo("#cta", {{opacity:0, y:-420}}, {{opacity:1, y:0, duration:F(12), ease:E.settle}}, 14.40);
tl.to("#stage", {{filter:"blur(10px) brightness(.85)", duration:0.3, ease:E.soft}}, 14.40);
tl.fromTo("#finger", {{opacity:0, x:160, y:200}}, {{opacity:1, x:0, y:0, duration:F(12), ease:E.land}}, 14.70);
tl.to("#finger", {{scale:.86, duration:F(4), ease:E.exit}}, 15.03);
tl.to("#finger", {{scale:1, duration:F(6), ease:E.land}}, 15.16);
tl.to("#ctabtn", {{scale:.93, duration:F(4), ease:E.exit}}, 15.03);
tl.to("#ctabtn", {{scale:1, duration:F(6), ease:E.land}}, 15.16);
tl.fromTo("#tapring", {{opacity:1, scale:.6}}, {{opacity:0, scale:1.9, duration:F(16), ease:E.soft, immediateRender:false}}, 15.05);
tl.to(["#cta","#finger"], {{opacity:0, y:-60, duration:F(6), ease:E.throw}}, 15.86);

// ---------- END CARD ----------
tl.fromTo("#end", {{opacity:0}}, {{opacity:1, duration:F(6), ease:E.soft}}, {VID_END - 0.1});
tl.fromTo("#end .hero", {{y:120, scale:1.08}}, {{y:0, scale:1, duration:F(14), ease:E.land}}, {VID_END - 0.1});
tl.fromTo("#end .tagl", {{opacity:0, y:50}}, {{opacity:1, y:0, duration:F(11), ease:E.land}}, {VID_END + 0.12});
tl.fromTo("#end .nm", {{opacity:0, y:30}}, {{opacity:1, y:0, duration:F(10), ease:E.land}}, {VID_END + 0.22});
tl.fromTo("#endbtn", {{opacity:0, y:40}}, {{opacity:1, y:0, duration:F(10), ease:E.land}}, {VID_END + 0.32});
tl.to("#endbtn", {{scale:1.05, duration:F(6), ease:E.move, yoyo:true, repeat:1}}, {VID_END + 0.70});

// ---------- captions (karaoke) ----------
const CAPS = {json.dumps(caps_js)};
CAPS.forEach(c=>{{
  tl.fromTo("#"+c.id, {{opacity:0, y:26}}, {{opacity:1, y:0, duration:F(6), ease:E.land}}, c.s);
  c.w.forEach(([id,t,emph])=>{{
    tl.to("#"+id, {{color:"#ffffff", duration:F(2), ease:"none"}}, t);
    tl.fromTo("#"+id, {{scale:emph?1.28:1.18}}, {{scale:1, duration:F(7), ease:E.snap, immediateRender:false}}, t);
  }});
  tl.to("#"+c.id, {{opacity:0, y:-16, duration:F(5), ease:E.exit}}, c.e - F(5));
  tl.set("#"+c.id, {{opacity:0}}, c.e);
}});

// ---------- progress bar ----------
tl.fromTo("#prog", {{scaleX:0}}, {{scaleX:1, duration:T, ease:"none"}}, 0);

window.__timelines = window.__timelines || {{}};
window.__timelines['main'] = tl;
</script>
</body>
</html>
"""
open("index.html", "w").write(html)
print("ok", len(caps_js), "caption chunks")
