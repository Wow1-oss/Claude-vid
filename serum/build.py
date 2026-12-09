"""Builds index.html (HyperFrames composition) for the Innisfree serum UGC edit."""
import json

W = json.load(open("words.json"))
TOTAL = 26.53
CHUNKS = [2, 2, 2, 1, 2,            # hook (word pop)
          2, 3, 3, 1, 2, 2, 3, 2, 2, 2,
          3, 3, 2, 3, 3, 2, 2, 2, 2,
          2, 1, 3, 3, 3,
          2, 3, 3]
HOOK_N = 5          # first 5 groups = word-pop hook
SPECIAL = set()
EMPH = {5, 7, 8, 17, 20, 21, 26, 29, 32, 33, 35, 36, 39, 44, 46, 49, 51, 53, 54, 61, 63, 64, 72}
assert sum(CHUNKS) == len(W), (sum(CHUNKS), len(W))

groups, i = [], 0
for n in CHUNKS:
    groups.append(list(range(i, i + n))); i += n

caps_html, caps_js = [], []
for gi, g in enumerate(groups):
    s = W[g[0]]["s"] - 0.04
    nxt = W[groups[gi + 1][0]]["s"] - 0.04 if gi + 1 < len(groups) else TOTAL
    e = min(nxt, W[g[-1]]["e"] + 0.45)
    kind = "hook" if gi < HOOK_N else ("cta" if gi in SPECIAL else "body")
    spans = []
    for wi in g:
        cls = "w em f-winky-rough" if wi in EMPH else "w"
        spans.append(f'<span id="w{wi}" class="{cls}">{W[wi]["w"]}</span>')
    caps_html.append(f'<div id="cap{gi}" class="cap {kind}"><div class="pill">{"".join(spans)}</div></div>')
    caps_js.append({"id": f"cap{gi}", "s": round(s, 2), "e": round(e, 2), "k": kind,
                    "w": [[f"w{wi}", round(W[wi]["s"], 2), wi in EMPH] for wi in g]})

CX = [80, 250, 430, 610, 800, 940, 160, 520, 700, 880, 330, 60]
CAPSULES = "".join(f'<div class="capsule" id="cp{k}" style="left:{x}px;top:-220px"></div>' for k, x in enumerate(CX))
DAYS = "".join(f'<div class="day" id="d{k}"><span>{k + 1}</span></div>' for k in range(7))

BASKET = ('<svg viewBox="0 0 48 48" width="70" height="70" style="flex:0 0 70px"><path d="M8 18h32l-3.5 20a3 3 0 0 1-3 2.5h-19a3 3 0 0 1-3-2.5z" '
          'fill="#3a2219"/><path d="M16 18l6-10M32 18l-6-10" stroke="#3a2219" stroke-width="3.5" stroke-linecap="round" fill="none"/>'
          '<path d="M18 26v8M24 26v8M30 26v8" stroke="#ffd23f" stroke-width="3" stroke-linecap="round"/></svg>')
DROP = ('<svg viewBox="0 0 40 40" width="56" height="56" style="flex:0 0 56px"><path d="M20 4C14 13 9 19 9 25a11 11 0 0 0 22 0c0-6-5-12-11-21z" fill="#f2a23a"/>'
        '<path d="M15 26a5 5 0 0 0 5 5" stroke="#fff6ee" stroke-width="3" fill="none" stroke-linecap="round"/></svg>')
FEATHER = ('<svg viewBox="0 0 40 40" width="56" height="56" style="flex:0 0 56px"><path d="M33 6C20 7 11 16 10 29l-3 6 3-1c13-1 22-10 23-28z" fill="#f4b6c2"/>'
           '<path d="M8 34L26 14" stroke="#3a2219" stroke-width="2.5" stroke-linecap="round"/></svg>')
