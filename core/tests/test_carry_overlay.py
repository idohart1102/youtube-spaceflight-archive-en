"""Thử carry chế độ overlay (sổ lỗi 68, MrBeast 2026-12-06) trên E002 thật, không ghi gì vĩnh viễn (mọi file đổi tạm đều trả lại).

  RZ_E002=<thư mục E002> .venv/bin/python core/tests/test_carry_overlay.py
Ca: (1) chương chỉ khác lớp chữ phủ (nhãn, speaker, thẻ chương, logo) qua; (2) đổi clip một cảnh (giả) bị từ chối;
(3) đổi thứ tự hai cảnh (giả) bị từ chối; (4) chương có cảnh đổi hình thật (ch06, s202) bị từ chối; (5) thiếu bằng chứng
Neon/GPT, thiếu người duyệt bị từ chối; (6) đổi nhãn (caption) không làm hỏng carry.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import rz  # noqa: E402
import sigs  # noqa: E402

R = []
BASE = os.environ.get('RZ_BASE', '16d28ff')


def case(name, ok, detail=''):
    R.append(bool(ok))
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {name}{': ' + str(detail)[:200] if detail else ''}")


def rec_for(ep, ch, **kw):
    clips = {}
    for l in open(ep / 'qa' / 'clips_base_16d28ff.txt', encoding='utf-8'):
        p = l.split()
        if len(p) == 2:
            clips[p[0].removesuffix('.json')] = p[1]
    G = [g for g in rz.gates(ep) if g['gate'] in (f'chapter:{ch}', f'override:chapter:{ch}') and g['verdict'] == 'ĐẠT']
    old = (rz.load_json(ep / sigs.CARRY_FILE, {}).get('carried') or {}).get(ch) or {}
    r = {'mode': 'overlay', 'from_sig': old.get('from_sig') or G[-1]['in_sha'], 'to_sig': sigs.chapter_sig(ep, ch),
         'base_commit': BASE, 'base_clips': clips, 'gpt': 'qa/sheet_review.md', 'neon': 'qa/plan_lint.md',
         'by': 'MrBeast quyết', 'reason': 'thử'}
    r.update(kw)
    return r


def main():
    if os.environ.get('RZ_E002'):
        ep = Path(os.environ['RZ_E002'])
    else:
        hits = sorted(rz.EPISODES.glob('E002_*')) + sorted(rz.EPISODES.glob('E002'))
        if not hits:
            print('[BỎ QUA] không có tập E002 trong episodes/ của repo này; đặt RZ_E002=<bản E002 còn build> để chạy')
            raise SystemExit(0)
        ep = hits[0]
    if not (ep / 'build' / 'episode.json').exists():  # E002 đã giao kho, media + build đã dọn (12 giờ): không còn gì để thử
        print(f'[BỎ QUA] {ep.name}: không còn build/episode.json (đã dọn sau giao kho); đặt RZ_E002=<bản E002 còn build> để chạy')
        raise SystemExit(0)
    got, why = sigs.chapter_carry_check(ep, 'ch02', rec_for(ep, 'ch02'))
    case('ch02 chỉ khác lớp chữ phủ/thẻ chương/logo: carry overlay hợp lệ', got, why)

    epi = rz.load_json(ep / 'build' / 'episode.json')
    sc = next(s for s in epi['scenes'] if s['ch'] == 'ch02' and s['kind'] == 'clip')
    cj = ep / 'build' / 'public' / (sc['src'][:-4] + '.json')
    raw = cj.read_bytes()
    try:
        j = json.loads(raw)
        j['hash'] = 'gia-' + str(j.get('hash'))
        cj.write_text(json.dumps(j), encoding='utf-8')
        got2, why2 = sigs.chapter_carry_check(ep, 'ch02', rec_for(ep, 'ch02', to_sig=None))
        case(f'đổi clip {sc["id"]} (giả): từ chối', got2 is None, why2)
    finally:
        cj.write_bytes(raw)

    p = ep / 'edl.json'
    raw = p.read_bytes()
    try:
        e = json.loads(raw)
        ids = [s['id'] for s in e['scenes']]
        ch2 = [i for i, s in enumerate(e['scenes']) if s['id'] in {x['id'] for x in epi['scenes'] if x['ch'] == 'ch02'}]
        a, b = ch2[2], ch2[3]
        e['scenes'][a], e['scenes'][b] = e['scenes'][b], e['scenes'][a]
        p.write_text(json.dumps(e, ensure_ascii=False), encoding='utf-8')
        got3, why3 = sigs.chapter_carry_check(ep, 'ch02', rec_for(ep, 'ch02', to_sig=None))
        case(f'đổi thứ tự {ids[a]} ↔ {ids[b]} (giả): từ chối', got3 is None and 'ngoài lớp chữ phủ' in why3, why3)
        e = json.loads(raw)
        for s in e['scenes']:
            if s['id'] == ids[a]:
                s['caption'] = 'Nhãn thử, 1962'
        p.write_text(json.dumps(e, ensure_ascii=False), encoding='utf-8')
        n0 = sigs.overlay_neutral(ep, 'ch02', json.loads(raw), rz.load_yaml(ep / 'oton.yaml'))
        n1 = sigs.overlay_neutral(ep, 'ch02', rz.load_json(p), rz.load_yaml(ep / 'oton.yaml'))
        case('đổi nhãn (caption) không làm đổi phần ngoài lớp chữ phủ', n0 == n1)
    finally:
        p.write_bytes(raw)

    got4, why4 = sigs.chapter_carry_check(ep, 'ch06', rec_for(ep, 'ch06'))
    case('ch06 (s202 đổi từ clip sang bản đồ): từ chối', got4 is None, why4)
    r6 = rec_for(ep, 'ch06', allow_scenes=['s202'], reason='MrBeast quyết thử')
    got6, why6 = sigs.chapter_carry_check(ep, 'ch06', r6)
    case('ch06 với allow_scenes s202 (GPT đã duyệt, người quyết): qua', got6, why6)
    case('allow_scenes mà lý do không ghi người quyết: từ chối', sigs.chapter_carry_check(ep, 'ch06', {**r6, 'reason': 'thử'})[0] is None)
    okp = ep / 'qa' / 'sheet_ok.json'
    raw_ok = okp.read_bytes()
    try:
        ok = json.loads(raw_ok)
        ok.pop('s202', None)
        okp.write_text(json.dumps(ok), encoding='utf-8')
        got7, why7 = sigs.chapter_carry_check(ep, 'ch06', r6)
        case('allow_scenes s202 khi GPT chưa duyệt ảnh ghép s202 (giả): từ chối', got7 is None, why7)
    finally:
        okp.write_bytes(raw_ok)
    case('thiếu bằng chứng Neon: từ chối', sigs.chapter_carry_check(ep, 'ch02', rec_for(ep, 'ch02', neon='qa/khong-co.md'))[0] is None)
    case('thiếu người duyệt: từ chối', sigs.chapter_carry_check(ep, 'ch02', rec_for(ep, 'ch02', by=''))[0] is None)
    case('chữ ký đổi sau khi ghi carry: từ chối', sigs.chapter_carry_check(ep, 'ch02', rec_for(ep, 'ch02', to_sig='khac'))[0] is None)
    print(f'\n{sum(R)}/{len(R)} ĐẠT')
    sys.exit(0 if all(R) else 1)


if __name__ == '__main__':
    main()
