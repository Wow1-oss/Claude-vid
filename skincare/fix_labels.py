"""Replace the wrong net-content text printed on the jars in the AI product clip.

Lotion jar shows "60 mL / 12.50 mL" -> "10 ml / 0.34 oz" (spec sheet).
Balm jar shows  "59 mL / 10.03 oz" -> "5 g / 0.18 oz"   (spec sheet).
Partially visible labels at the frame edge are removed (inpainted).
Each label is tracked per frame with template matching, the old text is
inpainted away, and the new text is drawn with matching tilt, softness and grain.
"""
import subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

FONT = "work/label-font.woff2"
W, H = 1080, 1920

# shot -> list of (box x0,y0,x1,y1, new text or None, tilt deg, font px)
JOBS = {
    "b05": [((222, 1448, 448, 1506), "10 ml / 0.34 oz", -1.5, 27),
            ((940, 1384, 1080, 1420), None, 0, 0)],
    "b06": [((668, 1362, 888, 1410), "5 g / 0.18 oz", -2.5, 28),
            ((0, 1470, 200, 1508), None, 0, 0)],
}


def read_frames(path):
    cap = cv2.VideoCapture(path); out = []
    while True:
        ok, f = cap.read()
        if not ok: break
        out.append(f)
    return out


def text_layer(text, size, tilt, color):
    font = ImageFont.truetype(FONT, size)
    l, t, r, b = font.getbbox(text)
    im = Image.new("RGBA", (r - l + 40, b - t + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - l, 20 - t), text, font=font, fill=color + (235,))
    im = im.rotate(-tilt, resample=Image.BICUBIC, expand=True)
    a = np.asarray(im).astype(np.float32) / 255
    a[..., 3] = cv2.GaussianBlur(a[..., 3], (0, 0), 0.7)
    return a


def process(name):
    frames = read_frames(f"work/{name}.mp4")
    rng = np.random.default_rng(3)
    jobs = []
    for (x0, y0, x1, y1), text, tilt, size in JOBS[name]:
        tmpl = cv2.cvtColor(frames[0][y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
        patch = frames[0][y0:y1, x0:x1]
        g = cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY)
        dark = patch[g < np.percentile(g, 8)].mean(0)       # ink colour (BGR)
        jobs.append(dict(box=(x0, y0, x1, y1), tmpl=tmpl, text=text, tilt=tilt, size=size,
                         ink=tuple(int(v) for v in dark[::-1])))
    out = []
    for f in frames:
        f = f.copy()
        for j in jobs:
            x0, y0, x1, y1 = j["box"]; pad = 16
            sx0, sy0 = max(0, x0 - pad), max(0, y0 - pad)
            sx1, sy1 = min(W, x1 + pad), min(H, y1 + pad)
            gray = cv2.cvtColor(f[sy0:sy1, sx0:sx1], cv2.COLOR_BGR2GRAY)
            res = cv2.matchTemplate(gray, j["tmpl"], cv2.TM_CCOEFF_NORMED)
            _, score, _, loc = cv2.minMaxLoc(res)
            dx, dy = (sx0 + loc[0] - x0, sy0 + loc[1] - y0) if score > 0.4 else (0, 0)
            bx0, by0, bx1, by1 = x0 + dx, y0 + dy, min(W, x1 + dx), y1 + dy
            reg = f[by0:by1, bx0:bx1]
            rg = cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY).astype(np.float32)
            bg = cv2.medianBlur(rg.astype(np.uint8), 21).astype(np.float32)
            red = reg[..., 2].astype(np.int16) - reg[..., 1].astype(np.int16)
            mask = (((bg - rg) > 22) & (red < 45)).astype(np.uint8) * 255
            mask = cv2.dilate(mask, np.ones((5, 5), np.uint8)) & ((red < 45).astype(np.uint8) * 255)
            full = np.zeros(f.shape[:2], np.uint8); full[by0:by1, bx0:bx1] = mask
            f = cv2.inpaint(f, full, 5, cv2.INPAINT_TELEA)
            # soften the cleaned strip a touch and restore grain
            reg = f[by0:by1, bx0:bx1].astype(np.float32)
            reg = cv2.GaussianBlur(reg, (0, 0), 1.2)
            reg += rng.normal(0, 3.0, reg.shape)
            if j["text"]:
                a = text_layer(j["text"], j["size"], j["tilt"], j["ink"])
                th, tw = a.shape[:2]
                cx, cy = (bx1 - bx0) // 2, (by1 - by0) // 2
                ox, oy = cx - tw // 2, cy - th // 2
                rx0, ry0 = max(0, ox), max(0, oy)
                rx1, ry1 = min(reg.shape[1], ox + tw), min(reg.shape[0], oy + th)
                al = a[ry0 - oy:ry1 - oy, rx0 - ox:rx1 - ox]
                ink = np.array(j["ink"][::-1], np.float32)
                reg[ry0:ry1, rx0:rx1] = reg[ry0:ry1, rx0:rx1] * (1 - al[..., 3:]) + ink * al[..., 3:]
            f[by0:by1, bx0:bx1] = np.clip(reg, 0, 255).astype(np.uint8)
        out.append(f)
    tmp = f"work/{name}_fixed.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                          "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "15", "-pix_fmt", "yuv420p",
                          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", tmp],
                         stdin=subprocess.PIPE)
    for f in out: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(["mv", tmp, f"work/{name}.mp4"], check=True)
    cv2.imwrite(f"work/{name}_labelcheck.jpg", out[len(out) // 2][1300:1600])
    print(name, len(out), "frames fixed")


for n in JOBS:
    process(n)