TICK = ('<svg viewBox="0 0 40 40" width="54" height="54" style="flex:0 0 54px"><circle cx="20" cy="20" r="18" fill="#5fae7a"/>'
        '<path d="M11 21l6 6 12-13" stroke="#fff" stroke-width="4.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
UP = ('<svg viewBox="0 0 40 40" width="60" height="60" style="flex:0 0 60px"><path d="M20 5l13 15h-8v15H15V20H7z" fill="#fff6ee"/></svg>')

html = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<link rel="stylesheet" href="fonts/fonts.css">
<script src="vendor/gsap.min.js"></script>
<style>
:root{{--cream:#fff6ee;--orange:#ef6a2a;--brown:#3a2219;--pink:#f4b6c2;--yellow:#ffd23f;--peach:#ffd9c2}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"F Winky Sans",sans-serif;font-weight:900}}
#ground{{position:absolute;inset:0;background:radial-gradient(120% 80% at 50% 40%,#f6d9c6,#c98d6c)}}
#cam{{position:absolute;inset:0;transform-origin:50% 45%}}
#stage{{position:absolute;inset:0;overflow:hidden}}
#stage video{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
#tint{{position:absolute;inset:0;background:#55606a;mix-blend-mode:soft-light;opacity:0}}
#glow{{position:absolute;inset:0;mix-blend-mode:screen;opacity:0;
  background:radial-gradient(700px 600px at 50% 45%,rgba(255,214,170,.55),rgba(255,214,170,0) 70%)}}
#vig{{position:absolute;inset:0;background:radial-gradient(130% 95% at 50% 45%,rgba(0,0,0,0) 60%,rgba(60,25,10,.30) 100%)}}
/* circle on cheek */
#ring{{position:absolute;left:450px;top:900px;width:340px;height:300px;opacity:0}}
/* headlines */
.hl{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;white-space:nowrap;opacity:0;line-height:1}}
#hDark{{top:250px;font-size:150px;color:var(--cream);text-shadow:0 6px 0 var(--orange),0 14px 40px rgba(60,25,10,.45)}}
#h7{{top:215px;font-size:260px;color:var(--orange);-webkit-text-stroke:10px var(--cream);paint-order:stroke fill;text-shadow:0 16px 40px rgba(60,25,10,.4)}}
#hKusam{{top:300px;font-size:190px;color:#e9e4df;text-shadow:0 8px 0 #6d625b,0 18px 40px rgba(0,0,0,.35)}}
#hTry{{top:280px;font-size:210px;color:var(--cream);text-shadow:0 8px 0 var(--orange),0 18px 50px rgba(60,25,10,.45)}}
/* chips */
.chip{{position:absolute;display:flex;align-items:center;gap:16px;padding:18px 32px;border-radius:999px;
  font-size:62px;line-height:1;white-space:nowrap;opacity:0;box-shadow:0 12px 30px rgba(60,25,10,.28)}}
.c-or{{background:var(--orange);color:var(--cream)}}
.c-cr{{background:var(--cream);color:var(--brown)}}
.c-pk{{background:var(--pink);color:var(--brown)}}
#chDark{{left:70px;top:300px}}
#chTak{{left:170px;top:430px}}
#chRingan{{left:70px;top:330px}}
#chMeresap{{left:150px;top:460px}}
#chSens{{left:60px;top:560px;font-size:54px}}
#chAcne{{left:60px;top:680px;font-size:54px}}
#chNaik{{left:0;right:0;margin:0 auto;width:fit-content;top:300px;font-size:84px;padding:22px 40px}}
/* product tag */
#tag{{position:absolute;left:60px;top:560px;width:430px;padding:24px 28px;border-radius:28px;background:var(--cream);color:var(--brown);
  font-size:40px;line-height:1.12;opacity:0;box-shadow:0 16px 40px rgba(60,25,10,.3)}}
