"""Thumbnail ghép layer AI (Sếp duyệt 2026-12-08; docs/title-thumbnail-rules.md v5.7 mục 3.6; skill tao-thumbnail mục 3A).
Áp từ E006 (core/config.yaml thumb_layers.from); E001-E005 giữ nguyên, trừ tập CTR thấp làm lại thumbnail (lệnh optin).

  .venv/bin/python core/scripts/thumb_layers.py plan E006                         # kiểm phiếu plan từ video viral (goi-dang/thumb-plan.yaml)
  .venv/bin/python core/scripts/thumb_layers.py gen <spec.json> --layer bg --runner <model id> [--no-log]
                                                                                 # tạo layer AI qua 9router, khai origin/model/prompt vào spec
  .venv/bin/python core/scripts/thumb_layers.py cutout <ảnh> --out <a.png> --mode dark-bg|luma|ellipse [--lo 40 --hi 90]
                                                  [--box x0,y0,x1,y1]             # tách nền ảnh thật (chủ thể PNG nền trong) + kiểm mép
  .venv/bin/python core/scripts/thumb_layers.py render <spec.json> [--lint-only]   # ghép + kiểm; ghi <out>-layers.json và tờ <out>-check.jpg
  .venv/bin/python core/scripts/thumb_layers.py optin E002 --reason "CTR thấp ..."  # E001-E005: tập CTR thấp làm lại theo luật mới

Spec (đường dẫn file tính từ thư mục chứa spec; mỗi layer một dòng nguồn gốc):
{
  "episode": "E006", "out": "PA1-x.jpg",
  "scene_note": "vì sao cảnh ghép KHÔNG vẽ điều chưa từng xảy ra (điều kiện 3)",
  "layers": [
    {"id": "bg", "role": "bg", "file": "bg.png", "origin": "ai", "model": "cx/gpt-image-2.6-sunburst", "prompt": "...",
     "refs": ["ref.jpg"], "depicts": "generic" | "event", "facts": ["F16"], "people": "none", "focus": [0.5, 0.5],
     "grade": {"brightness": 1.0, "contrast": 1.0, "saturation": 1.0}},
    {"id": "ghost", "role": "ghost", "file": "x.jpg", "origin": "real", "source": "T01 Commons Starfish5.JPG", "license": "PD",
     "blur": 20, "opacity": 0.18, "box": [0.0, 0.0, 0.55, 1.0], "gray": true},
    {"id": "subj", "role": "subject", "file": "telstar.png", "origin": "real_cutout", "source": "T02 NASA", "license": "PD",
     "center": [0.74, 0.5], "height": 0.82, "people": "none"},
    {"id": "glow", "role": "atmo", "origin": "code", "glow": {"center": [0.7, 0.3], "radius": 0.45, "color": "#ff6a3d", "opacity": 0.5}},
    {"id": "grain", "role": "atmo", "origin": "code", "grain": 0.03}
  ],
  "scrim": {"solid": 0.30, "fade": 0.32, "alpha": 235},
  "lines": [{"text": "ATOMBOMBE", "size": 150, "color": "white"}], "text_x": 56, "text_y": 120
}
Thứ tự lớp cố định: nền → không khí "under" → gradient tối trái → hình mờ → chủ thể → không khí → chữ.
Kiểm (lỗi là chặn): đủ vai (1 nền, ≥ 1 chủ thể, 1 hình mờ); origin hợp lệ; layer AI có prompt + model, depicts (event thì có
facts); chủ thể AI có refs + review_ok (GPT soi đúng chi tiết) + real_search (vì sao không có ảnh thật đủ tốt); layer AI không
có mặt người (people face chỉ ảnh thật); chủ thể là PNG nền trong, mép qua check_cutout; hình mờ nhoè ≥ ghost_blur_min, độ đậm
trong ghost_opacity; gradient chuyển ≥ fade_min; tương phản chữ ≥ contrast_min, nền dưới chữ đủ êm (text_bg_std_max) và tối
(left_luma_max); không bước nhảy độ sáng cột (seam_max); góc dưới phải trống; ≤ 6 từ, không nhãn, file < 2 MB.
Phiếu plan (goi-dang/thumb-plan.yaml): nguon vidiq, ≥ plan_min_samples mẫu cùng ngách, tiếng Đức, video dài, ≥ 100.000 view,
mỗi mẫu có bo_cuc + mau_sac; nguyen_ly; tu_mau (phương án mượn gì từ mẫu nào).
Luật v5.8 (title-thumbnail-rules mục 3.7, từ config pack_v58.thumb_from = E007): plan thêm cam_xuc {PA1, PA2} (ky_thu | to_mo |
cang_thang; cấm soc/chet_choc, R2a-R2b) và doi_thu (≥ 5 file thumbnail đối thủ Đức, R11); spec: một chủ thể (R3, nhiều layer thì
subject_group), mặt người cần face_note (R4), ≤ 1 con số (R5), cảnh báo > 4 từ (R1) và chữ tông chết chóc (R2a); render ghi thêm
<out>-devices.jpg (168 px giữa 5 đối thủ, 360 px nền tối/sáng, 1280 px).
Chuẩn bố cục E008 (title-thumbnail-rules mục 3.8, Sếp chốt 2026-12-11; từ config thumb_e008.from = E009): chủ thể ảnh thật tách
nền cỡ lớn bên PHẢI tràn mép trên-dưới; bên trái-trên là đồ họa chuyển đổi + mũi tên trắng dày + mốc năm/nhãn ngắn (layer role
"graphic", PNG nền trong, đặt trên chủ thể, dưới chữ; nhãn khai ở "labels"); hook 2 dòng IN HOA góc DƯỚI-TRÁI, dòng 1 trắng
nhỏ hơn, dòng 2 vàng to hơn ("segments": [{"text", "color"}] để phối vàng + trắng), viền đen + bóng đổ; hình mờ không bắt buộc.
  {"id": "graphic", "role": "graphic", "file": "overlay.png", "origin": "code", "labels": ["HUBBLE", "ROMAN"]}
"""
import argparse
import base64
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

import rz

K = rz.CFG.get('thumb_layers') or {}
P58 = rz.CFG.get('pack_v58') or {}
CAM_XUC = {'ky_thu': 'điều lạ có thật (R2b, ưu tiên)', 'to_mo': 'tò mò', 'cang_thang': 'căng thẳng không phô chết chóc'}
CAM_XUC_BAN = {'soc', 'chet_choc', 'kinh_di', 'bi_thuong'}   # R2a: không tông sốc/chết chóc


def v58_on(ep) -> bool:
    """Luật thumbnail v5.8 (R1-R5, R11; title-thumbnail-rules mục 3.7): từ pack_v58.thumb_from."""
    p58 = rz.CFG.get('pack_v58') or {}
    return ep is not None and rz.ep_num(ep) >= int(p58.get('thumb_from', 7))


def e008_on(ep) -> bool:
    """Chuẩn bố cục thumbnail E008 (title-thumbnail-rules mục 3.8, Sếp chốt 2026-12-11): từ thumb_e008.from."""
    te = rz.CFG.get('thumb_e008') or {}
    return ep is not None and rz.ep_num(ep) >= int(te.get('from', 9))


def v2_on(ep, spec: dict | None = None) -> bool:
    """Bộ luật Thumbnail chuẩn toàn hệ thống v2.1 (Space Studio Thumbnail Standard v2.1): DE từ E011+, kênh mới EN/JA/ES từ E001.
    Có thể ép bật trên spec thử bằng `standard: "v2.1"` / `"v2"` hoặc `v2: true`."""
    if spec and (str(spec.get('standard', '')).lower() in ('v2', '2.0', 'v2.1', '2.1') or spec.get('v2') is True or spec.get('v21') is True):
        return True
    return rz.thumb_v2_on(ep)


VALID_LAYOUTS = ('T1', 'T2', 'T3', 'T4', 'T5')
VALID_TEXT_ZONES = ('bl', 'tl', 'bc')
VALID_ACCESSORIES = ('focus-bracket', 'spot', 'isolate')
FORBIDDEN_UPSCALES = {'ai', 'generative', 'esrgan', 'realesrgan', 'topaz', 'diffusion', 'superres', 'sr', 'gigapixel'}
ARROW_ALLOWED_LAYOUTS = {'T1', 'T3', 'T4', ''}
TOPIC_ANCHOR_LEXICON = {
    'voyager', 'hubble', 'apollo', 'merkur', 'mercury', 'mars', 'jupiter', 'saturn', 'venus', 'titan', 'europa', 'pluto',
    'neptun', 'neptune', 'uranus', 'mond', 'moon', 'erde', 'earth', 'sonne', 'sun', 'cassini', 'galileo', 'pioneer',
    'challenger', 'columbia', 'discovery', 'atlantis', 'endeavour', 'skylab', 'sputnik', 'vostok', 'wostok', 'soyuz',
    'sojus', 'artemis', 'starship', 'curiosity', 'perseverance', 'ingenuity', 'rosetta', 'philae', 'horizons', 'webb',
    'jwst', 'kepler', 'chandra', 'spitzer', 'dart', 'hera', 'juno', 'osiris', 'parker', 'bepicolombo', 'tiangong',
    'luna', 'venera', 'phobos', 'viking', 'mariner', 'gemini', 'ranger', 'surveyor', 'telstar', 'echo', 'buran',
    'energia', 'ariane', 'falcon', 'spacex', 'nasa', 'starliner', 'dragon', 'orion', 'roman', 'james',
}


def spec_layout(spec: dict) -> str:
    """Chuẩn hóa tên khuôn v2.1 (T1..T5). Ánh xạ 'clean_1in2' cũ sang 'T1'."""
    raw = str(spec.get('layout') or '').strip()
    if not raw:
        return ''
    if raw.lower() == 'clean_1in2':
        return 'T1'
    return raw.upper()


def _acc_kind(l: dict) -> str:
    k = str(l.get('kind') or l.get('accessory') or '').strip().lower().replace('_', '-')
    return k


def _split_t4_lines(spec: dict) -> tuple[dict | None, list[dict]]:
    """Tách khối số khổng lồ `stat` (nếu có) và các dòng Hook của khuôn T4.
    Hỗ trợ cả `spec["stat"]` riêng lẫn `lines[0]` gắn `role: "stat"`."""
    lines = list(spec.get('lines') or [])
    if isinstance(spec.get('stat'), dict):
        return spec['stat'], lines
    if len(lines) >= 3 and str(lines[0].get('role', '')).lower() == 'stat':
        return lines[0], lines[1:]
    return None, lines


def _promise_portrait_approved(ep: Path | None) -> str:
    """v2.1 T5: tự đọc ngày duyệt chân dung `portrait_approved: YYYY-MM-DD` từ promise.md (duyệt ở Bước 2)."""
    if not ep:
        return ''
    pm = ep / 'promise.md'
    if not pm.exists():
        return ''
    txt = pm.read_text(encoding='utf-8')
    m = re.search(r'(?:portrait_approved|chân\s*dung\s*duyệt|duyệt\s*chân\s*dung)\s*[:=]\s*["\'`]?(\d{4}-\d{2}-\d{2})', txt, re.I)
    return m.group(1) if m else ''


def _brand_for(spec: dict) -> dict:
    return rz.thumb_brand(spec.get('brand') if isinstance(spec.get('brand'), dict) else None)


def _brand_accent_tokens(brand: dict, is_v2: bool, accent_flag: str) -> tuple[set[str], set[str]]:
    """Trả (tập màu nhấn mặc định hợp lệ, tập màu ice hợp lệ) theo thumb_brand của kênh."""
    ac = str(brand.get('accent_color') or '#FFD400').strip().lower()
    an = str(brand.get('accent_name') or 'yellow').strip().lower()
    ic = str(brand.get('ice_color') or '#8FD3FF').strip().lower()
    accent_ok = {'accent', 'yellow', 'amber', '#ffd400', '#ffc800', ac, an}
    ice_ok = {'ice', '#8fd3ff', ic} if (is_v2 and accent_flag == 'ice') else set()
    return accent_ok, ice_ok


def thumb_kit_dir() -> Path:
    v2 = rz.CFG.get('thumb_v2') or {}
    rel = str(v2.get('kit_dir') or 'assets/thumb-kit')
    p = Path(rel)
    return p if p.is_absolute() else (rz.CORE / p)


def load_thumb_kit() -> dict:
    p = thumb_kit_dir() / 'thumb-kit.yaml'
    return (rz.load_yaml(p) or {}) if p.exists() else {}


def verify_kit_arrow(kit_id: str, custom_file: Path | None = None) -> tuple[bool, str, Path | None]:
    """Xác minh mũi tên thuộc thư viện khóa core/assets/thumb-kit/ (đúng ID + khớp SHA256)."""
    import hashlib  # noqa: PLC0415
    kit = load_thumb_kit()
    arrows = kit.get('arrows') or {}
    if not kit_id or kit_id not in arrows:
        return False, f'mũi tên "{kit_id or "(chưa khai)"}" không thuộc thư viện khóa thumb-kit ({", ".join(sorted(arrows))})', None
    ent = arrows[kit_id] or {}
    fp = thumb_kit_dir() / str(ent.get('file', ''))
    if not fp.is_file():
        return False, f'thiếu file mũi tên khóa {fp.name} trong thumb-kit', None
    want_sha = str(ent.get('sha256') or '').strip().lower()
    if not want_sha:
        return False, f'thumb-kit.yaml thiếu mã băm sha256 khóa cho mũi tên "{kit_id}"', None
    got_sha = hashlib.sha256(fp.read_bytes()).hexdigest().lower()
    if got_sha != want_sha:
        return False, f'file mũi tên khóa {kit_id} bị sửa lệch SHA256 ({got_sha[:12]} ≠ {want_sha[:12]})', None
    if custom_file is not None:
        if not custom_file.is_file():
            return False, f'không thấy file mũi tên {custom_file}', None
        c_sha = hashlib.sha256(custom_file.read_bytes()).hexdigest().lower()
        if c_sha != want_sha:
            return False, f'file mũi tên {custom_file.name} không khớp bản khóa thumb-kit/{kit_id} (chặn mũi tên ngoài thumb-kit / PowerPoint)', None
    return True, 'ok', fp


