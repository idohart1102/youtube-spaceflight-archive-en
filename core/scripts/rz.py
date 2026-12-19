"""Thư viện dùng chung của bộ máy Raumzeugen. Các script khác import file này; không gọi trực tiếp.

Cấu trúc một tập (docs/pipeline.md mục "Khung file"):
  episodes/<E001_slug>/
    status.yaml, log.md                 trạng thái, trần vòng, nhật ký
    brief.md, raw.md, facts.md          brief, số liệu thô, dữ kiện có nguồn
    footage.yaml, oton.yaml, images.yaml  kho tư liệu của tập (giấy phép từng nguồn), tiếng gốc, ảnh AI
    promise.md                          phiếu lời hứa (skill dong-goi)
    script.de.md, script.vi.md          kịch bản tiếng Đức và bản lược tiếng Việt
    edl.json, HANDOFF.md                kế hoạch cảnh (Pha 1)
    voice/                              giọng theo đoạn + mốc từng từ
    media/                              tư liệu tải về, ảnh, tiếng gốc (không vào Git)
    build/                              thư mục public của Remotion, cache cảnh, bản trộn âm (không vào Git)
    qa/                                 kết quả máy kiểm và người chấm (gates.jsonl là sổ cổng duy nhất)
    render/                             bản cuối (không vào Git)
    goi-dang/                           gói đăng: metadata.md, thumb/, de.srt, quellen.txt, preview.png
"""
from __future__ import annotations

import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

import yaml

_HERE = Path(__file__).resolve()
if _HERE.parents[1].name == 'core':
    CORE = _HERE.parents[1]
    ROOT = _HERE.parents[2]
else:
    CORE = _HERE.parents[1]
    ROOT = _HERE.parents[1]


def _hub() -> Path:
    """Thư mục IDOHART UNIVERSE (platform/tts, thư viện nhạc). Luồng v4 (V15): tự suy ra cả ở worktree Orca, qua thư mục .git chung
    của repo chính, để lệnh không cần tiền tố RZ_HUB=... (tiền tố làm lệnh không khớp mẫu quyền). RZ_HUB chỉ còn là ghi đè."""
    if os.environ.get('RZ_HUB'):
        return Path(os.environ['RZ_HUB'])
    for p in ROOT.parents:
        if (p / 'platform').exists():
            return p
    try:
        common = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--path-format=absolute', '--git-common-dir'],
                                capture_output=True, text=True, timeout=5).stdout.strip()
        if common:
            for p in Path(common).parent.parents:
                if (p / 'platform').exists():
                    return p
    except (OSError, subprocess.SubprocessError, IndexError):
        pass
    return ROOT.parents[2] if len(ROOT.parents) > 2 else ROOT.parent


HUB = _hub()
EPISODES = ROOT / 'episodes'


def _deep_merge(base: dict, over: dict) -> dict:
    """Trộn sâu dict: khóa trong `over` ghi đè `base`; dict lồng nhau trộn đệ quy, list/scalar thay hẳn."""
    out = dict(base or {})
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _profile_file() -> Path:
    env = os.environ.get('RZ_PROFILE', '').strip()
    if env:
        return Path(env)
    return ROOT / 'studio-profile.yaml'


def _load_profile_and_cfg() -> tuple[dict, dict]:
    """Nạp cấu hình theo Profile Contract: deep-merge core/config.defaults.yaml (+ core/config.yaml nếu có) + profile/config.yaml."""
    cfg: dict = {}
    for p in (CORE / 'config.defaults.yaml', CORE / 'config.yaml'):
        if p.exists():
            cfg = _deep_merge(cfg, yaml.safe_load(p.read_text(encoding='utf-8')) or {})
    pf = _profile_file()
    prof = (yaml.safe_load(pf.read_text(encoding='utf-8')) or {}) if pf.exists() else {}
    if isinstance(prof, dict):
        cfg_rel = prof.get('config')
        if cfg_rel:
            cp = Path(cfg_rel) if Path(cfg_rel).is_absolute() else (pf.parent / cfg_rel)
            if cp.exists():
                cfg = _deep_merge(cfg, yaml.safe_load(cp.read_text(encoding='utf-8')) or {})
        if isinstance(prof.get('config_overrides'), dict):
            cfg = _deep_merge(cfg, prof['config_overrides'])
    return (prof if isinstance(prof, dict) else {}), cfg


PROFILE: dict = {}
CFG: dict = {}
AI_LABEL_LAST_LEGACY = 1  # E001 giữ nhãn KI-Illustration, Symbolbild và câu báo AI; từ E002 không có (kênh mới: 0 qua profile)


def reload_config() -> dict:
    """Nạp lại PROFILE và CFG (hữu ích trong test đổi RZ_PROFILE / profile/config.yaml)."""
    global PROFILE, CFG, AI_LABEL_LAST_LEGACY
    PROFILE, CFG = _load_profile_and_cfg()
    AI_LABEL_LAST_LEGACY = int((CFG.get('legacy') or {}).get('ai_label_last_legacy', 1))
    return CFG


reload_config()


def profile() -> dict:
    return PROFILE


def lang() -> str:
    return str(PROFILE.get('language') or 'de').strip().lower()


THUMB_LOCALE_DEFAULTS: dict[str, dict] = {
    'de': {'min_words': 2, 'max_words': 6, 'max_chars_per_line': 14, 'font': 'BarlowCondensed-ExtraBold.ttf',
           'uppercase': True, 'thousands_sep': '.', 'forbid_hyphen_wrap': True},
    'en': {'min_words': 2, 'max_words': 6, 'max_chars_per_line': 14, 'font': 'BarlowCondensed-ExtraBold.ttf',
           'uppercase': True, 'thousands_sep': ',', 'forbid_hyphen_wrap': False},
    'es': {'min_words': 2, 'max_words': 6, 'max_chars_per_line': 14, 'font': 'BarlowCondensed-ExtraBold.ttf',
           'uppercase': True, 'thousands_sep': '.', 'keep_inverted_punct': True},
    'ja': {'min_words': 0, 'max_words': 0, 'max_chars_per_line': 12, 'max_lines': 2, 'font': 'NotoSansJP-Black.ttf',
           'font_fallback': 'MPLUS1-Black.ttf', 'uppercase': False, 'thousands_sep': ','},
}


def thumb_locale(lang_code: str | None = None) -> dict:
    """Thông số đa ngôn ngữ thumbnail v2.1 (DE · EN · ES · JA): đọc từ studio-profile.yaml thumbnail_locale / thumb_v2.locales."""
    lc = str(lang_code or lang() or 'de').strip().lower()
    base = dict(THUMB_LOCALE_DEFAULTS.get(lc) or THUMB_LOCALE_DEFAULTS['de'])
    cfg_loc = ((CFG.get('thumb_v2') or {}).get('locales') or {}).get(lc)
    if isinstance(cfg_loc, dict):
        base.update(cfg_loc)
    prof_loc = PROFILE.get('thumbnail_locale')
    if isinstance(prof_loc, dict) and (lang_code is None or lc == lang()):
        base.update(prof_loc)
    base['lang'] = lc
    return base


THUMB_BRAND_DEFAULTS: dict[str, object] = {
    'accent_color': '#FFD400',
    'accent_name': 'yellow',
    'ice_color': '#8FD3FF',
    'line1_color': '#FFFFFF',
    'accessory_color': '#FFD400',
    'text_zone_default': 'bl',
    'allowed_text_zones': ['bl', 'tl', 'bc'],
    'font': 'BarlowCondensed-ExtraBold.ttf',
    'stroke_ratio': 0.06,
    'stroke_color': '#000000',
    'layout_weights': {'T1': 1.0, 'T2': 1.0, 'T3': 0.9, 'T4': 1.0, 'T5': 0.8},
    'style_tone': 'documentary_cinematic',
}


def thumb_brand(brand_override: dict | None = None) -> dict:
    """Biến thể nhận diện thumbnail riêng từng kênh (Standard v2.1): đọc từ studio-profile.yaml `thumb_brand`,
    fallback mặc định từ config.defaults.yaml `thumb_v2.brand_default` và THUMB_BRAND_DEFAULTS. Luôn cấm `br`."""
    base = dict(THUMB_BRAND_DEFAULTS)
    base['layout_weights'] = dict(THUMB_BRAND_DEFAULTS['layout_weights'])  # type: ignore[arg-type]
    base['allowed_text_zones'] = list(THUMB_BRAND_DEFAULTS['allowed_text_zones'])  # type: ignore[arg-type]
    cfg_b = (CFG.get('thumb_v2') or {}).get('brand_default')
    if isinstance(cfg_b, dict):
        base = _deep_merge(base, cfg_b)
    prof_b = PROFILE.get('thumb_brand')
    if isinstance(prof_b, dict):
        base = _deep_merge(base, prof_b)
    if isinstance(brand_override, dict):
        base = _deep_merge(base, brand_override)
    zones = [z for z in (base.get('allowed_text_zones') or ['bl', 'tl', 'bc']) if str(z).lower() in ('bl', 'tl', 'bc')]
    base['allowed_text_zones'] = zones or ['bl', 'tl', 'bc']
    dz = str(base.get('text_zone_default') or 'bl').strip().lower()
    base['text_zone_default'] = dz if dz in ('bl', 'tl', 'bc') else 'bl'
    base['channel_id'] = str(PROFILE.get('channel_id') or default_channel())
    return base


def thumb_v2_on(ep) -> bool:
    """True nếu tập áp Bộ luật Thumbnail chuẩn toàn hệ thống v2.1 (config thumb_v2.from: DE E011+, kênh mới EN/JA/ES: 1)."""
    if ep is None:
        return False
    frm = int((CFG.get('thumb_v2') or {}).get('from', 11))
    return ep_num(ep) >= frm


def cta_v6_on(ep) -> bool:
    """True nếu tập áp Bộ luật CTA 3 Nhịp Chuẩn Mới v6.0 (config cta_v6.from: DE E013+, kênh mới EN: 1)."""
    if ep is None:
        return False
    frm = int((CFG.get('cta_v6') or {}).get('from', 13))
    return ep_num(ep) >= frm


def cta_brand() -> dict:
    """Chữ ký CTA Nhịp 3 riêng từng kênh (không chứa tên kênh, luật 2026-12-17): đọc từ studio-profile.yaml `cta_brand`,
    fallback `config.defaults.yaml cta_v6.brand_default`."""
    base = dict((CFG.get('cta_v6') or {}).get('brand_default') or {})
    prof_b = PROFILE.get('cta_brand')
    if isinstance(prof_b, dict):
        base = _deep_merge(base, prof_b)
    if not base.get('channel_name'):
        base['channel_name'] = str(PROFILE.get('channel_name') or default_channel())
    return base


