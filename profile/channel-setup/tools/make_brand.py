"""Spaceflight Archive channel art v2 (documentary identity, no audio motifs).

Usage: python make_brand_v2.py <assets_dir> <fonts_dir> <barlow_xb.ttf> <dark_frame.jpg> <bright_frame.jpg> <banner_photo.jpg>
"""
import random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(sys.argv[1]); PREV = OUT / "previews"; PREV.mkdir(parents=True, exist_ok=True)
FONTS = Path(sys.argv[2]); FONT_XB = sys.argv[3]
DARK_SRC, BRIGHT_SRC, BANNER_SRC = sys.argv[4], sys.argv[5], sys.argv[6]
MONO = str(FONTS / "IBMPlexMono-Bold.ttf"); MONO_M = str(FONTS / "IBMPlexMono-Medium.ttf")
SERIF_I = str(FONTS / "IBMPlexSerif-MediumItalic.ttf")

NAVY = (11, 18, 32); NAVY2 = (22, 34, 58)
AMBER = (255, 159, 28); ICE = (125, 211, 252); SKY = (56, 189, 248); WHITE = (255, 255, 255)
random.seed(7)

SLOGAN = "SPACEFLIGHT HISTORY DOCUMENTARIES"
LINE3 = "Archive film  ·  Mission records  ·  The decisions behind every flight"


def font(p, s):
    return ImageFont.truetype(p, s)


def radial_bg(w, h, c_in, c_out, cx=0.5, cy=0.5, r=0.75):
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.clip(np.sqrt(((xx - cx * w) / w) ** 2 + ((yy - cy * h) / h) ** 2) / r, 0, 1)[..., None]
    arr = np.array(c_in) * (1 - dist) + np.array(c_out) * dist
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def centered_text(d, cx, cy, s, f, **kw):
    b = d.textbbox((0, 0), s, font=f)
    d.text((cx - (b[2] - b[0]) / 2 - b[0], cy - (b[3] - b[1]) / 2 - b[1]), s, font=f, **kw)
    return b


def brackets(d, box, k, w, color):
    L, T, R, B = box
    for cx, cy, sx, sy in [(L, T, 1, 1), (R, T, -1, 1), (L, B, 1, -1), (R, B, -1, -1)]:
        d.line([(cx, cy), (cx + sx * k, cy)], fill=color, width=w)
        d.line([(cx, cy), (cx, cy + sy * k)], fill=color, width=w)


# ------------------------------------------------------------------ marks
def mark_pa1(S, bug=False):
    """Viewfinder mark: white SA framed by 4 ice-blue corner brackets, amber underline bar."""
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(FONT_XB, int(S * (0.50 if not bug else 0.56)))
    cy = S * (0.47 if not bug else 0.46)
    m = S * (0.22 if not bug else 0.12)
    box = (m, S * (0.25 if not bug else 0.16), S - m, S * (0.75 if not bug else 0.80))
    brackets(d, box, int(S * 0.11), int(S * (0.026 if not bug else 0.04)), ICE + (255,))
    centered_text(d, S / 2, cy, "SA", f, fill=WHITE + (255,))
    bw, bh = S * (0.20 if not bug else 0.26), S * (0.022 if not bug else 0.036)
    yb = S * (0.665 if not bug else 0.715)
    d.rectangle([S / 2 - bw / 2, yb, S / 2 + bw / 2, yb + bh], fill=AMBER + (255,))
    return img


