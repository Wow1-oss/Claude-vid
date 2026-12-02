"""Builds index.html (HyperFrames composition) for the cera-HA moisturiser edit."""
import json

TOTAL = 10.0

# word timings (faster-whisper medium text, re-timed against the RMS envelope)
CHUNKS = [
    [("Ada", 2.44), ("7X", 2.74, 1), ("ceramides", 3.33, 1)],
    [("4D", 4.15, 1), ("hyaluronic", 4.60), ("acid", 5.10)],
    [("bantu", 5.98), ("hydrate", 6.33, 1)],
    [("jaga", 6.90), ("skin", 7.32), ("barrier", 7.48, 1)],
    [("Ringan", 8.28, 1), ("je,", 8.68)],
    [("tekstur", 9.03), ("dia", 9.50)],
]
ENDS = [3.95, 5.60, 6.86, 7.90, 9.00, 9.85]

caps_html, caps_js = [], []
for gi, (g, e) in enumerate(zip(CHUNKS, ENDS)):
    spans = []
    for wi, w in enumerate(g):
        em = len(w) > 2
        spans.append(f'<span id="c{gi}w{wi}" class="w{" emph" if em else ""}">{w[0]}</span>')
    caps_html.append(f'<div id="cap{gi}" class="cap">{"".join(spans)}</div>')
    caps_js.append({"id": f"cap{gi}", "s": g[0][1], "e": e,
                    "w": [[f"c{gi}w{wi}", w[1], len(w) > 2] for wi, w in enumerate(g)]})

SFX = [  # file, start, volume
    ("whoosh", 0.00, 0.45), ("swish", 0.40, 0.35), ("pop", 1.12, 0.5), ("sparkle", 1.20, 0.35),
    ("swish", 1.98, 0.35), ("hit", 2.74, 0.5), ("pop", 3.33, 0.4),
    ("whoosh", 4.05, 0.45), ("drop", 4.55, 0.45), ("drop", 4.80, 0.4), ("drop", 5.05, 0.45), ("drop", 5.30, 0.4),
    ("swish", 5.82, 0.35), ("whoosh", 5.96, 0.4), ("drop", 6.33, 0.45), ("drop", 6.55, 0.4),
    ("chime", 7.48, 0.35), ("hit", 8.28, 0.55), ("sparkle", 8.32, 0.4),
    ("swish", 8.94, 0.35), ("pop", 9.10, 0.4), ("tick", 9.50, 0.4),
]
sfx_html = "\n".join(
    f'  <audio id="sfx{k}" class="clip" src="audio/{f}.wav" data-start="{t}" data-duration="{min(1.2, round(TOTAL - t, 2))}" data-volume="{v}"></audio>'
    for k, (f, t, v) in enumerate(SFX))

DROP = ('<svg viewBox="0 0 40 52" width="40" height="52"><path d="M20 2C14 14 4 24 4 34a16 16 0 0 0 32 0C36 24 26 14 20 2z" '
        'fill="#7fd3f5" stroke="#fff" stroke-width="3"/><ellipse cx="14" cy="34" rx="4" ry="7" fill="#fff" opacity=".7"/></svg>')
CHECK = ('<svg viewBox="0 0 40 40" width="46" height="46"><circle cx="20" cy="20" r="19" fill="#2a8fe6"/>'
         '<path d="M11 21l6 6 12-13" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>')
SPARK = ('<svg viewBox="0 0 40 40" width="{s}" height="{s}"><path d="M20 0C22 12 28 18 40 20C28 22 22 28 20 40C18 28 12 22 0 20C12 18 18 12 20 0z" fill="{c}"/></svg>')
FEATHER = ('<svg viewBox="0 0 120 200" width="120" height="200"><path d="M95 8C40 30 18 90 30 160c30-10 62-50 70-100 3-20 0-38-5-52z" fill="#fff" stroke="#e79bb0" stroke-width="5"/>'
           '<path d="M92 14C70 70 50 120 20 196" stroke="#e79bb0" stroke-width="5" fill="none" stroke-linecap="round"/></svg>')

