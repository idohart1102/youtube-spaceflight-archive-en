"""Thử cơ chế carry kết quả chấm chương (sổ lỗi 63, MrBeast duyệt 2026-12-06) trên E002 thật, không ghi gì vĩnh viễn.

  RZ_E002=<thư mục E002> .venv/bin/python core/tests/test_chapter_carry.py
Ca: (1) ch02 đã carry hợp lệ; (2) đổi mã băm clip một cảnh của ch02 (giả) thì carry bị từ chối, trả lại như cũ;
(3) ch07 (thật sự đổi: bỏ màn hình nguồn) bị từ chối; (4) thiếu người duyệt / thiếu số đo thì từ chối; (5) cổng khác không bị ảnh hưởng.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import rz  # noqa: E402
import sigs  # noqa: E402

R = []


def case(name, ok, detail=''):
    R.append(ok)
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {name}{': ' + detail if detail else ''}")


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
    d = rz.load_json(ep / sigs.CARRY_FILE, {})
    rec = (d.get('carried') or {}).get('ch02')
    if not rec:
        sys.exit('E002 chưa carry ch02 (status.py carry E002 --chapter ch02 ...)')
    if rec.get('mode') == 'overlay':  # từ 2026-12-06 tối E002 carry theo overlay (sổ lỗi 68): dựng bản ghi chế độ code để thử ca từ chối
        print('[BỎ QUA] ca hợp lệ chế độ code: ch02 hiện carry chế độ overlay (test_carry_overlay.py)')
        rec = {'from_sig': 'a58ffd9b33b6', 'to_sig': sigs.chapter_sig(ep, 'ch02'), 'code_commit': '9a52901', 'by': 'MrBeast quyết',
               'reason': 'thử'}
    else:
        got, why = sigs.chapter_carry_check(ep, 'ch02')
        case('ch02 carry hợp lệ, cổng chương ĐẠT ở bản hiện tại', bool(got) and rz.gate_state(ep, 'chapter:ch02', sigs.current(ep, 'chapter:ch02'))[0], why)

    epi = rz.load_json(ep / 'build' / 'episode.json')
    sc = next(s for s in epi['scenes'] if s['ch'] == 'ch02' and s['kind'] == 'clip')
    cj = ep / 'build' / 'public' / (sc['src'][:-4] + '.json')
    raw = cj.read_bytes()
    try:
        j = json.loads(raw)
        j['hash'] = 'gia-' + str(j.get('hash'))
        cj.write_text(json.dumps(j), encoding='utf-8')
        got2, why2 = sigs.chapter_carry_check(ep, 'ch02', rec)
        case(f'đổi clip {sc["id"]} (giả) thì carry chế độ code bị từ chối', got2 is None, why2)
        got3, why3 = sigs.chapter_carry_check(ep, 'ch02', {k: v for k, v in rec.items() if k != 'to_sig'})
        case('ghi carry mới trên clip đã đổi: tính lại với mã cũ không ra bản đã chấm, từ chối', got3 is None and 'khác bản đã chấm' in why3, why3)
    finally:
        cj.write_bytes(raw)
    case('trả clip về như cũ: carry hiện hành (overlay/code) của ch02 vẫn hợp lệ', bool(sigs.chapter_carry_check(ep, 'ch02')[0]))

    rec7 = {'from_sig': 'f96e4785480c', 'to_sig': sigs.chapter_sig(ep, 'ch07'), 'code_commit': rec['code_commit'],
            'by': 'MrBeast quyết', 'reason': 'thử'}
    got7, why7 = sigs.chapter_carry_check(ep, 'ch07', rec7)
    case('ch07 (bỏ màn hình nguồn, chương thật sự đổi) bị từ chối', got7 is None, why7)
    case('thiếu người duyệt thì từ chối', sigs.chapter_carry_check(ep, 'ch02', {**rec, 'by': ''})[0] is None)
    saved = (ep / sigs.CARRY_FILE).read_bytes()
    try:
        dd = json.loads(saved)
        dd['chapters'].pop('ch02', None)
        (ep / sigs.CARRY_FILE).write_text(json.dumps(dd), encoding='utf-8')
        case('thiếu số đo khung của chương thì từ chối', sigs.chapter_carry_check(ep, 'ch02')[0] is None)
    finally:
        (ep / sigs.CARRY_FILE).write_bytes(saved)
    case('cổng khác (render-check) không dùng carry', sigs.current(ep, 'render-check') == sigs._f(ep, 'render/final.mp4'))
    print(f'\n{sum(R)}/{len(R)} ĐẠT')
    sys.exit(0 if all(R) else 1)


if __name__ == '__main__':
    main()
