"""Nạp gói Handoff Pack (DE → EN) vào thư mục tập EN, gắn [BEAT_XX] và phân loại `oton.lang` (Final v7.0 Phụ lục C).

  .venv/bin/python core/scripts/adaptation/import_pack.py --pack /tmp/handoff_E011 --ep E001

Chức năng:
1. Kiểm MD5 từ `manifest.json` (nếu có).
2. Chép `footage.yaml`, `media/oton/`, `media_used/` -> `media/raw/`, `saban_assets/` -> `media/img/`.
3. Tách kịch bản DE (`script.de.md`) thành các nhịp `[BEAT_01]`, `[BEAT_02]`... ghi vào `adaptation/beats.yaml` và
   `adaptation/source_script_beats.md` kèm ánh xạ cảnh DE trong `edl.json` theo `beat_id` để Opus viết lại kịch bản EN
   giữ nguyên mốc neo `[BEAT_XX]`.
4. Phân loại `oton.lang` cho từng mục trong `oton.yaml`:
   - `en_archival`: băng ghi âm gốc NASA / sứ mệnh tiếng Anh lưu trữ → giữ phụ đề EN sạch + `who`.
   - `en_hd`: phỏng vấn / âm thanh tiếng Anh hiện đại rõ → chỉ `who_max` (không phụ đề kín).
   - `non_en`: tiếng Đức / Nga / ngôn ngữ khác → giữ tối đa ≤ 8 giây câu lịch sử hoặc đánh dấu chuyển tường thuật.
   Chặn nếu `en_archival`/`en_hd` thiếu `transcript_orig` (cấm dịch ngược từ phụ đề Đức).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import rz  # noqa: E402

OTON_LANGS = ('en_archival', 'en_hd', 'non_en')


def _md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def classify_oton_lang(oid: str, entry: dict, foot_entry: dict | None = None) -> str:
    """Phân loại `oton.lang` (en_archival | en_hd | non_en) từ metadata oton.yaml + footage.yaml."""
    explicit = str(entry.get('lang') or '').strip().lower()
    if explicit in OTON_LANGS:
        return explicit
    blob = ' '.join(str(x or '') for x in (
        entry.get('source'), entry.get('who'), entry.get('note'), entry.get('transcript_orig'),
        (foot_entry or {}).get('archive'), (foot_entry or {}).get('credit'), (foot_entry or {}).get('source'),
        (foot_entry or {}).get('title'), (foot_entry or {}).get('lang'),
    )).lower()
    if any(k in blob for k in ('russian', 'russisch', 'soviet', 'roskosmos', 'german', 'deutsch', 'bundesarchiv', 'dlr', 'non_en')):
        if not any(k in blob for k in ('nasa', 'houston', 'apollo', 'gemini', 'shuttle', 'capcom', 'english')):
            return 'non_en'
    if any(k in blob for k in ('interview', 'podcast', 'hd_audio', 'en_hd', 'modern')):
        return 'en_hd'
    return 'en_archival'


ANCHOR_BASE_RE = re.compile(r'^(o\d+|ch\d\d_\d+|ch\d\d)(?=$|[:$+-])')


def _scene_anchor_base(at_val) -> str:
    """Tách mã đoạn/tiếng gốc/chương từ mốc `at` (hỗ trợ cả ch00_1-0.80, o01$, ch01_2:Wort#2, ch01)."""
    s = str(at_val or '').strip()
    m = ANCHOR_BASE_RE.match(s)
    return m.group(1) if m else ''


def build_beats(script_de_text: str, edl_de: dict) -> tuple[list[dict], str]:
    """Gắn `[BEAT_01]`, `[BEAT_02]`... cho từng seg/oton trong script.de.md và nối ĐỦ mọi scene DE tương ứng
    (không bỏ sót ch00_1-0.80, o01$, mốc đầu chương chNN, hay cảnh mốc số)."""
    sc = rz.parse_script(script_de_text)
    scenes = list((edl_de or {}).get('scenes') or [])
    beats: list[dict] = []
    md_lines = ['# Source DE Script with [BEAT_XX] Anchors (DE → EN Adaptation)', '']
    idx = 0
    anchor_to_beat_idx: dict[str, int] = {}
    ch_first_beat: dict[str, int] = {}

    for ch in sc['chapters']:
        if ch['num'] > 0:
            md_lines.append(f"\n[KAPITEL: {ch['title']}]\n")
        for it in ch['items']:
            if it['type'] == 'pause':
                continue
            idx += 1
            bid = f'BEAT_{idx:02d}'
            anchor = it['id']
            b_pos = len(beats)
            anchor_to_beat_idx[anchor] = b_pos
            ch_first_beat.setdefault(ch['id'], b_pos)
            if it['type'] == 'seg':
                text = rz.seg_text(it)
                beats.append({
                    'beat_id': bid,
                    'chapter': ch['id'],
                    'type': 'seg',
                    'de_seg_id': anchor,
                    'de_text': text,
                    'de_scenes': [],
                })
                md_lines.append(f'[{bid}] ({anchor})')
                md_lines.append(text)
                md_lines.append('')
            elif it['type'] == 'oton':
                beats.append({
                    'beat_id': bid,
                    'chapter': ch['id'],
                    'type': 'oton',
                    'oton_id': anchor,
                    'de_scenes': [],
                })
                md_lines.append(f'[{bid}] [O-TON {anchor}]')
                md_lines.append('')

    # Gán mọi cảnh DE vào đúng beat theo thứ tự (kể cả ch00_1-0.80, o01$, chNN, hoặc cảnh không khớp mốc -> bám beat gần nhất)
    last_b = 0
    for s in scenes:
        sid = s.get('id')
        if not sid or not beats:
            continue
        base = _scene_anchor_base(s.get('at'))
        if base in anchor_to_beat_idx:
            b_idx = anchor_to_beat_idx[base]
        elif base in ch_first_beat:
            b_idx = ch_first_beat[base]
        elif s.get('ch') and s['ch'] in ch_first_beat:
            b_idx = ch_first_beat[s['ch']]
        else:
            b_idx = last_b
        beats[b_idx]['de_scenes'].append(sid)
        last_b = b_idx
    return beats, '\n'.join(md_lines).rstrip() + '\n'


def import_handoff_pack(pack_dir: Path, ep: Path, strict_transcript: bool = False) -> dict:
    pack_dir = Path(pack_dir).resolve()
    ep = Path(ep).resolve()
    if not pack_dir.is_dir():
        sys.exit(f'không thấy thư mục Handoff Pack: {pack_dir}')

    # 1. Xác minh MD5 nếu có manifest.json
    man = rz.load_json(pack_dir / 'manifest.json', {}) or {}
    bad_md5 = []
    for rel, want in (man.get('files_md5') or {}).items():
        fp = pack_dir / rel
        if not fp.exists() or _md5_file(fp) != want:
            bad_md5.append(rel)
    if bad_md5:
        sys.exit(f'Handoff Pack hỏng / sai MD5: {", ".join(bad_md5[:10])}')

    # 2. Chép footage.yaml và media
    foot_src = pack_dir / 'footage.yaml'
    foot = (yaml.safe_load(foot_src.read_text(encoding='utf-8')) or {}) if foot_src.exists() else {}
    if foot_src.exists():
        shutil.copy2(foot_src, ep / 'footage.yaml')
    if (pack_dir / 'images.yaml').exists():
        shutil.copy2(pack_dir / 'images.yaml', ep / 'images.yaml')
    ep_facts = ep / 'facts.md'
    if (pack_dir / 'facts.md').exists() and (not ep_facts.exists() or not ep_facts.read_text(encoding='utf-8').strip()):
        shutil.copy2(pack_dir / 'facts.md', ep_facts)

    if (pack_dir / 'media' / 'oton').is_dir():
        (ep / 'media' / 'oton').mkdir(parents=True, exist_ok=True)
        for p in sorted((pack_dir / 'media' / 'oton').rglob('*')):
            if p.is_file():
                dst = ep / 'media' / 'oton' / p.relative_to(pack_dir / 'media' / 'oton')
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dst)

    if (pack_dir / 'media_used').is_dir():
        mu_root = pack_dir / 'media_used'
        for p in sorted(mu_root.rglob('*')):
            if not p.is_file():
                continue
            rel = p.relative_to(mu_root)
            dst = (ep / rel) if len(rel.parts) > 1 else (ep / 'media' / 'raw' / p.name)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)

    if (pack_dir / 'saban_assets').is_dir():
        (ep / 'media' / 'img').mkdir(parents=True, exist_ok=True)
        for p in sorted((pack_dir / 'saban_assets').glob('*')):
            if p.is_file():
                shutil.copy2(p, ep / 'media' / 'img' / p.name)

    # 3. Chép nguyên bản DE sang adaptation/ và gắn [BEAT_XX]
    ad_dir = ep / 'adaptation'
    ad_dir.mkdir(parents=True, exist_ok=True)
    for fn in ('script.de.md', 'edl.json', 'manifest.json'):
        if (pack_dir / fn).exists():
            shutil.copy2(pack_dir / fn, ad_dir / f'source_{fn}')

    de_script = (pack_dir / 'script.de.md').read_text(encoding='utf-8') if (pack_dir / 'script.de.md').exists() else ''
    de_edl = rz.load_json(pack_dir / 'edl.json', {}) or {}
    beats, beats_md = build_beats(de_script, de_edl)
    rz.save_yaml(ad_dir / 'beats.yaml', {'direction': 'DE->EN', 'source_episode': man.get('source_episode', ''), 'beats': beats})
    (ad_dir / 'source_script_beats.md').write_text(beats_md, encoding='utf-8')

    # 4. Phân loại oton.yaml và áp quy tắc transcript_orig
    oton_src = pack_dir / 'oton.yaml'
    oton_in = (yaml.safe_load(oton_src.read_text(encoding='utf-8')) or {}) if oton_src.exists() else {}
    oton_out = {}
    missing_orig = []
    for oid, o in oton_in.items():
        if not isinstance(o, dict):
            continue
        item = dict(o)
        f_ent = foot.get(item.get('src')) if isinstance(foot, dict) else None
        olang = classify_oton_lang(str(oid), item, f_ent)
        item['lang'] = olang
        orig = str(item.get('transcript_orig') or '').strip()
        if olang == 'en_archival':
            item['subtitle_mode'] = 'en_clean'
            if orig:
                item['sub'] = orig
            else:
                item['sub'] = ''
                missing_orig.append(str(oid))
        elif olang == 'en_hd':
            item['subtitle_mode'] = 'who_max'
            if orig:
                item['sub'] = orig
            else:
                missing_orig.append(str(oid))
        else:  # non_en
            item['subtitle_mode'] = 'non_en_cap_8s'
            dur = float(item.get('dur') or 0)
            if dur > 8.0:
                item['en_action'] = 'trim_to_8s_or_narrate'
                item['dur_original_de'] = dur
                item['dur'] = 8.0
        oton_out[oid] = item

    if strict_transcript and missing_orig:
        sys.exit(f'CHẶN: O-Ton tiếng Anh thiếu transcript_orig (cấm dịch ngược từ phụ đề DE): {", ".join(missing_orig)}')

    rz.save_yaml(ep / 'oton.yaml', oton_out)
    rz.log(ep, f'import_pack (DE→EN): nạp từ {pack_dir.name}, {len(beats)} beats, {len(oton_out)} O-Ton'
           + (f'; thiếu transcript_orig: {", ".join(missing_orig)}' if missing_orig else ''))
    return {
        'episode': ep.name,
        'beats_count': len(beats),
        'oton_count': len(oton_out),
        'oton_langs': {k: v['lang'] for k, v in oton_out.items()},
        'missing_transcript_orig': missing_orig,
        'beats_file': str(ad_dir / 'beats.yaml'),
    }


def main():
    ap = argparse.ArgumentParser(description='Nạp Handoff Pack DE → EN vào tập EN')
    ap.add_argument('--pack', required=True, help='thư mục Handoff Pack đã xuất')
    ap.add_argument('--ep', required=True, help='mã tập EN hoặc đường dẫn thư mục tập EN')
    ap.add_argument('--strict-transcript', action='store_true', help='chặn cứng nếu O-Ton tiếng Anh thiếu transcript_orig')
    a = ap.parse_args()
    ep = rz.episode_dir(a.ep)
    res = import_handoff_pack(Path(a.pack), ep, strict_transcript=a.strict_transcript)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