# 4D hyaluronic: 4 skin layers + droplets
LAYERS = "".join(f'<div class="layer" id="ly{i}" style="top:{i*75}px;background:{c}"><span class="ln">{i+1}</span></div>'
                 for i, c in enumerate(["#ffe4e9", "#fbd3dc", "#f6c2cf", "#efb0c1"]))
DROPS4 = "".join(f'<div class="hd" id="hd{i}" style="left:{90+i*150}px">{DROP}</div>' for i in range(4))
# skin barrier: brick wall 4 rows
BRICKS = []
for r in range(4):
    off = 0 if r % 2 == 0 else -70
    for c in range(6):
        BRICKS.append(f'<div class="brick" style="left:{off + c*140}px;top:{r*70}px"></div>')
BRICKS = "".join(BRICKS)
DROPS2 = "".join(f'<div class="bd" id="bd{i}" style="left:{x}px">{DROP}</div>' for i, x in enumerate([90, 250, 410, 570, 730]))

html = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="vendor/gsap.min.js"></script>
<style>
@font-face{{font-family:"Winkle";src:url("fonts/Winkle-Regular.ttf") format("truetype");font-display:block}}
:root{{--blue:#2a8fe6;--navy:#16365f;--pink:#e79bb0;--blush:#fde7ec;--cream:#fffaf7;--aqua:#7fd3f5}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:"Winkle",sans-serif}}
#ground{{position:absolute;inset:0;background:radial-gradient(circle,rgba(255,255,255,.55) 0 5px,transparent 6px) 0 0/90px 90px,radial-gradient(110% 70% at 50% 30%,#fdeff3,#f3d6de 60%,#e6c2cf)}}
#cam{{position:absolute;inset:0;transform-origin:50% 45%;overflow:hidden}}
#stage{{position:absolute;inset:0;overflow:hidden}}
#stage video{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
#glow{{position:absolute;inset:0;mix-blend-mode:soft-light;opacity:.35;
  background:radial-gradient(700px 600px at 70% 20%,rgba(255,230,236,.9),rgba(255,230,236,0) 70%)}}