def forbidden_channel_names() -> list[str]:
    """Danh sách tên kênh & alias CẤM nhắc chính xác trong lời đọc kịch bản (luật 2026-12-17).
    Đọc động từ studio-profile.yaml (`channel_name`, `forbidden_channel_names`, `cta_brand.*`),
    chỉ fallback sang `config.defaults.yaml cta_v6.brand_default` khi không có hồ sơ kênh."""
    raw: list[str] = []
    if PROFILE:
        prof_b = PROFILE.get('cta_brand') if isinstance(PROFILE.get('cta_brand'), dict) else {}
        for src in (PROFILE, prof_b):
            if src.get('channel_name'):
                raw.append(str(src['channel_name']))
            for nm in (src.get('forbidden_channel_names') or []):
                if nm:
                    raw.append(str(nm))
    if not raw:
        bd = (CFG.get('cta_v6') or {}).get('brand_default') or {}
        if bd.get('channel_name'):
            raw.append(str(bd['channel_name']))
        for nm in (bd.get('forbidden_channel_names') or []):
            if nm:
                raw.append(str(nm))
    out: list[str] = []
    seen: set[str] = set()
    for nm in raw:
        s = nm.strip()
        if s and s.lower() not in seen:
            seen.add(s.lower())
            out.append(s)
    return out


def native_voice() -> dict:
    """Chuẩn 100% Native Spoken Documentary riêng từng kênh: đọc từ studio-profile.yaml `native_voice`,
    fallback `config.defaults.yaml cta_v6.native_voice_default`."""
    base = dict((CFG.get('cta_v6') or {}).get('native_voice_default') or {})
    prof_v = PROFILE.get('native_voice')
    if isinstance(prof_v, dict):
        base = _deep_merge(base, prof_v)
    return base


def whisper_lang() -> str:
    return str(PROFILE.get('whisper_lang') or (CFG.get('voice') or {}).get('whisper_lang') or lang()).strip().lower()


def script_name() -> str:
    return str(PROFILE.get('script_file') or f'script.{lang()}.md')


def script_path(ep: Path) -> Path:
    ep = Path(ep)
    p = ep / script_name()
    if p.exists() or lang() == 'de':
        return p
    return p


def srt_name() -> str:
    return str(PROFILE.get('srt_file') or f'{lang()}.srt')


def srt_path(ep: Path) -> Path:
    return Path(ep) / 'goi-dang' / srt_name()


def default_skin() -> str:
    return str(PROFILE.get('default_skin') or PROFILE.get('default_channel')
               or (CFG.get('brand') or {}).get('skin_default') or 'raumzeugen')


def default_channel() -> str:
    return str(PROFILE.get('default_channel') or default_skin())


def length_groups() -> dict[str, tuple[int, int]]:
    """Nhóm độ dài hợp lệ của kênh ({'12-18': (12, 18), ...}) đọc từ studio-profile.yaml / config."""
    raw = PROFILE.get('length_groups') or CFG.get('length_groups') or ['15-20', '22-26', '27-30']
    out: dict[str, tuple[int, int]] = {}
    if isinstance(raw, dict):
        for k, v in raw.items():
            if isinstance(v, (list, tuple)) and len(v) == 2:
                out[str(k)] = (int(v[0]), int(v[1]))
    elif isinstance(raw, list):
        for item in raw:
            s = str(item).strip()
            m = re.fullmatch(r'(\d+)\s*-\s*(\d+)', s)
            if m:
                out[s] = (int(m.group(1)), int(m.group(2)))
    return out or {'15-20': (15, 20), '22-26': (22, 26), '27-30': (27, 30)}


def lexicon_path() -> Path:
    rel = PROFILE.get('lexicon')
    if rel:
        p = Path(rel)
        return p if p.is_absolute() else (ROOT / p)
    return CORE / 'lexicon.yaml'


def lexicon_heard_path() -> Path:
    rel = PROFILE.get('lexicon_heard')
    if rel:
        p = Path(rel)
        return p if p.is_absolute() else (ROOT / p)
    return CORE / 'lexicon-heard.yaml'


def brand_dir() -> Path:
    rel = PROFILE.get('brand_dir')
    if rel:
        p = Path(rel)
        cand = p if p.is_absolute() else (ROOT / p)
        if cand.exists():
            return cand
    return CORE / 'remotion' / 'public' / 'brand'


def validator_path(name: str) -> Path | None:
    if not PROFILE:
        return None
    vmap = PROFILE.get('validators') or {}
    rel = vmap.get(name) if isinstance(vmap, dict) else None
    if rel:
        p = Path(rel)
        p = p if p.is_absolute() else (ROOT / p)
        if p.exists():
            return p
    cand = ROOT / 'profile' / 'validators' / f'{name}.yaml'
    return cand if cand.exists() else None


def ledger_path(key: str, default_rel: str) -> Path:
    lmap = PROFILE.get('ledgers') or {}
    rel = lmap.get(key) if isinstance(lmap, dict) else None
    if rel:
        p = Path(rel)
        return p if p.is_absolute() else (ROOT / p)
    return ROOT / default_rel


def doc_path(rel_or_key: str) -> Path:
    """Giải đường dẫn tài liệu theo thứ tự: studio-profile.yaml docs[key|rel] -> ROOT/rel -> CORE/rules/<name>."""
    dmap = PROFILE.get('docs') or {}
    if isinstance(dmap, dict):
        if rel_or_key in dmap:
            p = Path(dmap[rel_or_key])
            return p if p.is_absolute() else (ROOT / p)
        stem_key = Path(rel_or_key).stem.replace('-', '_')
        if stem_key in dmap:
            p = Path(dmap[stem_key])
            return p if p.is_absolute() else (ROOT / p)
    p = Path(rel_or_key)
    cand = p if p.is_absolute() else (ROOT / p)
    if cand.exists():
        return cand
    if str(rel_or_key).startswith('docs/'):
        fallback = CORE / 'rules' / Path(rel_or_key).name
        if fallback.exists():
            return fallback
    return cand


# ---------- tập ----------
def ai_label_last_legacy() -> int:
    return int((CFG.get('legacy') or {}).get('ai_label_last_legacy', AI_LABEL_LAST_LEGACY))


def ai_label_legacy(ep: Path) -> bool:
    """True nếu tập thuộc luật cũ (DE E001): còn nhãn KI-Illustration trên hình và câu nói rõ giọng tổng hợp/ảnh AI.
    Kênh mới đặt legacy.ai_label_last_legacy: 0 nên E001 áp luật hiện hành (không nhãn AI trên hình/lời)."""
    m = re.match(r'E(\d{3})', Path(ep).name)
    return bool(m) and int(m.group(1)) <= ai_label_last_legacy()


# ---------- nguồn gốc từng mục images.yaml (sổ lỗi 80) ----------
# Từ luật sa bàn (2026-12-06) images.yaml chứa cả ảnh thật cắt nền, mô hình 3D NASA lẫn ảnh 9router. Trường `origin` khai rõ:
#   real_cutout = ảnh thật (PD/CC) cắt nền · nasa3d = mô hình 3D NASA chụp ra PNG · ai = ảnh 9router/AI (kèm `tool`).
# Thiếu `origin` hoặc giá trị lạ: máy cảnh báo và coi như ảnh AI (an toàn, không lỡ giấu ảnh AI trong mô tả).
# Khai real_cutout/nasa3d mà mục có dấu hiệu AI rõ (prompt, kind photoreal, chữ 9router) thì vẫn coi như AI.
IMG_ORIGINS = ('real_cutout', 'nasa3d', 'ai')
IMG_REAL = ('real_cutout', 'nasa3d')
_ORIGIN_STRIP = re.compile(r',[ \t]*(?:origin|tool):[ \t]*(?:"[^"\n]*"|[^,}\n]+?)[ \t]*(?=[,}])'
                           r'|^[ \t]+(?:origin|tool):[^\n]*\n', re.M)


def image_origin(name: str, it: dict | None) -> tuple[str, list[str]]:
    """(nguồn máy dùng: real_cutout | nasa3d | ai, [vấn đề]). Không chắc thì 'ai'."""
    it = it if isinstance(it, dict) else {}
    o = it.get('origin')
    if o is None and it.get('source') in IMG_ORIGINS:  # chấp nhận `source: <loại>` làm tên khác của origin
        o = it.get('source')
    if o not in IMG_ORIGINS:
        why = f'giá trị lạ "{o}"' if o else 'thiếu trường origin'
        return 'ai', [f'{name}: {why} (real_cutout | nasa3d | ai), máy coi như ảnh AI; khai bằng images_origin.py']
    blob = ' '.join(str(it.get(k) or '') for k in ('tool', 'model', 'method', 'note', 'source')).lower()
    ai_sign = bool(it.get('prompt')) or it.get('kind') == 'photoreal' or '9router' in blob
    if o == 'ai':
        return 'ai', ([] if it.get('tool') else [f'{name}: origin ai thiếu `tool` (công cụ 9router, vd 9router/<model>)'])
    if ai_sign:
        return 'ai', [f'{name}: khai origin {o} nhưng có dấu hiệu AI (prompt/photoreal/9router), máy coi như ảnh AI']
    P = []
    if not it.get('license'):
        P.append(f'{name}: origin {o} thiếu `license`')
    if not any(it.get(k) for k in ('src', 'source', 'url')):
        P.append(f'{name}: origin {o} thiếu nguồn (`src` mã footage, `source` hoặc `url`)')
    return o, P


def _edl_image_refs(ep: Path) -> set[str]:
    """Mọi chuỗi / tên file / stem được tham chiếu trong edl.json (khóa kép X6 cho fallback images.yaml)."""
    edl = load_json(Path(ep) / 'edl.json', {}) or {}
    refs: set[str] = set()

    def _walk(o):
        if isinstance(o, dict):
            for val in o.values():
                _walk(val)
        elif isinstance(o, list):
            for val in o:
                _walk(val)
        elif isinstance(o, str) and o:
            refs.add(o)
            p = Path(o)
            refs.add(p.name)
            refs.add(p.stem)

    _walk(edl)
    return refs


def image_origins(ep: Path) -> tuple[dict, list[str]]:
    """({tên: nguồn} của mọi mục images.yaml còn dùng (bỏ mục đã `deleted`, hoặc mục `fallback: nasa_real_or_minimal`
    khi tập đã qua 4b VÀ mục đó không còn tham chiếu ở bất kỳ đâu trong edl.json), [vấn đề])."""
    ep = Path(ep)
    imgs = load_yaml(ep / 'images.yaml') or {}
    past = past_4b(ep)
    edl_refs = _edl_image_refs(ep) if past else set()
    out, P = {}, []
    for k, v in imgs.items():
        if isinstance(v, dict) and v.get('deleted'):
            continue
        if isinstance(v, dict) and v.get('fallback') == 'nasa_real_or_minimal' and past:
            ks = str(k)
            cands = {ks, f'{ks}.png', f'{ks}.jpg', f'{ks}.webp'}
            if v.get('file'):
                fp = Path(str(v['file']))
                cands |= {str(v['file']), fp.name, fp.stem}
            if not (cands & edl_refs):
                continue
        o, p = image_origin(str(k), v)
        out[k] = o
        P += p
    return out, P