#tag b{{display:block;color:var(--orange);font-size:56px;margin-bottom:6px}}
#tagLine{{position:absolute;left:190px;top:780px;width:8px;height:120px;border-radius:4px;background:var(--cream);opacity:0;transform-origin:50% 0}}
/* b-roll */
#broll{{position:absolute;inset:0;opacity:0;overflow:hidden}}
#bimg{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
#bshade{{position:absolute;inset:0;background:linear-gradient(180deg,rgba(255,240,228,.55) 0%,rgba(255,240,228,0) 38%,rgba(60,25,10,0) 70%,rgba(60,25,10,.35) 100%)}}
.capsule{{position:absolute;width:62px;height:150px;border-radius:31px;opacity:0;
  background:linear-gradient(180deg,#ff9a3c 0 50%,#fff6ee 50% 100%);box-shadow:inset -8px -6px 14px rgba(0,0,0,.12),0 10px 20px rgba(60,25,10,.25)}}
#count{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;top:250px;font-size:250px;line-height:1;color:var(--orange);
  -webkit-text-stroke:12px var(--cream);paint-order:stroke fill;opacity:0;text-shadow:0 18px 50px rgba(60,25,10,.35)}}
#chVit{{left:0;right:0;margin:0 auto;width:fit-content;top:540px;font-size:66px}}
/* polaroid */
#pol{{position:absolute;left:520px;top:430px;width:470px;padding:22px 22px 0;background:#fffdf9;border-radius:10px;opacity:0;
  box-shadow:0 30px 60px rgba(60,25,10,.35)}}
#pol img{{display:block;width:426px;height:560px;object-fit:cover;object-position:50% 40%;border-radius:4px}}
#pol p{{font-size:50px;color:var(--brown);text-align:center;padding:16px 0 22px}}
/* calendar */
#cal{{position:absolute;left:0;right:0;margin:0 auto;width:880px;top:520px;padding:40px 40px 46px;border-radius:44px;background:var(--cream);opacity:0;
  box-shadow:0 30px 70px rgba(60,25,10,.35)}}
#cal h3{{font-size:88px;color:var(--brown);text-align:center;margin-bottom:26px}}
#cal h3 span{{color:var(--orange)}}
#days{{display:flex;flex-wrap:wrap;justify-content:center;gap:22px}}
.day{{width:170px;height:150px;border-radius:30px;background:#f3e4d8;color:#b79a88;display:flex;align-items:center;justify-content:center;font-size:84px}}
#d6{{background:#f3e4d8}}
#stamp{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;top:270px;padding:18px 40px;border:8px solid var(--cream);border-radius:22px;
  background:var(--orange);color:var(--cream);font-size:92px;line-height:1;opacity:0;box-shadow:0 16px 40px rgba(60,25,10,.3)}}
/* basket CTA */
#basket{{position:absolute;left:60px;top:1420px;display:flex;align-items:center;gap:18px;padding:16px 34px 16px 22px;border-radius:999px;
  background:var(--yellow);color:var(--brown);font-size:56px;line-height:1;opacity:0;box-shadow:0 14px 34px rgba(60,25,10,.35)}}
/* captions */
#captions{{position:absolute;left:0;right:0;top:1300px;height:200px}}
.cap{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;max-width:1000px;opacity:0}}
.pill{{background:rgba(255,246,238,.94);color:var(--brown);border-radius:30px;padding:14px 26px 18px;font-size:64px;line-height:1.08;text-align:center;
  box-shadow:0 10px 30px rgba(60,25,10,.25)}}
.cap.hook .pill,.cap.cta .pill{{background:none;box-shadow:none;padding:0;font-size:104px;color:var(--cream);
  text-shadow:0 6px 0 rgba(60,25,10,.55),0 0 30px rgba(60,25,10,.45)}}
