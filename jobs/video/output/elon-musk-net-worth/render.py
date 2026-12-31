"""Render 'How Elon Musk Built His Net Worth' Short (1080x1920, 30fps).
Usage: python3 render.py <voice_dir> <out.mp4>
voice_dir holds l1.wav..l9.wav (one per scene)."""
import sys, math, random, subprocess, wave, os
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
F = lambda n: os.path.join(ROOT, "brand/fonts", n)
LIB = lambda n: os.path.join(ROOT, "jobs/assets/library", n)
SFX = lambda n: os.path.join(ROOT, "jobs/video/references/sfx", n)
W, H, FPS = 1080, 1920, 30
VOICE = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = sys.argv[2] if len(sys.argv) > 2 else "out.mp4"

ORANGE, GREEN, RED, GOLD = (255, 106, 0), (0, 200, 110), (220, 30, 40), (232, 182, 80)
INK, CREAM = (20, 18, 16), (240, 232, 214)

LINES = [l.strip() for l in open(os.path.join(os.path.dirname(__file__), "voice-lines.txt"))]
CAPS = [  # caption text shown (numbers as digits)
    "At 12, he sold a video game for $500. Today, he's worth over $900 billion.",
    "Elon Musk was born in Pretoria, South Africa, in 1971. As a kid, he taught himself to code, and built a space game called Blastar.",
    "At 17, he moved to Canada. In 1995, he and his brother Kimbal started Zip2, online city guides for newspapers.",
    "In 1999, Compaq bought Zip2 for $307 million. Elon's share: about $22 million.",
    "Instead of relaxing, he put most of it into a new company, X.com, which became PayPal. In 2002, eBay bought PayPal for $1.5 billion. Elon got about $176 million.",
    "Then he bet almost everything on two crazy ideas: rockets and electric cars. By 2008, SpaceX's first three rockets had failed, and Tesla was running out of money.",
    "The fourth rocket reached orbit. Weeks later, NASA gave SpaceX a huge contract, and Tesla survived.",
    "Today, Tesla and SpaceX make him the richest person on Earth.",
    "Would you bet everything, twice? Follow for more money stories.",
]

def wav_len(p):
    with wave.open(p) as w: return w.getnframes() / w.getframerate()

GAP = 0.3
DUR = [wav_len(os.path.join(VOICE, f"l{i+1}.wav")) + GAP for i in range(9)]
START = [sum(DUR[:i]) for i in range(9)]
TOTAL = sum(DUR) + 0.6

def font(name, size, var=None):
    f = ImageFont.truetype(F(name), size)
    if var:
        try: f.set_variation_by_axes(var)
        except Exception: pass
    return f

FONTS = {}
def fnt(key, size):
    k = (key, size)
    if k not in FONTS:
        FONTS[k] = {"anton": lambda: font("Anton-Regular.ttf", size),
                    "bebas": lambda: font("BebasNeue-Regular.ttf", size),
                    "serif": lambda: font("InstrumentSerif-Italic.ttf", size),
                    "serifr": lambda: font("InstrumentSerif-Regular.ttf", size),
                    "mont": lambda: font("Montserrat-Variable.ttf", size, [900]),
                    "space": lambda: font("SpaceGrotesk-Variable.ttf", size, [700])}[key]()
    return FONTS[k]

def load(p, size=(W, H)):
    return Image.open(p).convert("RGBA").resize(size)