def ai_images(ep: Path) -> list[str]:
    """Tên các mục images.yaml máy coi là ảnh AI (origin ai, thiếu origin, hoặc có dấu hiệu AI)."""
    return [k for k, o in image_origins(ep)[0].items() if o == 'ai']


def images_yaml_sha(p: Path, n: int = 12) -> str:
    """Mã băm images.yaml bỏ qua trường `origin`/`tool` (thêm trường nguồn không làm hỏng cổng plan-lint, prep-assets đã ĐẠT).
    File không có hai trường này cho đúng mã như file_sha."""
    p = Path(p)
    if not p.exists():
        return 'missing'
    return hashlib.sha256(_ORIGIN_STRIP.sub('', p.read_bytes().decode('utf-8')).encode('utf-8')).hexdigest()[:n]


def symbolbild_legacy(ep: Path) -> bool:
    """True nếu tập còn nhãn \"Symbolbild\" trên hình (E001). Từ E002 không có nhãn ảnh minh họa nào trên hình (Sếp chốt 2026-12-05
    sau khi xem E001); tư liệu đứng thay khai nội bộ bằng trường stand_in trong edl.json, lời không được khẳng định hình là chính sự kiện."""
    return ai_label_legacy(ep)


def labels3(ep: Path) -> bool:
    """True từ E003 (config captions.from; Sếp chốt 2026-12-06): chú thích hình khó hiểu kiểu phim tài liệu (một dòng góc dưới trái,
    hiện ~3,5 s đầu cảnh), người nói vô danh ghi vai trò + nguồn + năm, dòng tên người nói to và rõ hơn. E001-E002 giữ nguyên."""
    return ep_num(ep) >= int((CFG.get('captions') or {}).get('from', 10 ** 6))


def cards6(ep: Path) -> bool:
    """True từ E006 (config infocards.from; Sếp chốt 2026-12-07): thẻ thông tin nhân vật / mốc / tàu-thiết bị và thanh dòng thời gian
    chương (card-rules mục 7). Tập thử E9xx cũng áp. E001-E005 không dựng lại."""
    return ep_num(ep) >= int((CFG.get('infocards') or {}).get('from', 10 ** 6))


def script_rubric10(ep: Path) -> bool:
    """True từ E010 (config script_rubric.from; Sếp duyệt 2026-12-11): bảng chấm kịch bản 6 mục, 3 điều kiện Đạt/Trượt, bản đồ rủi
    ro tụt retention. E001-E009 giữ bảng cũ."""
    return ep_num(ep) >= int((CFG.get('script_rubric') or {}).get('from', 10))


def motion_auto_mode(ep: Path) -> str:
    """Hướng Ken Burns ổn định theo nội dung (motion_auto.py, sổ lỗi 85). 'off': không giải "auto" (tập khóa core cũ); 'optin': giải
    `motion: "auto"` khai ở cảnh (không đổi băm cảnh nào đã có); 'default': cảnh still/ai bỏ trống `motion` cũng tự chọn.
    Config `motion_auto.from` / `default_from`; status.yaml `motion_auto: off|optin|default` ghi đè. Không bao giờ tự bật cho tập cũ."""
    v = status(ep).get('motion_auto')
    if v in ('off', 'optin', 'default'):
        return v
    K = CFG.get('motion_auto') or {}
    n = ep_num(ep)
    if n >= int(K.get('default_from', 10 ** 6)):
        return 'default'
    return 'optin' if n >= int(K.get('from', 10 ** 6)) else 'off'


def ep_num(ep: Path) -> int:
    m = re.match(r'E(\d{3})', Path(ep).name)
    return int(m.group(1)) if m else 0


def probe(ep: Path) -> bool:
    """Tập chạy thử bộ máy (audit trước E006): mã E9xx VÀ status.yaml `probe: true`. Chỉ nới các luật đo theo độ dài tập thật
    (độ dài ước theo nhóm, độ dài video) thành cảnh báo, để chạy trọn luồng trên tập 1-3 phút; không nới luật nội dung, sàn, cổng.
    Tập thật (E001-E899) không bao giờ là tập thử, kể cả khi ghi nhầm ô probe."""
    return ep_num(ep) >= 900 and status(ep).get('probe') is True


def v3(ep: Path) -> bool:
    """True nếu tập theo luồng v3 (research/pipeline-v3-proposal.md, docs/decisions.md 2026-12-06): tư liệu thật 75% cả tập và
    6 phút đầu, minh họa, sa bàn trước 2:00, không chữ nguồn trên hình, không màn hình QUELLEN. Tập E9xx (tập giả để thử) cũng theo v3."""
    n = ep_num(ep)
    return n >= int(CFG.get('v3', {}).get('from', 3))


def pace(ep: Path) -> bool:
    """True nếu tập theo luật nhịp cảnh Sếp chốt 2026-12-06 (config pace, áp từ E002 bản dựng lại): cấm cảnh dưới 1 s, không quá
    3 cảnh dưới 2 s liền nhau (trừ montage_ok), chuyển cảnh đầu trong giây 5-8; kèm sa bàn có chiều sâu trước 2:00 và bỏ màn QUELLEN."""
    return ep_num(ep) >= int(CFG.get('pace', {}).get('from', 2))


def episode_dir(arg: str | Path) -> Path:
    """Nhận E001, E001_slug hoặc đường dẫn; trả thư mục tập."""
    p = Path(arg)
    if p.is_dir():
        return p.resolve()
    code = str(arg).split('_')[0].upper()
    hits = sorted(EPISODES.glob(f'{code}_*')) + sorted(EPISODES.glob(code))
    if not hits:
        sys.exit(f'không thấy tập {arg} trong {EPISODES}')
    return hits[0].resolve()


def code_of(ep: Path) -> str:
    return ep.name.split('_')[0]


def load_yaml(p: Path, default=None):
    if not p.exists():
        return {} if default is None else default
    return yaml.safe_load(p.read_text(encoding='utf-8')) or ({} if default is None else default)


def save_yaml(p: Path, data) -> None:
    """Ghi nguyên tử (file tạm rồi đổi tên): tiến trình khác đọc cùng lúc không thấy file ghi dở (luồng v4, chấm song song)."""
    tmp = p.with_name(f'.{p.name}.{os.getpid()}.tmp')
    tmp.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=120), encoding='utf-8')
    os.replace(tmp, p)


def load_json(p: Path, default=None):
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding='utf-8'))


def save_json(p: Path, data) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')


# ---------- băm ----------
def sha(*parts, n: int = 12) -> str:
    h = hashlib.sha1()
    for p in parts:
        h.update(p if isinstance(p, bytes) else json.dumps(p, sort_keys=True, ensure_ascii=False).encode())
    return h.hexdigest()[:n]


def file_sha(p: Path, n: int = 12) -> str:
    p = Path(p)
    if not p.exists():
        return 'missing'
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()[:n]


# ---------- lệnh ngoài ----------
def ff(*args, quiet=True) -> None:
    cmd = ['ffmpeg', '-nostdin', '-y'] + (['-loglevel', 'error'] if quiet else []) + [str(a) for a in args]
    subprocess.run(cmd, check=True)


def duration(p: Path) -> float:
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                         capture_output=True, text=True).stdout.strip()
    return float(out) if out else 0.0


def now() -> str:
    return dt.datetime.now().isoformat(timespec='seconds')


# ---------- sổ cổng (qa/gates.jsonl) ----------
# Mỗi dòng: {ts, gate, round, verdict: ĐẠT|KHÔNG ĐẠT|LỖI, score?, by, out, out_sha, note}
# Chỉ script chấm (gemini_run.py, gpt_review.py, script/plan/meta check) ghi dòng này. Người làm không tự ghi ĐẠT.
NO_OVERRIDE = ('script', 'voice', 'chapter', 'final', 'thumbnail-vidiq')  # 4 cổng Neon High: quá trần thì can_sep → Sếp, không có ngoại lệ
BY_SEP = 'sep (chủ kênh)'  # ngoại lệ cổng Neon High chỉ bằng quyết định của Sếp (status.py override --by sep), gắn đúng một bản
BY_MRBEAST = 'mrbeast (thay Sếp)'  # MrBeast quyết thay Sếp (quyền giao 2026-12-05); sổ ghi đúng người quyết (sổ lỗi 59)


def _term_to_exit():
    """Chạy thử E990 (audit trước E006): kill tiến trình Python đang chờ agy/codex thì tiến trình con mồ côi vẫn chạy, đốt hạn mức
    và có thể ghi phiếu của bản cũ. Đổi SIGTERM thành SystemExit: subprocess.run bắt ngoại lệ, kill tiến trình con rồi mới thoát."""
    import signal  # noqa: PLC0415
    import threading  # noqa: PLC0415
    if threading.current_thread() is not threading.main_thread():
        return
    try:
        if signal.getsignal(signal.SIGTERM) in (signal.SIG_DFL, None):
            signal.signal(signal.SIGTERM, lambda n, f: sys.exit(128 + n))
    except (ValueError, OSError):
        pass


def past_4b(ep: Path) -> bool:
    """Tập đã có kế hoạch cảnh thật (bước 4b). Chạy thử E990: khung tập mới đã chép sẵn edl.json rỗng (scenes: []),
    nên "có file edl.json" không có nghĩa là đã qua 4b."""
    e = load_json(ep / 'edl.json', {}) or {}
    return bool(e.get('scenes'))


def vi_stale(ep: Path) -> str | None:
    """Bản lược script.vi.md tóm bản kịch bản khác bản hiện tại (chạy thử E990, audit trước E006): Sếp đọc bản lược cũ.
    Không chặn (luật: bản lược không chặn tiến độ); signoff (status.py) in CẢNH BÁO, điều phối chạy lại gemini_run.py --role script-vi."""
    if not (ep / 'script.vi.md').exists():
        return 'chưa có script.vi.md'
    m = load_json(ep / 'qa' / 'script_vi.json', {}) or {}
    sp = script_path(ep)
    if not m.get('de_sha'):
        return 'script.vi.md không ghi bản kịch bản đã tóm (qa/script_vi.json): chạy lại gemini_run.py --role script-vi'
    if m['de_sha'] != file_sha(sp):
        return f'script.vi.md tóm bản kịch bản cũ ({sp.name} đã sửa sau đó): chạy lại gemini_run.py --role script-vi'
    return None


STREAK_GATES = frozenset({'plan-lint', 'sheet-run', 'coverage-machine', 'frame-check', 'meta', 'asset'})
PER_OBJECT_GATES = frozenset({'thumbnail-vidiq'})


