"""Thử luật nhãn kiểu phim tài liệu (Sếp chốt 2026-12-06, plan_lint.label_checks) trên dữ liệu dựng tay và nhãn thật của E001/E002.

  .venv/bin/python core/tests/test_labels.py
Không đọc media, không ghi gì.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scripts'))
import plan_lint as PL  # noqa: E402

R = []


def case(name, ok, detail=''):
    R.append(ok)
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {name}{': ' + detail if detail else ''}")


def run(scenes, cards=(), words=(), plan=None):
    epi = {'scenes': scenes, 'cards': list(cards), 'otons': [], 'chapters': []}
    tl = {'segs': {'x': {'words': list(words)}}}
    ctx = {s['id']: {'stand_in': s.get('stand_in')} for s in scenes}
    E, W = [], []
    PL.label_checks(epi, tl, ctx, plan or {}, 10 ** 6, E, W)
    return E


def sc(i, t, cap=None, stand=None, **kw):
    return {'id': f's{i:03d}', 'start': t, 'end': t + 4, 'kind': 'clip', 'caption': cap, 'stand_in': stand, **kw}


def main():
    # (2a) nhãn loại hình
    for cap in ('Fernsehbild aus Apollo 8, Dezember 1968', 'Telstar-Testbild, Juli 1962', 'Luftaufnahme USA, 1958',
                'NASA-Visualisierung, 2024', 'Trickkarte, 1959', 'Satellitenfotos, 1965'):
        E = run([sc(1, 0, cap)])
        case(f'loại hình bị bắt: {cap}', any('loại hình' in e for e in E))
    for cap in ('Kontrollraum Houston, Dezember 1968', 'Johnston-Atoll, 1962', 'Ausbildung der Crew, 1968', 'Weißes Haus, Juni 2024',
                'Unterzeichnung, 27. Januar 1967'):
        E = run([sc(1, 0, cap)])
        case(f'nhãn sạch không bị bắt: {cap}', not any('loại hình' in e for e in E), '; '.join(E))
    # (2b) nhãn trên hình đứng thay
    E = run([sc(1, 0, 'Andover, Juli 1962', stand='Antenne Andover, Juli 1962')])
    case('nhãn trên hình đứng thay bị bắt', any('đứng thay (stand_in) mang nhãn' in e for e in E))
    # (2c) lời chỉ thẳng vào hình đứng thay
    w = [{'w': x, 's': 1.0 + 0.3 * k} for k, x in enumerate('Hier sehen wir den Start der Rakete'.split())]
    E = run([sc(1, 0, stand='Thor 1958')], words=w)
    case('lời chỉ vào hình đứng thay bị bắt', any('chỉ thẳng vào hình' in e for e in E))
    w = [{'w': x, 's': 1.0 + 0.3 * k} for k, x in enumerate('Im Juli startet die Rakete vom Atoll'.split())]
    E = run([sc(1, 0, stand='Thor 1958')], words=w)
    case('lời kể bình thường không bị bắt', not any('chỉ thẳng vào hình' in e for e in E))
    E = run([sc(1, 0)], words=[{'w': x, 's': 1.0 + 0.3 * k} for k, x in enumerate('Hier sehen wir den Start'.split())])
    case('lời chỉ vào hình thật (không đứng thay) không bị bắt', not any('chỉ thẳng vào hình' in e for e in E))
    # (3) dấu FALSCH / X đỏ
    cross = {'items': [], 'marks': [{'type': 'cross', 'x': .5, 'y': .5, 'at': 1}]}
    E = run([sc(1, 0, kind='sabaan', sabaan=cross)])
    case('1 dấu X: cho qua', not any('FALSCH' in e for e in E))
    E = run([sc(1, 0, kind='sabaan', sabaan=cross), {'id': 's002', 'start': 9, 'end': 12, 'kind': 'illus',
             'illus': {'items': [{'tag': 'text', 'text': 'FALSCH'}]}}])
    case('2 dấu (X + FALSCH): bị bắt', any('FALSCH' in e for e in E))
    E = run([sc(1, 0)], cards=[{'text': '1 Woche', 'sub': 'FALSCH', 'at': 1, 'dur': 3}, {'text': '5-7 Stunden ✗', 'at': 60, 'dur': 3}])
    case('2 thẻ đóng dấu: bị bắt', any('FALSCH' in e for e in E))
    # (4) nhãn Mono chỉ lần đầu
    E = run([sc(1, 0, 'Kontrollraum Houston, Dezember 1968'), sc(2, 10, 'Kontrollraum Houston, Dezember 1968')])
    case('nhãn trùng y hệt bị bắt', any('lặp lại' in e for e in E))
    E = run([sc(1, 0, 'John F. Kennedy, Juli 1962'), sc(2, 10, 'Kennedy, 26. Juli 1963')])
    case('nhắc lại người (Kennedy) bị bắt', any('nhắc lại "kennedy"' in e for e in E), '; '.join(E))
    E = run([sc(1, 0, 'Start Apollo 7, 11. Oktober 1968'), sc(2, 10, 'Start Apollo 8, 21. Dezember 1968')])
    case('Apollo 7 khác Apollo 8 (không bắt)', not E, '; '.join(E))
    E = run([sc(1, 0, 'Johnston-Atoll, 1962')], cards=[{'text': 'Johnston-Atoll', 'kind': 'place', 'at': 30, 'dur': 3}])
    case('thẻ nơi chốn lặp nhãn cảnh bị bắt', any('lặp' in e or 'nhắc lại' in e for e in E))
    # nhãn thật: E002 bản trong kho phải bị bắt (Telstar-Testbild, Kennedy lặp, Washington lặp, nhãn trên hình đứng thay)
    root = HERE.parent.parent / 'episodes'
    PINNED = {'E002': '1370b20~1:episodes/E002_starfish-prime-1962/edl.json'}
    for code, need in (('E002', ('loại hình', 'stand_in', 'lặp')), ('E001', ('loại hình', 'lặp'))):
        # E002 đã dựng lại theo luật mới ở 1370b20 (bỏ chính các nhãn này): thử trên bản edl ngay trước đó, ghim theo commit (A3)
        pin = PINNED.get(code)
        txt = None
        if pin:
            r = subprocess.run(['git', '-C', str(HERE), 'show', pin], capture_output=True, text=True)
            txt = r.stdout if r.returncode == 0 else None
            if txt is None:
                print(f'[BỎ QUA] {code}: repo không có commit lịch sử ghim {pin}')
                continue
        if txt is None:
            f = next(root.glob(f'{code}_*/edl.json'), None)
            txt = f.read_text(encoding='utf-8') if f else None
        if not txt:
            print(f'[BỎ QUA] {code}: không thấy edl.json (cả bản ghim {pin})')
            continue
        d = json.loads(txt)
        scenes = [dict(s, start=i * 5.0, end=i * 5.0 + 5) for i, s in enumerate(d['scenes'])]
        cards = [dict(c, at=60.0 * (k + 1)) for k, c in enumerate(d.get('cards', []))]
        E = run(scenes, cards=cards)
        hit = {k: sum(k in e for e in E) for k in need}
        case(f'{code}: nhãn thật bị bắt {hit}', all(hit.values()))
        print('   ' + '\n   '.join(E[:40]))
    bad = sum(1 for x in R if x is False)
    print(f'\n{len(R) - bad}/{len(R)} ĐẠT')
    raise SystemExit(1 if bad else 0)


if __name__ == '__main__':
    main()
