#!/usr/bin/env python3
"""Dựng thumbnail Raumzeugen theo docs/title-thumbnail-rules.md mục 3.

Chạy: uv run --with pillow python render_thumb.py spec.json
spec.json:
{
  "out": "episodes/apollo-12/thumb-A.jpg",
  "layout": "A" | "B" | "C",            # A vật thể bên phải, B chân dung bên phải, C ảnh tràn khung + số liệu
  "image": "đường dẫn ảnh tư liệu (đã có giấy phép, ghi trong bảng nguồn); hoặc file video + "t": giây lấy khung",
  "trim_bars": false,                   # true: bỏ dải đen quanh khung (phim 4:3 trong 16:9)
  "crop": [0.1, 0.0, 0.9, 0.7],         # tùy chọn: cắt sát chủ thể (phân số 0-1), không tạo file trung gian
  "focus": [0.5, 0.6],                  # điểm giữ khi cắt ảnh (0-1)
  "lines": [ {"text": "BLITZ IN", "size": 200, "color": "white"},
             {"text": "DIE RAKETE", "size": 160, "color": "ice"} ],   # tối đa 6 từ, có từ khóa chủ đề (v5.2)
  "quote": false,                       # true = câu nói thật (mục 3.1 điểm 8): chữ nghiêng, hoa thường theo chính tả
  # "label": bỏ từ luật v5.2 (2026-12-06): thumbnail không có ô nhãn thời điểm; spec có "label" thì máy chặn
  "corner": null,  # để trống: không chữ AI (v4.4), không "Symbolbild"/nhãn minh họa (v4.6, từ E002)
  "ticks": 0, "tick_red": -1,           # layout C: số vạch dữ liệu, vạch thứ mấy tô đỏ (-1 = không)
  "brightness": 1.0, "saturation": 1.0, "contrast": 1.2,
  "scrim": {"solid": 0.36, "fade": 0.30, "alpha": 245}  # layout C: lớp tối đặc sau chữ rồi chuyển mượt (mặc định từ 2026-12-06)
}
Ra: ảnh 1280x720 JPG và một tờ kiểm <out>-check.jpg (cỡ lớn, cỡ 168x94 màu, 168x94 trắng đen).
"""
import json, sys, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageOps

W, H = 1280, 720
BG = (5, 8, 15)
COLORS = {"white": (233, 238, 245), "ice": (143, 211, 255), "red": (255, 90, 79)}
ROOT = Path(__file__).resolve().parents[4]  # thư mục dự án
FONT_DIR = ROOT / "cache" / "fonts"
FONTS = {
    "eb": "BarlowCondensed-ExtraBold.ttf",
    "ebi": "BarlowCondensed-ExtraBoldItalic.ttf",
}
MONO = ROOT / "core" / "remotion" / "public" / "fonts" / "IBMPlexMono-Bold.ttf"  # nhãn thời điểm: IBM Plex Mono Bold (luật 3.x)


def font(key, size):
    p = FONT_DIR / FONTS[key]
    if not p.exists():
        FONT_DIR.mkdir(parents=True, exist_ok=True)
        url = f"https://github.com/google/fonts/raw/main/ofl/barlowcondensed/{FONTS[key]}"
        urllib.request.urlretrieve(url, p)  # giấy phép OFL
    return ImageFont.truetype(str(p), size)


def mono(size):
    try:
        return ImageFont.truetype(str(MONO), size)
    except OSError:
        raise SystemExit(f'thiếu font {MONO} (IBM Plex Mono Bold, OFL)')


def cover(im, box, focus):
    bw, bh = box
    r = max(bw / im.width, bh / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - bw) * focus[0]); y = int((im.height - bh) * focus[1])
    return im.crop((x, y, x + bw, y + bh))


def grade(im, s):
    im = ImageEnhance.Color(im).enhance(s.get("saturation", 1.0))
    im = ImageEnhance.Contrast(im).enhance(s.get("contrast", 1.2))
    return ImageEnhance.Brightness(im).enhance(s.get("brightness", 1.0))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def gradient_scrim(im, solid=0.36, fade=0.30, alpha=245):
    """Lớp tối từ trái: đặc (alpha) tới `solid` chiều ngang (sau khối chữ), rồi chuyển mượt (smoothstep) sang trong suốt trong
    `fade` chiều ngang. Không có đường ranh (Sếp nhận xét E002 PA1 2026-12-06: mép dọc cứng làm thumbnail như 2 nửa ảnh ghép)."""
    g = Image.new("L", (W, H), 0); d = ImageDraw.Draw(g)
    x0, x1 = W * solid, W * (solid + fade)
    for x in range(W):
        d.line([(x, 0), (x, H)], fill=int(alpha * (1 - smooth((x - x0) / max(1, x1 - x0)))))
    return Image.composite(Image.new("RGB", (W, H), BG), im, g)


def side_panel(im, width, fade):
    """Bố cục A/B: ảnh phủ phần phải rồi chuyển mượt về nền tối bên trái (không mép cứng). `fade` tối thiểu 30% chiều ngang."""
    base = Image.new("RGB", (W, H), BG)
    base.paste(im, (W - width, 0))
    fade = max(fade, int(W * 0.30))
    x0 = W - width
    mask = Image.new("L", (W, H), 0); d = ImageDraw.Draw(mask)
    for x in range(W):
        d.line([(x, 0), (x, H)], fill=int(255 * smooth((x - x0) / fade)))
    return Image.composite(base, Image.new("RGB", (W, H), BG), mask)