def hard_max_rounds() -> int:
    """Trần vòng cứng tuyệt đối (v1.2.0, item 79): mặc định 3 cho mọi cổng lặp."""
    return int((CFG.get('loop_guards') or {}).get('hard_max_rounds', 3))


def gate_base_cap(ep: Path, gate: str) -> int | None:
    """Trần nền của một cổng theo config.yaml caps (kẹp cứng <= hard_max_rounds)."""
    gkey = gate.split(':')[0]
    if gkey in PER_OBJECT_GATES:
        return None  # thumbnail-vidiq khóa cứng <= 3 cho từng phương án (PA1/PA2) trong status.py cmd_vidiq
    cap = (CFG.get('caps') or {}).get(gkey)
    if cap is None:
        return None
    cap = int(cap)
    if gkey == 'voice' and not v52(ep) and cap > 2:
        cap = 2  # E006/E007 giữ trần cũ 2 lượt (F7 áp từ E008)
    return min(cap, hard_max_rounds())


def gate_cap(ep: Path, gate: str) -> int | None:
    """Trần hiệu lực của một cổng (v1.2.0):
    - Trần nền + cap_bonus cũ BỊ KẸP CỨNG ở <= hard_max_rounds (3).
    - Chỉ `sep_cap_override` (chỉ `status.py resume --by sep` kèm "Sếp quyết" mới ghi được) mới nâng trần vượt 3."""
    base = gate_base_cap(ep, gate)
    if base is None:
        return None
    st = status(ep) if (Path(ep) / 'status.yaml').exists() else {}
    legacy_bonus = max(0, int((st.get('cap_bonus') or {}).get(gate, 0)))
    sep_bonus = max(0, int((st.get('sep_cap_override') or {}).get(gate, 0)))
    return min(base + legacy_bonus, hard_max_rounds()) + sep_bonus


def gate_used_rounds(ep: Path, gate: str) -> int:
    """Số lượt đã dùng để đối chiếu trần:
    - Cổng theo đợt/chuỗi (STREAK_GATES): số lượt KHÔNG ĐẠT liên tiếp kể từ lượt ĐẠT gần nhất.
    - Cổng tích lũy (script, voice, lexicon, promise, facts, coverage, chapter:chNN, final, package, thumbnail, thumbnail-gpt):
      tổng số lượt hợp lệ (verdict != 'LỖI') của đúng cổng/chương đó (tính cả lượt xác nhận --full)."""
    gkey = gate.split(':')[0]
    G = [g for g in gates(ep) if g['gate'] == gate and g['verdict'] != 'LỖI']
    if gkey in STREAK_GATES:
        streak = 0
        for g in reversed(G):
            if g['verdict'] == 'KHÔNG ĐẠT':
                streak += 1
            else:
                break
        return streak
    return len(G)


def assert_gate_allowed(ep: Path, gate: str) -> tuple[int, int | None]:
    """Chặn TRƯỚC KHI CHẠY nếu cổng đã chạm/vượt trần cứng (v1.2.0). Trả (đã_dùng, trần)."""
    cap = gate_cap(ep, gate)
    if cap is None:
        return 0, None
    used = gate_used_rounds(ep, gate)
    if used >= cap:
        if not (status(ep).get('can_sep') if (Path(ep) / 'status.yaml').exists() else False):
            set_status(ep, can_sep=True, can_sep_reason=f'{gate} quá trần {cap} lượt chấm')
        raise SystemExit(
            f'DỪNG CỨNG (v1.2.0): cổng {gate} đã chạm trần {used}/{cap} vòng — cấm chạy tiếp hoặc tự bơm cap_bonus. '
            f'Chỉ Sếp mở ngoại lệ tường minh bằng: status.py resume {code_of(ep)} --gate {gate} --by sep --reason "Sếp quyết <ngày>: <lý do>"'
        )
    return used, cap


def gate_log(ep: Path, gate: str, verdict: str, by: str, out: Path | None = None, score=None, note: str = '', rnd=None,
             in_sha: str | None = None, fallback: bool = False, escalation: str = ''):
    """Ghi một lượt chấm. in_sha = mã băm của ĐÚNG bản được chấm (sigs.py); đổi bản sau đó thì ĐẠT mất hiệu lực."""
    q = ep / 'qa'
    q.mkdir(parents=True, exist_ok=True)
    with ep_lock(ep):  # luồng v4: đếm lượt và ghi trong cùng một khóa, chấm chương song song không trùng số lượt
        if rnd is None:
            rnd = 1 + sum(1 for g in gates(ep) if g['gate'] == gate and g['verdict'] != 'LỖI')
        rec = {'ts': now(), 'gate': gate, 'round': rnd, 'verdict': verdict, 'score': score, 'by': by,
               'out': str(out.relative_to(ep)) if out else None, 'out_sha': file_sha(out) if out else None,
               'in_sha': in_sha, 'note': note}
        if fallback:
            rec['fallback'] = True
        if escalation:
            rec['escalation'] = escalation
        with (q / 'gates.jsonl').open('a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    gkey = gate.split(':')[0]
    cap = gate_cap(ep, gate)
    used = gate_used_rounds(ep, gate) if cap else rnd
    if verdict == 'KHÔNG ĐẠT' and 'xác nhận toàn chương' in (note or ''):
        set_status(ep, can_sep=True, can_sep_reason=f'{gate} quá trần (lượt xác nhận toàn chương trượt)')
        print(f'DỪNG: {gate} lượt xác nhận toàn chương trượt → can_sep. Báo Sếp (vượt trần 3 vòng chỉ --by sep).')
        return rec
    if verdict == 'KHÔNG ĐẠT' and gkey == 'voice' and v52(ep) and used == 2 and cap and cap >= 3:
        ok3, why3 = voice_round3_ok(ep)
        if not ok3:
            set_status(ep, can_sep=True, can_sep_reason=f'voice lượt 2 không tự chạy lượt 3 ({why3}, F7 v5.2)')
            print(f'DỪNG: voice lượt 2 không giảm lỗi nặng ({why3}) → can_sep: true (F7 v5.2).')
            return rec
    if verdict == 'KHÔNG ĐẠT' and cap and used >= cap:
        set_status(ep, can_sep=True, can_sep_reason=f'{gate} quá trần {cap} lượt chấm')
        print(f'DỪNG: {gate} đã {used}/{cap} lượt không đạt → can_sep: true (trần cứng v1.2.0 ≤ {hard_max_rounds()}). '
              f'Vượt trần chỉ Sếp mở ngoại lệ: status.py resume {code_of(ep)} --gate {gate} --by sep --reason "Sếp quyết <ngày>: <lý do>"')
    return rec


def voice_round3_ok(ep: Path) -> tuple[bool, str]:
    """F7 v5.2: caps.voice = 3 chỉ tự chạy lượt 3 khi số lỗi nặng lượt 2 giảm rõ rệt (< lượt 1)."""
    G = [g for g in gates(ep) if g['gate'] == 'voice' and g['verdict'] in ('ĐẠT', 'KHÔNG ĐẠT')]
    if len(G) < 2:
        return True, 'chưa đủ 2 lượt'
    def _sev(g):
        m = re.search(r'lỗi nặng\s+(\d+)', str(g.get('note') or ''))
        return int(m.group(1)) if m else None
    s1, s2 = _sev(G[-2]), _sev(G[-1])
    if s1 is None or s2 is None:
        return False, f'không đọc được số lỗi nặng ({s1} → {s2})'
    if s2 < s1:
        return True, f'lỗi nặng giảm {s1} → {s2}'
    return False, f'lỗi nặng không giảm ({s1} → {s2})'


def thumbs(ep: Path) -> list[Path]:
    """Thumbnail của tập (render_thumb.py xuất JPG; chấp nhận cả PNG), bỏ tờ kiểm *-check."""
    d = ep / 'goi-dang' / 'thumb'
    return sorted(p for p in d.glob('*') if p.suffix.lower() in ('.jpg', '.jpeg', '.png') and not p.stem.endswith('-check'))


def gates(ep: Path) -> list[dict]:
    p = ep / 'qa' / 'gates.jsonl'
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]


# người chấm được phép theo cổng (chống tự ghi ĐẠT): bản ghi có "by" khác danh sách này bị bỏ qua
def allowed_by(gate: str):
    m = CFG['models']
    g = gate.split(':')[0]
    gpt = list(dict.fromkeys([m['gpt_review'], 'gpt-6.2-sol', 'cx/gpt-6.2-sol']))
    groles = (CFG.get('roles_v5') or {}).get('gemini_roles') or {}

    def _gm(role: str, default_key: str) -> str:
        k = groles.get(role, default_key)
        return m.get(k, k)

    # v1.6.0: đọc động từ roles_v5.gemini_roles; chapter hỗ trợ escalation 2 tầng (gemini_med + gemini_high);
    # lexicon & vs-reference dùng gemini_med (v1.6.0) + tương thích bản ghi lịch sử gemini_high;
    # script / voice / final giữ gemini_high.
    out = {
        'script-machine': ['script_check.py'], 'voice-machine': ['voice.py'], 'plan-lint': ['plan_lint.py'], 'prep-assets': ['prep_assets.py'],
        'audio-master': ['mix_audio.py'], 'frame-check': ['frame_check.py'], 'render-check': ['render.py'], 'meta': ['meta_check.py'],
        'script': [_gm('qc-script', 'gemini_high')],
        'voice': [_gm('qc-voice', 'gemini_high')],
        'chapter': list(dict.fromkeys([_gm('qc-chapter', 'gemini_med'), m['gemini_high']])),
        'final': [_gm('qc-final', 'gemini_high')],
        'facts': list(dict.fromkeys([_gm('fact-check', 'gemini_med'), m['carbon']])),
        'promise': list(dict.fromkeys([_gm('qc-promise', 'gemini_med'), m['carbon']])),
        'package': list(dict.fromkeys([_gm('qc-package', 'gemini_med'), m['carbon']])),
        'thumbnail': [_gm('qc-thumbnail', 'carbon')],
        'asset': gpt, 'thumbnail-gpt': gpt,
        'thumbnail-vidiq': ['vidIQ (Sonnet)', 'vidIQ (Neon Medium)', 'agy mcp', m['gemini_med']],
        'vs-reference': list(dict.fromkeys([_gm('vs-reference', 'gemini_med'), m['gemini_high']])),
        'lexicon': list(dict.fromkeys([_gm('qc-lexicon', 'gemini_med'), m['gemini_high']])),
        'coverage': gpt, 'coverage-machine': ['coverage.py'],
    }.get(g, [])
    return _with_legacy(out)