# ---------- Bộ kiểm tự động Space Studio Thumbnail Standard v2.0 ----------
SPOILER_PAT_V2 = re.compile(
    r'\b(?:the\s+answer|answer\s*:|solved|the\s+solution|solution\s*:|here\s+is\s+why|here\'?s\s+why|'
    r'one\s+tiny\s+switch|the\s+secret\s+is|because\s+of|that\'?s\s+why|'
    r'die\s+antwort|antwort\s*:|lösung|die\s+lösung|gelöst|deshalb\s+war|darum\s+war|'
    r'la\s+respuesta|respuesta\s*:|resuelto|la\s+solución|solución\s*:)\b'
    r'|答え|解答|正解は|解決策',
    re.I,
)
DRY_CMD_PAT_V2 = re.compile(r'\b(?:flight\s*,\s*try|try\s+sce\s+to\s+aux|sce\s+to\s+aux)\b', re.I)
ICE_TOPIC_PAT = re.compile(r'\b(?:eis|ice|cryo|kryo|frost|frozen|glacier|water\s+ice|wassereis|hielo)\b|băng|nước\s*đá|氷|水氷', re.I)
HARDWARE_DEAD_PAT = re.compile(
    r'\b(?:fuel\s+cells?|cells?|batter(?:y|ies)|engines?|power|radios?|sensors?|systems?|thrusters?|signals?|computers?|panels?|reactors?|probes?|rovers?|satellites?)\b',
    re.I,
)
ARROW_BAD_STYLES = {'straight', 'powerpoint', 'clipart', 'block', 'flat', 'custom', 'line'}
TITLE_STOP_V2 = {
    # DE
    'der', 'die', 'das', 'den', 'dem', 'des', 'ein', 'eine', 'einen', 'einem', 'einer', 'und', 'oder', 'aber', 'doch',
    'im', 'in', 'am', 'an', 'auf', 'aus', 'bei', 'mit', 'von', 'vom', 'zu', 'zum', 'zur', 'für', 'nach', 'vor', 'über',
    'unter', 'durch', 'gegen', 'ohne', 'um', 'ist', 'war', 'sind', 'waren', 'wird', 'wurde', 'hat', 'hatte', 'wie', 'was',
    'warum', 'wer', 'wo', 'wann', 'als', 'wenn', 'weil', 'dass', 'nicht', 'kein', 'keine', 'noch', 'nur', 'auch', 'schon',
    'sehr', 'sein', 'seine', 'ihr', 'ihre', 'sich', 'davon', 'dabei', 'dafür', 'damit', 'diese', 'dieser', 'dieses',
    # EN
    'the', 'and', 'for', 'with', 'from', 'into', 'onto', 'over', 'under', 'about', 'after', 'before', 'that', 'this',
    'these', 'those', 'what', 'when', 'where', 'which', 'while', 'how', 'why', 'who', 'did', 'does', 'was', 'were', 'are',
    'been', 'being', 'have', 'has', 'had', 'not', 'but', 'still', 'just', 'only', 'very', 'more', 'most', 'then', 'than',
    'they', 'them', 'their', 'there', 'here', 'could', 'would', 'should', 'will', 'can', 'may', 'one', 'two', 'all',
    # ES
    'los', 'las', 'una', 'unos', 'unas', 'del', 'por', 'para', 'con', 'sin', 'sobre', 'entre', 'hasta', 'desde', 'como',
    'cómo', 'que', 'qué', 'quien', 'quién', 'donde', 'dónde', 'cuando', 'cuándo', 'pero', 'más', 'fue', 'fueron', 'era',
    'son', 'está', 'están', 'este', 'esta', 'estos', 'estas', 'todo', 'toda', 'todos',
}


def _spec_title(spec: dict, ep: Path | None) -> str:
    if spec.get('title'):
        return str(spec['title']).strip()
    if ep is None:
        return ''
    md = ep / 'goi-dang' / 'metadata.md'
    if md.exists():
        m = re.search(r'^\|\s*1\s*\|\s*([^|\n]+)\|', md.read_text(encoding='utf-8'), re.M)
        if m:
            return m.group(1).strip()
    pm = ep / 'promise.md'
    if pm.exists():
        m = re.search(r'(?:tiêu\s*đề(?:\s*đã\s*duyệt)?|title)\s*[:：]\s*[„"“]?([^\n”"]+)', pm.read_text(encoding='utf-8'), re.I)
        if m:
            return m.group(1).strip()
    return ''


def _content_words(text: str) -> set[str]:
    lat = {w.lower() for w in re.findall(r'[A-Za-zÄÖÜäöüßÁÉÍÓÚÑáéíóúñ]{4,}', text or '') if w.lower() not in TITLE_STOP_V2}
    cjk = set(re.findall(r'[\u3040-\u30ff\u4e00-\u9fff]{2,}', text or ''))
    return lat | cjk