def mark_pa2(S, bug=False):
    """Trajectory mark (PA2, chosen by Seep 2026-12-19): white SA with a BOLD amber ascent arc rising
    from lower-left past the A, ending in a white satellite dot. v3: arc and dot thickened so they read
    at 48 px and on bright scenes; a clear gap is cut out of the letters where the arc crosses them."""
    def arc_pts(n=240):
        p0 = np.array([S * 0.08, S * (0.82 if not bug else 0.86)])
        p1 = np.array([S * (0.80 if not bug else 0.86), S * (0.86 if not bug else 0.92)])
        p2 = np.array([S * (0.80 if not bug else 0.86), S * (0.24 if not bug else 0.12)])
        return [tuple((1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t ** 2 * p2) for t in np.linspace(0, 1, n)], p2
    pts, p2 = arc_pts()
    w = S * (0.060 if not bug else 0.080)        # arc stroke (v2: 0.03 / 0.045)
    gap = S * (0.030 if not bug else 0.035)      # clearance cut into letters
    r = S * (0.068 if not bug else 0.088)        # satellite dot (v2: 0.035 / 0.05)
    def stroke(draw, width, fill, taper=True):
        n = len(pts)
        for i in range(n - 1):
            k = (0.55 + 0.45 * i / n) if taper else 1.0
            ww = width * k
            draw.line([pts[i], pts[i + 1]], fill=fill, width=max(2, int(ww)))
            x, y = pts[i]; draw.ellipse([x - ww / 2, y - ww / 2, x + ww / 2, y + ww / 2], fill=fill)
    # letters
    letters = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ld = ImageDraw.Draw(letters)
    f = font(FONT_XB, int(S * (0.48 if not bug else 0.52)))
    centered_text(ld, S * (0.42 if not bug else 0.39), S * (0.47 if not bug else 0.45), "SA", f, fill=WHITE + (255,))
    # cut a gap in the letters along the arc and around the dot
    cut = Image.new("L", (S, S), 0); cd = ImageDraw.Draw(cut)
    stroke(cd, w + 2 * gap, 255, taper=False)
    x, y = p2; R = r + gap; cd.ellipse([x - R, y - R, x + R, y + R], fill=255)
    la = np.array(letters.split()[3]).astype(np.int32) - np.array(cut).astype(np.int32)
    letters.putalpha(Image.fromarray(np.clip(la, 0, 255).astype(np.uint8)))
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0)); img.alpha_composite(letters)
    d = ImageDraw.Draw(img)
    stroke(d, w, AMBER + (255,))
    d.ellipse([x - r, y - r, x + r, y + r], fill=WHITE + (255,))
    return img


def avatar(mark_fn, size=800):
    S = size * 2
    bg = radial_bg(S, S, NAVY2, NAVY, r=0.7).convert("RGBA")
    bg.alpha_composite(mark_fn(S))
    return bg.convert("RGB").resize((size, size), Image.LANCZOS)


def bug(mark_fn, size):
    """Transparent overlay: mark + dark outline + soft drop shadow for any background."""
    S = size * 4
    m = mark_fn(S, bug=True)
    a = m.split()[3]
    outline = a.filter(ImageFilter.MaxFilter(int(S * 0.025) | 1))
    shadow = a.filter(ImageFilter.MaxFilter(int(S * 0.02) | 1)).filter(ImageFilter.GaussianBlur(S * 0.035))
    base = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0)); sh.putalpha(shadow.point(lambda v: int(v * 0.55)))
    ol = Image.new("RGBA", (S, S), (5, 9, 16, 0)); ol.putalpha(outline.point(lambda v: int(v * 0.85)))
    base.alpha_composite(sh); base.alpha_composite(ol); base.alpha_composite(m)
    return base.resize((size, size), Image.LANCZOS)


# ------------------------------------------------------------------ frames
def frame_1920(src, box):
    im = Image.open(src).convert("RGB").crop(box)
    return im.resize((1920, 1080), Image.LANCZOS)


def bug_on_frame(frame, bug_img, label):
    """Skin spec (core/remotion/src/skins.extra.ts): size 88, right 52, top 44, opacity 0.8."""
    fr = frame.convert("RGBA")
    b = bug_img.resize((88, 88), Image.LANCZOS)
    b.putalpha(b.split()[3].point(lambda v: int(v * 0.8)))
    fr.alpha_composite(b, (1920 - 52 - 88, 44))
    # zoom inset of the corner (2x), bottom-left
    corner = fr.crop((1920 - 360, 0, 1920, 200)).resize((720, 400), Image.LANCZOS)
    d = ImageDraw.Draw(fr)
    fr.alpha_composite(corner, (24, 1080 - 424))
    d.rectangle([24, 1080 - 424, 24 + 720, 1080 - 24], outline=(255, 255, 0, 255), width=3)
    d.text((32, 1080 - 456), label + "  |  inset: top-right corner at 2x", font=font(MONO_M, 22), fill=(255, 255, 0, 255))
    return fr.convert("RGB")


# ------------------------------------------------------------------ banners
W, H = 2560, 1440
SAFE = (507, 508, 2053, 931)


def grain(img, amt=10):
    arr = np.array(img).astype(np.int16)
    n = np.random.default_rng(3).normal(0, amt, arr.shape[:2])[..., None]
    return Image.fromarray(np.clip(arr + n, 0, 255).astype(np.uint8))