def _with_legacy(ids: list) -> list:
    """v1.6.3 (Sếp quyết 2026-12-19: thay gemini-4-neon bằng opus-5.5 medium): kênh override models.gemini_* sang model mới thì bản ghi
    lịch sử do model cũ chấm (models_legacy.<khóa>) vẫn hợp lệ — đổi người chấm không xóa cổng đã ĐẠT."""
    m, leg = CFG['models'], CFG.get('models_legacy') or {}
    out = list(ids)
    for key, olds in leg.items():
        if m.get(key) in ids:
            out += [o for o in (olds or []) if o not in out]
    return out


def _record_valid(ep: Path, g: dict) -> str:
    """'' nếu bản ghi hợp lệ; ngược lại lý do."""
    ok_by = list(allowed_by(g['gate']))
    if g.get('fallback'):
        fb_allowed = set((CFG.get('v52') or {}).get('fallback_review') or []) | {CFG['models']['gemini_med'], CFG['models']['gemini_high']}
        if g.get('by') in fb_allowed:
            ok_by.append(g['by'])
    if ok_by and g['by'] not in ok_by:
        return f"người ghi '{g['by']}' không phải người chấm của cổng"
    if g.get('out'):
        f = ep / g['out']
        if not f.exists() or file_sha(f) != g.get('out_sha'):
            return 'báo cáo chấm đã bị sửa hoặc mất'
    if (g['gate'] != 'thumbnail-vidiq'
            and g['by'] in (CFG['models']['gemini_high'], CFG['models']['gemini_med'], CFG['models']['carbon'])
            and not g.get('fallback')):
        log = ep / 'qa' / 'gemini_runs.jsonl'
        outs = {json.loads(l).get('out') for l in log.read_text(encoding='utf-8').splitlines()} if log.exists() else set()
        if not any(str(o).endswith('/' + g['out']) for o in outs if o):  # so theo đường dẫn tương đối trong tập
            return 'không có lượt chạy Gemini tương ứng trong qa/gemini_runs.jsonl'
    return ''


def gate_state(ep: Path, gate: str, in_sha: str | None = None) -> tuple[bool, str]:
    ok, why = _gate_state(ep, gate, in_sha)
    if ok and v3(ep) and gate.startswith('chapter:') and 'ngoại lệ' not in why:
        # luồng v3: chương qua bằng lượt có phạm vi phải có lượt xác nhận toàn chương (0 lỗi nặng, >= pass.chapter_min) cùng bản
        G = [g for g in gates(ep) if g['gate'] == gate and g['verdict'] == 'ĐẠT' and not _record_valid(ep, g)
             and (not in_sha or g.get('in_sha') == in_sha)]
        if G and 'có phạm vi' in (G[-1].get('note') or ''):
            return False, 'qua lượt có phạm vi; cần lượt xác nhận toàn chương (gemini_run.py --full), 0 lỗi nặng và >= 85'
    return ok, why


def _gate_state(ep: Path, gate: str, in_sha: str | None = None) -> tuple[bool, str]:
    """(ĐẠT?, lý do). ĐẠT khi lượt chấm hợp lệ cuối cùng ĐẠT và chấm đúng bản hiện tại (in_sha);
    hoặc Opus ghi ngoại lệ SAU lượt chấm cuối, cho đúng bản hiện tại (không áp cho 4 cổng Neon High);
    hoặc Sếp quyết ngoại lệ (BY_SEP) cho đúng cổng đó và đúng bản đã chấm (in_sha bắt buộc khớp)."""
    G = gates(ep)
    idx_last, last = -1, None
    for k, g in enumerate(G):
        if g['gate'] == gate and g['verdict'] != 'LỖI' and not _record_valid(ep, g):
            idx_last, last = k, g
    ov = [(k, g) for k, g in enumerate(G) if g['gate'] == f'override:{gate}']
    if ov:
        k, o = ov[-1]
        if gate.split(':')[0] not in NO_OVERRIDE:
            if k > idx_last and (not in_sha or o.get('in_sha') == in_sha):
                return True, 'ngoại lệ Opus'
        elif o.get('by') in (BY_SEP, BY_MRBEAST) and k > idx_last and in_sha and o.get('in_sha') == in_sha:
            return True, 'ngoại lệ Sếp quyết'
    if last is None:
        bad = [g for g in G if g['gate'] == gate and _record_valid(ep, g)]
        return False, ('bản ghi không hợp lệ: ' + _record_valid(ep, bad[-1])) if bad else 'chưa chấm'
    if in_sha and last.get('in_sha') != in_sha:
        # Sổ lỗi 52: bản hiện tại trùng một bản đã chấm trước đó (vd trả kế hoạch về bản đã ĐẠT sau một lượt thử sửa trượt):
        # xét lượt chấm cuối CỦA ĐÚNG in_sha này; lượt trượt cùng in_sha mới hơn vẫn tính trượt.
        same = [g for g in G if g['gate'] == gate and g['verdict'] != 'LỖI' and not _record_valid(ep, g) and g.get('in_sha') == in_sha]
        if same and same[-1]['verdict'] == 'ĐẠT':
            return True, f"ĐẠT (lượt {same[-1]['round']}, đúng bản hiện tại)"
    if last['verdict'] != 'ĐẠT':
        return False, f"lượt {last['round']} {last['verdict']}"
    if in_sha and last.get('in_sha') != in_sha:
        return False, 'bản đã đổi sau lượt chấm ĐẠT (chấm lại)'
    return True, 'ĐẠT'


def gate_ok(ep: Path, gate: str, in_sha: str | None = None) -> bool:
    return gate_state(ep, gate, in_sha)[0]


CORE_VER_PARTS = ('scripts', 'remotion/src', 'remotion/render_chunks.mjs', 'templates', 'config.defaults.yaml', 'config.yaml', 'policy.yaml')
DATA_SHARED = ('lexicon.yaml', 'lexicon-heard.yaml', 'lexicon-en.yaml', 'lexicon-heard-en.yaml')  # dữ liệu dùng chung: không tính vào core_ver (sửa giữa tập được)


def core_ver() -> str:
    """Băm code và bộ mẫu của core/ (luồng v3, đóng băng theo tập). Không gồm dữ liệu dùng chung (từ điển phát âm) và các dòng
    lớp logo mang dấu [logo] (worker logo E002: logo nằm ngoài chữ ký cổng), không gồm __pycache__."""
    files = []
    for part in CORE_VER_PARTS:
        p = CORE / part
        if not p.exists():
            continue
        files += [p] if p.is_file() else sorted(f for f in p.rglob('*') if f.is_file() and '__pycache__' not in f.parts
                                                  and f.name not in DATA_SHARED and f.suffix != '.pyc')
    blobs = []
    for f in files:
        b = f.read_bytes()
        if f.suffix in ('.ts', '.tsx') and b'[logo]' in b:
            b = b''.join(l for l in b.splitlines(keepends=True) if b'[logo]' not in l)
        if f.name == 'LogoBug.tsx':
            continue
        blobs.append(str(f.relative_to(CORE)).encode() + b'\0' + b)
    return sha(*blobs)


def guard(ep: Path) -> None:
    """Dừng mọi script khi tập đang có cờ can_sep (chờ Sếp). Luồng v3: dừng khi core/ khác bản tập đã mở (core_ver)."""
    st = status(ep)
    if st.get('can_sep'):
        sys.exit(f"tập {ep.name} đang dừng chờ Sếp (can_sep): {st.get('can_sep_reason')}. "
                 'Sếp quyết xong thì: status.py resume <mã> --reason "..."')
    if v3(ep) and st.get('core_ver') and st.get('core_ver') != core_ver() and not os.environ.get('RZ_CORE_ANY'):
        sys.exit(f"core/ đã đổi so với bản tập {ep.name} mở ({st['core_ver']} → {core_ver()}): một tập chạy trên một bản core/ "
                 '(luật cứng 16). Trả core/ về bản cũ, hoặc MrBeast duyệt: status.py upgrade-core <mã> --reason "MrBeast quyết ..."')


# ---------- status.yaml ----------
def status(ep: Path) -> dict:
    return load_yaml(ep / 'status.yaml')


def set_status(ep: Path, **kw) -> dict:
    with ep_lock(ep):  # luồng v4: nhiều lượt chấm song song không ghi đè nhau
        st = status(ep)
        for k, v in kw.items():
            st[k] = v
        st['updated'] = now()
        save_yaml(ep / 'status.yaml', st)
        return st


def log(ep: Path, line: str) -> None:
    with (ep / 'log.md').open('a', encoding='utf-8') as f:
        f.write(f'- {now()} {line}\n')


# ---------- kịch bản ----------
MARK = re.compile(r'^\[(KAPITEL|O-TON|PAUSE)\s*:?\s*([^\]]*)\]\s*$', re.I)


def parse_script(text: str) -> dict:
    """Đọc script.de.md (sổ tay A.11).

    - Phần đầu tới dòng `---` đầu tiên là ghi chú cho người làm (kiểu cấu trúc, thang câu hỏi...), không đọc.
    - Sau đó: mỗi câu một dòng; đoạn văn cách nhau một dòng trống (mỗi đoạn văn là một lượt TTS, nên 3-8 câu). `[KAPITEL: Tên]` mở chương; lời trước chương đầu là mở đầu (ch00, không hiện tên chương).
      `[O-TON o01]` chèn tiếng gốc khai trong oton.yaml. `[PAUSE 1.5s]` thêm khoảng lặng. `[RẼ]` đánh dấu cú rẽ (bỏ khi đọc).
      `<!-- ... -->` là ghi chú, bỏ khi đọc.
    Trả về {chapters: [{id, num, title, items: [{type: seg|oton|pause, ...}]}]}; mỗi seg là một lượt TTS.
    """
    text = re.sub(r'<!--.*?-->', '', text, flags=re.S)
    parts = re.split(r'^---\s*$', text, maxsplit=1, flags=re.M)
    body = parts[1] if len(parts) == 2 else parts[0]
    chapters = [{'id': 'ch00', 'num': 0, 'title': '', 'items': []}]
    buf: list[str] = []

    def flush():
        if buf:
            ch = chapters[-1]
            n = sum(1 for i in ch['items'] if i['type'] == 'seg') + 1
            lines = [l for l in buf if l.strip()]
            ch['items'].append({'type': 'seg', 'id': f"{ch['id']}_{n}", 'lines': lines})
            buf.clear()

    for raw in body.splitlines():
        line = raw.strip()
        if not line:  # dòng trống = hết một đoạn văn = một lượt TTS (sửa một từ chỉ tạo lại đoạn đó)
            flush()
            continue
        if line.startswith('#'):
            continue
        m = MARK.match(line)
        if m:
            kind, arg = m.group(1).upper(), m.group(2).strip()
            flush()
            if kind == 'KAPITEL':
                num = len(chapters)
                chapters.append({'id': f'ch{num:02d}', 'num': num, 'title': arg, 'items': []})
            elif kind == 'O-TON':
                chapters[-1]['items'].append({'type': 'oton', 'id': arg.split()[0]})
            else:
                sec = float(re.sub(r'[^\d.,]', '', arg).replace(',', '.') or 1.0)
                chapters[-1]['items'].append({'type': 'pause', 'sec': sec})
            continue
        buf.append(line)
    flush()
    if not chapters[0]['items']:
        chapters.pop(0)
    return {'chapters': chapters}