def check_subject_cutout_v2(path: Path, lid: str) -> list[str]:
    """v2.0: chặn cứng chủ thể chính chưa tách nền sạch (khung chữ nhật còn dính nền trời/nền phòng)."""
    v2 = rz.CFG.get('thumb_v2') or {}
    clear_min = float(v2.get('subject_clear_min', 0.08))
    bop_max = float(v2.get('subject_border_opaque_max', 0.70))
    im = Image.open(path)
    has_alpha = im.mode in ('RGBA', 'LA', 'PA') or (im.mode == 'P' and 'transparency' in im.info)
    if not has_alpha:
        return [f'{lid}: v2.0: chủ thể chính phải là PNG có kênh alpha nền trong thực sự (không dán ảnh JPG/RGB khung chữ nhật)']
    a = np.asarray(im.convert('RGBA'), dtype=np.float32)[..., 3] / 255.0
    clear = float((a <= 0.02).mean())
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    bop = float((border > 0.5).mean())
    ch = max(4, min(12, a.shape[0] // 20))
    cw = max(4, min(12, a.shape[1] // 20))
    corners = [float(a[:ch, :cw].mean() > 0.5), float(a[:ch, -cw:].mean() > 0.5),
               float(a[-ch:, :cw].mean() > 0.5), float(a[-ch:, -cw:].mean() > 0.5)]
    n_corners = sum(1 for c in corners if c)
    errs = []
    if clear < clear_min:
        errs.append(f'{lid}: v2.0: chủ thể chính chưa tách nền sạch (vùng trong suốt {clear:.1%} < {clear_min:.0%}, nghi khung chữ nhật còn dính nền)')
    if n_corners >= 3 or bop > bop_max:
        errs.append(f'{lid}: v2.0: chủ thể chính dính khung chữ nhật/nền trời-phòng ({n_corners}/4 góc đặc, viền đặc {bop:.0%} > {bop_max:.0%})')
    return errs


def check_bg_texture_v2(bg_img: Image.Image) -> tuple[dict, list[str]]:
    """v2.0: chặn cứng nền phẳng đơn sắc HOẶC nền gradient đen->xám trơn kiểu PowerPoint (đặc biệt nửa trái 0-55%)."""
    v2 = rz.CFG.get('thumb_v2') or {}
    lmin = float(v2.get('bg_left_std_min', 0.015))
    fmin = float(v2.get('bg_full_std_min', 0.020))
    hpmin = float(v2.get('bg_local_hp_std_min', 0.006))
    Y = luma(np.asarray(bg_img.convert('RGB')))
    left_w = int(W * 0.55)
    left_std = float(Y[:, :left_w].std())
    full_std = float(Y.std())
    # High-pass cục bộ (Y - trung bình cửa sổ 7x7 qua ảnh tích phân): nền sao/Milky Way >= 0.03, gradient PowerPoint trơn ~ 0.00001
    pad = np.pad(Y, 3, mode='edge')
    cs = np.pad(pad, ((1, 0), (1, 0)), mode='constant').cumsum(0).cumsum(1)
    h, w = Y.shape
    mean7 = (cs[7:7 + h, 7:7 + w] - cs[:h, 7:7 + w] - cs[7:7 + h, :w] + cs[:h, :w]) / 49.0
    hp = Y - mean7
    left_hp_std = float(hp[:, :left_w].std())
    full_hp_std = float(hp.std())
    errs = []
    if left_std < lmin or full_std < fmin:
        errs.append(f'v2.0: chặn nền phẳng PowerPoint (độ lệch sáng nền nửa trái {left_std:.4f} < {lmin}, toàn nền {full_std:.4f} < {fmin}); '
                    'bắt buộc nền vũ trụ thật giàu kết cấu (starfield/Milky Way/Hubble)')
    elif left_hp_std < hpmin or full_hp_std < hpmin:
        errs.append(f'v2.0: chặn nền gradient trơn PowerPoint thiếu kết cấu cục bộ '
                    f'(high-pass 7x7 nửa trái {left_hp_std:.5f} / toàn nền {full_hp_std:.5f} < {hpmin}); '
                    'bắt buộc nền vũ trụ thật có hạt/sao/tinh vân (starfield/Milky Way/Hubble)')
    return {
        'bg_left_std': round(left_std, 4),
        'bg_full_std': round(full_std, 4),
        'bg_left_hp_std': round(left_hp_std, 5),
        'bg_full_hp_std': round(full_hp_std, 5),
    }, errs


def _crop_short_edge_px(path: Path, crop_box=None) -> tuple[int, int]:
    """Đo kích thước (w, h) gốc của ảnh hoặc vùng cắt crop [x0, y0, x1, y1] (phân số 0..1 hoặc px) trước khi scale."""
    with Image.open(path) as im:
        iw, ih = im.size
    if not crop_box or len(crop_box) != 4:
        return iw, ih
    x0, y0, x1, y1 = [float(v) for v in crop_box]
    if max(abs(x0), abs(y0), abs(x1), abs(y1)) <= 1.01:
        cw = int(round(max(0.0, x1 - x0) * iw))
        ch = int(round(max(0.0, y1 - y0) * ih))
    else:
        cw = int(round(max(0.0, x1 - x0)))
        ch = int(round(max(0.0, y1 - y0)))
    return cw, ch


def check_plate_v21(l: dict, base: Path) -> list[str]:
    """v2.1: kiểm vai `plate` (ảnh thật toàn khung, không bắt alpha): origin=real, sàn cạnh ngắn ≥ 640 px, cấm upscale tạo sinh."""
    errs = []
    lid = l.get('id', 'plate')
    v2 = rz.CFG.get('thumb_v2') or {}
    min_px = int(v2.get('plate_min_short_px', 640))
    if l.get('origin') != 'real':
        errs.append(f'{lid}: v2.1 vai "plate" bắt buộc ảnh thật (origin: "real", có source/license; không dùng AI làm plate)')
    up = str(l.get('upscale') or 'none').strip().lower()
    if up in FORBIDDEN_UPSCALES or (up not in ('none', '', 'lanczos')):
        errs.append(f'{lid}: v2.1 cấm upscale tạo sinh AI ("{up}") trên ảnh lưu trữ; chỉ cho phép upscale: none | lanczos')
    if l.get('file') and spec_path(base, l['file']).exists():
        cw, ch = _crop_short_edge_px(spec_path(base, l['file']), l.get('crop'))
        if min(cw, ch) < min_px:
            errs.append(f'{lid}: v2.1 độ phân giải gốc quá nhỏ ({cw}×{ch} px, cạnh ngắn {min(cw, ch)} < {min_px} px trước khi scale)')
    return errs


def recent_channel_pa1_layouts(ep: Path | None) -> list[str]:
    """Đọc danh sách khuôn PA1 (T1..T5) của các tập trước cùng kênh/bộ áo (theo thứ tự mã tập tăng dần)."""
    if ep is None or not rz.EPISODES.is_dir():
        return []
    cur_num = rz.ep_num(ep)
    cur_skin = str((rz.status(ep) or {}).get('skin') or rz.default_skin()).strip().lower()
    found: list[tuple[int, str]] = []
    for d in sorted(rz.EPISODES.iterdir()):
        if not d.is_dir():
            continue
        n = rz.ep_num(d)
        if n <= 0 or n >= cur_num:
            continue
        st = rz.status(d) or {}
        sk = str(st.get('skin') or rz.default_skin()).strip().lower()
        if sk != cur_skin:
            continue
        lay = str(st.get('thumb_layout_pa1') or '').strip().upper()
        if not lay:
            tc = rz.load_json(d / 'qa' / 'thumb_choice.json', {}) or {}
            lay = str(tc.get('pa1_layout') or '').strip().upper()
        if not lay:
            for p in sorted((d / 'goi-dang').rglob('PA1*-layers.json')):
                r = rz.load_json(p, {}) or {}
                if r.get('ok') and r.get('layout'):
                    lay = str(r['layout']).strip().upper()
                    break
        if lay in VALID_LAYOUTS:
            found.append((n, lay))
    found.sort(key=lambda x: x[0])
    return [lay for _, lay in found]


def check_layout_rotation(pa1_layout: str, pa2_layout: str = '', same_layout_reason: str = '',
                          recent_pa1: list[str] | None = None, window: int = 5, max_in_window: int = 2) -> list[str]:
    """v2.1: kiểm luật xoay khuôn — PA1 != PA2 (trừ same_layout_reason), PA1 không lặp tập liền trước cùng kênh,
    trong `window` (5) tập gần nhất 1 khuôn làm PA1 tối đa `max_in_window` (2) lần."""
    errs = []
    l1 = str(pa1_layout or '').strip().upper()
    l2 = str(pa2_layout or '').strip().upper()
    if l1 and l2 and l1 == l2 and not str(same_layout_reason or '').strip():
        errs.append(f'v2.1 xoay khuôn: PA1 và PA2 trùng khuôn {l1}; bắt buộc PA1 != PA2 (ngoại lệ phải khai same_layout_reason)')
    hist = [str(x).strip().upper() for x in (recent_pa1 or []) if str(x).strip().upper() in VALID_LAYOUTS]
    if l1 in VALID_LAYOUTS and hist:
        if hist[-1] == l1:
            errs.append(f'v2.1 xoay khuôn: PA1 dùng khuôn {l1} trùng khuôn PA1 tập liền trước cùng kênh (phải xoay sang khuôn khác)')
        elif hist[-window:].count(l1) >= max_in_window:
            errs.append(f'v2.1 xoay khuôn: khuôn {l1} đã làm PA1 {hist[-window:].count(l1)} lần trong {window} tập gần nhất (tối đa {max_in_window})')
    return errs


def check_arrow_v2(spec: dict, base: Path) -> list[str]:
    """v2.1: mũi tên hạ xuống PHỤ KIỆN TÙY CHỌN (mặc định KHÔNG mũi tên; chỉ bật khi có arrow_reason thật và khuôn cho phép).
    Tổng phụ kiện (mũi tên cong thumb-kit | focus-bracket | spot | isolate) ≤ 1 mỗi thumbnail.
    Vẫn chặn cứng mọi layer không phải origin='kit' khai arrow_kit/kit_id/arrow_file/has_arrow/arrow_style (chống lách),
    chặn mũi tên ngoài thumb-kit, mũi tên thẳng PowerPoint, vòng đỏ, clipart, hoặc ≥ 2 mũi tên / ≥ 2 phụ kiện."""
    errs = []
    layers = spec.get('layers') or []
    layout = spec_layout(spec)
    v2 = rz.CFG.get('thumb_v2') or {}
    max_acc = int(v2.get('max_accessories', 1))
    kit_arrows = 0
    code_accessories: list[tuple[str, str]] = []

    for l in layers:
        lid = l.get('id', l.get('role', '?'))
        role = l.get('role')
        org = l.get('origin')
        astyle = str(l.get('arrow_style', '')).strip().lower()
        if astyle in ARROW_BAD_STYLES:
            errs.append(f'{lid}: v2.1: chặn mũi tên kiểu "{astyle}" (chỉ dùng mũi tên cong mượt khóa trong thumb-kit)')
        if l.get('clipart') or l.get('icons') or l.get('red_circle'):
            errs.append(f'{lid}: v2.1: cấm icon clipart / vòng tròn đỏ rời rạc trên thumbnail')
        ac = int(l.get('arrows_count', 0) or 0)
        if ac > 1:
            errs.append(f'{lid}: v2.1: cấm dùng từ 2 mũi tên trở lên (có {ac})')
        if org == 'kit':
            kit_arrows += max(1, ac)
            kit_id = str(l.get('kit_id') or l.get('arrow_kit') or '').strip()
            afile = spec_path(base, l['arrow_file']) if l.get('arrow_file') else None
            ok, why, _ = verify_kit_arrow(kit_id, afile)
            if not ok:
                errs.append(f'{lid}: v2.1: {why}')
            ar = str(l.get('arrow_reason') or spec.get('arrow_reason') or '').strip()
            if not ar:
                errs.append(f'{lid}: v2.1: mũi tên là phụ kiện tùy chọn (mặc định 0 mũi tên); chỉ bật khi khai arrow_reason '
                            '(quan hệ quỹ đạo / biến đổi A->B có thật trong facts.md)')
            if layout and layout not in ARROW_ALLOWED_LAYOUTS:
                errs.append(f'{lid}: v2.1: khuôn {layout} không dùng phụ kiện mũi tên (chỉ T1/T3/T4 khi có arrow_reason)')
        else:
            # Cấm lách guard: mọi layer không phải origin='kit' KHÔNG được khai arrow_kit / kit_id / arrow_file / has_arrow=true / arrows_count>0
            bad_keys = [k for k in ('arrow_kit', 'kit_id', 'arrow_file') if l.get(k)]
            if l.get('has_arrow') is True:
                bad_keys.append('has_arrow')
            if ac > 0:
                bad_keys.append('arrows_count')
            if bad_keys:
                errs.append(
                    f'{lid}: v2.1: chặn lách guard mũi tên — layer origin="{org}" không được khai {", ".join(bad_keys)}; '
                    'mũi tên CHỈ được đưa vào ảnh qua layer riêng origin="kit" với kit_id trong thumb-kit (kiểm SHA256 thật và dán PNG khóa)'
                )
            ak = _acc_kind(l)
            if role == 'accessory' or ak in VALID_ACCESSORIES:
                if ak not in VALID_ACCESSORIES:
                    errs.append(f'{lid}: v2.1: phụ kiện "{ak or "(chưa khai)"}" không hợp lệ (chỉ {", ".join(VALID_ACCESSORIES)})')
                else:
                    code_accessories.append((lid, ak))
                    if layout == 'T5':
                        errs.append(f'{lid}: v2.1: khuôn T5 Nhân chứng không dùng phụ kiện "{ak}"')
                    elif ak in ('focus-bracket', 'isolate') and layout and layout != 'T2':
                        errs.append(f'{lid}: v2.1: phụ kiện "{ak}" chỉ dùng cho khuôn T2 Bằng chứng (đang là {layout})')
                    elif ak == 'spot' and layout and layout not in ('T1', 'T2'):
                        errs.append(f'{lid}: v2.1: phụ kiện "spot" chỉ dùng cho khuôn T1/T2 (đang là {layout})')

    if kit_arrows > 1:
        errs.append(f'v2.1: cấm dùng từ 2 mũi tên trở lên trên toàn thumbnail (đang có {kit_arrows})')
    total_acc = kit_arrows + len(code_accessories)
    if total_acc > max_acc:
        errs.append(f'v2.1: tổng {total_acc} phụ kiện vượt trần tối đa {max_acc} phụ kiện mỗi thumbnail '
                    '(chỉ chọn tối đa 1: mũi tên cong thumb-kit | focus-bracket | spot | isolate)')
    return errs


def _title_overlap_problems(full_hook: str, title: str, spec: dict, v2: dict) -> list[str]:
    """v2.1: nới luật chống trùng tiêu đề cho phép giữ từ khóa neo chủ đề (`topic_anchor_allowed`) để khán giả
    hiểu ngay trong 1 giây, nhưng VẪN chặn copy nguyên cụm 3 từ tiêu đề hoặc lặp ≥ 2 danh từ/động từ ngoài từ khóa neo."""
    if not (title and full_hook):
        return []
    tok_h = [w.lower() for w in re.findall(r'[A-Za-zÄÖÜäöüßÁÉÍÓÚÑáéíóúñ0-9]+', full_hook)]
    tok_t = [w.lower() for w in re.findall(r'[A-Za-zÄÖÜäöüßÁÉÍÓÚÑáéíóúñ0-9]+', title)]
    if len(tok_h) >= 3 and len(tok_t) >= 3:
        t_ngrams = {tuple(tok_t[i:i + 3]) for i in range(len(tok_t) - 2)}
        for i in range(len(tok_h) - 2):
            ng = tuple(tok_h[i:i + 3])
            if ng in t_ngrams:
                return [f'v2.1: Hook copy nguyên cụm tiêu đề "{" ".join(ng)}"; '
                        'được giữ từ khóa neo chủ đề nhưng không chép nguyên cụm tiêu đề']
    raw_anchors = []
    for k in ('anchor', 'topic_anchor', 'topic_anchors'):
        val = spec.get(k)
        if isinstance(val, list):
            raw_anchors.extend(str(x) for x in val)
        elif val:
            raw_anchors.append(str(val))
    anchor_words = _content_words(' '.join(raw_anchors))
    allow_anchor = bool(spec.get('topic_anchor_allowed', v2.get('topic_anchor_allowed', True)))
    if allow_anchor:
        anchor_words |= TOPIC_ANCHOR_LEXICON
    hw, tw = _content_words(full_hook), _content_words(title)
    shared_all = hw & tw
    shared_non_anchor = shared_all - anchor_words
    if allow_anchor:
        if len(shared_non_anchor) >= 2 or (shared_non_anchor and hw and hw <= tw):
            return [f'v2.1: Hook trùng danh từ/động từ chính của tiêu đề {sorted(shared_non_anchor)}; '
                    'Hook phải bổ trợ mở Curiosity Gap (chỉ được giữ từ khóa neo chủ đề, không lặp câu tiêu đề)']
    else:
        if shared_non_anchor or len(shared_all) >= 2:
            return [f'v2.0: Hook trùng danh từ/động từ chính của tiêu đề {sorted(shared_non_anchor or shared_all)}; '
                    'Hook phải bổ trợ mở Curiosity Gap, không lặp chữ tiêu đề']
    return []


def lint_v2(spec: dict, base: Path, ep: Path | None) -> tuple[list[str], list[str]]:
    """Bộ kiểm tự động Space Studio Thumbnail Standard v2.1 (áp từ thumb_v2.from: DE E011+, EN/JA/ES E001+)."""
    Er, Wn = [], []
    layers = spec.get('layers') or []
    stat_line, hook_lines = _split_t4_lines(spec)
    lang_code = str(spec.get('lang') or rz.lang() or 'de').strip().lower()
    loc = rz.thumb_locale(lang_code)
    brand = _brand_for(spec)
    v2 = rz.CFG.get('thumb_v2') or {}
    facts = (ep / 'facts.md').read_text(encoding='utf-8') if ep and (ep / 'facts.md').exists() else ''

    # 0. Kiểm khuôn T1..T5 và vùng chữ text_zone (bl | tl | bc; cấm br)
    raw_layout = str(spec.get('layout') or '').strip()
    layout = spec_layout(spec)
    if raw_layout and layout not in VALID_LAYOUTS:
        Er.append(f'v2.1: layout "{raw_layout}" không hợp lệ (chỉ {", ".join(VALID_LAYOUTS)})')
    elif not raw_layout:
        Er.append(f'v2.1: bắt buộc khai layout ({", ".join(VALID_LAYOUTS)})')

    tz = str(spec.get('text_zone') or brand.get('text_zone_default') or 'bl').strip().lower()
    if tz not in VALID_TEXT_ZONES:
        Er.append(f'v2.1: text_zone "{tz}" không hợp lệ (cấm góc dưới-phải "br" ô thời lượng; chỉ dùng bl | tl | bc)')

    # 1. Kiểm phụ kiện & mũi tên khóa thumb-kit (mặc định 0 mũi tên, tổng phụ kiện ≤ 1)
    Er += check_arrow_v2(spec, base)

    # 2. Kiểm chủ thể cắt nền sạch (bỏ qua vai `plate`) & kiểm vai `plate` / cận cảnh T2
    for l in layers:
        role = l.get('role')
        lid = l.get('id', role or '?')
        if role == 'plate':
            Er += check_plate_v21(l, base)
        elif role == 'subject':
            up = str(l.get('upscale') or 'none').strip().lower()
            if up in FORBIDDEN_UPSCALES or (up not in ('none', '', 'lanczos')):
                Er.append(f'{lid}: v2.1 cấm upscale tạo sinh AI ("{up}"); chỉ cho phép upscale: none | lanczos')
            if l.get('file') and spec_path(base, l['file']).exists():
                Er += check_subject_cutout_v2(spec_path(base, l['file']), lid)
                if layout == 'T2' and l.get('crop'):
                    cw, ch = _crop_short_edge_px(spec_path(base, l['file']), l.get('crop'))
                    min_px = int(v2.get('plate_min_short_px', 640))
                    if min(cw, ch) < min_px:
                        Er.append(f'{lid}: v2.1 T2 vùng cắt cận cảnh quá nhỏ ({cw}×{ch} px < {min_px} px)')

    # 2b. Luật đặc thù từng khuôn T3, T4, T5
    plates = [l for l in layers if l.get('role') == 'plate']
    subjects = [l for l in layers if l.get('role') == 'subject']
    if layout == 'T3':
        for l in plates + subjects:
            if l.get('origin') not in ('real', 'real_cutout', 'nasa3d'):
                Er.append(f'{l.get("id", "?")}: v2.1 T3 Đối chiếu bắt buộc ảnh thật cho cả 2 trạng thái/đối tượng (cấm AI vẽ cảnh trạng thái sau)')
        if len(plates) + len(subjects) < 2:
            Er.append('v2.1 T3 Đối chiếu cần 2 ảnh thật (2 plate, 2 subject kèm subject_group, hoặc 1 plate + 1 subject)')
        if 'transition_band' in spec:
            tb = float(spec['transition_band'])
            lo_tb, hi_tb = v2.get('t3_transition_band') or [0.15, 0.25]
            if not (float(lo_tb) <= tb <= float(hi_tb)):
                Er.append(f'v2.1 T3 dải chuyển transition_band={tb} ngoài [{lo_tb}, {hi_tb}] (15-25% chiều ngang)')
    elif layout == 'T4':
        if not stat_line or not re.search(r'\d', line_text(stat_line)):
            Er.append('v2.1 T4 Con số bắt buộc có khối số khổng lồ (`stat: {"text": "...", "size": ...}` hoặc dòng đầu `role: "stat"`) chứa con số thật')
        else:
            st_nums = re.findall(r'\d+(?:[.,]\d+)?', line_text(stat_line))
            if facts and st_nums:
                facts_norm = re.sub(r'(?<=\d)[.,](?=\d{3}(?!\d))', '', facts)
                miss = [n for n in st_nums if n not in facts and re.sub(r'[.,]', '', n) not in facts_norm]
                if miss:
                    Er.append(f'v2.1 T4 số khổng lồ không có trong facts.md: {", ".join(miss)}')
            st_sz = int(stat_line.get('size', 0))
            if len(hook_lines) == 2:
                h1_sz, h2_sz = int(hook_lines[0].get('size', 0)), int(hook_lines[1].get('size', 0))
                if st_sz <= max(h1_sz, h2_sz):
                    Er.append(f'v2.1 T4 thứ bậc chữ: cỡ con số khổng lồ ({st_sz}) phải lớn nhất (lớn hơn Hook {h1_sz}/{h2_sz})')
            if lang_code != 'ja':
                t4_max_w = int(v2.get('t4_hook_max_words', 4))
                nw_h = sum(len(line_text(l).split()) for l in hook_lines)
                if nw_h > t4_max_w:
                    Er.append(f'v2.1 T4 Hook có {nw_h} từ, tối đa {t4_max_w} từ để không ngộp cùng con số khổng lồ')
        for l in subjects:
            if float((l.get('center') or [0.75, 0.5])[0]) < 0.55:
                Er.append(f'{l.get("id", "subject")}: v2.1 T4 chủ thể đặt bên PHẢI (center x ≥ 0.55) nhường trái cho con số khổng lồ')
    elif layout == 'T5':
        face_real = [l for l in plates + subjects if l.get('people') == 'face' and l.get('origin') in ('real', 'real_cutout')]
        if not face_real:
            Er.append('v2.1 T5 Nhân chứng bắt buộc có ít nhất 1 layer ảnh lưu trữ PD người thật (origin: real|real_cutout, people: "face")')

    # 3. Ngoại lệ chân dung người (T5 & mọi khuôn: chỉ ảnh thật + face_note + portrait_approved tự đọc được từ promise.md)
    auto_pa = _promise_portrait_approved(ep)
    for l in layers:
        if l.get('people') == 'face':
            if l.get('origin') not in ('real', 'real_cutout'):
                Er.append(f'{l.get("id", "?")}: v2.1 cấm mặt người trên layer origin="{l.get("origin")}" (mặt người chỉ dùng ảnh lưu trữ thật)')
            pa = str(l.get('portrait_approved') or spec.get('portrait_approved') or auto_pa or '').strip()
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', pa):
                Er.append(f'{l.get("id", "?")}: v2.1: ảnh chân dung người cần cờ portrait_approved: "<YYYY-MM-DD>" '
                          '(hoặc ghi `portrait_approved: YYYY-MM-DD` trong promise.md duyệt ở Bước 2)')

    # 4. Kiểm chữ Hook: màu nhận diện thumb_brand + ngoại lệ đóng accent=ice, thứ bậc chữ, Zero Spoiler, Curiosity Gap, chống lặp tiêu đề, đa ngôn ngữ
    full_texts = [line_text(l) for l in hook_lines]
    full_hook = ' '.join(full_texts).strip()
    if len(hook_lines) == 2:
        s2 = segments(hook_lines[1])
        accent_flag = str(spec.get('accent') or brand.get('accent_name') or 'yellow').strip().lower()
        brand_acc_ok, ice_ok_set = _brand_accent_tokens(brand, True, accent_flag)
        ice_any = {'ice', '#8fd3ff', str(brand.get('ice_color') or '#8FD3FF').strip().lower()}
        uses_ice = any(str(s['color']).lower() in ice_any for s in s2)
        if uses_ice or accent_flag == 'ice':
            reason_blob = ' '.join(str(x or '') for x in (spec.get('accent_reason'), spec.get('scene_note'), full_hook))
            if accent_flag != 'ice' or not ICE_TOPIC_PAT.search(reason_blob):
                Er.append(f'v2.1: màu nhấn xanh băng (accent=ice) thuộc danh sách đóng, chỉ dùng cho chủ đề băng/nước đá/cryo '
                          f'có khai báo accent: "ice" + accent_reason; mặc định của kênh là {brand.get("accent_color", "#FFD400")}')
        elif not any(str(s['color']).lower() in brand_acc_ok for s in s2):
            Er.append(f'v2.1: dòng 2 mặc định bắt buộc dùng màu nhấn kênh ("accent" / {brand.get("accent_color", "#FFD400")}) '
                      '(trừ ngoại lệ đóng accent=ice cho chủ đề băng/cryo)')

        # Thứ bậc cỡ chữ (trừ T4 đã kiểm riêng stat > hook_l2 > hook_l1): Hook L2 > Hook L1 > Số liệu > Nhãn sứ mệnh (≤ 60% L1)
        l1_sz, l2_sz = int(hook_lines[0].get('size', 0)), int(hook_lines[1].get('size', 0))
        max_ratio = float(v2.get('mission_label_ratio_max', 0.60))
        for l in layers:
            if l.get('role') != 'graphic':
                continue
            lsz = l.get('label_sizes') or {}
            m_sz = int(l.get('metric_size') or lsz.get('metric') or 0)
            ms_sz = int(l.get('mission_label_size') or lsz.get('mission') or 0)
            if m_sz and l1_sz and m_sz >= l1_sz:
                Er.append(f'{l.get("id", "graphic")}: v2.1 thứ bậc chữ: cỡ số liệu ({m_sz}) phải nhỏ hơn Hook dòng 1 ({l1_sz})')
            if ms_sz and l1_sz and ms_sz > round(l1_sz * max_ratio):
                Er.append(f'{l.get("id", "graphic")}: v2.1 thứ bậc chữ: nhãn sứ mệnh ({ms_sz}) > {int(max_ratio * 100)}% chiều cao Hook dòng 1 ({l1_sz})')
            if m_sz and ms_sz and ms_sz > m_sz:
                Er.append(f'{l.get("id", "graphic")}: v2.1 thứ bậc chữ: nhãn sứ mệnh ({ms_sz}) phải ≤ cỡ số liệu ({m_sz})')

    # Zero Spoiler tự động (đa ngôn ngữ DE · EN · ES · JA)
    m_sp = SPOILER_PAT_V2.search(full_hook)
    if m_sp:
        Er.append(f'v2.1 Zero Spoiler: Hook tiết lộ đáp án ("{m_sp.group(0)}"); bắt buộc mở Curiosity Gap (câu hỏi / nghịch lý chưa giải đáp)')
    # Cấm câu lệnh / mã kỹ thuật khô đứng trơ thiếu Curiosity Gap
    if DRY_CMD_PAT_V2.search(full_hook) and '?' not in full_hook:
        Er.append(f'v2.1 Curiosity Gap: Hook là câu lệnh kỹ thuật khô đứng trơ ("{full_hook}"), thiếu câu hỏi/nghịch lý cho khán giả phổ thông')
    import sigs  # noqa: PLC0415
    for bc in sigs.bare_codes(full_hook):
        Er.append(f'v2.1 Curiosity Gap: mã/số kỹ thuật "{bc}" đứng trơ trên Hook, phải kèm ngữ cảnh/câu hỏi')

    # Kiểm không lặp câu tiêu đề (v2.1: cho phép giữ từ khóa neo chủ đề topic_anchor_allowed)
    title = _spec_title(spec, ep)
    Er += _title_overlap_problems(full_hook, title, spec, v2)

    # Chuẩn đa ngôn ngữ (DE · EN · ES · JA)
    max_cpl = int(loc.get('max_chars_per_line', 14))
    for i, t in enumerate(full_texts, 1):
        t_clean = t.strip()
        n_nospace = len(re.sub(r'\s+', '', t_clean))
        if n_nospace > max_cpl:
            Er.append(f'v2.1 locale {lang_code.upper()}: dòng {i} "{t_clean}" dài {n_nospace} ký tự (tối đa {max_cpl} ký tự/dòng)')
        if loc.get('forbid_hyphen_wrap') and t_clean.endswith('-'):
            Er.append(f'v2.1 locale {lang_code.upper()}: dòng {i} "{t_clean}" ngắt từ dài bằng gạch nối cuối dòng (cấm; đổi từ ngắn hơn)')
    max_w = int(loc.get('max_words', 6))
    if max_w > 0:
        nw = sum(len(t.split()) for t in full_texts)
        if nw < int(loc.get('min_words', 2)):
            Er.append(f'v2.1 locale {lang_code.upper()}: Hook có {nw} từ, tối thiểu {loc.get("min_words", 2)} từ')
        if nw > max_w:
            Er.append(f'v2.1 locale {lang_code.upper()}: Hook có {nw} từ, tối đa {max_w} từ')
    if loc.get('keep_inverted_punct'):
        if '?' in full_hook and '¿' not in full_hook:
            Er.append('v2.1 locale ES: câu hỏi tiếng Tây Ban Nha phải giữ đủ dấu mở ngược "¿"')
        if '!' in full_hook and '¡' not in full_hook:
            Er.append('v2.1 locale ES: câu cảm thán tiếng Tây Ban Nha phải giữ đủ dấu mở ngược "¡"')

    # Locale dấu ngăn hàng nghìn (22.500 cho DE/ES vs 22,500 cho EN/JA) trên cả Hook, stat T4 và labels đồ họa
    graphics = [l for l in layers if l.get('role') == 'graphic']
    all_labels = list(full_texts) + ([line_text(stat_line)] if stat_line else [])
    all_labels += [str(x) for l in graphics for x in (l.get('labels') or [])]
    all_labels += [str(l.get(k)) for l in graphics for k in ('mission_label', 'metric_label') if l.get(k)]
    tsep = str(loc.get('thousands_sep') or '.')
    for txt_item in all_labels:
        if tsep == '.' and re.search(r'\b[1-9]\d{0,2},\d{3}(?!\d)', txt_item):
            Er.append(f'v2.1 locale {lang_code.upper()}: số "{txt_item}" dùng dấu phẩy hàng nghìn; {lang_code.upper()} bắt buộc dùng dấu chấm (vd 22.500)')
        elif tsep == ',' and re.search(r'\b[1-9]\d{0,2}\.\d{3}(?!\d)', txt_item):
            Er.append(f'v2.1 locale {lang_code.upper()}: số "{txt_item}" dùng dấu chấm hàng nghìn; {lang_code.upper()} bắt buộc dùng dấu phẩy (vd 22,500)')

    # Quy tắc 1 trong 2 & Trần tối đa 4 khối chữ/hình trên toàn ảnh
    hook_low = full_hook.lower()
    hook_nums = set(re.findall(r'\d+(?:[.,]\d+)?', full_hook))
    subj_blocks = 1 if (spec.get('subject_group') or (layout == 'T3' and plates)) else (len(subjects) + (1 if plates and not subjects else 0))
    n_blocks = (1 if hook_lines else 0) + (1 if stat_line else 0) + subj_blocks
    for l in graphics:
        lid = l.get('id', 'graphic')
        ml = str(l.get('mission_label') or '').strip()
        if ml and ml.lower() in hook_low:
            Er.append(f'{lid}: v2.1 luật 1 trong 2: Hook đã có tên sứ mệnh "{ml}", phải bỏ khối nhãn sứ mệnh ở vùng trên-trái')
        mtl = str(l.get('metric_label') or '').strip()
        if mtl:
            mnums = set(re.findall(r'\d+(?:[.,]\d+)?', mtl))
            if mnums and (mnums & hook_nums):
                Er.append(f'{lid}: v2.1 luật 1 trong 2: Hook đã có số liệu {sorted(mnums & hook_nums)}, phải bỏ khối số liệu ở vùng trên-trái')
        if l.get('origin') == 'kit':
            continue  # mũi tên khóa là đường dẫn nối, không tính thêm khối nội dung riêng
        if _acc_kind(l) in VALID_ACCESSORIES:
            continue  # phụ kiện không tính thêm khối nội dung
        if isinstance(l.get('blocks'), list):
            n_blocks += len(l['blocks'])
        else:
            labs = [str(x) for x in (l.get('labels') or [])]
            has_aux = l.get('aux_object', True)
            n_g = (1 if has_aux else 0) + (1 if (mtl or len(labs) >= 2) else 0) + max(0, len(labs) - 2) + int(l.get('extra_blocks', 0) or 0)
            n_blocks += max(1, n_g)
    max_blk = int(v2.get('max_blocks', 4))
    if n_blocks > max_blk:
        Er.append(f'v2.1: tổng {n_blocks} khối chữ/hình vượt trần tối đa {max_blk} khối (chống ngộp ở cỡ nhỏ 168 px)')

    # 5. Kiểm xoay khuôn ngay trên spec nếu khai báo `pa` / `prev_pa1_layout` / `pair_layout` / lịch sử kênh
    win = int(v2.get('rotation_window', 5))
    max_win = int(v2.get('rotation_max_in_window', 2))
    out_name = str(spec.get('out') or '')
    is_pa1 = (spec.get('pa') == 1) or bool(re.match(r'^PA1\b', out_name, re.I))
    hist = spec.get('recent_pa1_layouts')
    if hist is None and spec.get('prev_pa1_layout'):
        hist = [spec['prev_pa1_layout']]
    if hist is None and is_pa1 and ep is not None:
        hist = recent_channel_pa1_layouts(ep)
    if is_pa1 or spec.get('pair_layout') or spec.get('prev_pa1_layout') or spec.get('recent_pa1_layouts'):
        Er += check_layout_rotation(
            pa1_layout=layout if (is_pa1 or spec.get('prev_pa1_layout') or spec.get('recent_pa1_layouts') or spec.get('pair_layout')) else '',
            pa2_layout=str(spec.get('pair_layout') or ''),
            same_layout_reason=str(spec.get('same_layout_reason') or ''),
            recent_pa1=hist if (is_pa1 or spec.get('prev_pa1_layout') or spec.get('recent_pa1_layouts')) else None,
            window=win,
            max_in_window=max_win,
        )

    return Er, Wn


def segments(line: dict, default_color: str = 'white') -> list[dict]:
    """Một dòng chữ thành các đoạn {text, color}: "segments" (phối màu nhấn + trắng) hoặc text + color như cũ."""
    segs = line.get('segments') or [{'text': line.get('text', ''), 'color': line.get('color', default_color)}]
    return [{'text': str(s.get('text', '')), 'color': s.get('color', default_color)} for s in segs]


def line_text(line: dict) -> str:
    return ''.join(s['text'] for s in segments(line))


def lint_e008(spec: dict, base: Path, ep: Path | None) -> tuple[list, list]:
    """Luật mục 3.8 kiểm được bằng máy trên spec (chưa dựng). Tự động tương thích với Standard v2.1 (T1–T5 & thumb_brand)."""
    Er, Wn = [], []
    layers = spec.get('layers') or []
    is_v2 = v2_on(ep, spec)
    stat_line, lines = _split_t4_lines(spec) if is_v2 else (None, list(spec.get('lines') or []))
    layout = spec_layout(spec) if is_v2 else ''
    lang_code = str(spec.get('lang') or rz.lang() or 'de').strip().lower()
    loc = rz.thumb_locale(lang_code)
    brand = _brand_for(spec) if is_v2 else {}
    if spec.get('quote'):
        Er.append('E008: hook là chữ IN HOA, không dùng kiểu câu nói nghiêng (quote) từ E009 (mục 3.8)')
    if len(lines) != 2:
        Er.append(f'E008: hook đúng 2 dòng (có {len(lines)})')
    else:
        upper = [line_text(l) for l in lines]
        if not is_v2 or loc.get('uppercase', True):
            low = [t for t in upper if any(c.islower() and c != 'ß' for c in t)]
            if low:
                Er.append(f'E008: hook phải IN HOA: {low}')
        s1 = segments(lines[0], 'white')
        s2 = segments(lines[1], 'accent' if is_v2 else 'white')
        if any(str(s['color']).lower() not in ('white', '#ffffff', '#e9eef5') for s in s1):
            Er.append('E008: dòng 1 màu trắng ("white")')
        if is_v2:
            accent_flag = str(spec.get('accent') or brand.get('accent_name') or 'yellow').strip().lower()
            yellow, ice_ok = _brand_accent_tokens(brand, True, accent_flag)
        else:
            yellow = {'yellow', 'amber', '#ffd400', '#ffc800'}
            ice_ok = set()
        if not any(str(s['color']).lower() in (yellow | ice_ok) for s in s2):
            Er.append('E008: dòng 2 phải có màu vàng rực ("yellow" #FFD400 hoặc màu nhấn kênh; được phối với trắng)')
        if any(str(s['color']).lower() not in (yellow | ice_ok | {'white', '#ffffff'}) for s in s2):
            Er.append('E008: dòng 2 chỉ màu nhấn kênh hoặc màu nhấn + trắng')
        if int(lines[1].get('size', 0)) <= int(lines[0].get('size', 0)):
            Er.append('E008: dòng 2 phải to hơn dòng 1 (điểm nhấn)')
    graphics = [l for l in layers if l.get('role') == 'graphic']
    if not graphics and not is_v2:
        Er.append('E008: thiếu layer "graphic" (đồ họa chuyển đổi + mũi tên trắng dày bên trái-trên)')
    for l in graphics:
        if l.get('origin') == 'kit' or _acc_kind(l) in VALID_ACCESSORIES:
            continue
        if l.get('file') and spec_path(base, l['file']).exists():
            im = Image.open(spec_path(base, l['file']))
            if 'A' not in im.getbands() or im.getchannel('A').getextrema()[0] > 0:
                Er.append(f'{l.get("id")}: layer graphic phải là PNG nền trong')
    for l in layers:
        if l.get('role') == 'subject':
            if not is_v2 and float((l.get('center') or [0.72, 0.5])[0]) < 0.55:
                Er.append(f'{l.get("id")}: E008: chủ thể đặt bên PHẢI (center x ≥ 0.55)')
            if l.get('origin') == 'ai':
                Wn.append(f'{l.get("id")}: E008: chuẩn là ảnh thật NASA/ESA tách nền; chủ thể AI chỉ khi đủ điều kiện mục 3.6 điểm 5.1')
    labels = [str(x) for l in graphics for x in (l.get('labels') or [])]
    facts = (ep / 'facts.md').read_text(encoding='utf-8') if ep and (ep / 'facts.md').exists() else ''
    nums = sorted({n for t in labels for n in re.findall(r'\d+(?:[.,]\d+)?', t)})
    if nums:
        facts_norm = re.sub(r'(?<=\d)[.,](?=\d{3}(?!\d))', '', facts) if facts else ''
        miss = [n for n in nums if facts and n not in facts and re.sub(r'[.,]', '', n) not in facts_norm]
        if miss:
            Er.append(f'E008: số trên đồ họa không có trong facts.md: {", ".join(miss)}')
        Wn.append(f'E008: số trên đồ họa {nums}: phải đúng và xuất hiện trong 60 giây đầu video (không thì dùng nhãn sự vật)')
    if graphics and not labels and not all(l.get('origin') == 'kit' or _acc_kind(l) in VALID_ACCESSORIES for l in graphics):
        Wn.append('E008: layer graphic chưa khai "labels" (mốc năm / nhãn có trên đồ họa), máy không kiểm được số trên đồ họa')
    return Er, Wn


def subject_geometry(l: dict, base: Path) -> list[str]:
    """E008: chủ thể ~35-40% chiều ngang, tràn sát mép trên-dưới (cảnh báo, vì dáng ảnh thật mỗi cái một khác)."""
    im = Image.open(spec_path(base, l['file'])).convert('RGBA')
    if 'height' in l:
        h = int(H * float(l['height']))
        w = int(im.width * h / im.height)
    else:
        w = int(W * float(l.get('width', 0.45)))
        h = int(im.height * w / im.width)
    cx, cy = l.get('center', [0.72, 0.5])
    x, y = int(cx * W - w / 2), int(cy * H - h / 2)
    bb = im.getchannel('A').point(lambda v: 255 if v > 32 else 0).getbbox()
    if not bb:
        return [f'{l.get("id")}: chủ thể trong suốt hoàn toàn']
    x0, x1 = max(0, x + bb[0] * w // im.width), min(W, x + bb[2] * w // im.width)
    y0, y1 = max(0, y + bb[1] * h // im.height), min(H, y + bb[3] * h // im.height)
    out, wf = [], (x1 - x0) / W
    lo, hi = E.get('subject_width') or [0.30, 0.45]
    if not lo <= wf <= hi:
        out.append(f'{l.get("id")}: E008: chủ thể rộng {wf:.0%} khung, chuẩn khoảng 35-40%')
    m = float(E.get('subject_edge', 0.05))
    if y0 > H * m or y1 < H * (1 - m):
        out.append(f'{l.get("id")}: E008: chủ thể chưa tràn sát mép trên-dưới (từ {y0 / H:.0%} tới {y1 / H:.0%} chiều cao)')
    return out


def rival_files(ep, d: dict | None = None) -> list[Path]:
    """Thumbnail đối thủ Đức (R11) khai ở thumb-plan.yaml doi_thu: [{id, file}], file tính từ goi-dang/ hoặc gốc repo."""
    if d is None:
        p = ep / 'goi-dang' / 'thumb-plan.yaml'
        try:
            d = (rz.load_yaml(p) or {}) if p.exists() else {}
        except Exception:  # noqa: BLE001
            d = {}
    out = []
    for r in d.get('doi_thu') or []:
        f = str((r or {}).get('file', '') if isinstance(r, dict) else r)
        for c in (ep / 'goi-dang' / f, rz.ROOT / f):
            if f and c.is_file():
                out.append(c)
                break
    return out
W, H = 1280, 720
BG = (5, 8, 15)
COLORS = {'white': (233, 238, 245), 'ice': (143, 211, 255), 'red': (255, 90, 79), 'yellow': (255, 212, 0), 'amber': (255, 200, 0)}
E = rz.CFG.get('thumb_e008') or {}
COLORS_E008 = {'white': (255, 255, 255)}  # chuẩn E008 (mục 3.8): dòng 1 trắng thuần; tập cũ giữ trắng bộ áo
FONTS = {'eb': 'BarlowCondensed-ExtraBold.ttf', 'ebi': 'BarlowCondensed-ExtraBoldItalic.ttf'}
ROLES = ('bg', 'plate', 'ghost', 'subject', 'atmo', 'graphic', 'accessory')


# ---------- tiện ích ----------
def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def font(key, size, lang_code: str = ''):
    d = rz.ROOT / 'cache' / 'fonts'
    lc = str(lang_code or '').strip().lower()
    if lc == 'ja':
        for cand in (d / 'NotoSansJP-Black.ttf', d / 'MPLUS1-Black.ttf',
                     Path('/System/Library/Fonts/Hiragino Sans GB.ttc'),
                     Path('/System/Library/Fonts/ヒラギノ角ゴシック W8.ttc'),
                     Path('/System/Library/Fonts/Supplemental/Arial Unicode.ttf')):
            if cand.exists():
                return ImageFont.truetype(str(cand), size)
    p = d / FONTS[key]
    if not p.exists():
        d.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(f'https://github.com/google/fonts/raw/main/ofl/barlowcondensed/{FONTS[key]}', p)  # OFL
    return ImageFont.truetype(str(p), size)


def hexrgb(c):
    if isinstance(c, (list, tuple)):
        return tuple(int(v) for v in c[:3])
    if c in COLORS:
        return COLORS[c]
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def lin(v):
    """sRGB 0-1 → tuyến tính (WCAG)."""
    return np.where(v <= 0.03928, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def rel_lum(rgb):
    a = np.asarray(rgb, dtype=np.float64) / 255.0
    li = lin(a)
    return 0.2126 * li[..., 0] + 0.7152 * li[..., 1] + 0.0722 * li[..., 2]


def luma(arr):
    """Độ sáng cảm nhận 0-1 (Y' Rec.601) của mảng RGB uint8."""
    a = arr.astype(np.float64) / 255.0
    return a[..., 0] * 0.299 + a[..., 1] * 0.587 + a[..., 2] * 0.114


def cover(im, box, focus=(0.5, 0.5)):
    bw, bh = box
    r = max(bw / im.width, bh / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = int((im.width - bw) * focus[0])
    y = int((im.height - bh) * focus[1])
    return im.crop((x, y, x + bw, y + bh))


def grade(im, g):
    from PIL import ImageEnhance  # noqa: PLC0415
    if not g:
        return im
    rgb = im.convert('RGB')
    rgb = ImageEnhance.Color(rgb).enhance(g.get('saturation', 1.0))
    rgb = ImageEnhance.Contrast(rgb).enhance(g.get('contrast', 1.0))
    rgb = ImageEnhance.Brightness(rgb).enhance(g.get('brightness', 1.0))
    if im.mode == 'RGBA':
        rgb.putalpha(im.getchannel('A'))
    return rgb


def sha(p: Path, n=16) -> str:
    return rz.file_sha(p, n)


def spec_path(base: Path, f: str) -> Path:
    p = Path(f)
    return p if p.is_absolute() else (base / p)


def ep_of(spec: dict):
    code = spec.get('episode')
    if not code:
        return None
    try:
        return rz.episode_dir(code)
    except SystemExit:
        return None


# ---------- phiếu plan từ video viral ----------
def plan_problems(ep: Path, path: Path | None = None) -> list[str]:
    p = path or ep / 'goi-dang' / 'thumb-plan.yaml'
    if not p.exists():
        views = f'{int(K.get("plan_min_views", 100000)):,}'.replace(',', '.')
        return [f'thiếu {p.name} (plan từ video viral vidIQ: ≥ {K.get("plan_min_samples", 3)} mẫu cùng ngách, tiếng Đức, '
                f'video dài, ≥ {views} view; phân tích bố cục/màu trước khi tạo layer)']
    try:
        d = rz.load_yaml(p) or {}
    except Exception as e:  # noqa: BLE001
        return [f'{p.name} không đọc được: {str(e).splitlines()[0]}']
    out, notes = [], []
    if str(d.get('nguon', '')).lower() not in ('vidiq', 'yt-dlp'):
        out.append('thumb-plan.yaml: nguon phải là vidiq (nhánh B ghi yt-dlp, chấm bù vidIQ trước khi chốt)')
    good = []
    for i, m in enumerate(d.get('mau') or [], 1):
        why = []
        try:
            views = int(str(m.get('views') or 0).replace('.', '').replace(',', ''))
        except ValueError:
            views = 0
        if views < int(K.get('plan_min_views', 100000)):
            why.append(f"{m.get('views')} view")
        plan_lang = str((rz.CFG.get('thumb_layers') or {}).get('plan_lang') or rz.lang() or 'de').lower()
        if str(m.get('lang', '')).lower() != plan_lang:
            why.append(f"tiếng {m.get('lang') or '?'}")
        if m.get('short') or (m.get('duration_s') is not None and float(m['duration_s']) < 180):
            why.append('không phải video dài')
        if not (str(m.get('bo_cuc', '')).strip() and str(m.get('mau_sac', '')).strip()):
            why.append('thiếu bo_cuc/mau_sac')
        if not str(m.get('id', '')).strip():
            why.append('thiếu id')
        if why:
            notes.append(f"mẫu {i} ({m.get('id', '?')}) không tính: {', '.join(why)}")
        else:
            good.append(m)
    need = int(K.get('plan_min_samples', 3))
    if len(good) < need:
        out.append(f'thumb-plan.yaml: {len(good)} mẫu hợp lệ, cần ≥ {need}' + (f" ({'; '.join(notes)})" if notes else ''))
    if not d.get('nguyen_ly'):
        out.append('thumb-plan.yaml: thiếu nguyen_ly (nguyên lý bố cục/màu rút từ mẫu)')
    if not d.get('tu_mau'):
        out.append('thumb-plan.yaml: thiếu tu_mau (mỗi phương án mượn gì từ mẫu nào)')
    if v58_on(ep):  # luật v5.8 mục 3.7 (R2a, R2b, R11)
        cx = d.get('cam_xuc') or {}
        if not isinstance(cx, dict) or not all(cx.get(k) for k in ('PA1', 'PA2')):
            out.append('thumb-plan.yaml: thiếu cam_xuc {PA1, PA2} (ky_thu = điều lạ có thật, ưu tiên; to_mo; cang_thang) (R2b)')
        else:
            for k, v in cx.items():
                v = str(v).strip().lower()
                if v in CAM_XUC_BAN:
                    out.append(f'thumb-plan.yaml: cam_xuc {k} = {v}: không tông sốc/chết chóc (R2a)')
                elif v not in CAM_XUC:
                    out.append(f'thumb-plan.yaml: cam_xuc {k} = {v} lạ (chỉ {", ".join(CAM_XUC)})')
        need_r = int(P58.get('devices_rivals', 5))
        got = len(rival_files(ep, d))
        if got < need_r:
            out.append(f'thumb-plan.yaml: doi_thu có {got} file thumbnail đối thủ Đức, cần {need_r} (R11: tờ kiểm 168 px đặt cạnh đối thủ)')
    if v2_on(ep) and isinstance(d.get('layouts'), dict):
        lays = d['layouts']
        l1 = str(lays.get('PA1') or '').strip().upper()
        l2 = str(lays.get('PA2') or '').strip().upper()
        for k, lv in (('PA1', l1), ('PA2', l2)):
            if lv and lv not in VALID_LAYOUTS:
                out.append(f'thumb-plan.yaml: layouts.{k} = {lv} không hợp lệ (chỉ {", ".join(VALID_LAYOUTS)})')
        v2 = rz.CFG.get('thumb_v2') or {}
        out += check_layout_rotation(
            l1, l2,
            same_layout_reason=str(d.get('same_layout_reason') or ''),
            recent_pa1=recent_channel_pa1_layouts(ep),
            window=int(v2.get('rotation_window', 5)),
            max_in_window=int(v2.get('rotation_max_in_window', 2)),
        )
    return out


# ---------- kiểm spec ----------
def lint(spec: dict, base: Path, ep: Path | None) -> tuple[list, list]:
    E, Wn = [], []
    layers = spec.get('layers') or []
    roles = [l.get('role') for l in layers]
    is_v2 = v2_on(ep, spec)
    layout = spec_layout(spec) if is_v2 else ''
    for r in roles:
        if r not in ROLES:
            E.append(f'vai lạ "{r}" (chỉ {", ".join(ROLES)})')
    n_bg, n_plate, n_subj = roles.count('bg'), roles.count('plate'), roles.count('subject')
    if is_v2 and n_plate > 0:
        if n_bg > 0:
            E.append('v2.1: đã dùng vai plate toàn khung thì không khai thêm layer bg')
        if n_plate > 2:
            E.append(f'v2.1: tối đa 2 layer plate (chỉ T3 Đối chiếu), đang có {n_plate}')
        elif n_plate == 2 and layout != 'T3':
            E.append(f'v2.1: 2 layer plate chỉ dùng cho khuôn T3 Đối chiếu (đang là {layout or "?"})')
    else:
        if n_bg != 1:
            E.append(f'cần đúng 1 layer nền (bg), có {n_bg}')
        if not n_subj:
            E.append('cần ít nhất 1 layer chủ thể (subject)')
    if e008_on(ep) or is_v2:  # mục 3.8 & v2.1: hình mờ không bắt buộc
        if roles.count('ghost') > 1:
            E.append(f'tối đa 1 hình mờ (ghost), có {roles.count("ghost")}')
    elif roles.count('ghost') != 1:
        E.append('cần đúng 1 hình mờ (ghost) phía sau khối chữ bên trái (luật v5.7 mục 3.6 điểm 2)')
    if not str(spec.get('scene_note', '')).strip():
        E.append('thiếu scene_note: ghi vì sao cảnh ghép không vẽ điều chưa từng xảy ra (điều kiện 3)')
    facts = (ep / 'facts.md').read_text(encoding='utf-8') if ep and (ep / 'facts.md').exists() else ''
    origins = set(K.get('origins') or ['real', 'real_cutout', 'nasa3d', 'ai', 'ai_bg', 'code'])
    if is_v2:
        origins.update({'kit', 'ai_bg'})
    people_all = set(K.get('people') or [])
    people_ai = set(K.get('people_ai_ok') or ['none', 'silhouette', 'back', 'visor', 'crowd_far'])
    for l in layers:
        lid, role, org = l.get('id', '?'), l.get('role'), l.get('origin')
        if org not in origins:
            E.append(f'{lid}: origin "{org}" không hợp lệ ({", ".join(sorted(origins))})')
            continue
        is_code_acc = (org == 'code' and (role == 'accessory' or _acc_kind(l) in VALID_ACCESSORIES))
        if org == 'kit' or is_code_acc:
            pass  # kiểm ở check_arrow_v2
        elif (org != 'code' or role == 'graphic') and not l.get('file'):
            E.append(f'{lid}: thiếu file')
        elif l.get('file') and not spec_path(base, l['file']).exists():
            E.append(f'{lid}: không có file {l["file"]}')
        ppl = l.get('people', 'none')
        if people_all and ppl not in people_all:
            E.append(f'{lid}: people "{ppl}" không hợp lệ ({", ".join(sorted(people_all))})')
        if org in ('real', 'real_cutout', 'nasa3d'):
            if not (str(l.get('source', '')).strip() and str(l.get('license', '')).strip()):
                E.append(f'{lid}: ảnh thật thiếu source/license (luật cứng 2)')
        if org == 'ai_bg' and role != 'bg':
            E.append(f'{lid}: origin "ai_bg" chỉ được dùng cho layer nền (role: "bg"), không dùng cho role="{role}"')
        if org in ('ai', 'ai_bg'):
            if not (str(l.get('prompt', '')).strip() and str(l.get('model', '')).strip()):
                E.append(f'{lid}: layer AI thiếu prompt/model (gen ghi tự động; khai origin cho layer AI)')
            if ppl not in people_ai:
                E.append(f'{lid}: layer AI có người dạng "{ppl}": cấm mặt người thật do AI vẽ (điều kiện 2); chỉ dáng người, bóng '
                         'lưng, kính mũ phản chiếu; mặt người lấy ảnh thật')
            dep = l.get('depicts') or ('generic' if org == 'ai_bg' else None)
            if dep not in ('generic', 'event'):
                E.append(f'{lid}: layer AI cần depicts generic (nền chung: trời sao, biển, Trái Đất) hoặc event (kèm facts)')
            if dep == 'event':
                ids = l.get('facts') or []
                if not ids:
                    E.append(f'{lid}: depicts event cần facts (điều kiện 3: không vẽ cảnh chưa từng xảy ra)')
                elif facts:
                    miss = [i for i in ids if not re.search(rf'\b{re.escape(i)}\b', facts)]
                    if miss:
                        E.append(f'{lid}: facts không có trong facts.md: {", ".join(miss)}')
            for r in l.get('refs') or []:
                if not spec_path(base, r).exists():
                    E.append(f'{lid}: thiếu ảnh tham chiếu {r}')
            if role == 'subject':
                if not l.get('refs'):
                    E.append(f'{lid}: chủ thể AI phải có ảnh/bản vẽ tham chiếu (điều kiện 1)')
                if not str(l.get('review_ok', '')).strip():
                    E.append(f'{lid}: chủ thể AI chưa có GPT soi "đúng chi tiết" ĐẠT (đúng tàu, đúng phiên bản): review_ok')
                if not str(l.get('real_search', '')).strip():
                    E.append(f'{lid}: chủ thể AI cần real_search (đã tìm ảnh thật NASA ở đâu, vì sao không đủ tốt; điều kiện 1)')
        if role == 'subject' and l.get('file') and spec_path(base, l['file']).exists():
            import check_cutout  # noqa: PLC0415
            r = check_cutout.check_file(spec_path(base, l['file']))
            if r['verdict'] != 'ĐẠT':
                E.append(f'{lid}: chủ thể phải là PNG nền trong, mép sạch: {"; ".join(r["errors"]) or r["verdict"]}')
            Wn += [f'{lid}: {w}' for w in r['warnings']]
        if role == 'ghost':
            lo, hi = (K.get('ghost_opacity') or [0.06, 0.30])
            if float(l.get('blur', 0)) < float(K.get('ghost_blur_min', 14)):
                E.append(f'{lid}: hình mờ nhoè {l.get("blur", 0)} px < {K.get("ghost_blur_min", 14)} (nhoè mạnh, không tranh với chữ)')
            if not lo <= float(l.get('opacity', 0)) <= hi:
                E.append(f'{lid}: độ đậm hình mờ {l.get("opacity")} ngoài [{lo}, {hi}]')
        if org == 'code' and role not in ('graphic', 'accessory') and _acc_kind(l) not in VALID_ACCESSORIES and not any(k in l for k in ('glow', 'grain', 'tint')):
            E.append(f'{lid}: layer code cần glow, grain hoặc tint')
    sc = spec.get('scrim') or {}
    if float(sc.get('fade', 0.30)) < float(K.get('fade_min', 0.25)):
        E.append(f'gradient tối trái chuyển {sc.get("fade")} < {K.get("fade_min", 0.25)} chiều ngang (chuyển mượt, không chia cứng 2 nửa)')
    stat_line, hook_lines = _split_t4_lines(spec) if is_v2 else (None, list(spec.get('lines') or []))
    if not hook_lines:
        E.append('thiếu chữ (lines)')
    nw = sum(len(line_text(l).split()) for l in hook_lines)
    if nw > 6:
        E.append(f'chữ {nw} từ, tối đa 6 (luật v5.2 mục 3.1 điểm 3)')
    if spec.get('label') or spec.get('corner'):
        E.append('không ô nhãn / chữ góc trên thumbnail (luật v5.2 mục 3.1 điểm 5; v4.4, v4.6)')
    if v58_on(ep):  # luật v5.8 mục 3.7: R1 2-4 từ, R3 một chủ thể, R4 mặt người, R5 một con số
        if nw > int(P58.get('thumb_words_soft', 4)):
            Wn.append(f'R1: chữ {nw} từ; khuyên 2-4 từ (trần 6 giữ)')
        subs = [l for l in layers if l.get('role') == 'subject']
        if len(subs) > 1 and not str(spec.get('subject_group', '')).strip():
            E.append(f'R3: {len(subs)} layer chủ thể; thumbnail một chủ thể (nhiều layer là một cụm thì khai subject_group "<lý do>")')
        for l in layers:
            if l.get('people') == 'face' and not str(l.get('face_note', '')).strip():
                E.append(f'{l.get("id")}: R4 mặt người cần face_note (mặt người là chính câu chuyện, ảnh thật, nét mặt khớp lời hứa)')
        txt_all = ' '.join(([line_text(stat_line)] if stat_line else []) + [line_text(l) for l in hook_lines])
        nums = re.findall(r'\d+(?:[.,]\d+)?', txt_all)
        if len(nums) > int(P58.get('thumb_numbers_max', 1)):
            E.append(f'R5: {len(nums)} con số trên thumbnail {nums}; tối đa 1')
        elif nums and not str(spec.get('number_note', '')).strip():
            Wn.append('R5: có con số trên thumbnail: khai number_note vì sao con số là điều lạ')
        tone_list = (rz.CFG.get('pack_v58') or {}).get('thumb_tone_warn', P58.get('thumb_tone_warn', []))
        tone = [w for w in re.findall(r'[a-zäöüß]+', txt_all.lower()) if w in tone_list or w.startswith(('tödlich', 'schock'))]
        if is_v2 and HARDWARE_DEAD_PAT.search(txt_all):
            # v2.1: chấp nhận cách diễn đạt tự nhiên mạnh cho sự cố thiết bị thật (vd "FUEL CELLS DEAD"), không phải chết chóc con người
            tone = [w for w in tone if w != 'dead']
        if tone:
            Wn.append(f'R2a: tông sốc/chết chóc {sorted(set(tone))}: ưu tiên điều lạ có thật; GPT soi tông')
    if e008_on(ep) or is_v2:
        er, wn = lint_e008(spec, base, ep)
        E += er
        Wn += wn
    if is_v2:
        er2, wn2 = lint_v2(spec, base, ep)
        E += er2
        Wn += wn2
    if ep is not None and rz.ep_num(ep) >= int((rz.CFG.get('thumb_layers') or {}).get('from', 6)):
        E += [f'plan: {x}' for x in plan_problems(ep)]
    return E, Wn


def devices_sheet(img: Image.Image, rivals: list[Path], out: Path) -> Path:
    """R11: tờ kiểm đa thiết bị: hàng 1 ảnh 168 px giữa thumbnail đối thủ Đức (nền tối YouTube), hàng 2 bản 360 px trên nền
    tối và nền sáng, hàng 3 bản 1280 px. Người làm và GPT xem tờ này trước khi chấm vidIQ."""
    sw, sh, mw, mh = 168, 94, 360, 203
    sheet = Image.new('RGB', (1300, 20 + (sh + 20) + (mh + 40) + H + 20), (15, 15, 15))
    row = [Image.open(p).convert('RGB') for p in rivals[:5]]
    row.insert(min(2, len(row)), img)
    for i, t in enumerate(row):
        sheet.paste(ImageOps.fit(t, (sw, sh), Image.LANCZOS), (10 + i * (sw + 12), 20))
    y = 20 + sh + 20
    sheet.paste(Image.new('RGB', (mw + 40, mh + 40), (15, 15, 15)), (10, y))
    sheet.paste(img.resize((mw, mh), Image.LANCZOS), (30, y + 20))
    sheet.paste(Image.new('RGB', (mw + 40, mh + 40), (255, 255, 255)), (30 + mw + 40, y))
    sheet.paste(img.resize((mw, mh), Image.LANCZOS), (50 + mw + 40, y + 20))
    sheet.paste(img, (10, y + mh + 40))
    p = out.with_name(out.stem + '-devices.jpg')
    sheet.save(p, quality=88)
    return p


# ---------- ghép ----------
def scrim_mask(sc: dict, text_zone: str = 'bl') -> Image.Image:
    """Lớp tối bảo vệ chữ đi theo text_zone (bl | tl | bc; mặc định left/bl tương thích ngược)."""
    solid, fade, alpha = float(sc.get('solid', 0.30)), float(sc.get('fade', 0.32)), int(sc.get('alpha', 235))
    mode = str(sc.get('mode') or ('left' if text_zone == 'bl' else text_zone)).strip().lower()
    if mode == 'tl':
        yy, xx = np.mgrid[0:H, 0:W]
        fx = 1.0 - smooth((xx / W - solid) / max(0.05, fade))
        fy = 1.0 - smooth((yy / H - 0.36) / 0.36)
        m = np.clip(fx * (0.45 + 0.55 * fy), 0.0, 1.0) * alpha
        return Image.fromarray(m.astype(np.uint8), 'L')
    if mode == 'bc':
        yy = np.arange(H, dtype=np.float64) / H
        fy = smooth((yy - (1.0 - solid - fade)) / max(0.05, fade)) * alpha
        return Image.fromarray(np.tile(fy[:, None].astype(np.uint8), (1, W)), 'L')
    if mode == 'bl':
        yy, xx = np.mgrid[0:H, 0:W]
        fx = 1.0 - smooth((xx / W - solid) / max(0.05, fade))
        fy = smooth((yy / H - 0.25) / 0.45)
        m = np.clip(fx * (0.45 + 0.55 * fy), 0.0, 1.0) * alpha
        return Image.fromarray(m.astype(np.uint8), 'L')
    x = np.arange(W, dtype=np.float64)
    col = alpha * (1 - smooth((x - W * solid) / max(1.0, W * fade)))
    return Image.fromarray(np.tile(col.astype(np.uint8), (H, 1)), 'L')


def load_plate(l: dict, base: Path) -> Image.Image:
    """Nạp ảnh thật toàn khung (vai `plate`, hỗ trợ crop [x0,y0,x1,y1] theo phân số hoặc px, chỉ dùng LANCZOS)."""
    im = Image.open(spec_path(base, l['file'])).convert('RGB')
    cb = l.get('crop')
    if cb and len(cb) == 4:
        x0, y0, x1, y1 = [float(v) for v in cb]
        if max(abs(x0), abs(y0), abs(x1), abs(y1)) <= 1.01:
            box = (int(round(x0 * im.width)), int(round(y0 * im.height)), int(round(x1 * im.width)), int(round(y1 * im.height)))
        else:
            box = (int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1)))
        im = im.crop((max(0, box[0]), max(0, box[1]), min(im.width, box[2]), min(im.height, box[3])))
    return grade(cover(im, (W, H), l.get('focus', [0.5, 0.5])), l.get('grade'))


def blend_t3_plates(left_im: Image.Image, right_im: Image.Image, split_x: float = 0.50, band: float = 0.20) -> Image.Image:
    """v2.1 T3 Đối chiếu: ghép mượt 2 ảnh thật qua dải chuyển 15-25% chiều ngang (không tạo vạch cắt cứng 1 px)."""
    x = np.arange(W, dtype=np.float64) / W
    t = smooth((x - (split_x - band / 2.0)) / max(0.05, band))
    a = np.asarray(left_im.convert('RGB'), dtype=np.float64)
    b = np.asarray(right_im.convert('RGB'), dtype=np.float64)
    out = a * (1.0 - t[None, :, None]) + b * t[None, :, None]
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGB')


def apply_spot(canvas: Image.Image, l: dict) -> Image.Image:
    """v2.1 phụ kiện `spot`: giảm sáng có hướng (light falloff) quanh điểm chú ý [cx, cy]."""
    cx, cy = l.get('center', [0.68, 0.45])
    r = float(l.get('radius', 0.34))
    strength = float(l.get('strength', 0.55))
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx / W - cx) / max(0.05, r)) ** 2 + ((yy / H - cy) / max(0.05, r * (W / H))) ** 2)
    dark = smooth(np.clip(d - 0.55, 0.0, 1.5) / 1.1) * strength
    arr = np.asarray(canvas.convert('RGB'), dtype=np.float64) * (1.0 - dark[..., None])
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8), 'RGB')


def apply_isolate(canvas: Image.Image, l: dict) -> Image.Image:
    """v2.1 phụ kiện `isolate`: cô lập màu — giảm bão hòa vùng xung quanh, giữ nguyên màu thật tại điểm lạ [cx, cy]."""
    cx, cy = l.get('center', [0.68, 0.45])
    r = float(l.get('radius', 0.24))
    desat = float(l.get('desaturate', 0.80))
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - cx * W) / max(1.0, r * W)) ** 2 + ((yy - cy * H) / max(1.0, r * W)) ** 2)
    keep = 1.0 - smooth(np.clip(d - 0.5, 0.0, 1.0))
    arr = np.asarray(canvas.convert('RGB'), dtype=np.float64)
    gray = (arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114)[..., None]
    w_gray = (1.0 - keep)[..., None] * desat
    out = arr * (1.0 - w_gray) + gray * w_gray
    return Image.fromarray(out.clip(0, 255).astype(np.uint8), 'RGB')