.w{{display:inline-block;margin:0 9px}}
.w.em{{background:var(--orange);color:var(--cream);border-radius:16px;padding:2px 16px 8px}}
.cap.hook .w.em,.cap.cta .w.em{{background:none;color:var(--yellow);padding:0}}
#flash{{position:absolute;inset:0;background:#fff;opacity:0}}
#bar{{position:absolute;left:0;top:0;height:8px;width:1080px;background:var(--orange);opacity:.85;transform-origin:0 50%}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-start="0" data-duration="{TOTAL}">
  <div id="ground" class="clip" data-start="0" data-duration="{TOTAL}"></div>
  <div id="cam">
    <div id="stage">
      <video id="vid" src="footage.mp4" data-start="0" data-duration="{TOTAL}" data-has-audio="true"></video>
      <div id="tint"></div><div id="glow"></div><div id="vig"></div>
    </div>
    <svg id="ring" viewBox="0 0 340 300"><ellipse id="ringE" cx="170" cy="150" rx="150" ry="125" fill="none" stroke="#fff6ee" stroke-width="9"
      stroke-linecap="round" stroke-dasharray="900" stroke-dashoffset="900" transform="rotate(-12 170 150)"/></svg>
  </div>

  <div id="broll">
    <img id="bimg" src="img/product.jpg" alt=""><div id="bshade"></div>{CAPSULES}
  </div>

  <div id="hDark" class="hl f-winky-sans">DARK SPOT</div>
  <div id="h7" class="hl f-winky-rough">7 HARI</div>
  <div id="hKusam" class="hl f-winky-rough">KUSAM</div>
  <div id="chDark" class="chip c-or f-winky-rough">DARK SPOT</div>
  <div id="chTak" class="chip c-cr f-winky-sans">tak sekata</div>
  <div id="tag" class="f-winky-sans"><b class="f-winky-rough">Vitamin C</b>Green Tea Enzyme Brightening Serum</div>
  <div id="tagLine"></div>
  <div id="count" class="f-winky-rough">0</div>
  <div id="chVit" class="chip c-cr f-winky-sans">kapsul Vitamin C</div>
  <div id="chRingan" class="chip c-pk f-winky-sans">{FEATHER}ringan</div>
  <div id="chMeresap" class="chip c-or f-winky-rough">{DROP}cepat meresap</div>
  <div id="pol"><img src="img/selfie.jpg" alt=""><p class="f-winky-rough">real review!</p></div>
  <div id="chSens" class="chip c-cr f-winky-sans">{TICK}sensitive skin</div>
  <div id="chAcne" class="chip c-cr f-winky-sans">{TICK}acne-prone</div>
  <div id="stamp" class="f-winky-rough">KLINIKAL TEST</div>
  <div id="cal"><h3 class="f-winky-rough">dalam <span>7 hari</span></h3><div id="days" class="f-winky-rough">{DAYS}</div></div>
  <div id="hTry" class="hl f-winky-rough">NAK TRY?</div>
  <div id="chNaik" class="chip c-or f-winky-rough">{UP}harga naik</div>
  <div id="basket" class="f-winky-rough">{BASKET}tekan beg kuning</div>

  <div id="captions">
{chr(10).join("    " + c for c in caps_html)}
  </div>
  <div id="flash"></div>
  <div id="bar"></div>
</div>
<script>
const FPS = 30, F = n => n / FPS;
const E = {{ land:"power3.out", soft:"power2.out", snap:"expo.out", settle:"back.out(1.15)", exit:"power2.in", throw:"power4.in", move:"power2.inOut" }};
const tl = gsap.timeline({{paused:true}});
const CAPS = {json.dumps(caps_js)};

// progress bar
tl.fromTo("#bar",{{scaleX:0}},{{scaleX:1,duration:{TOTAL},ease:"none"}},0);