def banner_text(img, x, y1, align_left=True, size1=150):
    d = ImageDraw.Draw(img, "RGBA")
    f1, f2, f3 = font(FONT_XB, size1), font(MONO, int(size1 * 0.28)), font(MONO_M, int(size1 * 0.19))
    t1 = "SPACEFLIGHT ARCHIVE"
    b1 = d.textbbox((0, 0), t1, font=f1)
    w1 = b1[2] - b1[0]
    if not align_left:
        x = (SAFE[0] + SAFE[2] - w1) / 2
    d.text((x - b1[0], y1 - b1[1]), t1, font=f1, fill=WHITE)
    y2 = y1 + (b1[3] - b1[1]) + int(size1 * 0.2)
    # amber rule + slogan
    sp = int(size1 * 0.05)
    sw = sum(d.textbbox((0, 0), c, font=f2)[2] for c in SLOGAN) + sp * len(SLOGAN)
    xs = x if align_left else (SAFE[0] + SAFE[2] - sw) / 2
    cx = xs
    for c in SLOGAN:
        d.text((cx, y2), c, font=f2, fill=AMBER)
        cx += (d.textbbox((0, 0), c, font=f2)[2] if c != " " else f2.size * 0.45) + sp
    y3 = y2 + int(size1 * 0.5)
    w3 = d.textbbox((0, 0), LINE3, font=f3)[2]
    x3 = x if align_left else (SAFE[0] + SAFE[2] - w3) / 2
    d.text((x3, y3), LINE3, font=f3, fill=(214, 230, 245, 235))


def banner_pa1():
    """NASA archive photo sts061-73-040 (Hubble nears Endeavour, STS-61, Dec 1993), public domain.
    Photo placed on a black canvas (the frame's own background is space-black) so Hubble sits left
    and the title sits on clean black on the right."""
    src = Image.open(BANNER_SRC).convert("RGB")
    k = 0.45
    sm = src.resize((int(src.width * k), int(src.height * k)), Image.LANCZOS)
    canvas = Image.new("RGB", (W, H), (0, 0, 0))
    ox, oy = int(640 - 2449 * k), int(720 - 2698 * k)
    canvas.paste(sm, (ox, oy))
    arr = np.array(canvas).astype(np.float32)
    # feather the photo's right edge into black and darken behind the text
    xx = np.arange(W)
    edge = ox + sm.width
    fade = np.clip((edge - xx) / 260.0, 0, 1)
    textshade = np.clip(1 - (xx - 1050) / 300.0, 0.25, 1)
    arr *= (fade * textshade)[None, :, None]
    yy = np.linspace(-1, 1, H)[:, None]
    arr *= np.clip(1.1 - 0.3 * yy ** 2, 0, 1)[..., None]
    img = grain(Image.fromarray(arr.clip(0, 255).astype(np.uint8)), 5)
    d = ImageDraw.Draw(img, "RGBA")
    banner_text(img, 1150, 590, size1=106)
    d.text((1150, SAFE[3] - 40), "Photo: NASA archive sts061-73-040  \u00b7  STS-61, December 1993", font=font(MONO_M, 19), fill=(190, 200, 215, 170))
    return img


def banner_pa2():
    """Self-built cinematic plate: night-side Earth limb at sunrise, stars, film grain, letterbox."""
    img = radial_bg(W, H, (14, 22, 40), (3, 5, 10), cx=0.5, cy=0.9, r=0.9)
    dr = ImageDraw.Draw(img, "RGBA")
    for _ in range(1100):
        x, y = random.uniform(0, W), random.uniform(0, H * 0.75)
        r = random.choice([0.6, 0.8, 1.0, 1.3]); a = random.randint(50, 210)
        dr.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))
    # earth limb: big circle centred far below
    R = 3600; cx, cy = W * 0.5, H + R - 330
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
    for i, (col, wdt) in enumerate([((255, 170, 70, 120), 70), ((125, 211, 252, 90), 40), ((200, 235, 255, 200), 8)]):
        g.ellipse([cx - R - wdt / 2, cy - R - wdt / 2, cx + R + wdt / 2, cy + R + wdt / 2], outline=col, width=wdt)
    glow = glow.filter(ImageFilter.GaussianBlur(22))
    img = img.convert("RGBA"); img.alpha_composite(glow)
    dr = ImageDraw.Draw(img)
    dr.ellipse([cx - R, cy - R, cx + R, cy + R], fill=(6, 12, 22, 255))
    # sunrise flare at right of limb
    fl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
    fx, fy = W * 0.78, H - 330 + 60
    for rr, a in [(420, 40), (220, 80), (90, 170), (30, 255)]:
        fd.ellipse([fx - rr, fy - rr * 0.35, fx + rr, fy + rr * 0.35], fill=(255, 196, 120, a))
    fl = fl.filter(ImageFilter.GaussianBlur(30)); img.alpha_composite(fl)
    img = grain(img.convert("RGB"), 7)
    d = ImageDraw.Draw(img, "RGBA")
    # thin letterbox bars on TV view
    d.rectangle([0, 0, W, 90], fill=(0, 0, 0, 255)); d.rectangle([0, H - 90, W, H], fill=(0, 0, 0, 255))
    brackets(d, (SAFE[0] + 20, SAFE[1] - 4, SAFE[2] - 20, SAFE[3] + 4), 46, 5, SKY)
    banner_text(img, 0, 575, align_left=False, size1=150)
    return img