def draw_focus_bracket(canvas: Image.Image, l: dict, brand: dict) -> Image.Image:
    """v2.1 phụ kiện `focus-bracket` (T2 Bằng chứng): khung 4 góc kỹ thuật kiểu NASA + nhãn đo xa tùy chọn (0 mũi tên)."""
    cx_f, cy_f = l.get('center', [0.72, 0.34])
    cx = int(round(cx_f * W)) if cx_f <= 1.01 else int(round(cx_f))
    cy = int(round(cy_f * H)) if cy_f <= 1.01 else int(round(cy_f))
    sz = l.get('size', [160, 160])
    bw = int(round(sz[0] * W)) if float(sz[0]) <= 1.01 else int(round(float(sz[0])))
    bh = int(round(sz[1] * H)) if float(sz[1]) <= 1.01 else int(round(float(sz[1])))
    arm = int(l.get('arm', max(18, min(36, min(bw, bh) // 5))))
    thick = int(l.get('thickness', 5))
    col_raw = l.get('color') or brand.get('accessory_color') or brand.get('accent_color') or '#FFD400'
    col = hexrgb(col_raw)
    x0, y0 = max(12, cx - bw // 2), max(12, cy - bh // 2)
    x1, y1 = min(W - 12, cx + bw // 2), min(H - 12, cy + bh // 2)

    def _corners(draw, rgba_c, w_px, dx=0, dy=0):
        draw.line([(x0 + dx, y0 + arm + dy), (x0 + dx, y0 + dy), (x0 + arm + dx, y0 + dy)], fill=rgba_c, width=w_px, joint='miter')
        draw.line([(x1 - arm + dx, y0 + dy), (x1 + dx, y0 + dy), (x1 + dx, y0 + arm + dy)], fill=rgba_c, width=w_px, joint='miter')
        draw.line([(x0 + dx, y1 - arm + dy), (x0 + dx, y1 + dy), (x0 + arm + dx, y1 + dy)], fill=rgba_c, width=w_px, joint='miter')
        draw.line([(x1 - arm + dx, y1 + dy), (x1 + dx, y1 + dy), (x1 + dx, y1 - arm + dy)], fill=rgba_c, width=w_px, joint='miter')

    out = canvas.convert('RGBA')
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    _corners(ImageDraw.Draw(sh), (0, 0, 0, 230), thick + 4, 0, 2)
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4.0)))
    fg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    df = ImageDraw.Draw(fg)
    _corners(df, (*col, 255), thick)
    tick = 8
    df.line([(cx, max(4, y0 - 6)), (cx, max(2, y0 - 6 - tick))], fill=(255, 255, 255, 220), width=2)
    df.line([(cx, min(H - 4, y1 + 6)), (cx, min(H - 2, y1 + 6 + tick))], fill=(255, 255, 255, 220), width=2)
    df.line([(max(4, x0 - 6), cy), (max(2, x0 - 6 - tick), cy)], fill=(255, 255, 255, 220), width=2)
    df.line([(min(W - 4, x1 + 6), cy), (min(W - 2, x1 + 6 + tick), cy)], fill=(255, 255, 255, 220), width=2)
    tag = str(l.get('tag') or l.get('left_tag') or '').strip()
    if tag:
        f_tag = font('eb', 26)
        tbb = df.textbbox((0, 0), tag, font=f_tag)
        tw, th = tbb[2] - tbb[0], tbb[3] - tbb[1]
        px, py = 12, 6
        bx1 = max(tw + px * 2 + 12, x0 - 16)
        bx0 = bx1 - tw - px * 2
        by0 = max(12, y0 + 2)
        by1 = by0 + th + py * 2
        df.rounded_rectangle([bx0, by0, bx1, by1], radius=4, fill=(6, 11, 20, 215), outline=(*col, 235), width=2)
        df.text((bx0 + px - tbb[0], by0 + py - tbb[1]), tag, font=f_tag, fill=(255, 255, 255, 255))
        mid_y = (by0 + by1) // 2
        if bx1 + 2 < x0 - 2:
            df.line([(bx1 + 2, mid_y), (x0 - 3, mid_y)], fill=(*col, 210), width=2)
    out.alpha_composite(fg)
    return out.convert('RGB')


def glow_layer(g: dict) -> tuple[Image.Image, Image.Image]:
    cx, cy = g.get('center', [0.5, 0.5])
    r = float(g.get('radius', 0.4)) * W
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((xx - cx * W) ** 2 + (yy - cy * H) ** 2) / max(1.0, r)
    a = (1 - smooth(d)) * float(g.get('opacity', 0.5))
    col = Image.new('RGB', (W, H), hexrgb(g.get('color', '#ff6a3d')))
    return col, Image.fromarray((a * 255).astype(np.uint8), 'L')


def screen(base: Image.Image, top: Image.Image, mask: Image.Image) -> Image.Image:
    b = np.asarray(base, dtype=np.float64) / 255
    t = np.asarray(top, dtype=np.float64) / 255
    m = np.asarray(mask, dtype=np.float64)[..., None] / 255
    out = 1 - (1 - b) * (1 - t * m)
    return Image.fromarray((out * 255).clip(0, 255).astype(np.uint8), 'RGB')


def apply_atmo(canvas: Image.Image, l: dict, base: Path, seed=7) -> Image.Image:
    if 'glow' in l:
        col, m = glow_layer(l['glow'])
        canvas = screen(canvas, col, m) if l.get('blend', 'screen') == 'screen' else Image.composite(col, canvas, m)
    if 'tint' in l:
        t = l['tint']
        canvas = Image.blend(canvas, Image.new('RGB', (W, H), hexrgb(t.get('color', '#05080f'))), float(t.get('opacity', 0.1)))
    if l.get('grain'):
        rng = np.random.default_rng(seed)
        n = rng.normal(0, float(l['grain']) * 255, (H, W, 1))
        canvas = Image.fromarray((np.asarray(canvas, dtype=np.float64) + n).clip(0, 255).astype(np.uint8), 'RGB')
    if l.get('file'):
        im = cover(Image.open(spec_path(base, l['file'])).convert('RGB'), (W, H), l.get('focus', [0.5, 0.5]))
        m = Image.new('L', (W, H), int(255 * float(l.get('opacity', 0.5))))
        canvas = screen(canvas, im, m) if l.get('blend', 'screen') == 'screen' else Image.composite(im, canvas, m)
    return canvas


def place_subject(canvas: Image.Image, l: dict, base: Path) -> Image.Image:
    im = grade(Image.open(spec_path(base, l['file'])).convert('RGBA'), l.get('grade'))
    if 'height' in l:
        h = int(H * float(l['height']))
        w = int(im.width * h / im.height)
    else:
        w = int(W * float(l.get('width', 0.45)))
        h = int(im.height * w / im.width)
    im = im.resize((max(1, w), max(1, h)), Image.LANCZOS)
    cx, cy = l.get('center', [0.72, 0.5])
    x, y = int(cx * W - w / 2), int(cy * H - h / 2)
    out = canvas.convert('RGBA')
    if l.get('shadow'):  # bóng mềm để chủ thể tách khỏi nền
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        sh.putalpha(im.getchannel('A').point(lambda v: int(v * float(l['shadow']))))
        sl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        sl.paste(sh, (x + 10, y + 14), sh)
        out.alpha_composite(sl.filter(ImageFilter.GaussianBlur(18)))
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    layer.paste(im, (x, y), im)
    out.alpha_composite(layer)
    return out.convert('RGB')


def place_ghost(canvas: Image.Image, l: dict, base: Path) -> Image.Image:
    x0, y0, x1, y1 = l.get('box', [0.0, 0.0, 0.55, 1.0])
    bw, bh = int((x1 - x0) * W), int((y1 - y0) * H)
    im = cover(Image.open(spec_path(base, l['file'])).convert('RGB'), (bw, bh), l.get('focus', [0.5, 0.5]))
    if l.get('mirror'):
        im = ImageOps.mirror(im)
    if l.get('gray'):
        im = ImageOps.grayscale(im).convert('RGB')
    im = grade(im, l.get('grade'))
    im = im.filter(ImageFilter.GaussianBlur(float(l.get('blur', 20))))
    # mặt nạ mềm 4 phía: hình mờ không có khung (không mép cứng)
    xs = np.linspace(0, 1, bw)
    ys = np.linspace(0, 1, bh)
    fx = smooth(np.minimum(xs, 1 - xs) / 0.25)
    fy = smooth(np.minimum(ys, 1 - ys) / 0.20)
    m = (np.outer(fy, fx) * float(l.get('opacity', 0.18)) * 255).astype(np.uint8)
    out = canvas.copy()
    out.paste(im, (int(x0 * W), int(y0 * H)), Image.fromarray(m, 'L'))
    return out


def draw_text(img: Image.Image, spec: dict, e008=False, brand: dict | None = None, text_zone: str = 'bl') -> tuple[Image.Image, list]:
    o = img.convert('RGBA')
    outline = bool(spec.get('stroke', e008)) or e008   # chuẩn E008/v2.1: viền đen + bóng đổ chắc, đọc được ở 168 px
    b = brand or {}
    pal = dict(COLORS_E008 if e008 else {})
    if b:
        pal['white'] = hexrgb(b.get('line1_color', '#FFFFFF'))
        pal['accent'] = hexrgb(b.get('accent_color', '#FFD400'))
        pal['ice'] = hexrgb(b.get('ice_color', '#8FD3FF'))
    fill = lambda c: pal.get(str(c).lower()) or pal.get(c) or hexrgb(c)  # noqa: E731
    fkey = 'ebi' if spec.get('quote') else 'eb'
    lang_code = str(spec.get('lang') or rz.lang() or 'de').strip().lower()
    is_v2_spec = bool(b)
    stat_line, hook_lines = _split_t4_lines(spec) if is_v2_spec else (None, list(spec['lines']))
    render_items = []
    if stat_line:
        render_items.append((stat_line, True, 'white'))
    for idx, l in enumerate(hook_lines):
        render_items.append((l, False, 'accent' if (is_v2_spec and idx == 1) else 'white'))

    stroke_ratio = float(spec.get('stroke_ratio') or b.get('stroke_ratio') or E.get('stroke', 0.06))
    d = ImageDraw.Draw(o, 'RGBA')
    measured = []
    for l, is_stat, def_col in render_items:
        size = int(l['size'])
        f = font(fkey, size, lang_code=lang_code)
        sw = int(l['stroke']) if l.get('stroke') else (max(3, round(size * stroke_ratio)) if outline else 0)
        segs = segments(l, def_col)
        full = ''.join(s['text'] for s in segs)
        bb0 = d.textbbox((0, 0), full, font=f, stroke_width=sw)
        adv_h = d.textbbox((0, 0), full, font=f)[3]
        gap = int(l.get('gap_after', 22 if is_stat else spec.get('line_gap', 0)))
        measured.append((l, is_stat, f, sw, segs, full, bb0, adv_h, gap))

    total_h = sum(m[7] for m in measured) + sum(m[8] for m in measured[:-1])
    if 'text_y' in spec:
        y = int(spec['text_y'])
    elif text_zone == 'tl':
        y = 44
    elif text_zone in ('bl', 'bc') and is_v2_spec:
        y = max(36, H - 46 - total_h)
    else:
        y = max(90, (H - sum(int(m[0]['size']) for m in measured)) // 2 - 20)

    cw, _ch = K.get('corner') or [220, 90]
    placed, boxes = [], []
    for l, is_stat, f, sw, segs, full, bb0, adv_h, gap in measured:
        lw = bb0[2] - bb0[0]
        if 'x' in l:
            x = int(l['x'])
        elif 'text_x' in spec:
            x = int(spec['text_x'])
        elif text_zone == 'bc':
            x = max(40, min(W - cw - lw - 12, (W - lw) // 2))
        else:
            x = 52
        bb = d.textbbox((x, y), full, font=f, stroke_width=sw)
        placed.append((x, y, f, sw, segs, l.get('glow')))
        color = next((s['color'] for s in segs if str(s['color']).lower() != 'white'), segs[0]['color'])
        boxes.append({'text': full, 'color': color, 'rgbs': [fill(s['color']) for s in segs],
                      'box': [int(v) for v in bb], 'is_stat': is_stat})
        y += adv_h + gap
    if outline:  # bóng đổ mềm dưới cả khối chữ
        sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(sh)
        for x, ly, f, sw, segs, _gl in placed:
            ds.text((x + 4, ly + 6), ''.join(s['text'] for s in segs), font=f, fill=(0, 0, 0, 200), stroke_width=sw,
                    stroke_fill=(0, 0, 0, 200))
        o.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
        for x, ly, f, sw, segs, gl in placed:
            if gl:
                gc = hexrgb(gl)
                gl_im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(gl_im).text((x, ly), ''.join(s['text'] for s in segs), font=f, fill=(*gc, 105))
                o.alpha_composite(gl_im.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(o, 'RGBA')
    stroke_col = hexrgb(b.get('stroke_color', '#000000')) if b else (0, 0, 0)
    for x, ly, f, sw, segs, _gl in placed:
        done = ''
        for s in segs:
            d.text((x + d.textlength(done, font=f), ly), s['text'], font=f, fill=fill(s['color']), stroke_width=sw,
                   stroke_fill=stroke_col)
            done += s['text']
    return o.convert('RGB'), boxes


def checks(pre: Image.Image, stage: Image.Image, boxes: list, spec: dict, is_v2: bool = False) -> tuple[dict, list]:
    """Kiểm tương phản vùng chữ (đi theo hộp chữ ở bl/tl/bc), độ êm/tối nền dưới chữ, bước nhảy gradient (nới dải chuyển cho T3), góc dưới phải."""
    arr = np.asarray(pre)
    Y = luma(arr)
    E, rows = [], []
    for b in boxes:
        x0, y0, x1, y1 = b['box']
        x0, y0, x1, y1 = max(0, x0 - 6), max(0, y0 - 6), min(W, x1 + 6), min(H, y1 + 6)
        reg = arr[y0:y1, x0:x1].reshape(-1, 3)
        Lb = rel_lum(reg)
        lb95 = float(np.percentile(Lb, 95))
        cr = min((max(lt, lb95) + 0.05) / (min(lt, lb95) + 0.05)   # nhiều màu một dòng: lấy màu tương phản kém nhất
                 for lt in (float(rel_lum(np.array(c))) for c in b.get('rgbs') or [hexrgb(b['color'])]))
        yreg = Y[y0:y1, x0:x1]
        row = {'text': b['text'], 'contrast_p95': round(cr, 2), 'bg_std': round(float(yreg.std()), 3), 'bg_mean': round(float(yreg.mean()), 3)}
        rows.append(row)
        if cr < float(K.get('contrast_min', 4.5)):
            E.append(f'"{b["text"]}": tương phản {cr:.2f} < {K.get("contrast_min", 4.5)} (nền dưới chữ quá sáng)')
        if row['bg_std'] > float(K.get('text_bg_std_max', 0.10)):
            E.append(f'"{b["text"]}": nền dưới chữ rối (độ lệch sáng {row["bg_std"]} > {K.get("text_bg_std_max", 0.10)}): hình mờ/chủ thể tranh với chữ')
        if row['bg_mean'] > float(K.get('left_luma_max', 0.22)):
            E.append(f'"{b["text"]}": nền dưới chữ chưa đủ tối ({row["bg_mean"]} > {K.get("left_luma_max", 0.22)})')
    col = luma(np.asarray(stage)).mean(axis=0)
    jump = float(np.abs(col[8:] - col[:-8]).max())
    jump_1px = float(np.abs(col[1:] - col[:-1]).max())
    layout = spec_layout(spec) if is_v2 else ''
    v2 = rz.CFG.get('thumb_v2') or {}
    if layout == 'T3':
        smax_t3 = float(v2.get('seam_max_t3', 0.14))
        hard1 = float(v2.get('hard_seam_1px_max', 0.12))
        if jump_1px > hard1:
            E.append(f'v2.1 T3: vạch cắt cứng 1 px (chênh cột kề {jump_1px:.3f} > {hard1}); phải chuyển mượt trong dải 15-25%')
        elif jump > smax_t3:
            E.append(f'v2.1 T3: dải chuyển có bước nhảy độ sáng {jump:.3f} > {smax_t3} (chưa đủ mượt)')
    elif jump > float(K.get('seam_max', 0.05)):
        E.append(f'gradient có bước nhảy độ sáng {jump:.3f} > {K.get("seam_max", 0.05)} (thấy ranh, chia 2 nửa)')
    cw, ch = K.get('corner') or [220, 90]
    hit = [b['text'] for b in boxes if b['box'][2] > W - cw and b['box'][3] > H - ch]
    if hit:
        E.append(f'chữ lấn góc dưới phải {cw}×{ch} (nhãn thời lượng): {", ".join(hit)}')
    return {'text': rows, 'seam_jump': round(jump, 3), 'seam_jump_1px': round(jump_1px, 3)}, E


def render(spec_file: Path, lint_only=False) -> dict:
    spec = json.loads(spec_file.read_text(encoding='utf-8'))
    base = spec_file.parent
    ep = ep_of(spec)
    E, Wn = lint(spec, base, ep)
    is_v2 = v2_on(ep, spec)
    layout = spec_layout(spec) if is_v2 else ''
    brand = _brand_for(spec) if is_v2 else None
    text_zone = str(spec.get('text_zone') or (brand or {}).get('text_zone_default') or 'bl').strip().lower()
    rep = {'spec': spec_file.name, 'episode': spec.get('episode'), 'ts': rz.now(), 'errors': E, 'warnings': Wn}
    if is_v2:
        rep['layout'] = layout
        rep['text_zone'] = text_zone
        rep['brand'] = {k: brand[k] for k in ('channel_id', 'accent_color', 'accent_name', 'ice_color', 'accessory_color', 'text_zone_default') if k in brand}
    if lint_only or any(e.startswith(('cần đúng 1 layer nền', 'cần ít nhất 1 layer chủ thể')) or 'không có file' in e or 'thiếu file' in e for e in E):
        rep['ok'] = False if E else None
        return rep
    L = {r: [l for l in spec['layers'] if l.get('role') == r] for r in ROLES}
    if L['plate']:
        if layout == 'T3' and len(L['plate']) >= 2:
            left_p = load_plate(L['plate'][0], base)
            right_p = load_plate(L['plate'][1], base)
            canvas = blend_t3_plates(left_p, right_p, float(spec.get('split_x', 0.50)), float(spec.get('transition_band', 0.20)))
        else:
            canvas = load_plate(L['plate'][0], base)
    else:
        bgl = L['bg'][0]
        canvas = grade(cover(Image.open(spec_path(base, bgl['file'])).convert('RGB'), (W, H), bgl.get('focus', [0.5, 0.5])), bgl.get('grade'))
    bg_metrics, E_bg = check_bg_texture_v2(canvas) if is_v2 else ({}, [])
    for l in L['atmo']:
        if l.get('under'):
            canvas = apply_atmo(canvas, l, base)
    canvas = Image.composite(Image.new('RGB', (W, H), BG), canvas, scrim_mask(spec.get('scrim') or {}, text_zone if is_v2 else 'bl'))
    for l in L['ghost']:
        canvas = place_ghost(canvas, l, base)
    stage = canvas.copy()  # nền + gradient + hình mờ: đo bước nhảy (chia 2 nửa)
    for l in L['subject']:
        canvas = place_subject(canvas, l, base)
    for l in L['atmo']:
        if not l.get('under'):
            ak = _acc_kind(l)
            if ak == 'spot':
                canvas = apply_spot(canvas, l)
            elif ak == 'isolate':
                canvas = apply_isolate(canvas, l)
            else:
                canvas = apply_atmo(canvas, l, base)
    for l in L['accessory']:
        ak = _acc_kind(l)
        if ak == 'spot':
            canvas = apply_spot(canvas, l)
        elif ak == 'isolate':
            canvas = apply_isolate(canvas, l)
        elif ak == 'focus-bracket':
            canvas = draw_focus_bracket(canvas, l, brand or _brand_for(spec))
    for l in L['graphic']:  # đồ họa chuyển đổi + mũi tên khóa thumb-kit (PNG nền trong), trên cùng, dưới chữ
        if l.get('origin') == 'kit':
            ok_k, _, kfp = verify_kit_arrow(str(l.get('kit_id') or l.get('arrow_kit') or ''))
            if ok_k and kfp:
                ar = Image.open(kfp).convert('RGBA')
                if l.get('rotate'):
                    ar = ar.rotate(float(l['rotate']), expand=True, resample=Image.BICUBIC)
                w = int(W * float(l.get('width', 0.32)))
                h = max(1, int(ar.height * w / ar.width))
                ar = ar.resize((max(1, w), h), Image.LANCZOS)
                cx, cy = l.get('center', [0.40, 0.22])
                layer_k = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                layer_k.paste(ar, (int(cx * W - w / 2), int(cy * H - h / 2)), ar)
                canvas = Image.alpha_composite(canvas.convert('RGBA'), layer_k).convert('RGB')
            continue
        ak = _acc_kind(l)
        if ak == 'focus-bracket':
            canvas = draw_focus_bracket(canvas, l, brand or _brand_for(spec))
            continue
        g = cover(Image.open(spec_path(base, l['file'])).convert('RGBA'), (W, H), l.get('focus', [0.5, 0.5]))
        canvas = Image.alpha_composite(canvas.convert('RGBA'), g).convert('RGB')
    pre = canvas
    img, boxes = draw_text(pre, spec, e008_on(ep) or is_v2, brand=brand, text_zone=text_zone if is_v2 else 'bl')
    m, E2 = checks(pre, stage, boxes, spec, is_v2=is_v2)
    m.update(bg_metrics)
    E2 = E_bg + E2
    if is_v2:
        if layout == 'T4':
            for l in L['subject']:
                Wn += subject_geometry(l, base)
        hook_boxes = [b for b in boxes if not b.get('is_stat')]
        if text_zone == 'bl':
            if any(b['box'][0] > W * 0.12 or b['box'][1] < H * 0.35 for b in hook_boxes):
                E2.append('v2.1: text_zone "bl" yêu cầu hook ở góc DƯỚI-TRÁI (mép trái ≤ 12% chiều ngang, bắt đầu dưới 35% chiều cao)')
        elif text_zone == 'tl':
            if any(b['box'][0] > W * 0.12 or b['box'][3] > H * 0.65 for b in hook_boxes):
                E2.append('v2.1: text_zone "tl" yêu cầu hook ở góc TRÊN-TRÁI (mép trái ≤ 12% chiều ngang, kết thúc trên 65% chiều cao)')
        elif text_zone == 'bc':
            if any(b['box'][1] < H * 0.40 for b in hook_boxes):
                E2.append('v2.1: text_zone "bc" yêu cầu hook ở dải DƯỚI-GIỮA (bắt đầu dưới 40% chiều cao)')
    elif e008_on(ep):
        for l in L['subject']:
            Wn += subject_geometry(l, base)
        if any(b['box'][0] > W * 0.10 or b['box'][1] < H * 0.45 for b in boxes):
            E2.append('E008: hook phải ở góc DƯỚI-TRÁI (mép trái ≤ 10% chiều ngang, bắt đầu dưới 45% chiều cao)')
    out = spec_path(base, spec['out'])
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, quality=int(spec.get('quality', 92)))
    if out.stat().st_size >= 2 * 1024 * 1024:
        E2.append(f'file {out.stat().st_size // 1024} KB ≥ 2 MB')
    sheet = Image.new('RGB', (640 + 2 * 168 + 60, 380), (30, 30, 30))
    sheet.paste(img.resize((640, 360)), (10, 10))
    small = img.resize((168, 94), Image.LANCZOS)
    sheet.paste(small, (670, 10))
    sheet.paste(ImageOps.grayscale(small).convert('RGB'), (670 + 188, 10))
    sheet.save(out.with_name(out.stem + '-check.jpg'), quality=90)
    if v58_on(ep):  # R11: kiểm đa thiết bị
        rv = rival_files(ep)
        rep['devices'] = devices_sheet(img, rv, out).name
        if len(rv) < int(P58.get('devices_rivals', 5)):
            E2.append(f'R11: tờ đa thiết bị chỉ có {len(rv)} thumbnail đối thủ Đức, cần {P58.get("devices_rivals", 5)} (thumb-plan.yaml doi_thu)')
    rep['errors'] = E + E2
    stat_line_out, hook_lines_out = _split_t4_lines(spec) if is_v2 else (None, list(spec['lines']))
    rep.update(out=out.name, sha=sha(out), metrics=m, ok=not (E + E2),
               layers=[{k: v for k, v in l.items() if k in ('id', 'role', 'origin', 'file', 'source', 'license', 'model', 'tool', 'prompt',
                                                             'refs', 'depicts', 'facts', 'people', 'review_ok', 'real_search', 'runner', 'labels',
                                                             'arrow_kit', 'kit_id', 'arrow_reason', 'kind', 'upscale', 'crop', 'portrait_approved')}
                       | ({'sha': sha(spec_path(base, l['file']))} if l.get('file') else {}) for l in spec['layers']],
               scene_note=spec.get('scene_note'), lines=[line_text(l) for l in hook_lines_out])
    if stat_line_out:
        rep['stat'] = line_text(stat_line_out)
    if spec.get('same_layout_reason'):
        rep['same_layout_reason'] = spec['same_layout_reason']
    out.with_name(out.stem + '-layers.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding='utf-8')
    return rep


def report_for(ep: Path, img: Path) -> dict | None:
    """Báo cáo -layers.json khớp mã băm ảnh (ảnh chép sang goi-dang/thumb/ và đổi tên vẫn khớp)."""
    h = sha(img)
    for p in sorted((ep / 'goi-dang').rglob('*-layers.json')):
        try:
            r = json.loads(p.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if r.get('sha') == h:
            return r
    return None


def offer_problems(ep: Path, imgs: list) -> list[str]:
    """Điều kiện thumb-offer của luật ghép layer (v5.7 mục 3.6 + v2.1 xoay khuôn): phiếu plan đạt; mỗi phương án có báo cáo ĐẠT;
    v2.1: kiểm PA1 != PA2 về khuôn (trừ same_layout_reason) và PA1 không lặp tập liền trước cùng kênh."""
    out = [f'plan: {x}' for x in plan_problems(ep)]
    reps = []
    for i, p in enumerate(imgs, 1):
        r = report_for(ep, p)
        reps.append(r)
        if not r:
            out.append(f'P{i} {p.name}: không có báo cáo ghép layer khớp mã băm (dựng bằng thumb_layers.py render)')
        elif not r.get('ok'):
            out.append(f'P{i} {p.name}: báo cáo ghép layer còn lỗi: ' + '; '.join(r.get('errors') or []))
    if v2_on(ep) and len(reps) >= 2 and reps[0] and reps[1]:
        l1 = str(reps[0].get('layout') or '').strip().upper()
        l2 = str(reps[1].get('layout') or '').strip().upper()
        plan_p = ep / 'goi-dang' / 'thumb-plan.yaml'
        plan_d = (rz.load_yaml(plan_p) or {}) if plan_p.exists() else {}
        reason = str(reps[0].get('same_layout_reason') or reps[1].get('same_layout_reason') or plan_d.get('same_layout_reason') or '')
        v2 = rz.CFG.get('thumb_v2') or {}
        out += check_layout_rotation(
            l1, l2,
            same_layout_reason=reason,
            recent_pa1=recent_channel_pa1_layouts(ep),
            window=int(v2.get('rotation_window', 5)),
            max_in_window=int(v2.get('rotation_max_in_window', 2)),
        )
    return out


# ---------- tạo layer AI qua 9router ----------
STYLE = {
    'bg': ('Background plate for a documentary YouTube thumbnail, 16:9 composition, photographic but calm, rich deep shadows, '
           'no text, no letters, no logos, no watermark, no borders. Keep the left 40% of the frame dark and simple (text goes there). '
           'Never show a recognizable human face.'),
    'atmo': ('Atmospheric light layer for compositing: light, glow, haze or aurora only on a pure black background, no objects, '
             'no text, no logos, no faces.'),
    'subject': ('A single isolated subject on a fully transparent background, exactly matching the attached reference images in '
                'shape, proportions, markings and version; invent nothing. No text, no logos except those visible in the references, '
                'no recognizable human face.'),
    'ghost': ('Soft, simple, low-detail image for a heavily blurred backdrop, no text, no logos, no recognizable human face.'),
}


def gen(spec_file: Path, lid: str, runner: str, no_log=False) -> dict:
    import gen_images  # noqa: PLC0415  khóa 9router, địa chỉ, kiểm người gọi dùng chung
    import roles  # noqa: PLC0415
    spec = json.loads(spec_file.read_text(encoding='utf-8'))
    base = spec_file.parent
    ep = ep_of(spec)
    l = next((x for x in spec['layers'] if x.get('id') == lid), None)
    if not l:
        raise SystemExit(f'không có layer {lid}')
    if l.get('origin') not in ('ai', 'ai_bg') or not l.get('prompt'):
        raise SystemExit(f'{lid}: chỉ tạo layer origin ai / ai_bg có prompt (ảnh thật cắt nền dùng lệnh cutout)')
    if l.get('people', 'none') not in set(K.get('people_ai_ok') or []):
        raise SystemExit(f'{lid}: layer AI không được có mặt người (điều kiện 2)')
    if l.get('role') == 'subject' and not l.get('refs'):
        raise SystemExit(f'{lid}: chủ thể AI phải có ảnh/bản vẽ tham chiếu (điều kiện 1)')
    model = roles.image_model(ep) if ep else rz.CFG['models']['image']
    if ep is None or roles.applies(ep):
        why = gen_images.runner_problem(runner, step='thumbnail')
        if why:
            raise SystemExit(why)
    refs = [spec_path(base, r) for r in l.get('refs') or []]
    miss = [str(r) for r in refs if not r.exists()]
    if miss:
        raise SystemExit(f'thiếu ảnh tham chiếu {miss}')
    prompt = STYLE.get(l['role'], '') + '\n\nScene: ' + l['prompt'].strip()
    if ep and l.get('facts'):
        fl = gen_images.facts_lines(ep, l['facts'])
        if fl:
            prompt += '\n\nVerified facts to respect:\n' + fl
    if refs:
        prompt += f'\n\nUse the {len(refs)} attached reference image(s) as ground truth.'
    transparent = l['role'] == 'subject'
    body = {'model': model, 'prompt': prompt, 'size': l.get('size', '1536x1024'),
            **({'background': 'transparent', 'output_format': 'png'} if transparent else {'background': 'opaque'})}
    if refs:
        body['images'] = [base64.b64encode(p.read_bytes()).decode() for p in refs]
    req = urllib.request.Request(gen_images.BASE + '/images/generations', data=json.dumps(body).encode(),
                                 headers={'content-type': 'application/json', 'authorization': 'Bearer ' + gen_images.key()}, method='POST')
    t0 = time.monotonic()
    target = spec_path(base, l['file'])
    target.parent.mkdir(parents=True, exist_ok=True)
    rec = {'id': lid, 'spec': spec_file.name, 'model': model, 'runner': runner or None, 'prompt': prompt, 'refs': l.get('refs', []), 'ts': rz.now()}
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            payload = json.loads(r.read())
        target.write_bytes(base64.b64decode(payload['data'][0]['b64_json']))
        rec.update(outcome='success', sha=sha(target))
    except urllib.error.HTTPError as e:
        rec.update(outcome='error', http=e.code, error=e.read()[:400].decode('utf-8', 'replace'))
    except Exception as e:  # noqa: BLE001
        rec.update(outcome='error', error=str(e)[:400])
    rec['seconds'] = round(time.monotonic() - t0, 1)
    with (base / 'layers-manifest.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    if rec['outcome'] != 'success':
        raise SystemExit(f'9router lỗi (giữ lỗi upstream, không tự đổi tuyến): {rec.get("http", "")} {rec.get("error", "")}')
    l.update(model=model, tool=f'9router/{model}', runner=runner or None, gen_ts=rec['ts'])  # khai origin cho layer AI
    spec_file.write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding='utf-8')
    if ep and not no_log:
        rz.log(ep, f'thumb_layers.py gen: {spec_file.name}/{lid} → {target.name} (9router/{model}, người gọi {runner or "-"}); prompt trong '
                   f'{base.name}/layers-manifest.jsonl')
    return {k: v for k, v in rec.items() if k != 'prompt'}


# ---------- tách nền ảnh thật ----------
def cutout(src: Path, out: Path, mode: str, lo: float, hi: float, box=None, feather=1.2, ellipse=None) -> dict:
    im = Image.open(src).convert('RGB')
    if box:
        x0, y0, x1, y1 = box
        im = im.crop((int(im.width * x0), int(im.height * y0), int(im.width * x1), int(im.height * y1)))
    Y = luma(np.asarray(im)) * 255
    if mode == 'luma':  # vật tự phát sáng (quả cầu lửa, quầng sáng): alpha mềm theo độ sáng
        a = smooth((Y - lo) / max(1.0, hi - lo))
        m = Image.fromarray((a * 255).astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(feather * 2))
    elif mode == 'ellipse':
        m = Image.new('L', im.size, 0)
        ImageDraw.Draw(m).ellipse([2, 2, im.width - 3, im.height - 3], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(feather * 3))
    else:  # dark-bg: vật sáng trên nền tối đều (ảnh NASA chụp studio): ngưỡng → lấp lỗ (tô từ biên) → mềm mép
        b = Image.fromarray(((Y > (lo + hi) / 2) * 255).astype(np.uint8), 'L')
        b = b.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(5))  # đóng khe nhỏ giữa các ô pin
        pad = ImageOps.expand(b, 1, 0)
        ImageDraw.floodfill(pad, (0, 0), 128)
        arr = np.asarray(pad)[1:-1, 1:-1]
        keep = arr != 128
        if ellipse:  # vật tròn có nửa khuất tối (vệ tinh hình cầu): hợp với elip x0,y0,x1,y1 (phân số) để giữ phần tối trong thân
            e = Image.new('L', im.size, 0)
            ImageDraw.Draw(e).ellipse([ellipse[0] * im.width, ellipse[1] * im.height, ellipse[2] * im.width, ellipse[3] * im.height], fill=255)
            keep = keep | (np.asarray(e) > 0)
        solid = Image.fromarray((keep * 255).astype(np.uint8), 'L').filter(ImageFilter.MinFilter(3))
        m = solid.filter(ImageFilter.GaussianBlur(feather))
    rgba = im.copy()
    rgba.putalpha(m)
    bb = m.point(lambda v: 255 if v > 8 else 0).getbbox()
    if bb:
        pad = 6
        bb = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(im.width, bb[2] + pad), min(im.height, bb[3] + pad))
        rgba = rgba.crop(bb)
    out.parent.mkdir(parents=True, exist_ok=True)
    rgba.save(out)
    import check_cutout  # noqa: PLC0415
    return check_cutout.check_file(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('plan')
    p.add_argument('episode')
    p.add_argument('--file', default='', help='phiếu plan khác goi-dang/thumb-plan.yaml (làm thử)')
    p = sub.add_parser('gen')
    p.add_argument('spec')
    p.add_argument('--layer', required=True)
    p.add_argument('--runner', default='')
    p.add_argument('--no-log', action='store_true', help='không ghi log.md của tập (làm thử ngoài nhánh tập)')
    p = sub.add_parser('cutout')
    p.add_argument('src')
    p.add_argument('--out', required=True)
    p.add_argument('--mode', choices=['dark-bg', 'luma', 'ellipse'], default='dark-bg')
    p.add_argument('--lo', type=float, default=40)
    p.add_argument('--hi', type=float, default=90)
    p.add_argument('--box', default='')
    p.add_argument('--feather', type=float, default=1.2)
    p.add_argument('--ellipse', default='', help='dark-bg: hợp thêm elip x0,y0,x1,y1 (phân số) cho vật tròn có phần thân tối')
    p = sub.add_parser('render')
    p.add_argument('spec')
    p.add_argument('--lint-only', action='store_true')
    p = sub.add_parser('optin')
    p.add_argument('episode')
    p.add_argument('--reason', required=True, help='"CTR thấp ... (MrBeast duyệt <ngày>)"')
    a = ap.parse_args()
    if a.cmd == 'plan':
        pr = plan_problems(rz.episode_dir(a.episode), Path(a.file) if a.file else None)
        print('\n'.join(pr) or 'thumb-plan.yaml ĐẠT')
        sys.exit(1 if pr else 0)
    if a.cmd == 'gen':
        print(json.dumps(gen(Path(a.spec), a.layer, a.runner, a.no_log), ensure_ascii=False))
    elif a.cmd == 'cutout':
        box = [float(v) for v in a.box.split(',')] if a.box else None
        ell = [float(v) for v in a.ellipse.split(',')] if a.ellipse else None
        r = cutout(Path(a.src), Path(a.out), a.mode, a.lo, a.hi, box, a.feather, ell)
        print(json.dumps(r, ensure_ascii=False))
        sys.exit(0 if r['verdict'] == 'ĐẠT' else 1)
    elif a.cmd == 'render':
        r = render(Path(a.spec), a.lint_only)
        for w in r.get('warnings') or []:
            print('cảnh báo:', w)
        for e in r.get('errors') or []:
            print('LỖI:', e)
        if r.get('metrics'):
            print(json.dumps(r['metrics'], ensure_ascii=False))
        print(('ĐẠT ' if r.get('ok') else 'CHƯA ĐẠT ') + (r.get('out') or a.spec))
        sys.exit(0 if r.get('ok') or (a.lint_only and not r.get('errors')) else 1)
    elif a.cmd == 'optin':
        ep = rz.episode_dir(a.episode)
        tl_from = int((rz.CFG.get('thumb_layers') or {}).get('from', 6))
        if rz.ep_num(ep) >= tl_from:
            raise SystemExit(f'{ep.name} đã thuộc luật ghép layer (từ E{tl_from:03d}), không cần optin')
        rz.set_status(ep, thumb_layers_optin={'reason': a.reason, 'ts': rz.now()})
        rz.log(ep, f'thumbnail: áp luật ghép layer AI (v5.7 mục 3.6) cho tập CTR thấp làm lại: {a.reason}')
        print(f'{ep.name}: bật luật ghép layer (PA1 ≥ 80, PA2 ≥ 70 khi khác hướng rõ, tối đa 2 lượt QC, thumb-offer cần plan + báo cáo layer)')


if __name__ == '__main__':
    main()