BG = {}
def bgs():
    if BG: return BG
    grid = load(LIB("textures/grid-paper.png"))
    BG["grid"] = grid
    BG["warm"] = load(LIB("textures/paper-warm.png"))
    white = np.asarray(load(LIB("textures/paper-white.png")).convert("L"), np.float32)
    half = np.asarray(Image.open(LIB("textures/halftone-screen.png")).convert("L").resize((W, H)), np.float32) / 255.0
    BG["bw"] = Image.fromarray((white * (0.82 + 0.18 * half)).astype(np.uint8)).convert("RGBA")
    BG["dark"] = load(LIB("textures/dark-gradient.png"))
    g = np.asarray(Image.open(LIB("overlays/film-grain.png")).convert("L").resize((W, H)), np.float32)
    BG["grain"] = (g - g.mean()) / 128.0
    BG["dust"] = np.asarray(Image.open(LIB("overlays/dust-scratches.png")).convert("L").resize((W, H)), np.float32) / 255.0
    v = Image.open(LIB("overlays/vignette.png")).convert("RGBA").resize((W, H))
    v.putalpha(v.getchannel("A").point(lambda a: int(a * .55)))
    BG["vig"] = v
    BG["circle"] = Image.open(LIB("shapes/dashed-circle.png")).convert("RGBA")
    BG["marker"] = Image.open(LIB("shapes/highlight-marker.png")).convert("RGBA")
    return BG

# ---------- easing / helpers ----------
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def text_c(d, xy, s, f, fill, anchor="mm", stroke=0, sfill=INK):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)

