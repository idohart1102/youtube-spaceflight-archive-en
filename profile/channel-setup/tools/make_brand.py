"""Build Spaceflight Archive channel art (logo x2, banner x2, watermark, previews)."""
import math, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(sys.argv[1])
PREV = OUT / "previews"
FONT_XB = "/tmp/sa-build/BarlowCondensed-ExtraBold.ttf"
FONTS = Path(sys.argv[2])  # core/remotion/public/fonts
MONO = str(FONTS / "IBMPlexMono-Bold.ttf")
MONO_M = str(FONTS / "IBMPlexMono-Medium.ttf")
EARTHRISE = sys.argv[3]

NAVY = (11, 18, 32)
NAVY2 = (20, 32, 54)
AMBER = (255, 159, 28)
ICE = (125, 211, 252)
SKY = (56, 189, 248)
WHITE = (255, 255, 255)

random.seed(7)
np.random.seed(7)


def font(path, size):
    return ImageFont.truetype(path, size)


def waveform(n, seed=3):
    """Speech-like envelope: bursts of syllables with pauses (illustrative only)."""
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 1, n)
    env = np.zeros(n)
    t = 0.0
    while t < 1:
        dur = rng.uniform(0.03, 0.09)
        amp = rng.uniform(0.35, 1.0)
        c = t + dur / 2
        env += amp * np.exp(-((x - c) ** 2) / (2 * (dur / 3.2) ** 2))
        t += dur + rng.uniform(0.0, 0.05)
    env = np.clip(env, 0, 1)
    jitter = rng.uniform(0.55, 1.0, n)
    return env * jitter


def draw_bars(d, x0, x1, yc, hmax, color, bar_w, gap, seed=3, minh=2):
    n = int((x1 - x0) // (bar_w + gap))
    w = waveform(n, seed)
    for i, a in enumerate(w):
        h = max(minh, a * hmax)
        x = x0 + i * (bar_w + gap)
        d.rounded_rectangle([x, yc - h / 2, x + bar_w, yc + h / 2], radius=bar_w / 2, fill=color)


def text_w(d, s, f, spacing=0):
    if spacing == 0:
        b = d.textbbox((0, 0), s, font=f)
        return b[2] - b[0]
    return sum(d.textbbox((0, 0), ch, font=f)[2] - d.textbbox((0, 0), ch, font=f)[0] for ch in s) + spacing * (len(s) - 1)


def draw_spaced(d, xy, s, f, fill, spacing):
    x, y = xy
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill)
        b = d.textbbox((0, 0), ch, font=f)
        x += (b[2] - b[0]) + spacing if ch != " " else f.size * 0.35 + spacing


def radial_bg(w, h, c_in, c_out, cx=0.5, cy=0.5, r=0.75):
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt(((xx - cx * w) / w) ** 2 + ((yy - cy * h) / h) ** 2) / r
    dist = np.clip(dist, 0, 1)[..., None]
    arr = np.array(c_in) * (1 - dist) + np.array(c_out) * dist
    return Image.fromarray(arr.astype(np.uint8), "RGB")


def stars(img, count, maxr=1.6, alpha=(60, 220)):
    d = ImageDraw.Draw(img, "RGBA")
    w, h = img.size
    for _ in range(count):
        x, y = random.uniform(0, w), random.uniform(0, h)
        r = random.choice([0.6, 0.8, 1.0, 1.2, maxr])
        a = random.randint(*alpha)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, a))


