"""Beat-ID Anchored EDL Auto-Remap chiều DE → EN + 4 khóa hình-nhịp cứng + Post-Trim Gate (Final v7.0 Phụ lục C).

  .venv/bin/python core/scripts/adaptation/edl_auto_remap.py E001 [--align] [--dry-run]

Quy trình:
1. Đọc `adaptation/beats.yaml`, `adaptation/source_edl.json`, kịch bản EN (`script.en.md` có mốc `[BEAT_XX]`),
   `oton.yaml`, `footage.yaml`, `images.yaml` và mốc từng từ `voice/*.words.json` (tùy chọn `--align` gọi
   `mlx-whisper` giữ `~/.space-studio/locks/heavy.lock` với `RZ_WHISPER_LANG=en`).
2. Ghép các cảnh DE thuộc mỗi `[BEAT_XX]` sang thời lượng lời EN tương ứng của đúng Beat đó.
3. Áp 4 KHÓA HÌNH-NHỊP CỨNG:
   (1) O-Ton `1.00x` (`speed = 1.0`, `non_en` chặn trần ≤ 8,0 s);
   (2) Clip thật chặn trần `source_duration` (`in + dur * speed <= source_duration`);
   (3) Drop/Merge mọi cảnh `< 1.2 s` vào cảnh kề (không để nháy < 1,0 s);
   (4) Khóa sàn `infocard` (≥ 3,0 s, kẹp 3–6 s), `caption` (≥ 2,5 s), `sabaan`/`illus` (≥ 6,0 s).
4. Chạy **Post-Trim Gate** bắt buộc:
   - Sàn tư liệu thật ≥ 75% cả tập & ≥ 75% 6 phút đầu & ≥ 70% mỗi 6 phút sau (tôn trọng `floor_override`);
   - Có ≥ 1 cảnh sa bàn/minh họa chiều sâu bắt đầu trước `2:00` (`120 s`);
   - Hook `0–5 s` sạch (chuyển cảnh đầu trong `[5.0, 8.0]`, không thẻ/chữ che 0–5 s);
   - Thẻ Cấp 1 (`hero`) bắt đầu trong `5.0–7.0 s` (sau chuyển cảnh đầu ≥ `0.3 s`);
   - `0% SVG` (không `illus.method == 'a'`, không `illus.items`, mỗi `illus` có ≥ 1 lớp PNG chủ thể `role != 'bg'`).
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import rz  # noqa: E402

BEAT_RE = re.compile(r'\[(BEAT_\d+)\]')
MIN_SCENE_S = 1.2
INFOCARD_MIN_S = 3.0
INFOCARD_MAX_S = 6.0
CAPTION_MIN_S = 2.5
SABAAN_MIN_S = 6.0
NON_EN_OTON_MAX_S = 8.0


def align_en_voice(ep: Path) -> None:
    """Chạy mlx-whisper tiếng Anh cho các đoạn giọng thiếu .words.json dưới khóa heavy.lock."""
    vdir = ep / 'voice'
    if not vdir.is_dir():
        return
    todo = [p for p in sorted(vdir.glob('*.mp3')) if not (vdir / f'{p.stem}.words.json').exists()]
    if not todo:
        return
    py = rz.HUB / rz.CFG['paths']['whisper_python']
    if not py.exists():
        sys.exit(f'không thấy Python mlx-whisper tại {py}')
    env = {**os.environ, 'RZ_WHISPER_LANG': rz.whisper_lang()}
    with rz.heavy_slot('whisper-remap-en', rz.code_of(ep)):
        subprocess.run([str(py), '-I', str(rz.CORE / 'scripts' / 'whisper_words.py'),
                        rz.CFG['paths']['whisper_model'], str(vdir), *map(str, todo)], env=env, check=True)


def parse_en_beat_durations(ep: Path, oton: dict) -> dict[str, dict]:
    """Đọc script EN và tính thời lượng từng `[BEAT_XX]` theo voice/*.words.json (hoặc ước WPM nếu chưa TTS)."""
    sp = rz.script_path(ep)
    raw = sp.read_text(encoding='utf-8')
    sc = rz.parse_script(raw)
    wpm = float((rz.CFG.get('voice') or {}).get('words_per_min', 155))
    vdir = ep / 'voice'
    beats_en: dict[str, dict] = {}
    t_cursor = float((rz.CFG.get('timeline') or {}).get('lead_in', 0.8))
    seg_gap = float((rz.CFG.get('timeline') or {}).get('seg_gap', 0.45))

    for ch in sc['chapters']:
        for it in ch['items']:
            if it['type'] == 'seg':
                txt = rz.seg_text(it)
                m = BEAT_RE.search(txt)
                bid = m.group(1) if m else ''
                wj = rz.load_json(vdir / f"{it['id']}.words.json", {}) or {}
                words = wj.get('words') or []
                if words:
                    dur = float(words[-1].get('e', 0.0))
                else:
                    clean_words = BEAT_RE.sub('', txt).split()
                    dur = round(max(1.0, len(clean_words) / wpm * 60.0), 3)
                if bid:
                    beats_en[bid] = {
                        'beat_id': bid,
                        'type': 'seg',
                        'en_seg_id': it['id'],
                        'ch': ch['id'],
                        'start': round(t_cursor, 3),
                        'dur': round(dur, 3),
                    }
                t_cursor += dur + seg_gap
            elif it['type'] == 'oton':
                oid = it['id']
                o = (oton or {}).get(oid) or {}
                dur = float(o.get('dur') or 0.0)
                if o.get('lang') == 'non_en' and dur > NON_EN_OTON_MAX_S:
                    dur = NON_EN_OTON_MAX_S
                beats_en[f'OTON:{oid}'] = {
                    'beat_id': f'OTON:{oid}',
                    'type': 'oton',
                    'oton_id': oid,
                    'ch': ch['id'],
                    'start': round(t_cursor, 3),
                    'dur': round(dur, 3),
                }
                t_cursor += dur + float((rz.CFG.get('timeline') or {}).get('oton_pad', 0.35))
            elif it['type'] == 'pause':
                t_cursor += float(it.get('sec', 0.0))
    return beats_en


def apply_four_locks(scenes: list[dict], foot: dict, oton: dict) -> tuple[list[dict], list[str]]:
    """Áp 4 khóa hình-nhịp cứng trên danh sách cảnh có start/end (giây)."""
    notes: list[str] = []
    out = [copy.deepcopy(s) for s in scenes]

    # Khóa 1: O-Ton 1.00x & non_en <= 8.0s
    for s in out:
        at = str(s.get('at') or '')
        if at in (oton or {}):
            if s.get('speed') not in (None, 1, 1.0):
                notes.append(f"{s['id']}: ép O-Ton speed {s['speed']} -> 1.00x (Khóa 1)")
                s['speed'] = 1.0
            o = oton[at]
            dur = s['end'] - s['start']
            if o.get('lang') == 'non_en' and dur > NON_EN_OTON_MAX_S:
                notes.append(f"{s['id']}: cắt O-Ton non_en {dur:.2f}s -> {NON_EN_OTON_MAX_S:.1f}s (Khóa 1)")
                s['end'] = round(s['start'] + NON_EN_OTON_MAX_S, 3)

    # Khóa 2: Clip thật chặn trần source_duration
    for s in out:
        if s.get('kind') != 'clip':
            continue
        f_ent = (foot or {}).get(s.get('src')) or {}
        src_dur = float(f_ent.get('duration') or f_ent.get('dur') or 0.0)
        if src_dur > 0:
            t_in = float(s.get('in') or 0.0)
            spd = float(s.get('speed') or 1.0)
            dur = s['end'] - s['start']
            max_dur = max(0.0, (src_dur - t_in) / max(spd, 0.25))
            if dur > max_dur + 0.02 and max_dur > 0:
                notes.append(f"{s['id']}: chặn trần source_duration ({dur:.2f}s -> {max_dur:.2f}s, nguồn {src_dur:.2f}s, Khóa 2)")
                s['end'] = round(s['start'] + max_dur, 3)

    # Khóa 3: Drop/Merge cảnh < 1.2s vào cảnh liền kề
    merged: list[dict] = []
    for s in out:
        dur = round(s['end'] - s['start'], 3)
        if dur < MIN_SCENE_S and merged:
            notes.append(f"{s['id']}: gộp cảnh ngắn {dur:.2f}s (< {MIN_SCENE_S}s) vào {merged[-1]['id']} (Khóa 3)")
            merged[-1]['end'] = s['end']
        else:
            merged.append(s)
    # Nếu cảnh đầu < 1.2s và còn cảnh sau, gộp vào cảnh thứ 2
    if len(merged) >= 2 and (merged[0]['end'] - merged[0]['start']) < MIN_SCENE_S:
        notes.append(f"{merged[0]['id']}: gộp cảnh đầu ngắn vào {merged[1]['id']} (Khóa 3)")
        merged[1]['start'] = merged[0]['start']
        merged.pop(0)

    # Khóa 4: Sàn thời lượng infocard / caption / sabaan
    for i, s in enumerate(merged):
        dur = s['end'] - s['start']
        min_need = 0.0
        if s.get('kind') in ('sabaan', 'illus'):
            min_need = max(min_need, SABAAN_MIN_S)
        if isinstance(s.get('infocard'), dict):
            min_need = max(min_need, INFOCARD_MIN_S)
            ic_dur = float(s['infocard'].get('dur') or INFOCARD_MIN_S)
            s['infocard']['dur'] = round(max(INFOCARD_MIN_S, min(INFOCARD_MAX_S, ic_dur)), 2)
        if s.get('caption'):
            min_need = max(min_need, CAPTION_MIN_S)
        if min_need > 0 and dur < min_need:
            delta = round(min_need - dur, 3)
            if i + 1 < len(merged) and (merged[i + 1]['end'] - merged[i + 1]['start']) - delta >= MIN_SCENE_S:
                merged[i]['end'] = round(merged[i]['end'] + delta, 3)
                merged[i + 1]['start'] = merged[i]['end']
                notes.append(f"{s['id']}: nới sàn {dur:.2f}s -> {min_need:.2f}s (mượn từ {merged[i + 1]['id']}, Khóa 4)")
            else:
                notes.append(f"{s['id']}: cảnh báo không đủ chỗ nới sàn {min_need:.2f}s (hiện {dur:.2f}s, Khóa 4)")

    return merged, notes


def post_trim_gate(ep: Path, scenes: list[dict], foot: dict, imgs: dict) -> tuple[bool, list[str], dict]:
    """Post-Trim Gate bắt buộc (Final v7.0 Phụ lục C):
    1) >=75% tư liệu thật cả tập & 6p đầu, >=70% mỗi 6p sau (tôn trọng floor_override);
    2) >=1 sa bàn/minh họa chiều sâu bắt đầu trước 2:00 (120s);
    3) 0-5s hook sạch (chuyển cảnh đầu trong 5.0-8.0s, không hero/infocard trong 0-5s);
    4) thẻ Cấp 1 (hero) bắt đầu trong 5.0-7.0s (>= first_cut + 0.3s);
    5) 0% SVG (cấm illus.method='a' / illus.items / thiếu lớp PNG chủ thể role != 'bg')."""
    errs: list[str] = []
    if not scenes:
        return False, ['danh sách cảnh rỗng sau remap'], {}
    plan_by_id = {s['id']: s for s in scenes}
    total_end = max(s['end'] for s in scenes)
    fl = rz.floors(ep)

    def _ratio(w0: float, w1: float) -> float:
        span = max(0.001, min(w1, total_end) - w0)
        vid, arc = rz.real_archive_seconds(scenes, plan_by_id, foot, imgs, total_end, w0, w1)
        return (vid + arc) / span

    r_total = _ratio(0.0, total_end)
    r_first6 = _ratio(0.0, min(360.0, total_end))
    if r_total < fl['video_min_total']:
        errs.append(f"Post-Trim: sàn tư liệu thật cả tập {r_total:.1%} < {fl['video_min_total']:.0%}")
    if r_first6 < fl['video_min_first6']:
        errs.append(f"Post-Trim: sàn tư liệu thật 6 phút đầu {r_first6:.1%} < {fl['video_min_first6']:.0%}")
    win_ratios = []
    t = 360.0
    while t + 30.0 < total_end:
        rw = _ratio(t, min(t + 360.0, total_end))
        win_ratios.append((round(t, 1), round(rw, 3)))
        if rw < fl['video_min_window']:
            errs.append(f"Post-Trim: đoạn {int(t // 60)}-{int(min(t + 360, total_end) // 60)}p chỉ đạt {rw:.1%} < {fl['video_min_window']:.0%}")
        t += 360.0

    # 2. Sa bàn / minh họa chiều sâu < 2:00 (120s)
    has_early_sabaan = any(s.get('kind') in ('sabaan', 'illus') and float(s['start']) < 120.0 for s in scenes)
    if not has_early_sabaan:
        errs.append('Post-Trim: thiếu cảnh sa bàn/minh họa chiều sâu bắt đầu trước 2:00 (120s)')

    # 3. 0-5s hook sạch + chuyển cảnh đầu 5.0-8.0s
    first_cut = float(scenes[0]['end'])
    if not (5.0 <= first_cut <= 8.0):
        errs.append(f'Post-Trim: lần chuyển cảnh đầu ở {first_cut:.2f}s (cần 5.0-8.0s; v5.9 khuyên 5.0-6.5s)')
    if scenes[0].get('hero') or scenes[0].get('infocard'):
        errs.append('Post-Trim: cảnh mở 0-5s phải sạch, không đặt thẻ hero/infocard trên cảnh mở')

    # 4. Thẻ Cấp 1 (hero) bắt đầu trong 5.0-7.0s và >= first_cut + 0.3s
    hero_ok = False
    for s in scenes[1:]:
        h = s.get('hero')
        if isinstance(h, dict):
            h_start = float(h.get('start', s['start'] + 0.3))
            if first_cut + 0.3 - 1e-6 <= h_start <= 7.0:
                hero_ok = True
                break
    if not hero_ok:
        errs.append('Post-Trim: thiếu thẻ Cấp 1 (hero) bắt đầu trong giây 5.0-7.0 (≥ lần chuyển cảnh đầu + 0.3s)')

    # 5. 0% SVG
    for s in scenes:
        if s.get('kind') == 'illus':
            il = s.get('illus') or {}
            if il.get('method') == 'a':
                errs.append(f"{s['id']}: CẤM SVG (illus.method == 'a')")
            if il.get('items'):
                errs.append(f"{s['id']}: CẤM SVG (illus.items không được dùng từ v1.0)")
            subj_layers = [ly for ly in (il.get('layers') or []) if (ly.get('role') or 'subject') != 'bg']
            if not subj_layers:
                errs.append(f"{s['id']}: cảnh illus thiếu ≥ 1 lớp PNG chủ thể (role != 'bg')")

    metrics = {
        'total_end_s': round(total_end, 2),
        'real_ratio_total': round(r_total, 4),
        'real_ratio_first6': round(r_first6, 4),
        'window_ratios': win_ratios,
        'first_cut_s': round(first_cut, 2),
        'early_sabaan': has_early_sabaan,
        'hero_5_7_ok': hero_ok,
    }
    return len(errs) == 0, errs, metrics


def remap_episode(ep: Path, do_align: bool = False, dry_run: bool = False) -> dict:
    ep = Path(ep).resolve()
    if do_align:
        align_en_voice(ep)
    beats_doc = rz.load_yaml(ep / 'adaptation' / 'beats.yaml') or {}
    de_edl = rz.load_json(ep / 'adaptation' / 'source_edl.json', {}) or {}
    oton = rz.load_yaml(ep / 'oton.yaml') or {}
    foot = rz.load_yaml(ep / 'footage.yaml') or {}
    imgs = rz.load_yaml(ep / 'images.yaml') or {}

    en_beats = parse_en_beat_durations(ep, oton)
    de_scenes_by_id = {s['id']: s for s in (de_edl.get('scenes') or []) if s.get('id')}

    remapped: list[dict] = []
    for b in (beats_doc.get('beats') or []):
        bid = b['beat_id']
        if b['type'] == 'oton':
            en_b = en_beats.get(f"OTON:{b['oton_id']}")
        else:
            en_b = en_beats.get(bid)
        if not en_b:
            continue
        sc_ids = [sid for sid in (b.get('de_scenes') or []) if sid in de_scenes_by_id]
        if not sc_ids:
            continue
        b_start = en_b['start']
        b_dur = en_b['dur']
        each = b_dur / len(sc_ids)
        for k, sid in enumerate(sc_ids):
            sc = copy.deepcopy(de_scenes_by_id[sid])
            sc['start'] = round(b_start + k * each, 3)
            sc['end'] = round(b_start + (k + 1) * each, 3)
            sc['ch'] = en_b['ch']
            if b['type'] == 'seg':
                sc['at'] = en_b['en_seg_id'] if k == 0 else f"{en_b['en_seg_id']}+{k}"
            else:
                sc['at'] = b['oton_id']
            sc['beat_id'] = bid
            remapped.append(sc)

    locked, lock_notes = apply_four_locks(remapped, foot, oton)
    gate_ok, gate_errs, metrics = post_trim_gate(ep, locked, foot, imgs)

    new_edl = dict(de_edl)
    new_edl['scenes'] = locked
    report_lines = [
        f'# EDL Auto-Remap Report (DE → EN) — {ep.name}',
        '',
        f'- Cảnh sau remap + 4 khóa: **{len(locked)}**',
        f'- Post-Trim Gate: **{"ĐẠT" if gate_ok else "CHẶN"}**',
        f'- Số đo: `{json.dumps(metrics, ensure_ascii=False)}`',
        '',
        '## Ghi chú 4 khóa hình-nhịp',
        *(f'- {n}' for n in (lock_notes or ['(không cần điều chỉnh)'])),
        '',
        '## Lỗi Post-Trim Gate',
        *(f'- LỖI: {e}' for e in (gate_errs or ['(0 lỗi)'])),
    ]
    if not dry_run:
        rz.save_json(ep / 'edl.json', new_edl)
        (ep / 'qa').mkdir(parents=True, exist_ok=True)
        (ep / 'qa' / 'edl_remap_report.md').write_text('\n'.join(report_lines) + '\n', encoding='utf-8')
        rz.log(ep, f'edl_auto_remap: {len(locked)} cảnh, Post-Trim Gate={"ĐẠT" if gate_ok else f"CHẶN ({len(gate_errs)} lỗi)"}')

    return {
        'ok': gate_ok,
        'scenes_count': len(locked),
        'lock_notes': lock_notes,
        'errors': gate_errs,
        'metrics': metrics,
    }


def main():
    ap = argparse.ArgumentParser(description='Beat-ID Anchored EDL Auto-Remap DE → EN')
    ap.add_argument('episode', help='mã tập EN hoặc đường dẫn thư mục tập')
    ap.add_argument('--align', action='store_true', help='chạy mlx-whisper EN (giữ heavy.lock) cho các đoạn giọng chưa có .words.json')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    res = remap_episode(ep, do_align=a.align, dry_run=a.dry_run)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    sys.exit(0 if res['ok'] else 1)


if __name__ == '__main__':
    main()