def spoken(line: str) -> str:
    """Bỏ thẻ [RẼ] và mốc neo nhân bản [BEAT_XX] trong một dòng lời (không đọc thành tiếng, không vào .srt)."""
    return re.sub(r'\[BEAT_\d+\]\s*', '', re.sub(r'\[R[ẼE]\]', '', line)).strip()


def seg_text(seg: dict) -> str:
    return ' '.join(spoken(l) for l in seg['lines'])


def load_lexicon() -> list[tuple[re.Pattern, str]]:
    data = load_yaml(lexicon_path(), default={}) or {}
    lx = data.get('entries') or {}
    out = []
    for written, say in lx.items():
        out.append((re.compile(r'(?<![\w-])' + re.escape(str(written)) + r'(?![\w-])'), str(say)))
    for pat, say in (data.get('regex_entries') or {}).items():
        out.append((re.compile(str(pat)), str(say)))
    return out


def tts_text(text: str, lex=None) -> str:
    """Chữ gửi TTS: áp từ điển phát âm (profile lexicon / core/lexicon.yaml). Whisper so với chữ này."""
    for pat, say in (lex if lex is not None else load_lexicon()):
        text = pat.sub(say, text)
    return text


def norm_word(w: str) -> str:
    """Chuẩn hóa từ để so khớp Whisper/kịch bản. Tiếng Anh giữ dấu nháy đơn bên trong từ (don't, Apollo's)."""
    w = str(w or '').lower().replace('\u2019', "'").replace('\u2018', "'")
    if lang() == 'en':
        w = re.sub(r"[^\w']", '', w)
        return w.strip("'")
    return re.sub(r'[^\wäöüß]', '', w)


# ---------- luồng v4: khóa ghi theo tập, hàng đợi việc nặng toàn máy (research/pipeline-v4-proposal.md V7, V12) ----------

_LOCKS = threading.local()


@contextlib.contextmanager
def ep_lock(ep: Path):
    """Khóa ghi status.yaml / gates.jsonl của một tập, để nhiều lượt chấm chạy song song (V7) không ghi đè nhau.
    Gọi lồng nhau trong cùng tiến trình thì không khóa lại (flock theo file mở sẽ tự chặn chính mình)."""
    held = getattr(_LOCKS, 'held', None)
    if held is None:
        held = _LOCKS.held = {}
    key = str(ep.resolve())
    if held.get(key):
        held[key] += 1
        try:
            yield
        finally:
            held[key] -= 1
        return
    p = ep / 'qa' / '.lock'
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'a') as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        held[key] = 1
        try:
            yield
        finally:
            held[key] = 0
            fcntl.flock(f, fcntl.LOCK_UN)


REVIEW_LOCK_DIR = ('qa', '.cham-dang-chay')  # ngoài qa/runs, để bước dọn qa/runs không xóa luôn khóa


@contextlib.contextmanager
def review_lock(ep: Path | None, who: str, run: Path | None = None):
    """Đánh dấu một lượt chấm đang chạy của tập (sổ lỗi 77): gemini_run (chấm chương, bản cuối, giọng…) và gpt_review đặt
    khi bắt đầu, gỡ khi xong. Mỗi lượt một file khóa giữ flock suốt lượt; tiến trình chết thì hệ điều hành tự nhả flock,
    nên khóa tự hết hạn (active_reviews dọn file cũ). Bước dọn (prune, deliver) thấy khóa sống thì không đụng qa/runs."""
    if ep is None:
        yield
        return
    d = ep.joinpath(*REVIEW_LOCK_DIR)
    d.mkdir(parents=True, exist_ok=True)
    p = d / f'{re.sub(r"[^A-Za-z0-9_.-]", "_", who)}_{os.getpid()}_{threading.get_ident()}.lock'
    tmp = p.with_suffix('.tmp')  # khóa flock xong mới đổi tên thành .lock: bên kiểm không bao giờ thấy .lock chưa ai giữ
    f = open(tmp, 'w', encoding='utf-8')
    try:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps({'who': who, 'pid': os.getpid(), 'run': str(run or ''), 'start': now()}, ensure_ascii=False))
        f.flush()
        os.replace(tmp, p)
        yield p
    finally:
        try:
            p.unlink(missing_ok=True)
            tmp.unlink(missing_ok=True)
        finally:
            fcntl.flock(f, fcntl.LOCK_UN)
            f.close()


def active_reviews(ep: Path) -> list[dict]:
    """Các lượt chấm còn sống của tập. File khóa không còn ai giữ flock (tiến trình đã chết) thì xóa và bỏ qua."""
    d = ep.joinpath(*REVIEW_LOCK_DIR)
    out = []
    for p in sorted(d.glob('*.lock')) if d.exists() else []:
        try:
            f = open(p, 'r+', encoding='utf-8')
        except FileNotFoundError:
            continue
        with f:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                try:
                    info = json.loads(f.read() or '{}')
                except (ValueError, OSError):
                    info = {}
                out.append({'file': str(p), **info})
                continue
            p.unlink(missing_ok=True)  # khóa mồ côi: tiến trình chết giữa chừng
            fcntl.flock(f, fcntl.LOCK_UN)
    return out


FLOOR_KEYS = ('video_min_total', 'video_min_first6', 'video_min_window')
FLOOR_MIN = 0.5            # không tập nào được đặt sàn tư liệu thật dưới mức này
FLOOR_AUTH = 'Sếp quyết'   # sàn là luật của Sếp: ô floor_override chỉ có hiệu lực khi `by` ghi đúng quyết định của Sếp


def floor_problem(ov) -> str:
    """Lý do ô floor_override (status.yaml) không hợp lệ, hoặc '' nếu hợp lệ."""
    if not isinstance(ov, dict):
        return 'floor_override phải là bảng {video_min_total, video_min_first6, video_min_window, by}'
    if FLOOR_AUTH not in str(ov.get('by') or ''):
        return f'floor_override thiếu "{FLOOR_AUTH}" trong `by`: sàn tư liệu thật chỉ Sếp hạ được'
    vals = {k: ov[k] for k in FLOOR_KEYS if ov.get(k) is not None}
    if not vals:
        return 'floor_override không có sàn nào (video_min_total / video_min_first6 / video_min_window)'
    for k, v in vals.items():
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not FLOOR_MIN <= float(v) <= 1:
            return f'floor_override.{k} = {v!r}: phải là số từ {FLOOR_MIN} tới 1'
    bad = set(ov) - set(FLOOR_KEYS) - {'by', 'set'}
    return f'floor_override có ô lạ: {", ".join(sorted(bad))}' if bad else ''


def floor_default() -> dict:
    """Sàn tư liệu thật chung (config v3.video_min_*), dùng khi chưa có tập (vd phiếu đề, phieu_de.py)."""
    K = CFG.get('v3', {})
    return {k: float(K[k]) for k in FLOOR_KEYS}


def floors(ep: Path, who: str = '') -> dict:
    """Sàn tư liệu thật hiệu lực của tập (luật cứng 1): config v3.video_min_*, đè bằng ô floor_override của status.yaml nếu có và
    hợp lệ (Sếp quyết riêng tập, vd E005 Apollo 11 >65%, Sếp quyết 2026-12-06). Trả {video_min_total, video_min_first6,
    video_min_window, by}; `by` rỗng khi dùng sàn chung. Có `who` (tên script) thì khi dùng sàn riêng in một dòng và ghi log tập
    (mỗi bộ sàn ghi một lần). Ô không hợp lệ thì bỏ qua, in cảnh báo, giữ sàn chung."""
    K = CFG.get('v3', {})
    out = {k: float(K[k]) for k in FLOOR_KEYS}
    out['by'] = ''
    ov = status(ep).get('floor_override') if (Path(ep) / 'status.yaml').exists() else None
    if not ov:
        return out
    bad = floor_problem(ov)
    if bad:
        print(f'CẢNH BÁO {code_of(ep)}: {bad}; dùng sàn chung (status.py floor <mã> ... --reason "Sếp quyết ...")', file=sys.stderr)
        return out
    out.update({k: float(ov[k]) for k in FLOOR_KEYS if ov.get(k) is not None})
    out['by'] = str(ov['by'])
    if who:
        line = (f'sàn tư liệu thật riêng của tập ({who}): cả tập {out["video_min_total"]:.0%}, 6 phút đầu '
                f'{out["video_min_first6"]:.0%}, mỗi đoạn 6 phút sau {out["video_min_window"]:.0%} (sàn chung '
                f'{K["video_min_total"]:.0%}/{K["video_min_first6"]:.0%}/{K["video_min_window"]:.0%}); {out["by"]}')
        print(line)
        logp = Path(ep) / 'log.md'
        if line not in (logp.read_text(encoding='utf-8') if logp.exists() else ''):
            log(ep, line)
    return out


# Sàn tư liệu thật tính cả ảnh/tài liệu gốc có chuyển động camera (Sếp chốt 2026-12-06, mọi tập đang làm và về sau).
# Cảnh clip (video tư liệu) cộng như cũ. Cảnh still/doc chỉ cộng khi chắc là ảnh chụp / trang tài liệu gốc đúng vật, đúng năm
# và máy có chuyển động trên đó; không chắc thì không cộng. Không bao giờ cộng: sa bàn (kể cả dựng từ ảnh thật cắt nền),
# minh họa, đồ họa, ảnh 9router/AI (images.yaml), thẻ chữ, ảnh đứng yên (motion "none").
ARCHIVE_STILL_KINDS = ('still', 'doc')
ARCHIVE_FOOT_KINDS = ('image', 'doc')  # footage.yaml kind của ảnh chụp / trang tài liệu gốc
ARCHIVE_FOOT_NOT = ('cutout', 'nasa3d', 'simulation', 'artwork', 'illustration', 'render', 'ai')  # cờ footage.yaml: không phải ảnh gốc