# ---------------------------------------------------------------- LOGOS
def logo_pa1(size=800):
    """Navy disc, big white SA, amber waveform underline, ice ring."""
    S = size * 2  # supersample
    img = radial_bg(S, S, NAVY2, NAVY, r=0.7)
    d = ImageDraw.Draw(img)
    # ice ring (inside YouTube circle crop)
    m = int(S * 0.045)
    d.ellipse([m, m, S - m, S - m], outline=ICE, width=int(S * 0.018))
    f = font(FONT_XB, int(S * 0.56))
    s = "SA"
    b = d.textbbox((0, 0), s, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    x = (S - tw) / 2 - b[0]
    y = S * 0.43 - th / 2 - b[1]
    d.text((x, y), s, font=f, fill=WHITE)
    # amber waveform under the letters
    draw_bars(d, S * 0.25, S * 0.75, S * 0.735, S * 0.11, AMBER, bar_w=S * 0.014, gap=S * 0.009, seed=11, minh=S * 0.012)
    return img.resize((size, size), Image.LANCZOS)


def logo_pa2(size=800):
    """Amber disc, navy SA, orbit ellipse crossing with ice dot (mission-patch feel)."""
    S = size * 2
    img = Image.new("RGB", (S, S), AMBER)
    d = ImageDraw.Draw(img)
    f = font(FONT_XB, int(S * 0.58))
    s = "SA"
    b = d.textbbox((0, 0), s, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    x = (S - tw) / 2 - b[0]
    y = S * 0.5 - th / 2 - b[1]
    # orbit ellipse behind letters (tilted)
    orb = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(orb)
    od.ellipse([S * 0.1, S * 0.36, S * 0.9, S * 0.64], outline=NAVY + (255,), width=int(S * 0.02))
    orb = orb.rotate(-18, resample=Image.BICUBIC, center=(S / 2, S / 2))
    img.paste(orb, (0, 0), orb)
    d = ImageDraw.Draw(img)
    d.text((x, y), s, font=f, fill=NAVY, stroke_width=int(S * 0.018), stroke_fill=AMBER)
    # satellite dot on orbit (upper right)
    ang = math.radians(-18)
    px, py = S / 2 + S * 0.4 * math.cos(math.radians(-35)), S / 2 + S * 0.14 * math.sin(math.radians(-35))
    rx = S / 2 + (px - S / 2) * math.cos(ang) - (py - S / 2) * math.sin(ang)
    ry = S / 2 + (px - S / 2) * math.sin(ang) + (py - S / 2) * math.cos(ang)
    r = S * 0.04
    d.ellipse([rx - r, ry - r, rx + r, ry + r], fill=WHITE, outline=NAVY, width=int(S * 0.012))
    return img.resize((size, size), Image.LANCZOS)


def watermark(size=150):
    S = size * 4
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    f = font(FONT_XB, int(S * 0.62))
    s = "SA"
    b = d.textbbox((0, 0), s, font=f)
    tw, th = b[2] - b[0], b[3] - b[1]
    x = (S - tw) / 2 - b[0]
    y = S * 0.40 - th / 2 - b[1]
    d.text((x, y), s, font=f, fill=WHITE + (255,), stroke_width=int(S * 0.025), stroke_fill=(0, 0, 0, 150))
    draw_bars(d, S * 0.16, S * 0.84, S * 0.80, S * 0.16, AMBER + (255,), bar_w=S * 0.022, gap=S * 0.014, seed=11, minh=S * 0.02)
    return img.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------- BANNERS
W, H = 2560, 1440
SAFE = (507, 508, 2053, 931)  # 1546 x 423 centred


def banner_text(img, x_left, x_right, align="center"):
    d = ImageDraw.Draw(img, "RGBA")
    f1 = font(FONT_XB, 168)
    f2 = font(MONO, 50)
    f3 = font(MONO_M, 30)
    t1 = "SPACEFLIGHT ARCHIVE"
    t2 = "THE ACTUAL MISSION AUDIO"
    t3 = "Original NASA tapes  ·  Archive film  ·  The calls that decided each mission"
    sp2 = 9
    w1 = text_w(d, t1, f1)
    w2 = text_w(d, t2, f2, sp2)
    w3 = text_w(d, t3, f3)
    def xpos(w):
        return (x_left + x_right - w) / 2 if align == "center" else x_left
    y1 = 548
    b1 = d.textbbox((0, 0), t1, font=f1)
    d.text((xpos(w1) - b1[0], y1 - b1[1]), t1, font=f1, fill=WHITE)
    y2 = y1 + (b1[3] - b1[1]) + 34
    draw_spaced(d, (xpos(w2), y2), t2, f2, AMBER, sp2)
    y3 = y2 + 86
    d.text((xpos(w3), y3), t3, font=f3, fill=(214, 230, 245, 235))
    return d


def banner_pa1():
    img = radial_bg(W, H, (24, 38, 64), (6, 10, 20), cx=0.5, cy=0.52, r=0.62)
    stars(img, 900)
    d = ImageDraw.Draw(img, "RGBA")
    # faint console grid (flight-loop monitor feel)
    for x in range(0, W, 64):
        d.line([(x, 0), (x, H)], fill=(125, 211, 252, 10))
    for y in range(0, H, 64):
        d.line([(0, y), (W, y)], fill=(125, 211, 252, 10))
    # big amber waveform behind the safe area, fading at edges
    wave = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wd = ImageDraw.Draw(wave)
    draw_bars(wd, 0, W, 720, 520, AMBER + (70,), bar_w=10, gap=8, seed=5, minh=4)
    draw_bars(wd, 0, W, 720, 120, AMBER + (150,), bar_w=10, gap=8, seed=9, minh=4)
    mask = Image.new("L", (W, H), 0)
    md = np.array(mask, dtype=np.float32)
    xx = np.linspace(-1, 1, W)
    fade = np.clip(1.35 - np.abs(xx) * 1.0, 0, 1)
    md[:] = fade[None, :] * 255
    wave.putalpha(Image.fromarray(np.minimum(np.array(wave.split()[3], dtype=np.float32), md).astype(np.uint8)))
    img.paste(wave, (0, 0), wave)
    # dark plate behind text for legibility
    plate = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(plate)
    pd.rounded_rectangle([SAFE[0] + 40, SAFE[1] + 10, SAFE[2] - 40, SAFE[3] - 10], radius=24, fill=(6, 10, 20, 150))
    plate = plate.filter(ImageFilter.GaussianBlur(18))
    img.paste(plate, (0, 0), plate)
    # ice corner brackets around safe area (brand accessory)
    d = ImageDraw.Draw(img, "RGBA")
    L, T, R, B = SAFE[0] + 20, SAFE[1] - 4, SAFE[2] - 20, SAFE[3] + 4
    k, wdt = 46, 5
    for (cx, cy, sx, sy) in [(L, T, 1, 1), (R, T, -1, 1), (L, B, 1, -1), (R, B, -1, -1)]:
        d.line([(cx, cy), (cx + sx * k, cy)], fill=SKY, width=wdt)
        d.line([(cx, cy), (cx, cy + sy * k)], fill=SKY, width=wdt)
    banner_text(img, SAFE[0], SAFE[2])
    return img


def banner_pa2():
    er = Image.open(EARTHRISE).convert("RGB")
    crop = er.crop((0, 1000, 2400, 2350))  # 2400x1350 (16:9)
    img = crop.resize((W, H), Image.LANCZOS)
    # darken left for text
    arr = np.array(img).astype(np.float32)
    xx = np.linspace(0, 1, W)
    shade = np.clip(1.0 - (0.62 - xx) * 0.9, 0.55, 1.0)
    arr *= shade[None, :, None]
    img = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    f1 = font(FONT_XB, 124)
    f2 = font(MONO, 38)
    f3 = font(MONO_M, 26)
    x = SAFE[0] + 30
    t1 = "SPACEFLIGHT ARCHIVE"
    b1 = d.textbbox((0, 0), t1, font=f1)
    y1 = 580
    d.text((x - b1[0], y1 - b1[1]), t1, font=f1, fill=WHITE)
    y2 = y1 + (b1[3] - b1[1]) + 30
    draw_spaced(d, (x, y2), "THE ACTUAL MISSION AUDIO", f2, AMBER, 7)
    # small waveform under tagline
    draw_bars(d, x, x + 560, y2 + 92, 36, AMBER + (230,), bar_w=7, gap=6, seed=11, minh=4)
    d.text((x, y2 + 150), "Original NASA tapes  ·  Archive film  ·  The calls that decided each mission", font=f3, fill=(214, 230, 245, 235))
    return img


# ---------------------------------------------------------------- PREVIEWS
def circle_crop(img, px):
    im = img.resize((px, px), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (px * 4, px * 4), 0)
    ImageDraw.Draw(m).ellipse([0, 0, px * 4 - 1, px * 4 - 1], fill=255)
    im.putalpha(m.resize((px, px), Image.LANCZOS))
    return im


def logo_preview(logos):
    sheet = Image.new("RGB", (900, 500), (255, 255, 255))
    dark = Image.new("RGB", (900, 500), (15, 15, 15))
    for bg, name in [(sheet, "light"), (dark, "dark")]:
        d = ImageDraw.Draw(bg)
        f = font(MONO_M, 18)
        fg = (20, 20, 20) if name == "light" else (235, 235, 235)
        for row, (label, lg) in enumerate(logos):
            y = 20 + row * 240
            d.text((20, y), label, font=f, fill=fg)
            x = 20
            for px in (176, 98, 48, 32, 24):
                c = circle_crop(lg, px)
                bg.paste(c, (x, y + 30), c)
                d.text((x, y + 30 + px + 4), f"{px}px", font=f, fill=fg)
                x += px + 60
        bg.save(PREV / f"logo-sizes-{name}.png")


def banner_preview(banner, name):
    """Show what each device sees: TV full, desktop strip, mobile safe area."""
    pw = 1280
    full = banner.resize((pw, int(pw * H / W)), Image.LANCZOS)
    d = ImageDraw.Draw(full, "RGBA")
    s = pw / W
    # desktop visible strip 2560x423 centred
    d.rectangle([0, 508 * s, pw - 1, 931 * s], outline=(255, 255, 0, 255), width=2)
    d.rectangle([SAFE[0] * s, SAFE[1] * s, SAFE[2] * s, SAFE[3] * s], outline=(0, 255, 120, 255), width=2)
    f = font(MONO_M, 16)
    d.text((8, 508 * s - 22), "desktop (2560x423)", font=f, fill=(255, 255, 0, 255))
    d.text((SAFE[0] * s + 6, SAFE[3] * s + 6), "safe area / mobile (1546x423)", font=f, fill=(0, 255, 120, 255))
    full.save(PREV / f"{name}-zones.png")
    desk = banner.crop((0, 508, W, 931)).resize((1280, int(1280 * 423 / W)), Image.LANCZOS)
    desk.save(PREV / f"{name}-desktop-view.png")
    mob = banner.crop(SAFE).resize((773, int(773 * 423 / 1546)), Image.LANCZOS)
    mob.save(PREV / f"{name}-mobile-view.png")


def main():
    l1, l2 = logo_pa1(), logo_pa2()
    l1.save(OUT / "logo-pa1-800.png")
    l2.save(OUT / "logo-pa2-800.png")
    logo_preview([("PA1 (recommended)", l1), ("PA2", l2)])
    wm = watermark()
    wm.save(OUT / "watermark-150.png")
    # watermark preview on dark/bright frames at real size
    pv = Image.new("RGB", (600, 200), (30, 30, 30))
    pv.paste(Image.new("RGB", (300, 200), (225, 225, 225)), (300, 0))
    pv.paste(wm, (75, 25), wm)
    pv.paste(wm, (375, 25), wm)
    pv.save(PREV / "watermark-on-dark-and-light.png")
    b1, b2 = banner_pa1(), banner_pa2()
    b1.save(OUT / "banner-pa1-2560x1440.png", optimize=True)
    b2.save(OUT / "banner-pa2-2560x1440.jpg", quality=92)
    banner_preview(b1, "banner-pa1")
    banner_preview(b2, "banner-pa2")


main()