#vig{{position:absolute;inset:0;pointer-events:none;background:radial-gradient(130% 95% at 50% 45%,rgba(0,0,0,0) 60%,rgba(40,15,20,.35) 100%)}}
.t3d{{color:#fff;text-shadow:6px 7px 0 var(--pink),0 10px 30px rgba(60,20,30,.35)}}
/* hook title */
#title{{position:absolute;left:0;right:0;top:250px;text-align:center}}
#tl1{{display:block;width:fit-content;margin:0 auto;font-size:130px;line-height:1;opacity:0}}
#tl2{{display:block;width:fit-content;margin:14px auto 0;font-size:200px;line-height:1;opacity:0;color:var(--blue);
  text-shadow:7px 8px 0 #fff,12px 14px 0 var(--pink),0 14px 40px rgba(20,40,80,.35)}}
.sp{{position:absolute;opacity:0}}
/* 7X badge */
#b7{{position:absolute;left:710px;top:250px;width:310px;height:310px;border-radius:50%;background:var(--blue);opacity:0;
  border:10px solid #fff;box-shadow:12px 14px 0 var(--pink),0 20px 50px rgba(20,40,80,.35);text-align:center;color:#fff}}
#b7 .n{{font-size:150px;line-height:1;margin-top:42px}}
#b7 .l{{font-size:46px;line-height:1}}
/* B-roll 1: 4D hyaluronic card */
#br1{{position:absolute;left:60px;right:60px;top:200px;height:640px;border-radius:44px;background:var(--cream);opacity:0;overflow:hidden;
  box-shadow:0 30px 70px rgba(60,20,30,.35);border:8px solid #fff}}
#br1 .hd1{{position:absolute;left:0;right:0;top:40px;text-align:center;font-size:88px;color:var(--navy);line-height:1}}
#br1 .hd1 b{{font-weight:400;color:var(--blue)}}
#skin{{position:absolute;left:50px;right:50px;top:290px;height:300px;border-radius:26px;overflow:hidden}}
.layer{{position:absolute;left:0;right:0;height:75px}}
.layer .ln{{position:absolute;right:20px;top:8px;width:58px;height:58px;border-radius:50%;background:#fff;color:var(--blue);font-size:44px;
  display:flex;align-items:center;justify-content:center}}
.hd{{position:absolute;top:170px;opacity:0}}
.glowl{{position:absolute;left:0;right:0;height:75px;background:rgba(127,211,245,.55);opacity:0}}
/* split-screen B-roll 2 */
#br2{{position:absolute;left:60px;right:60px;top:200px;height:640px;border-radius:44px;background:#eaf6ff;opacity:0;overflow:hidden;
  border:8px solid #fff;box-shadow:0 30px 70px rgba(20,40,80,.3)}}
#br2 .hd2{{position:absolute;left:0;right:0;top:36px;text-align:center;font-size:96px;color:var(--navy);line-height:1}}
#wall{{position:absolute;left:40px;right:40px;top:300px;height:280px;overflow:hidden;border-radius:20px}}
.brick{{position:absolute;width:130px;height:60px;border-radius:14px;background:#f4d9c4;border:4px solid #fff}}
.bd{{position:absolute;top:150px;opacity:0}}
#wet{{position:absolute;inset:0;background:linear-gradient(rgba(127,211,245,.0),rgba(127,211,245,.45));opacity:0}}
#shield{{position:absolute;left:30px;right:30px;top:288px;height:304px;border-radius:28px;border:10px solid var(--blue);opacity:0;
  box-shadow:0 0 0 8px rgba(255,255,255,.8),0 0 40px rgba(42,143,230,.6)}}
#chk{{position:absolute;left:0;right:0;margin:0 auto;top:150px;width:fit-content;display:flex;gap:18px;opacity:0}}
.chip{{display:flex;align-items:center;gap:12px;background:#fff;border-radius:44px;padding:8px 30px 10px 12px;font-size:56px;color:var(--navy);
  box-shadow:0 10px 24px rgba(20,40,80,.2)}}
.chip svg{{flex:0 0 46px}}
/* ringan */
#rg{{position:absolute;left:0;right:0;margin:0 auto;top:240px;width:fit-content;font-size:210px;line-height:1;opacity:0}}
#rgs{{position:absolute;left:0;right:0;margin:0 auto;top:470px;width:fit-content;font-size:58px;color:var(--navy);background:#fff;
  padding:8px 34px 12px;border-radius:40px;opacity:0;box-shadow:6px 7px 0 var(--pink)}}
#fth{{position:absolute;left:770px;top:180px;opacity:0}}
/* end card */
#end{{position:absolute;left:60px;right:60px;top:210px;height:300px;border-radius:44px;background:rgba(255,250,247,.94);opacity:0;
  text-align:center;border:8px solid #fff;box-shadow:12px 14px 0 var(--pink),0 30px 60px rgba(60,20,30,.3)}}