def banner_previews(b, name):
    pw = 1280; s = pw / W
    full = b.resize((pw, int(pw * H / W)), Image.LANCZOS); d = ImageDraw.Draw(full)
    d.rectangle([0, 508 * s, pw - 1, 931 * s], outline=(255, 255, 0), width=2)
    d.rectangle([SAFE[0] * s, SAFE[1] * s, SAFE[2] * s, SAFE[3] * s], outline=(0, 255, 120), width=2)
    f = font(MONO_M, 16)
    d.text((8, 508 * s - 22), "desktop (2560x423)", font=f, fill=(255, 255, 0))
    d.text((SAFE[0] * s + 6, SAFE[3] * s + 6), "safe area / mobile (1546x423)", font=f, fill=(0, 255, 120))
    full.save(PREV / f"{name}-zones.png")
    b.crop((0, 508, W, 931)).resize((1280, 212), Image.LANCZOS).save(PREV / f"{name}-desktop-view.png")
    b.crop(SAFE).resize((773, 211), Image.LANCZOS).save(PREV / f"{name}-mobile-view.png")


def circle(img, px):
    im = img.resize((px, px), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (px * 4, px * 4), 0); ImageDraw.Draw(m).ellipse([0, 0, px * 4 - 1, px * 4 - 1], fill=255)
    im.putalpha(m.resize((px, px), Image.LANCZOS)); return im


def avatar_sheet(items):
    for mode, bgc, fg in [("light", (255, 255, 255), (20, 20, 20)), ("dark", (15, 15, 15), (235, 235, 235))]:
        sh = Image.new("RGB", (900, 500), bgc); d = ImageDraw.Draw(sh); f = font(MONO_M, 18)
        for row, (label, av) in enumerate(items):
            y = 20 + row * 240; d.text((20, y), label, font=f, fill=fg); x = 20
            for px in (176, 98, 48, 32, 24):
                c = circle(av, px); sh.paste(c, (x, y + 30), c); d.text((x, y + 34 + px), f"{px}px", font=f, fill=fg); x += px + 60
        sh.save(PREV / f"logo-avatar-sizes-{mode}.png")


def main():
    global PREV
    dark = frame_1920(DARK_SRC, (0, 1100, 4779, 1100 + 2688))
    bright = frame_1920(BRIGHT_SRC, (0, 0, 2387, 1343))
    ARCH = OUT / "archive-pa1"; (ARCH / "previews").mkdir(parents=True, exist_ok=True)
    out = {}
    for tag, fn, dst in [("pa2", mark_pa2, OUT), ("pa1", mark_pa1, ARCH)]:
        pv = dst / "previews"
        a = avatar(fn); a.save(dst / f"logo-{tag}-avatar-800.png"); out[tag] = a
        b512 = bug(fn, 512); b512.save(dst / f"logo-{tag}-bug-512.png")
        b256 = bug(fn, 256); b256.save(dst / f"logo-{tag}-bug-256.png")
        bug_on_frame(dark, b512, f"{tag.upper()} bug on dark NASA frame sts061-73-040").save(pv / f"logo-{tag}-bug-on-dark-1920.jpg", quality=90)
        bug_on_frame(bright, b512, f"{tag.upper()} bug on bright NASA frame 8552025").save(pv / f"logo-{tag}-bug-on-bright-1920.jpg", quality=90)
    avatar_sheet([("PA2 (chosen 2026-12-19, bold arc v3)", out["pa2"]), ("PA1 (archived)", out["pa1"])])
    wm = bug(mark_pa2, 150); wm.save(OUT / "watermark-150.png")
    pv = Image.new("RGB", (600, 200), (30, 30, 30)); pv.paste(Image.new("RGB", (300, 200), (225, 225, 225)), (300, 0))
    pv.paste(wm, (75, 25), wm); pv.paste(wm, (375, 25), wm); pv.save(PREV / "watermark-on-dark-and-light.png")
    b1, b2 = banner_pa1(), banner_pa2()
    b2.save(OUT / "banner-pa2-2560x1440.jpg", quality=92); banner_previews(b2, "banner-pa2")

    keep = PREV; PREV = ARCH / "previews"
    b1.save(ARCH / "banner-pa1-2560x1440.jpg", quality=92); banner_previews(b1, "banner-pa1")
    PREV = keep


main()