// ---- captions (karaoke) ----
CAPS.forEach(c => {{
  const big = c.k !== "body";
  tl.fromTo("#"+c.id,{{opacity:0,y:big?0:40,scale:big?1.5:1}},{{opacity:1,y:0,scale:1,duration:F(big?7:10),ease:big?E.snap:E.land}},c.s);
  c.w.forEach(([id,t,em],j) => {{
    if (c.k === "body") {{
      if (!em) tl.to("#"+id,{{color:"#ef6a2a",duration:F(3),ease:"none"}},t);
      tl.fromTo("#"+id,{{scale:1.14}},{{scale:1,duration:F(7),ease:E.snap,immediateRender:false}},t);
    }} else if (j>0) {{
      tl.fromTo("#"+id,{{opacity:0,scale:1.6}},{{opacity:1,scale:1,duration:F(6),ease:E.snap,immediateRender:false}},t);
    }}
  }});
  tl.to("#"+c.id,{{opacity:0,y:-18,duration:F(5),ease:E.exit}},c.e-F(5));
}});
// body words reset colour inside each group: emphasised words keep box

// ---- B1 hook 0-2.5 ----
tl.fromTo("#cam",{{scale:1.15}},{{scale:1.1,duration:1.9,ease:"none"}},0);
tl.fromTo("#hDark",{{opacity:0,x:-260}},{{opacity:1,x:0,duration:F(10),ease:E.land}},0.12);
tl.to("#glow",{{opacity:.8,duration:0.6,ease:E.soft}},1.29);
tl.to("#hDark",{{opacity:0,y:-120,duration:F(6),ease:E.throw}},1.96-F(6));
tl.fromTo("#h7",{{opacity:0,scale:2.6}},{{opacity:1,scale:1,duration:F(8),ease:E.snap}},1.96);
tl.to("#cam",{{scale:1.15,duration:F(6),ease:E.snap}},1.96);
tl.to("#h7",{{opacity:0,y:-160,duration:F(6),ease:E.throw}},2.5-F(6));
// cut into main
tl.set("#flash",{{opacity:.9}},2.5); tl.to("#flash",{{opacity:0,duration:F(5),ease:E.exit}},2.5+F(2));
tl.set("#glow",{{opacity:0}},2.5);
tl.set("#cam",{{scale:1}},2.5);
tl.to("#cam",{{scale:1.06,duration:2.2,ease:"none"}},2.55);
// B2: punch on source cut, KUSAM mood
tl.set("#cam",{{scale:1.1}},4.83);
tl.to("#cam",{{scale:1.04,duration:1.3,ease:"none"}},4.85);
tl.to("#stage",{{filter:"saturate(0.6) brightness(0.93)",duration:F(8),ease:E.soft}},5.8);
tl.to("#tint",{{opacity:.5,duration:F(8),ease:E.soft}},5.8);
tl.fromTo("#hKusam",{{opacity:0,y:-80}},{{opacity:1,y:0,duration:F(9),ease:E.land}},5.84);
tl.to("#hKusam",{{x:-14,duration:F(2),ease:"none",yoyo:true,repeat:3}},5.9);
tl.to("#hKusam",{{opacity:0,x:-300,duration:F(6),ease:E.throw}},6.66);
// B3: ring on cheek + chips
tl.set("#ring",{{opacity:1}},6.8);
tl.fromTo("#ringE",{{strokeDashoffset:900}},{{strokeDashoffset:0,duration:F(12),ease:E.land}},6.81);
tl.fromTo("#chDark",{{opacity:0,x:-240,rotation:-3}},{{opacity:1,x:0,rotation:-3,duration:F(10),ease:E.land}},6.81);
tl.fromTo("#chTak",{{opacity:0,x:260,rotation:2}},{{opacity:1,x:0,rotation:2,duration:F(10),ease:E.land}},8.21);
tl.to("#cam",{{scale:1.08,duration:F(8),ease:E.snap}},8.21);
tl.to("#ring",{{opacity:0,scale:1.3,duration:F(5),ease:E.exit}},7.27-F(5));
tl.to(["#chDark","#chTak"],{{opacity:0,y:-60,duration:F(6),ease:E.exit}},8.88-F(6));
// B4: mood lift + product tag
tl.set("#stage",{{filter:"saturate(1) brightness(1)"}},8.88);
tl.set("#tint",{{opacity:0}},8.88);
tl.set("#cam",{{scale:1.1}},8.88);
tl.to("#cam",{{scale:1.02,duration:1.4,ease:"none"}},8.9);
tl.fromTo("#glow",{{opacity:0}},{{opacity:.6,duration:F(10),ease:E.soft,immediateRender:false}},8.9);
tl.fromTo("#tag",{{opacity:0,y:-90}},{{opacity:1,y:0,duration:F(11),ease:E.settle}},9.55);
tl.fromTo("#tagLine",{{opacity:0,scaleY:0.2}},{{opacity:1,scaleY:1,duration:F(8),ease:E.land}},9.7);
tl.to(["#tag","#tagLine"],{{opacity:0,x:-200,duration:F(6),ease:E.exit}},10.32);
tl.to("#glow",{{opacity:0,duration:F(6),ease:E.exit}},10.3);
// B5: silence -> 90,000 B-roll
tl.set("#flash",{{opacity:.85}},10.86); tl.to("#flash",{{opacity:0,duration:F(5),ease:E.exit}},10.86+F(2));
tl.fromTo("#broll",{{opacity:0}},{{opacity:1,duration:F(2),ease:"none"}},10.86);
tl.fromTo("#bimg",{{scale:1.18,y:40}},{{scale:1.04,y:0,duration:2.6,ease:"none"}},10.86);
const cnt={{v:0}};
tl.fromTo("#count",{{opacity:0,scale:2.2}},{{opacity:1,scale:1,duration:F(8),ease:E.snap}},10.9);
tl.to(cnt,{{v:90000,duration:0.7,ease:"power2.out",onUpdate:()=>{{document.getElementById("count").textContent=Math.round(cnt.v).toLocaleString("en-US");}}}},10.95);
tl.fromTo("#chVit",{{opacity:0,y:80}},{{opacity:1,y:0,duration:F(10),ease:E.land}},11.95);
const CX=[80,250,430,610,800,940,160,520,700,880,330,60], CR=[-25,18,-12,30,-20,10,22,-30,15,-8,26,-16];
CX.forEach((x,k)=>{{
  const t0=12.0+k*0.09;
  tl.set("#cp"+k,{{y:0,rotation:CR[k],opacity:1}},t0);
  tl.to("#cp"+k,{{y:1270+(k%4)*160,rotation:CR[k]*3,duration:0.9+(k%3)*0.15,ease:"power2.in"}},t0);
  tl.to("#cp"+k,{{opacity:0,duration:F(4),ease:"none"}},t0+0.85+(k%3)*0.15);
}});
tl.to(["#count","#chVit"],{{opacity:0,y:-120,duration:F(6),ease:E.throw}},13.45-F(6));
tl.set("#broll",{{opacity:0}},13.45);
tl.set("#cam",{{scale:1.1}},13.45);
tl.to("#cam",{{scale:1.03,duration:1.45,ease:"none"}},13.47);
// B6: texture chips
tl.set("#cam",{{scale:1}},14.95);
tl.to("#cam",{{scale:1.05,duration:1.5,ease:"none"}},14.96);
tl.fromTo("#chRingan",{{opacity:0,x:-260,rotation:-2}},{{opacity:1,x:0,rotation:-2,duration:F(10),ease:E.land}},15.74);
tl.to("#cam",{{scale:1.12,duration:F(8),ease:E.snap}},16.56);
tl.fromTo("#chMeresap",{{opacity:0,x:300,rotation:2}},{{opacity:1,x:0,rotation:2,duration:F(10),ease:E.land}},16.85);
tl.to(["#chRingan","#chMeresap"],{{opacity:0,y:-80,duration:F(6),ease:E.exit}},17.23-F(6));
// B7: polaroid + checklist (card layout)
tl.set("#cam",{{scale:1.06}},17.23);
tl.to("#stage",{{filter:"blur(12px) brightness(0.85)",duration:F(9),ease:E.soft}},17.45);
tl.fromTo("#pol",{{opacity:0,x:520,rotation:14}},{{opacity:1,x:0,rotation:5,duration:F(14),ease:E.soft}},17.42);
tl.fromTo("#chSens",{{opacity:0,x:-300}},{{opacity:1,x:0,duration:F(10),ease:E.land}},18.02);
tl.fromTo("#chAcne",{{opacity:0,x:-300}},{{opacity:1,x:0,duration:F(10),ease:E.land}},18.78);
tl.to("#pol",{{rotation:3,duration:1.6,ease:"none"}},18.0);
tl.to(["#pol","#chSens","#chAcne"],{{opacity:0,x:-700,duration:F(7),ease:E.throw}},19.76-F(7));
tl.to("#stage",{{filter:"blur(0px) brightness(1)",duration:F(6),ease:E.exit}},19.76-F(6));
// B8: klinikal stamp + calendar
tl.set("#cam",{{scale:1}},19.76);
tl.fromTo("#stamp",{{opacity:0,scale:2.8,rotation:-6}},{{opacity:1,scale:1,rotation:-6,duration:F(7),ease:E.throw}},19.85);
tl.to("#cam",{{x:-10,duration:F(1),yoyo:true,repeat:3,ease:"none"}},19.85+F(7));
tl.to("#stamp",{{opacity:0,y:-100,duration:F(6),ease:E.exit}},21.05);
tl.to("#stage",{{filter:"blur(12px) brightness(0.85)",duration:F(9),ease:E.soft}},21.35);
tl.fromTo("#cal",{{opacity:0,y:420}},{{opacity:1,y:0,duration:F(14),ease:E.soft}},21.35);
for (let k=0;k<7;k++) {{
  const t = 21.75 + k*0.24;
  tl.to("#d"+k,{{backgroundColor:k===6?"#ef6a2a":"#ffd9c2",color:k===6?"#fff6ee":"#3a2219",duration:F(3),ease:"none"}},t);
  tl.fromTo("#d"+k,{{scale:1.3}},{{scale:1,duration:F(7),ease:E.snap,immediateRender:false}},t);
}}
tl.fromTo("#d6",{{scale:1.6}},{{scale:1,duration:F(9),ease:E.settle,immediateRender:false}},23.38);
tl.to("#cal",{{opacity:0,y:500,duration:F(7),ease:E.throw}},23.95-F(7));
tl.to("#stage",{{filter:"blur(0px) brightness(1)",duration:F(6),ease:E.exit}},23.95-F(6));
// B9: NAK TRY? (silence before) + CTA
tl.fromTo("#hTry",{{opacity:0,scale:2.4}},{{opacity:1,scale:1,duration:F(7),ease:E.snap}},24.08);
tl.set("#cam",{{scale:1}},23.95);
tl.to("#cam",{{scale:1.12,duration:F(7),ease:E.snap}},24.08);
tl.to("#hTry",{{opacity:0,y:-140,duration:F(6),ease:E.throw}},24.66-F(6));
tl.to("#cam",{{scale:1.02,duration:F(10),ease:E.move}},24.66);
tl.fromTo("#basket",{{opacity:0,x:-420}},{{opacity:1,x:0,duration:F(11),ease:E.land}},24.72);
tl.to("#basket",{{y:14,duration:F(8),ease:E.move,yoyo:true,repeat:3}},25.2);
tl.fromTo("#chNaik",{{opacity:0,y:120}},{{opacity:1,y:0,duration:F(8),ease:E.snap}},25.68);
tl.to("#cam",{{scale:1.08,duration:F(8),ease:E.snap}},25.68);

window.__timelines = window.__timelines || {{}};
window.__timelines['main'] = tl;
</script>
</body>
</html>
"""
open("index.html", "w").write(html)
print("ok", len(groups), "groups")