#end .shop{{font-size:50px;color:var(--pink);margin-top:26px}}
#end .nm{{font-size:130px;color:var(--blue);line-height:1;margin-top:4px}}
#end .lm{{font-size:52px;color:var(--navy);margin-top:6px}}
/* captions */
#captions{{position:absolute;left:0;right:0;top:1240px;height:200px}}
.cap{{position:absolute;left:0;right:0;margin:0 auto;width:fit-content;max-width:980px;text-align:center;opacity:0;white-space:nowrap;
  font-size:92px;line-height:1.15;color:#fff}}
.w{{display:inline-block;margin:0 10px;color:rgba(255,255,255,.7);
  text-shadow:5px 6px 0 var(--pink),0 0 26px rgba(40,10,20,.55),0 2px 4px rgba(40,10,20,.5)}}
.w.emph{{background:var(--blue);color:#fff;padding:0 22px 8px;border-radius:26px;text-shadow:none;
  box-shadow:6px 7px 0 var(--pink),0 12px 30px rgba(20,40,80,.35)}}
#flash{{position:absolute;inset:0;background:#fff;opacity:0}}
#bar{{position:absolute;left:0;bottom:0;height:8px;width:1080px;background:var(--blue);transform-origin:0 50%;opacity:.85}}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
  <div id="ground" class="clip" data-start="0" data-duration="{TOTAL}"></div>
  <div id="cam">
    <div id="stage">
      <video id="vid" class="clip" src="footage.mp4" data-start="0" data-duration="{TOTAL}" data-has-audio="true"></video>
      <div id="glow"></div>
    </div>
  </div>
  <div id="vig"></div>

  <div id="title"><span id="tl1" class="t3d">Apa istimewa</span><span id="tl2">cera-HA ni?</span></div>
  <div id="sp0" class="sp" style="left:110px;top:430px">{SPARK.format(s=70, c="#fff")}</div>
  <div id="sp1" class="sp" style="left:900px;top:400px">{SPARK.format(s=56, c="#ffd9e2")}</div>
  <div id="sp2" class="sp" style="left:860px;top:640px">{SPARK.format(s=44, c="#fff")}</div>

  <div id="b7"><div class="n">7X</div><div class="l">ceramides</div></div>

  <div id="br1">
    <div class="hd1"><b>4D</b> Hyaluronic Acid</div>
    <div class="chip" style="position:absolute;left:0;right:0;margin:0 auto;top:150px;width:fit-content;font-size:52px">{DROP}Deeply Hydrating</div>
    <div id="skin">{LAYERS}{"".join(f'<div class="glowl" id="gl{i}" style="top:{i*75}px"></div>' for i in range(4))}</div>
    {DROPS4}
  </div>

  <div id="br2">
    <div class="hd2">Skin Barrier</div>
    <div id="chk"><div class="chip">{CHECK}Hydrate</div><div class="chip">{CHECK}Kukuh</div></div>
    <div id="wall">{BRICKS}<div id="wet"></div></div>
    <div id="shield"></div>
    {DROPS2}
  </div>

  <div id="rg" class="t3d">Ringan</div>
  <div id="rgs">Light Moisturiser</div>
  <div id="fth">{FEATHER}</div>

  <div id="end"><div class="shop">the pastels shop</div><div class="nm">cera-HA</div><div class="lm">Light Moisturiser</div></div>
  <div id="sp3" class="sp" style="left:70px;top:170px">{SPARK.format(s=70, c="#fff")}</div>
  <div id="sp4" class="sp" style="left:950px;top:470px">{SPARK.format(s=60, c="#ffd9e2")}</div>

  <div id="captions">
    {"".join(caps_html)}
  </div>
  <div id="flash"></div>
  <div id="bar"></div>

  <audio id="music" class="clip" src="audio/music.wav" data-start="0" data-duration="{TOTAL}" data-volume="0.22"></audio>
{sfx_html}
</div>
<script>
const FPS = 30, F = n => n / FPS;
const E = {{ land:"power3.out", soft:"power2.out", snap:"expo.out", settle:"back.out(1.15)", exit:"power2.in", throw:"power4.in", move:"power2.inOut" }};
const tl = gsap.timeline({{ paused: true }});
const CAPS = {json.dumps(caps_js)};

// ---------- camera: cut punches ----------
tl.fromTo("#cam", {{ scale:1.16 }}, {{ scale:1.0, duration:F(12), ease:E.snap }}, 0);
tl.to("#cam", {{ scale:1.06, duration:F(7), ease:E.snap }}, 1.12);
[[2.0,"50% 40%"],[8.0,"50% 40%"],[8.96,"50% 45%"]].forEach(([t,o]) =>
  tl.fromTo("#cam", {{ scale:1.12, transformOrigin:o }}, {{ scale:1.0, duration:F(9), ease:E.snap, immediateRender:false }}, t));
tl.to("#cam", {{ scale:1.07, duration:F(7), ease:E.snap }}, 2.74);
tl.to("#cam", {{ scale:1.1, duration:F(7), ease:E.snap }}, 8.28);

// ---------- hook ----------
tl.fromTo("#flash", {{ opacity:.85 }}, {{ opacity:0, duration:F(6), ease:E.exit }}, 0);
tl.fromTo("#tl1", {{ opacity:0, y:-160 }}, {{ opacity:1, y:0, duration:F(9), ease:E.land }}, 0.08);
tl.fromTo("#tl2", {{ opacity:0, scale:2.2 }}, {{ opacity:1, scale:1, duration:F(8), ease:E.snap }}, 1.12);
[["#sp0",1.18],["#sp1",1.24],["#sp2",1.30]].forEach(([id,t]) => {{
  tl.set(id, {{ opacity:1, scale:.5, rotation:0 }}, t);
  tl.to(id, {{ opacity:0, scale:1.6, rotation:90, duration:F(16), ease:E.soft }}, t);
}});
tl.to("#tl1", {{ opacity:0, x:-600, duration:F(6), ease:E.throw }}, 1.84);
tl.to("#tl2", {{ opacity:0, x:600, duration:F(6), ease:E.throw }}, 1.86);

// ---------- 7X badge ----------
tl.fromTo("#b7", {{ opacity:0, scale:2.4, rotation:-30 }}, {{ opacity:1, scale:1, rotation:-8, duration:F(8), ease:E.snap }}, 2.74);
tl.fromTo("#b7 .l", {{ y:30 }}, {{ y:0, duration:F(8), ease:E.land, immediateRender:false }}, 3.33);
tl.to("#b7", {{ rotation:-4, y:-12, duration:.6, ease:E.move }}, 3.2);
tl.to("#b7", {{ opacity:0, x:420, duration:F(7), ease:E.throw }}, 3.85);

// ---------- B-roll 1: 4D hyaluronic ----------
tl.to("#stage", {{ filter:"blur(12px) brightness(.85)", duration:F(9), ease:E.soft }}, 4.05);
tl.fromTo("#br1", {{ opacity:0, y:-700 }}, {{ opacity:1, y:0, duration:F(13), ease:E.soft }}, 4.05);
[0,1,2,3].forEach(i => {{
  const t = 4.50 + i*0.25;
  tl.fromTo("#hd"+i, {{ opacity:0, y:-60 }}, {{ opacity:1, y:160 + i*75, duration:F(8), ease:E.exit }}, t);
  tl.to("#hd"+i, {{ opacity:0, duration:F(4), ease:E.exit }}, t + F(8));
  tl.fromTo("#gl"+i, {{ opacity:0 }}, {{ opacity:1, duration:F(6), ease:E.soft }}, t + F(7));
  tl.fromTo("#ly"+i+" .ln", {{ scale:1.5 }}, {{ scale:1, duration:F(7), ease:E.snap }}, t + F(7));
}});
tl.to("#br1", {{ opacity:0, y:-760, duration:F(7), ease:E.throw }}, 5.70);
tl.to("#stage", {{ filter:"blur(0px) brightness(1)", duration:F(6), ease:E.exit }}, 5.75);

// ---------- B-roll 2: split screen, skin barrier ----------
tl.to("#cam", {{ scale:.5, transformOrigin:"50% 94%", borderRadius:"60px", duration:F(12), ease:E.move }}, 5.96);
tl.fromTo("#br2", {{ opacity:0, y:-700 }}, {{ opacity:1, y:0, duration:F(12), ease:E.soft }}, 5.96);
[0,1,2,3,4].forEach(i => {{
  const t = 6.33 + i*0.07;
  tl.fromTo("#bd"+i, {{ opacity:0, y:-40 }}, {{ opacity:1, y:200 + (i%2)*60, duration:F(9), ease:E.exit }}, t);
  tl.to("#bd"+i, {{ opacity:0, duration:F(4), ease:E.exit }}, t + F(9));
}});
tl.fromTo("#wet", {{ opacity:0 }}, {{ opacity:1, duration:F(12), ease:E.soft }}, 6.55);
tl.to(".brick", {{ backgroundColor:"#ffe9df", duration:F(12), ease:E.soft }}, 6.55);
tl.fromTo("#chk .chip", {{ opacity:0, y:90 }}, {{ opacity:1, y:0, duration:F(10), ease:E.land, stagger:F(14) }}, 6.40);
tl.set("#chk", {{ opacity:1 }}, 6.40);
tl.fromTo("#shield", {{ opacity:0, scale:1.3 }}, {{ opacity:1, scale:1, duration:F(8), ease:E.snap }}, 7.48);
tl.to("#br2", {{ opacity:0, y:-760, duration:F(7), ease:E.throw }}, 7.86);
tl.to("#cam", {{ scale:1.0, borderRadius:"0px", duration:F(4), ease:E.exit }}, 7.88);

// ---------- Ringan (silence before punch, 7.88-8.28) ----------
tl.fromTo("#rg", {{ opacity:0, scale:2.6 }}, {{ opacity:1, scale:1, duration:F(8), ease:E.snap }}, 8.28);
tl.fromTo("#rgs", {{ opacity:0, y:80 }}, {{ opacity:1, y:0, duration:F(10), ease:E.land }}, 8.50);
tl.fromTo("#fth", {{ opacity:0, x:120, y:-120, rotation:30 }}, {{ opacity:1, x:0, y:0, rotation:-8, duration:F(14), ease:E.land }}, 8.36);
tl.to("#fth", {{ y:40, rotation:6, duration:.5, ease:E.move }}, 8.83);
tl.to(["#rg","#rgs","#fth"], {{ opacity:0, y:-140, duration:F(6), ease:E.throw, stagger:F(1) }}, 8.86);

// ---------- end card (loops back to hook question) ----------
tl.fromTo("#end", {{ opacity:0, y:-420 }}, {{ opacity:1, y:0, duration:F(11), ease:E.land }}, 9.06);
tl.fromTo("#end .nm", {{ scale:1.6 }}, {{ scale:1, duration:F(8), ease:E.snap, immediateRender:false }}, 9.10);
[["#sp3",9.40],["#sp4",9.50]].forEach(([id,t]) => {{
  tl.set(id, {{ opacity:1, scale:.5, rotation:0 }}, t);
  tl.to(id, {{ opacity:0, scale:1.6, rotation:90, duration:F(14), ease:E.soft }}, t);
}});
tl.to("#end", {{ y:-14, duration:.45, ease:E.move }}, 9.45);

// ---------- captions (karaoke) ----------
CAPS.forEach(c => {{
  tl.fromTo("#"+c.id, {{ opacity:0, y:50 }}, {{ opacity:1, y:0, duration:F(6), ease:E.land }}, c.s);
  c.w.forEach(([id, t, em]) => {{
    if (!em) tl.to("#"+id, {{ color:"#ffffff", duration:F(2), ease:"none" }}, t);
    tl.fromTo("#"+id, {{ scale:1.25 }}, {{ scale:1, duration:F(6), ease:E.snap, immediateRender:false }}, t);
  }});
  tl.to("#"+c.id, {{ opacity:0, y:-24, duration:F(4), ease:E.exit }}, Math.max(c.s + 0.2, c.e - F(4)));
}});

// ---------- progress ----------
tl.fromTo("#bar", {{ scaleX:0 }}, {{ scaleX:1, duration:{TOTAL}, ease:"none" }}, 0);

window.__timelines = window.__timelines || {{}};
window.__timelines['main'] = tl;
tl.seek(0);
</script>
</body>
</html>
"""
open("index.html", "w").write(html)
print("index.html written")