def left_scrim(im, width=0.62, alpha=215):
    """Giữ cho spec cũ ("scrim": "linear"); mặc định từ 2026-12-06 là gradient_scrim."""
    g = Image.new("L", (W, H), 0); d = ImageDraw.Draw(g)
    for x in range(W):
        t = 1 - x / (W * width)
        d.line([(x, 0), (x, H)], fill=int(max(0, min(1, t)) * alpha))
    return Image.composite(Image.new("RGB", (W, H), BG), im, g)


def tag(d, text, pos, anchor_right=False):
    f = mono(34)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    x, y = pos
    if anchor_right:
        x = W - r - 50
    d.rounded_rectangle([x - 14, y - 10, x + r + 14, y + b + 12], 6, fill=(5, 8, 15, 195), outline=(143, 211, 255, 160), width=2)
    d.text((x, y), text, font=f, fill=COLORS["white"])


def load_source(s):
    """Ảnh nguồn: file ảnh, hoặc khung của video ("image": *.mp4/*.mov + "t": giây). Rồi "trim_bars": true bỏ dải đen hai bên/trên
    dưới (phim 4:3 trong khung 16:9), "crop": [x0, y0, x1, y1] (phân số 0-1) cắt sát chủ thể. Chạy thử E990: thiếu các tham số này
    nên phải tạo file cắt trung gian ngoài nhap.yaml, prune không biết mà dọn."""
    import subprocess, tempfile  # noqa: E401
    path = Path(s["image"])
    if path.suffix.lower() in (".mp4", ".mov", ".mkv", ".webm", ".m4v"):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "frame.png"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(s.get("t", 0)), "-i", str(path), "-frames:v", "1", str(f)], check=True)
            im = Image.open(f).convert("RGB")
            im.load()
    else:
        im = Image.open(path).convert("RGB")
    if s.get("trim_bars"):
        box = im.convert("L").point(lambda v: 255 if v > 12 else 0).getbbox()
        if box:
            im = im.crop(box)
    if s.get("crop"):
        x0, y0, x1, y1 = s["crop"]
        im = im.crop((int(im.width * x0), int(im.height * y0), int(im.width * x1), int(im.height * y1)))
    return im


def main(spec_path):
    s = json.loads(Path(spec_path).read_text())
    out = Path(s["out"]); out.parent.mkdir(parents=True, exist_ok=True)
    src = load_source(s)
    lay = s.get("layout", "A")
    if lay == "A":
        canvas = side_panel(grade(cover(src, (700, H), s.get("focus", [0.5, 0.5])), s), 700, 220)
    elif lay == "B":
        canvas = side_panel(grade(cover(src, (680, H), s.get("focus", [0.5, 0.2])), s), 680, 260)
    else:
        img = grade(cover(src, (W, H), s.get("focus", [0.5, 0.5])), s)
        sc = s.get("scrim", {})
        canvas = (left_scrim(img, 0.65, 225) if sc == "linear" else
                  gradient_scrim(img, sc.get("solid", 0.36), sc.get("fade", 0.30), sc.get("alpha", 245)))
    o = canvas.convert("RGBA"); d = ImageDraw.Draw(o, "RGBA")
    if s.get("label"):
        raise SystemExit("Không có ô nhãn thời điểm trên thumbnail (title-thumbnail-rules v5.2 mục 3.1 điểm 5, Sếp chốt "
                         "2026-12-06): bỏ ô 'label'; năm/ngày cần cho thông điệp thì đưa vào chữ chính.")
    n_words = sum(len(l["text"].split()) for l in s["lines"])
    if n_words > 6:
        raise SystemExit(f"Chữ thumbnail có {n_words} từ, tối đa 6 (title-thumbnail-rules v5.2 mục 3.1 điểm 3).")
    if s.get("corner"):
        if "KI" in s["corner"] or "AI" in s["corner"]:
            raise SystemExit("Không ghi chữ AI trên thumbnail (title-thumbnail-rules v4.4); ghi trong mô tả video.")
        if "symbolbild" in s["corner"].lower() or "illustration" in s["corner"].lower():
            raise SystemExit("Không ghi \"Symbolbild\" hay nhãn minh họa trên thumbnail (title-thumbnail-rules v4.6, từ E002).")
        tag(d, s["corner"], (0, 32), anchor_right=True)
    fkey = "ebi" if s.get("quote") else "eb"
    lines = s["lines"]
    total = sum(l["size"] for l in lines)
    y = s.get("text_y", max(110, (H - total) // 2 - 20))
    for l in lines:
        f = font(fkey, l["size"])
        d.text((s.get("text_x", 60), y), l["text"], font=f, fill=COLORS.get(l.get("color", "white"), COLORS["white"]))
        y += d.textbbox((0, 0), l["text"], font=f)[3]
    n = s.get("ticks", 0)
    for i in range(n):
        x = 70 + i * 24
        col = (255, 90, 79, 255) if i == s.get("tick_red", -1) else (143, 211, 255, 235)
        d.rounded_rectangle([x, y + 20, x + 12, y + 60], 3, fill=col)
    img = o.convert("RGB")
    # góc dưới phải để trống cho nhãn thời lượng: chỉ cảnh báo
    img.save(out, quality=92)
    sheet = Image.new("RGB", (640 + 2 * 168 + 60, 380), (30, 30, 30))
    sheet.paste(img.resize((640, 360)), (10, 10))
    small = img.resize((168, 94))
    sheet.paste(small, (670, 10)); sheet.paste(ImageOps.grayscale(small).convert("RGB"), (670 + 188, 10))
    chk = out.with_name(out.stem + "-check.jpg"); sheet.save(chk, quality=90)
    print(f"Đã dựng {out} và tờ kiểm {chk}")


if __name__ == "__main__":
    main(sys.argv[1])