def archive_still_problem(plan_scene: dict, foot: dict, imgs: dict | None = None) -> str:
    """Lý do cảnh still/doc KHÔNG được cộng vào sàn tư liệu thật, hoặc '' nếu được cộng. Trường edl `archival`:
    không khai = máy tự xét theo quy tắc dưới; `false` = không cộng (vd ảnh vẽ khái niệm của NASA, sơ đồ dựng sau);
    `true` = người lập khẳng định là ảnh/tài liệu gốc, nhưng vẫn phải qua mọi điều kiện cứng (không đè được)."""
    s = plan_scene or {}
    if s.get('kind') not in ARCHIVE_STILL_KINDS:
        return f'loại cảnh {s.get("kind")} không phải ảnh/tài liệu'
    if s.get('archival') is False:
        return 'edl khai archival: false'
    ref = s.get('src') or s.get('img')
    if ref in (imgs or {}) and ref not in (foot or {}):
        return f'{ref} ở images.yaml (ảnh AI/9router/cắt nền), không phải tư liệu gốc'
    f = (foot or {}).get(ref)
    if not f:
        return f'{ref} không có trong footage.yaml'
    fk = f.get('kind')
    if fk not in ARCHIVE_FOOT_KINDS:
        return f'{ref} footage kind "{fk}" không phải image/doc'
    bad = [k for k in ARCHIVE_FOOT_NOT if f.get(k)]
    if bad or s.get('simulation'):
        return f'{ref} khai {", ".join(bad) or "simulation"} (không phải ảnh gốc)'
    if s.get('stand_in'):
        return 'hình đứng thay (khác vật hoặc khác năm)'
    if s.get('kind') == 'still' and (s.get('motion') or 'in') == 'none':
        return 'ảnh tĩnh không chuyển động camera (motion "none")'
    return ''  # doc luôn có máy đẩy chậm (Scenes.tsx Doc); still mặc định motion "in"


def real_archive_seconds(scenes: list, plan: dict, foot: dict, imgs: dict | None, end: float,
                         w0: float = 0.0, w1: float | None = None) -> tuple:
    """(giây video tư liệu, giây ảnh/tài liệu gốc có chuyển động) trong [w0, min(w1, end)) của episode.json scenes.
    plan: {id: cảnh edl.json}. Tổng hai số là phần tư liệu thật tính sàn (luật cứng 1)."""
    hi = end if w1 is None else min(w1, end)
    vid = arc = 0.0
    for s in scenes:
        d = max(0.0, min(s['end'], hi) - max(s['start'], w0))
        if d <= 0:
            continue
        if s['kind'] == 'clip':
            vid += d
        elif s['kind'] in ARCHIVE_STILL_KINDS and not archive_still_problem({**(plan.get(s['id']) or {}), 'kind': s['kind']}, foot, imgs):
            arc += d
    return vid, arc


SPEED_RANGE = (0.25, 4.0)  # tốc độ phát cảnh clip (edl.json scene.speed); vd phim 16 mm quét 2× phát 0,5× (E005 F01, F03)


def clip_speed(c: dict) -> float:
    """Tốc độ phát của cảnh clip (mặc định 1). prep_assets.py cắt từ nguồn need = dur × speed rồi setpts=PTS/speed."""
    v = c.get('speed')
    return 1.0 if v is None else float(v)


def speed_problem(v) -> str:
    """Lý do giá trị speed của cảnh không hợp lệ, hoặc ''."""
    if v is None:
        return ''
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return f'speed {v!r} phải là số'
    if not SPEED_RANGE[0] <= float(v) <= SPEED_RANGE[1]:
        return f'speed {v} ngoài khoảng {SPEED_RANGE[0]}-{SPEED_RANGE[1]}'
    return ''


def src_span(c: dict) -> tuple[float, float]:
    """Khoảng nguồn (giây trong file gốc) mà cảnh clip dùng: in .. in + dur × speed, khớp cách prep_assets.py cắt.
    `dur` là thời lượng trên dòng thời gian của tập (cuts.json); với speed 0,5 cảnh 4 s chỉ lấy 2 s nguồn."""
    t0 = float(c['in'])
    return t0, t0 + float(c['dur']) * clip_speed(c)


def v4(ep: Path) -> bool:
    """Luồng v4 áp từ tập v4.from (E006). Tập cũ giữ luật máy cũ (luật cứng 16)."""
    return ep_num(ep) >= int((CFG.get('v4') or {}).get('from', 10 ** 6))


def v52(ep: Path) -> bool:
    """Tối ưu tốc độ + QC v5.2 Final (Sếp duyệt F1-F10, 2026-12-09): áp từ v52.from (E008); không đụng E006/E007."""
    return ep_num(ep) >= int((CFG.get('v52') or {}).get('from', 8))


def v53(ep: Path) -> bool:
    """Luật phân vai & tốc độ cố định v5.3 (Sếp duyệt 2026-12-11): áp từ v53.from (E010+); không đụng E009 đang chạy.
    Tập giả E9xx áp từ E910 (900 + from) để giữ nguyên các bài thử cũ E900–E909; có thể bật/tắt rõ bằng `v53: true|false` trong status.yaml."""
    v = status(Path(ep)).get('v53')
    if isinstance(v, bool):
        return v
    frm = int((CFG.get('v53') or {}).get('from', 10))
    n = ep_num(ep)
    return (n >= 900 + frm) if n >= 900 else (n >= frm)


def v54(ep: Path) -> bool:
    """Gói tối ưu v5.4 — Bản Thuần Opus (Sếp chốt 2026-12-13, áp từ E011+): giữ 100% tay Opus 5.5 Medium cho 11 vai sáng tạo,
    cấm tự đổi model dự phòng khi chạm weekly limit Claude, chuyển ban-dich-vi.md sang Gemini 4 Neon Low ("Neon Light").
    Tập giả E9xx áp từ E911 (900 + from); có thể bật/tắt rõ bằng `v54: true|false` trong status.yaml."""
    v = status(Path(ep)).get('v54')
    if isinstance(v, bool):
        return v
    frm = int((CFG.get('v54') or {}).get('from', 11))
    n = ep_num(ep)
    return (n >= 900 + frm) if n >= 900 else (n >= frm)



def cards59(ep: Path) -> bool:
    """Đồ họa & thẻ v5.9 (Sếp duyệt 2026-12-09; card-rules mục 8): thẻ Cấp 1 hook ≤ 7,0 s, thẻ Cấp 2 Mono 38 đáy 104 px hiện 3-6 s,
    thanh chương đáy 40 px, chú thích kỹ thuật Callout / khung 4 góc thay chữ đặt tay và vòng nét đứt, kiểm va chạm mặt nạ.
    Áp mặc định từ v59.from / cards59_from (DE: E008, EN: E001); tập cũ bật chọn qua `cards59: true` trong status.yaml."""
    v = status(Path(ep)).get('cards59')
    if isinstance(v, bool):
        return v
    frm = CFG.get('cards59_from')
    if frm is None:
        frm = (CFG.get('v59') or {}).get('from', 10 ** 6)
    return ep_num(ep) >= int(frm)


def v59_dur(text: str, kind: str = 'card') -> float:
    """Thời lượng tự tính của thẻ v5.9: base + ký tự / cps, kẹp trong khoảng của loại thẻ (card: 3-6 s, hero: 3,5-6 s)."""
    V = CFG.get('v59') or {}
    lo, hi = V.get('hero_dur' if kind == 'hero' else 'card_dur', [3.0, 6.0])
    base = float(V.get('hero_dur_base' if kind == 'hero' else 'card_dur_base', 2.0))
    return round(max(float(lo), min(float(hi), base + len(text or '') / float(V.get('card_cps', 15)))), 2)


def machine_state() -> dict:
    """RAM trống (gồm bộ nhớ có thể lấy lại), swap đã dùng, ổ trống của thư mục tập. Chỉ macOS; máy khác trả None."""
    out = {'ram_free_gb': None, 'swap_used_gb': None, 'pressure': None, 'disk_free_gb': round(shutil.disk_usage(EPISODES if EPISODES.exists() else ROOT).free / 2 ** 30, 1)}
    try:
        vm = subprocess.run(['vm_stat'], capture_output=True, text=True, timeout=5).stdout
        page = int(re.search(r'page size of (\d+)', vm).group(1))
        pages = {k: int(v) for k, v in re.findall(r'^(Pages [a-z ]+):\s+(\d+)\.', vm, re.M)}
        free = pages.get('Pages free', 0) + pages.get('Pages inactive', 0) + pages.get('Pages speculative', 0) + pages.get('Pages purgeable', 0)
        out['ram_free_gb'] = round(free * page / 2 ** 30, 1)
        sw = subprocess.run(['sysctl', '-n', 'vm.swapusage'], capture_output=True, text=True, timeout=5).stdout
        m = re.search(r'used = ([\d.]+)M', sw)
        out['swap_used_gb'] = round(float(m.group(1)) / 1024, 1) if m else None
        import heavy_slots  # noqa: PLC0415  v1.7.2: mức áp lực bộ nhớ macOS (1 bình thường, 2 vàng, 4 đỏ)
        out['pressure'] = heavy_slots.pressure_level()
    except (OSError, AttributeError, subprocess.SubprocessError, ValueError):
        pass
    return out


def heavy_lock_path() -> Path:
    """Trả đường dẫn khóa việc nặng dùng chung. Luôn bảo đảm ~/.raumzeugen/heavy.lock tồn tại trước rồi mới symlink
    ~/.space-studio/locks/heavy.lock sang đó, để DE và EN chắc chắn dùng chung đúng 1 file vật lý duy nhất."""
    if os.environ.get('RZ_HEAVY_LOCK'):
        return Path(os.environ['RZ_HEAVY_LOCK'])
    legacy = Path.home() / '.raumzeugen' / 'heavy.lock'
    p = Path.home() / '.space-studio' / 'locks' / 'heavy.lock'
    try:
        legacy.parent.mkdir(parents=True, exist_ok=True)
        if not legacy.exists():
            legacy.touch(exist_ok=True)
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.is_symlink():
            if p.exists() and p.resolve() != legacy.resolve():
                p.unlink()
            if not p.exists():
                p.symlink_to(legacy)
        return p
    except OSError:
        return legacy if legacy.exists() else p


def asset_lib_lock_path() -> Path:
    if os.environ.get('RZ_ASSET_LIB_LOCK'):
        return Path(os.environ['RZ_ASSET_LIB_LOCK'])
    return Path.home() / '.space-studio' / 'locks' / 'asset_lib.lock'


def _holder_paths() -> list[Path]:
    lp = heavy_lock_path()
    cands = [lp.resolve().with_suffix('.holder.json'), lp.with_suffix('.holder.json')]
    if not os.environ.get('RZ_HEAVY_LOCK'):
        cands.append(Path.home() / '.raumzeugen' / 'heavy.holder.json')
    out: list[Path] = []
    seen: set[str] = set()
    for c in cands:
        key = str(c)
        if key not in seen:
            seen.add(key)
            out.append(c)
    return out


def _repo_worktrees(repo: Path) -> list[Path]:
    """Liệt kê mọi worktree của repo (qua git worktree list --porcelain); không phải repo git thì trả [repo]."""
    out: list[Path] = []
    try:
        txt = subprocess.run(['git', '-C', str(repo), 'worktree', 'list', '--porcelain'],
                             capture_output=True, text=True, timeout=5).stdout
        for line in txt.splitlines():
            if line.startswith('worktree '):
                p = Path(line[9:].strip())
                if p.is_dir():
                    out.append(p)
    except (OSError, subprocess.SubprocessError):
        pass
    if not out and repo.is_dir():
        out.append(repo)
    return out