def pop_text(img, s, f, fill, cx, cy, t, stroke=0, sfill=INK, rot=0):
    """Scale-in text by t (0..1)."""
    if t <= 0: return
    sc = back(t)
    tmp = Image.new("RGBA", (W, 500), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((W // 2, 250), s, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sfill)
    bb = tmp.getbbox()
    if not bb: return
    tmp = tmp.crop(bb)
    nw, nh = max(1, int(tmp.width * sc)), max(1, int(tmp.height * sc))
    tmp = tmp.resize((nw, nh), Image.LANCZOS)
    if rot: tmp = tmp.rotate(rot, expand=True, resample=Image.BICUBIC)
    if t < 1:
        a = tmp.getchannel("A").point(lambda v: int(v * clamp(t * 3)))
        tmp.putalpha(a)
    img.alpha_composite(tmp, (int(cx - tmp.width / 2), int(cy - tmp.height / 2)))

def money(v):
    if v >= 1e9: return f"${v/1e9:,.0f}B" if v >= 1e10 else f"${v/1e9:,.1f}B"
    if v >= 1e6: return f"${v/1e6:,.0f}M"
    return f"${v:,.0f}"

def counter(a, b, t):  # log-space count
    t = ease(t)
    return math.exp(math.log(a) + (math.log(b) - math.log(a)) * t)

def grain(img, fr, k=0.10, dust=False):
    g = np.roll(bgs()["grain"], ((fr * 37) % 300, (fr * 53) % 300), (0, 1))
    a = np.asarray(img.convert("RGB"), np.float32)
    a = a * (1 + g[..., None] * k)
    if dust:
        dd = np.roll(bgs()["dust"], (fr * 211) % H, 0)
        a = a * (1 - dd[..., None] * .35) if fr % 2 else a + dd[..., None] * 60
    img.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA"))

def vintage(img, fr):
    grain(img, fr, 0.12, dust=True)
    img.alpha_composite(bgs()["vig"])

def shake(fr, f0, amp=14, dur=8):
    k = fr - f0
    if 0 <= k < dur:
        r = random.Random(fr); a = amp * (1 - k / dur)
        return int(r.uniform(-a, a)), int(r.uniform(-a, a))
    return 0, 0

def card(d, box, fill, outline=INK, w=6, r=24):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)

def label_tag(d, x, y, s, size=54, fg=CREAM, bg=INK):
    f = fnt("bebas", size); bb = d.textbbox((0, 0), s, font=f)
    tw = bb[2] - bb[0]
    d.rectangle((x - tw / 2 - 22, y - size * 0.55, x + tw / 2 + 22, y + size * 0.6), fill=bg)
    text_c(d, (x, y + 2), s, f, fg)

# ---------- drawings ----------
def rocket(d, cx, cy, s=1.0, col=INK, flame=0):
    w, h = 70 * s, 360 * s
    if flame:
        fl = h * 0.45 * flame
        d.polygon([(cx - w * .45, cy + h / 2), (cx + w * .45, cy + h / 2), (cx, cy + h / 2 + fl)], fill=(255, 170, 40))
        d.polygon([(cx - w * .25, cy + h / 2), (cx + w * .25, cy + h / 2), (cx, cy + h / 2 + fl * .6)], fill=(255, 245, 200))
    d.rectangle((cx - w / 2, cy - h / 2 + 60 * s, cx + w / 2, cy + h / 2), fill=col)
    d.polygon([(cx - w / 2, cy - h / 2 + 60 * s), (cx + w / 2, cy - h / 2 + 60 * s), (cx, cy - h / 2)], fill=col)
    d.polygon([(cx - w / 2, cy + h / 2 - 70 * s), (cx - w / 2 - 34 * s, cy + h / 2 + 10 * s), (cx - w / 2, cy + h / 2)], fill=col)
    d.polygon([(cx + w / 2, cy + h / 2 - 70 * s), (cx + w / 2 + 34 * s, cy + h / 2 + 10 * s), (cx + w / 2, cy + h / 2)], fill=col)

def red_x(d, cx, cy, r, t):
    if t <= 0: return
    k = ease(t) * r
    d.line((cx - k, cy - k, cx + k, cy + k), fill=RED, width=26)
    if t > .5:
        k2 = ease((t - .5) * 2) * r
        d.line((cx + k2, cy - k2, cx - k2, cy + k2), fill=RED, width=26)

def computer(d, cx, cy, t, fr):
    card(d, (cx - 300, cy - 230, cx + 300, cy + 190), (60, 52, 44), (25, 22, 18), 10, 30)
    d.rectangle((cx - 250, cy - 185, cx + 250, cy + 140), fill=(12, 30, 18))
    d.rectangle((cx - 160, cy + 190, cx + 160, cy + 240), fill=(50, 44, 38))
    d.rectangle((cx - 340, cy + 240, cx + 340, cy + 290), fill=(70, 62, 54))
    # pixel game
    gx = cx - 230 + int((fr * 7) % 440)
    for i in range(6):
        d.rectangle((cx - 200 + i * 70, cy - 150, cx - 170 + i * 70, cy - 125), fill=(90, 255, 120))
    d.polygon([(cx, cy + 60), (cx - 30, cy + 110), (cx + 30, cy + 110)], fill=(90, 255, 120))
    by = cy + 50 - int((fr * 18) % 200)
    d.rectangle((cx - 4, by, cx + 4, by + 18), fill=(200, 255, 200))
    if t > 0.25:
        text_c(d, (cx, cy - 40), "BLASTAR", fnt("space", 70), (90, 255, 120))

def chart(d, box, pts, t, col, width=14):
    x0, y0, x1, y1 = box
    n = len(pts) - 1
    k = ease(t) * n
    out = []
    for i, p in enumerate(pts):
        if i <= k: out.append(p)
        else:
            a = pts[i - 1]; f = k - (i - 1)
            out.append((a[0] + (p[0] - a[0]) * f, a[1] + (p[1] - a[1]) * f)); break
    xy = [(x0 + (x1 - x0) * px, y1 - (y1 - y0) * py) for px, py in out]
    if len(xy) > 1: d.line(xy, fill=col, width=width, joint="curve")
    if xy: d.ellipse((xy[-1][0] - 18, xy[-1][1] - 18, xy[-1][0] + 18, xy[-1][1] + 18), fill=col)

# ---------- scenes (local time lt, scene length L, absolute frame fr) ----------
def s1(img, d, lt, L, fr):
    img.alpha_composite(bgs()["grid"])
    c = bgs()["circle"].resize((520, 520))
    img.alpha_composite(c.rotate(-lt * 20), (280, 330))
    # pixel ship
    for (x, y) in [(0, -2), (-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-2, 1), (2, 1)]:
        d.rectangle((540 + x * 44 - 22, 590 + y * 44 - 22, 540 + x * 44 + 22, 590 + y * 44 + 22), fill=INK)
    label_tag(d, 540, 900, "AGE 12", 60)
    v = counter(500, 9e11, (lt - 1.6) / 2.6) if lt > 1.6 else 500
    s = "$500" if lt < 1.6 else money(v)
    pop_text(img, s + ("+" if lt > 4.2 else ""), fnt("anton", 190), ORANGE, 540, 1150, (lt) / .35, 8, INK)

def s2(img, d, lt, L, fr):
    img.alpha_composite(bgs()["warm"])
    pop_text(img, "pretoria, 1971", fnt("serif", 120), INK, 540, 330, lt / .5)
    computer(d, 540, 800, lt / L, fr)
    if lt > L * .55:
        label_tag(d, 540, 1170, "SELF-TAUGHT CODER", 64, CREAM, INK)
    vintage(img, fr)

def s3(img, d, lt, L, fr):
    img.alpha_composite(bgs()["warm"])
    # simple map dots
    sa, ca = (650, 1050), (330, 420)
    d.ellipse((sa[0] - 26, sa[1] - 26, sa[0] + 26, sa[1] + 26), fill=RED)
    text_c(d, (sa[0], sa[1] + 70), "SOUTH AFRICA", fnt("bebas", 64), INK)
    t = ease((lt - .3) / 2.0)
    pts = []
    for i in range(41):
        u = i / 40 * t
        x = sa[0] + (ca[0] - sa[0]) * u
        y = sa[1] + (ca[1] - sa[1]) * u - math.sin(u / max(t, 1e-6) * math.pi if t else 0) * 160 * t
        pts.append((x, y))
    for i in range(0, len(pts) - 1, 2):
        d.line((pts[i], pts[i + 1]), fill=INK, width=10)
    if t >= .98:
        d.ellipse((ca[0] - 26, ca[1] - 26, ca[0] + 26, ca[1] + 26), fill=RED)
        text_c(d, (ca[0], ca[1] - 70), "CANADA · AGE 17", fnt("bebas", 64), INK)
    if lt > L * .5:
        k = (lt - L * .5) / .4
        card(d, (140, 1260, 940, 1440), CREAM)
        pop_text(img, "ZIP2 · 1995", fnt("anton", 110), ORANGE, 540, 1350, k, 6, INK)
    vintage(img, fr)

def s4(img, d, lt, L, fr):
    img.alpha_composite(bgs()["grid"])
    label_tag(d, 540, 300, "1999 · COMPAQ BUYS ZIP2", 70)
    v = counter(1e6, 3.07e8, lt / 2.0)
    pop_text(img, money(v), fnt("anton", 220), INK, 540, 640, lt / .3, 0)
    if lt > L * .5:
        k = (lt - L * .5)
        img.alpha_composite(bgs()["marker"].resize((760, 200)), (160, 920))
        pop_text(img, "ELON: ~$22M", fnt("anton", 140), INK, 540, 1020, k / .35)

def s5(img, d, lt, L, fr):
    img.alpha_composite(bgs()["grid"])
    beats = [(0, "X.com"), (L * .28, "PayPal"), (L * .52, "eBay buys: $1.5B"), (L * .76, "ELON: ~$176M")]
    cur = [b for b in beats if lt >= b[0]][-1]
    i = beats.index(cur)
    col = [INK, (0, 80, 200), INK, ORANGE][i]
    size = [200, 200, 120, 150][i]
    dx, dy = shake(fr, int((START[4] + cur[0]) * FPS))
    pop_text(img, cur[1], fnt("anton", size), col, 540 + dx, 760 + dy, (lt - cur[0]) / .3, 8 if i == 3 else 0, INK)
    for j in range(i):
        text_c(d, (540, 1040 + j * 70), beats[j][1], fnt("bebas", 60), (110, 100, 90))

def s6(img, d, lt, L, fr):
    img.alpha_composite(bgs()["bw"])
    pop_text(img, "ALMOST BROKE", fnt("anton", 150), INK, 540, 280, lt / .4, rot=-3)
    xs = [270, 540, 810]
    for k, x in enumerate(xs):
        rocket(d, x, 720, .9, (40, 40, 40))
        red_x(d, x, 720, 120, (lt - (L * .35 + k * .55)) / .35)
    if lt > L * .62:
        t = (lt - L * .62) / (L * .3)
        chart(d, (120, 1050, 960, 1400), [(0, .95), (.3, .7), (.5, .75), (.75, .35), (1, .08)], t, RED)
        text_c(d, (540, 1460), "TESLA CASH", fnt("bebas", 60), RED)
    grain(img, fr)

def s7(img, d, lt, L, fr):
    img.alpha_composite(bgs()["dark"])
    r = random.Random(7)
    for _ in range(90):
        x, y = r.randint(0, W), r.randint(0, 1300)
        b = 120 + int(80 * math.sin(fr * .2 + x))
        d.point((x, y), fill=(b, b, b))
    rise = ease(lt / (L * .8))
    cy = 1350 - rise * 900
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse((540 - 220, cy + 80, 540 + 220, cy + 520), fill=(255, 150, 40, 140))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    rocket(d, 540, cy, 1.1, (235, 228, 215), flame=.8 + .2 * math.sin(fr))
    text_c(d, (540, 260), "4TH LAUNCH · ORBIT", fnt("bebas", 80), GOLD)
    if lt > L * .5:
        pop_text(img, "NASA CONTRACT", fnt("anton", 120), GOLD, 540, 1380, (lt - L * .5) / .3, 6, INK, rot=-6)
    vintage(img, fr)

def s8(img, d, lt, L, fr):
    img.alpha_composite(bgs()["grid"])
    chart(d, (120, 700, 960, 1300), [(0, .05), (.2, .1), (.4, .2), (.55, .3), (.7, .45), (.85, .7), (1, .97)], lt / (L * .8), GREEN, 18)
    v = counter(1e9, 9e11, lt / (L * .8))
    pop_text(img, money(v) + ("+" if lt > L * .8 else ""), fnt("anton", 190), INK, 540, 420, lt / .3, 0)
    if lt > L * .6:
        label_tag(d, 540, 1450, "#1 RICHEST ON EARTH", 80, CREAM, (0, 120, 70))

def s9(img, d, lt, L, fr):
    img.alpha_composite(bgs()["dark"])
    pop_text(img, "Would you bet", fnt("serif", 130), CREAM, 540, 620, lt / .4)
    pop_text(img, "everything", fnt("anton", 170), ORANGE, 540, 800, (lt - .3) / .4)
    pop_text(img, "— twice?", fnt("serif", 130), CREAM, 540, 980, (lt - .6) / .4)
    if lt > L * .55:
        label_tag(d, 540, 1200, "FOLLOW FOR MORE MONEY STORIES", 58, INK, GOLD)
    vintage(img, fr)

SCENES = [s1, s2, s3, s4, s5, s6, s7, s8, s9]

# ---------- captions ----------
def caption_chunks():
    out = []
    for i, cap in enumerate(CAPS):
        words = cap.split()
        voice = DUR[i] - GAP
        total = sum(len(w) + 1 for w in words)
        t = START[i]; acc = 0
        chunks = [words[j:j + 3] for j in range(0, len(words), 3)]
        for ch in chunks:
            n = sum(len(w) + 1 for w in ch)
            a = START[i] + voice * acc / total
            acc += n
            b = START[i] + voice * acc / total
            out.append((a, b, ch))
    return out
CHUNKS = caption_chunks()

def draw_caption(img, t):
    for a, b, ch in CHUNKS:
        if a <= t < b:
            f = fnt("mont", 74)
            d = ImageDraw.Draw(img)
            # current word highlight
            per = (b - a) / len(ch); k = min(len(ch) - 1, int((t - a) / per))
            widths = [d.textlength(w.upper() + " ", font=f) for w in ch]
            x = W / 2 - sum(widths) / 2
            y = 1640
            for j, w in enumerate(ch):
                col = (255, 214, 0) if j == k else (255, 255, 255)
                d.text((x, y), w.upper(), font=f, fill=col, anchor="lm", stroke_width=9, stroke_fill=(0, 0, 0))
                x += widths[j]
            return

# ---------- frame ----------
def frame(fr):
    random.seed(fr)
    t = fr / FPS
    i = max(j for j in range(9) if START[j] <= t) if t < START[-1] + DUR[-1] else 8
    lt = t - START[i]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    d = ImageDraw.Draw(img)
    SCENES[i](img, d, lt, DUR[i], fr)
    # whip-in transition: first 6 frames slide
    if lt < .2 and i > 0:
        off = int((1 - ease(lt / .2)) * W * .25)
        img = img.transform((W, H), Image.AFFINE, (1, 0, -off, 0, 1, 0), fillcolor=(0, 0, 0, 255))
    draw_caption(img, t)
    return img.convert("RGB").tobytes()

# ---------- audio ----------
def build_audio(path):
    sr = 44100
    n = int(TOTAL * sr)
    mix = np.zeros(n, np.float32)
    def add(p, at, vol=1.0):
        with wave.open(p) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
            srx = w.getframerate()
        if srx != sr:
            a = np.interp(np.linspace(0, len(a), int(len(a) * sr / srx), endpoint=False), np.arange(len(a)), a)
        s = int(at * sr); e = min(n, s + len(a)); mix[s:e] += a[:e - s] * vol
    voice = np.zeros(n, np.float32)
    for i in range(9):
        with wave.open(os.path.join(VOICE, f"l{i+1}.wav")) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            srx = w.getframerate()
        a = np.interp(np.linspace(0, len(a), int(len(a) * sr / srx), endpoint=False), np.arange(len(a)), a)
        s = int(START[i] * sr); e = min(n, s + len(a)); voice[s:e] += a[:e - s]
    voice *= 0.9 / max(1e-6, np.abs(voice).max())
    # music: dark cinematic pad + soft pulse, at about half the voice loudness
    t = np.arange(n) / sr
    pad = sum(np.sin(2 * np.pi * f * t) * g for f, g in [(55, .5), (82.4, .3), (110, .25), (164.8, .12)])
    pulse = np.sin(2 * np.pi * 55 * t) * (np.exp(-((t * 2) % 1) * 6)) * .5
    music = (pad * .6 + pulse) * np.clip(t / 2, 0, 1) * np.clip((TOTAL - t) / 2, 0, 1)
    vr = np.sqrt(np.mean(voice[voice != 0] ** 2)) if np.any(voice) else .1
    music *= (vr * 0.5) / np.sqrt(np.mean(music ** 2))
    mix += voice + music
    S = START
    sfx = [("tick.wav", .2, .6), ("hit-boom.wav", S[0] + 4.1, .8), ("whoosh.wav", S[1], .6), ("whoosh.wav", S[2], .6),
           ("pop.wav", S[2] + 2.3, .7), ("whoosh.wav", S[3], .6), ("cash-ding.wav", S[3] + DUR[3] * .5, .7),
           ("whoosh.wav", S[4], .6), ("cash-ding.wav", S[4] + DUR[4] * .76, .7), ("whoosh.wav", S[5], .6)]
    sfx += [("hit-boom.wav", S[5] + DUR[5] * .35 + k * .55, .6) for k in range(3)]
    sfx += [("riser.wav", S[6], .6), ("hit-boom.wav", S[6] + DUR[6] * .5, .8), ("whoosh.wav", S[7], .6),
            ("cash-ding.wav", S[7] + DUR[7] * .8, .7), ("whoosh.wav", S[8], .6)]
    for nme, at, v in sfx: add(SFX(nme), at, v * .55)
    mix /= max(1.0, np.abs(mix).max() / .95)
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    aud = OUT + ".wav"
    build_audio(aud)
    nf = int(TOTAL * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-i", aud, "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                          "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT],
                         stdin=subprocess.PIPE)
    with Pool(4, initializer=bgs) as pool:
        for k, b in enumerate(pool.imap(frame, range(nf), chunksize=8)):
            p.stdin.write(b)
            if k % 300 == 0: print("frame", k, "/", nf, flush=True)
    p.stdin.close(); p.wait()
    os.remove(aud)
    print("done", OUT, round(TOTAL, 1), "s")