def _primary_heavy_procs(de_roots: list[Path]) -> str:
    """Kiểm tra tiến trình render/whisper/ffmpeg đang chạy thuộc worktree của kênh chính (bắt lượt render dài >15 phút)."""
    if not de_roots:
        return ''
    try:
        ps = subprocess.run(['ps', '-Ao', 'command='], capture_output=True, text=True, timeout=5).stdout.splitlines()
    except (OSError, subprocess.SubprocessError):
        return ''
    markers = [str(r) for r in de_roots] + [r.name for r in de_roots if r.name not in ('episodes', 'main', 'orca')]
    for line in ps:
        if any(tok in line for tok in ('render_chunks.mjs', 'whisper_words.py', 'core/scripts/render.py', 'core/scripts/voice.py')):
            if any(m in line for m in markers):
                return f'kênh chính đang chạy tiến trình nặng ({line.strip()[:80]})'
    return ''


def primary_channel_busy(holder: dict | None = None, de_roots: list[Path] | None = None,
                         check_procs: bool = True, now_ts: float | None = None) -> str:
    """Priority Yield (100% read-only): nếu kênh hiện tại là secondary (vd EN), kiểm tra:
    1) heavy_holder() trên cả đường dẫn đã resolve (~/.raumzeugen/heavy.holder.json) lẫn ~/.space-studio/locks/;
    2) tiến trình render/whisper/voice đang chạy thuộc các worktree DE;
    3) toàn bộ worktree của DE (qua `git worktree list --porcelain`), không bỏ sót lượt render dài (>15 phút)."""
    if PROFILE.get('priority') != 'secondary':
        return ''
    h = heavy_holder() if holder is None else holder
    if h and h.get('root'):
        try:
            if Path(str(h['root'])).resolve() != ROOT.resolve():
                return f"kênh chính đang giữ heavy.lock ({h.get('what')} {h.get('ep')})"
        except OSError:
            if str(h.get('root')) != str(ROOT):
                return f"kênh chính đang giữ heavy.lock ({h.get('what')} {h.get('ep')})"
    if de_roots is None:
        raw_roots = PROFILE.get('yield_to_roots') or []
        if not raw_roots:
            de_default = HUB / 'projects' / 'youtube' / '8. niche Raumfahrt'
            if de_default.exists() and de_default.resolve() != ROOT.resolve():
                raw_roots = [str(de_default)]
        scan_roots: list[Path] = []
        seen_r: set[str] = set()
        for r in raw_roots:
            for wt in _repo_worktrees(Path(r)):
                key = str(wt.resolve())
                if key not in seen_r and wt.resolve() != ROOT.resolve():
                    seen_r.add(key)
                    scan_roots.append(wt)
    else:
        scan_roots = [Path(r) for r in de_roots if Path(r).is_dir()]
    if check_procs:
        pbusy = _primary_heavy_procs(scan_roots)
        if pbusy:
            return pbusy
    now_t = time.time() if now_ts is None else float(now_ts)
    for rp in scan_roots:
        ep_root = rp / 'episodes'
        if not ep_root.is_dir():
            continue
        for st_p in sorted(ep_root.glob('E[0-9][0-9][0-9]_*/status.yaml')):
            try:
                age_s = now_t - st_p.stat().st_mtime
                st = load_yaml(st_p) or {}
            except Exception:  # noqa: BLE001
                continue
            step = str(st.get('step') or '')
            if st.get('can_sep') or step.startswith(('trong-kho', 'da-dang')):
                continue
            # Bước nặng đang hoạt động: kiểm thêm lượt chấm sống (review_lock) hoặc cửa sổ 4 giờ (không bỏ sót render dài >15p)
            if re.match(r'^(4[acde]|render)', step):
                if age_s <= 4 * 3600 or active_reviews(st_p.parent):
                    return f"kênh chính ({rp.name}) đang ở bước nặng {st_p.parent.name[:4]} ({step})"
    return ''


def heavy_holders() -> list[dict]:
    """Mọi việc đang giữ slot nặng (v1.7.2): [{slot, pid, what, ep, ts, ...}]."""
    import heavy_slots  # noqa: PLC0415
    snap = heavy_slots.snapshot(heavy_slots.settings((CFG.get('v4') or {}).get('heavy') or {}),
                                measure_fn=lambda: {'ram_free_gb': None, 'pressure': None})
    return [{'slot': r['slot'], **(r['holder'] or {'what': '? (lõi cũ, không ghi holder)'})} for r in snap['slots'] if r['held']]


def heavy_holder() -> dict | None:
    for p in _holder_paths():
        h = load_json(p, None) if p.exists() else None
        if not h:
            continue
        if h.get('pid'):
            try:
                os.kill(int(h['pid']), 0)
                return h
            except (OSError, ValueError):
                continue
        return h
    return None


def heavy_ready(st: dict | None = None) -> str:
    """'' khi máy đủ chỗ cho một việc nặng; ngược lại là lý do phải chờ (ngưỡng ở config v4.heavy)."""
    k = (CFG.get('v4') or {}).get('heavy') or {}
    st = st or machine_state()
    why = []
    if st.get('ram_free_gb') is not None and st['ram_free_gb'] < k.get('ram_free_min_gb', 2.0):
        why.append(f"RAM trống {st['ram_free_gb']} GB < {k.get('ram_free_min_gb', 2.0)}")
    if st.get('swap_used_gb') is not None and st['swap_used_gb'] > k.get('swap_max_gb', 8.0):
        why.append(f"swap {st['swap_used_gb']} GB > {k.get('swap_max_gb', 8.0)}")
    if st['disk_free_gb'] < k.get('disk_free_min_gb', 10):
        why.append(f"ổ trống {st['disk_free_gb']} GB < {k.get('disk_free_min_gb', 10)}")
    return '; '.join(why)


def disk_block(free_gb: float, k: dict, what: str) -> None:
    """A9 sau B7 (Sếp duyệt 2026-12-08: được xóa media sớm hơn 12 giờ khi Drive đã đối chiếu md5 và ổ dưới 30 GB;
    hạ ngưỡng chặn cứng từ 20 GB xuống 10 GB, áp ngay cả E006 và E007): đã có đường dọn, nên sau khi tự dọn mà ổ vẫn
    dưới v4.heavy.disk_free_min_gb (10) thì chặn cứng việc nặng, không chờ rồi chạy cố."""
    lim = k.get('disk_free_min_gb', 10)
    if free_gb < lim:
        raise SystemExit(f'hàng đợi nặng: ổ trống {free_gb} GB < {lim} GB sau khi tự dọn media, không chạy {what}. Dọn ổ '
                         '(deliver.py --purge-due ở mọi worktree, prune.py) rồi chạy lại; vẫn đầy thì báo MrBeast')


@contextlib.contextmanager
def heavy_slot(what: str, ep_code: str = ''):
    """Giữ một slot việc nặng TOÀN MÁY trong lúc chạy (V12; v1.7.2: tối đa 2 slot, RAM ≥ 2 GB, áp lực bình thường,
    đêm 1 tập — scripts/heavy_slots.py). Lồng nhau (RZ_HEAVY_HELD) thì không lấy lại. Chờ quá hạn thì thoát mã 76."""
    if os.environ.get('RZ_HEAVY_HELD'):
        yield
        return
    import heavy_slots  # noqa: PLC0415
    k = (CFG.get('v4') or {}).get('heavy') or {}
    t0 = time.time()
    wait_max = k.get('wait_max_min', 60) * 60
    # Priority Yield (kênh phụ nhường kênh chính DE, read-only)
    said_yield = False
    while (pwhy := primary_channel_busy()) and time.time() - t0 < wait_max:
        if not said_yield:
            print(f'hàng đợi nặng (Priority Yield): nhường kênh chính ({pwhy})', flush=True)
            said_yield = True
        time.sleep(k.get('poll_s', 15))
    if machine_state()['disk_free_gb'] < k.get('disk_low_gb', 30):  # A9: ổ thấp thì dọn media đến hạn trước khi chạy việc nặng
        try:
            import doctor  # noqa: PLC0415
            doctor.auto_purge()
        except Exception as e:  # noqa: BLE001  dọn hỏng không chặn việc
            print(f'tự dọn media lỗi: {e}', flush=True)
    disk_block(machine_state()['disk_free_gb'], k, what)

    def _measure() -> dict:
        ms = machine_state()
        return {'ram_free_gb': ms.get('ram_free_gb'), 'pressure': ms.get('pressure')}

    def _swap_disk() -> str:  # RAM và áp lực do heavy_slots kiểm; ở đây chỉ còn swap + ổ
        ms = machine_state()
        return heavy_ready({**ms, 'ram_free_gb': None})

    with heavy_slots.acquire(what, ep_code, channel=str(PROFILE.get('channel_id') or ROOT.name), root=str(ROOT),
                             cfg_heavy=k, measure_fn=_measure, extra_check=_swap_disk):
        waited_s = time.time() - t0
        if waited_s >= 30:  # F9 v5.2: ghi phút chờ hàng đợi nặng vào log.md của tập
            wmin = round(waited_s / 60, 1)
            print(f'hàng đợi nặng: đã chờ {wmin} phút trước khi chạy {what}', flush=True)
            if ep_code:
                hits = sorted(EPISODES.glob(f'{str(ep_code).split("_")[0].upper()}_*')) + sorted(EPISODES.glob(str(ep_code).split('_')[0].upper()))
                if hits and hits[0].is_dir():
                    log(hits[0], f'heavy_slot ({what}): chờ hàng đợi nặng {wmin} phút')
        os.environ['RZ_HEAVY_HELD'] = '1'
        try:
            yield
        finally:
            os.environ.pop('RZ_HEAVY_HELD', None)


def heavy_max_slots() -> int:
    """Số slot việc nặng toàn máy hiện hành (env SS_HEAVY_MAX_SLOTS > <state>/config.yaml > config v4.heavy.max_slots > 2)."""
    import heavy_slots  # noqa: PLC0415
    return heavy_slots.settings((CFG.get('v4') or {}).get('heavy') or {})['max_slots']


def render_concurrency() -> int | None:
    """Số luồng Remotion: ban ngày ít (agent đang chạy, RAM 16 GB), ban đêm nhiều. Không vào mã băm cảnh."""
    k = (CFG.get('v4') or {}).get('render_concurrency') or {}
    if not k:
        return None
    h = dt.datetime.now().hour
    a, b = k.get('night_hours', [0, 7])
    return k.get('night') if a <= h < b else k.get('day')


_term_to_exit()  # mọi script nhập rz: kill (SIGTERM) thì dọn tiến trình con agy/codex/ffmpeg trước khi thoát
