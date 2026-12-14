"""Thử luật chú thích hình khó hiểu và vai trò người nói vô danh (Sếp chốt 2026-12-06, áp từ E003; config captions).

  .venv/bin/python core/tests/test_captions.py
Kiểm plan_lint.caption_checks, doc_look_checks M1b, key_oton_checks roles, label_checks l3, timeline.who_plan roles, rz.labels3.
Dữ liệu dựng tay, không đọc media, không ghi gì.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scripts'))
import plan_lint as PL  # noqa: E402
import rz  # noqa: E402
import timeline as TL  # noqa: E402

R = []


def case(name, ok, detail=''):
    R.append(ok)
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {name}{': ' + detail if detail else ''}")


def sc(i, t, d=6.0, **kw):
    return {'id': f's{i:03d}', 'ch': 'ch01', 'start': t, 'end': t + d, 'kind': 'clip', **kw}


def caps(scenes, foot=None, end=600.0):
    epi = {'scenes': scenes, 'cards': [], 'otons': [], 'chapters': []}
    ctx = {s['id']: {'stand_in': s.get('stand_in'), 'src': s.get('src'), 'year': s.get('year')} for s in scenes}
    E, W = [], []
    PL.caption_checks(epi, ctx, {s['id']: s for s in scenes}, foot or {}, end, E, W)
    return E, W


def has(E, s):
    return any(s in e for e in E)


def main():
    K = rz.CFG['captions']
    case('config captions.from = 3 (E001, E002 giữ nguyên)', K['from'] == 3 and not rz.labels3(Path('E002_x')) and rz.labels3(Path('E003_x')))
    case('config trần 3 chú thích mỗi 60 s (Sếp chốt 2026-12-06)', int(K['per_min']) == 3 and float(K['window']) == 60)

    # độ dài, kiểu slide
    E, _ = caps([sc(1, 20, caption='Photometer, Neuseeland 1962')])
    case('chú thích ngắn hợp lệ cho qua', not E, '; '.join(E))
    E, _ = caps([sc(1, 20, caption='Radarstation Andover, Maine')])
    case('"Radarstation Andover, Maine" cho qua', not E, '; '.join(E))
    case('config tối đa 10 chữ, 70 ký tự (Sếp sửa 2026-12-06, thay 6)', int(K['words_max']) == 10 and int(K['chars_max']) == 70)
    E, _ = caps([sc(1, 20, caption='Die große Radarstation der Bell Labs in Andover, Maine 1962')])
    case('chú thích 9 chữ (không tính năm) cho qua', not has(E, 'dài'), '; '.join(E))
    E, _ = caps([sc(1, 20, caption='Die Radarstation der Bell Labs in Andover, Maine, im Juli 1962')])
    case('chú thích 10 chữ + năm cho qua', not has(E, 'dài'), '; '.join(E))
    E, _ = caps([sc(1, 20, caption='Die alte Station der Bell Labs bei Andover im Staat Maine, USA')])
    case('chú thích quá 10 chữ bị bắt', has(E, 'dài'))
    E, _ = caps([sc(1, 20, caption='Bodenkontrollstation Kwajalein-Atoll, Marshallinseln, Radarbeobachtungsposten')])
    case('chú thích quá 70 ký tự bị bắt', has(E, 'dài'))
    E, _ = caps([sc(1, 20, caption='Radome: schützt die Antenne')])
    case('dấu hai chấm kiểu slide bị bắt', has(E, 'kiểu slide'))
    E, _ = caps([sc(1, 20, caption='• Photometer')])
    case('gạch đầu dòng bị bắt', has(E, 'kiểu slide'))
    E, _ = caps([sc(1, 20, caption='Houston, 20:17 Uhr')])
    case('giờ "20:17" không tính là slide', not has(E, 'kiểu slide'), '; '.join(E))
    # cảnh ngắn, hook
    E, _ = caps([sc(1, 20, 2.0, caption='Photometer, Neuseeland 1962')])
    case('cảnh 2 s mang chú thích bị bắt', has(E, 'kịp đọc'))
    E, _ = caps([sc(1, 0, 6.5, caption='Johnston-Atoll, 1962')])
    case('chú thích trong hook 8 s đầu bị bắt', has(E, 'hook'))
    E, _ = caps([sc(1, 6, 6.0, caption='Johnston-Atoll, 1962')])
    case('chú thích lúc 6 s (vùng chuyển cảnh 5-8 s) bị bắt', has(E, 'hook'))
    E, _ = caps([sc(1, 8, 6.0, caption='Johnston-Atoll, 1962')])
    case('chú thích từ giây 8 cho qua', not has(E, 'hook'))
    # khoảng cách 10 s
    E, _ = caps([sc(1, 20, caption='Johnston-Atoll, 1962'), sc(2, 26, caption='Photometer, Neuseeland 1962')])
    case('hai chú thích cách 6 s bị bắt', has(E, 'tối thiểu 10'))
    E, _ = caps([sc(1, 20, caption='Johnston-Atoll, 1962'), sc(2, 31, caption='Photometer, Neuseeland 1962')])
    case('hai chú thích cách 11 s cho qua', not E, '; '.join(E))
    # mật độ: tối đa 3 trong mỗi 60 s
    names = ['Johnston-Atoll', 'Photometer, Neuseeland', 'Radarstation Andover, Maine', 'Radome, Andover', 'Thor-Rakete, Startrampe']
    three = [sc(i + 1, 20 + 15 * i, caption=names[i]) for i in range(3)]
    E, _ = caps(three)
    case('3 chú thích trong 1 phút cho qua', not E, '; '.join(E))
    four = [sc(i + 1, 20 + 15 * i, caption=names[i]) for i in range(4)]
    E, _ = caps(four)
    case('4 chú thích trong 60 s bị bắt', has(E, 'tối đa 3 mỗi phút'))
    spread = [sc(i + 1, 20 + 21 * i, caption=names[i]) for i in range(5)]  # 20, 41, 62, 83, 104: mọi khung 60 s có ≤ 3
    E, _ = caps(spread)
    case('5 chú thích rải 21 s một (≤ 3 mỗi khung 60 s) cho qua', not E, '; '.join(E))
    # hình đứng thay
    foot = {'f1': {'year': 1959}}
    E, W = caps([sc(1, 20, caption='Thor-Start, Cape Canaveral 1959', stand_in='Thor 1959 thay Thor 1962', src='f1', year=1962)], foot)
    case('đứng thay, chú thích đúng năm thật của hình: cho qua, có cảnh báo cho người chấm', not E and any('người chấm soi' in w for w in W),
         '; '.join(E + W))
    E, _ = caps([sc(1, 20, caption='Thor-Start, Johnston 1962', stand_in='Thor 1959 thay Thor 1962', src='f1', year=1962)], foot)
    case('đứng thay, chú thích ghi năm sự kiện (ngụ ý chính sự kiện) bị bắt', has(E, 'hình đứng thay'))
    # label_checks: E002 (l3=False) vẫn cấm nhãn trên hình đứng thay; E003 (l3=True) chuyển cho caption_checks
    epi = {'scenes': [sc(1, 20, caption='Thor-Start, Cape Canaveral 1959', stand_in='x')], 'cards': []}
    ctx = {'s001': {'stand_in': 'x'}}
    E2, W2 = [], []
    PL.label_checks(epi, {'segs': {}}, ctx, {}, 600, E2, W2)
    E3, W3 = [], []
    PL.label_checks(epi, {'segs': {}}, ctx, {}, 600, E3, W3, l3=True)
    case('E002: hình đứng thay mang nhãn vẫn bị bắt', any('hình đứng thay' in e for e in E2))
    case('E003: hình đứng thay mang chú thích mô tả không bị label_checks bắt', not any('stand_in' in e for e in E3), '; '.join(E3))
    # credit/loại hình vẫn cấm
    E3 = []
    PL.label_checks({'scenes': [sc(1, 20, caption='Fernsehbild, Andover 1962')], 'cards': []}, {'segs': {}}, {}, {}, 600, E3, [], l3=True)
    case('E003: chú thích ghi loại hình (Fernsehbild) vẫn bị bắt', any('loại hình' in e for e in E3))

    # M1b người nói vô danh
    def m1(oton, roles=True):
        E, W = [], []
        PL.doc_look_checks({'scenes': [], 'cards': [], 'otons': [], 'chapters': []}, {}, {}, oton, 10 ** 6, E, W, roles=roles)
        return E
    case('M1b "Sprecher, US-Militärfilm · 1962" cho qua', not m1({'o1': {'who': 'Sprecher, US-Militärfilm · 1962', 'sub': 'x'}}))
    case('M1b "Reporter, CBS · 20. Juli 1969" cho qua', not m1({'o1': {'who': 'Reporter, CBS · 20. Juli 1969', 'sub': 'x'}}))
    case('M1b người nói để trống bị bắt (E003)', any('M1b' in e for e in m1({'o1': {'who': '', 'sub': 'x'}})))
    case('M1b "Sprecher" thiếu nguồn và năm bị bắt', any('M1b' in e for e in m1({'o1': {'who': 'Sprecher', 'sub': 'x'}})))
    case('M1b tên phim trong ngoặc bị bắt',
         any('M1b' in e for e in m1({'o1': {'who': 'Sprecher, „Starfish Prime Report“ · 1962', 'sub': 'x'}})))
    case('M1 tên người "Tên · năm" vẫn cho qua ở E003', not m1({'o1': {'who': 'John F. Kennedy · 1963', 'sub': 'x'}}))
    case('E002 (roles=False): người đọc vô danh để trống vẫn hợp lệ', not m1({'o1': {'who': '', 'sub': 'x'}}, roles=False))
    # key_oton: vai trò hợp lệ được làm lời trích then chốt từ E003
    E = []
    PL.key_oton_checks({'otons': {'o1': {'speaker': True}}}, {'o1': {'who': 'Sprecher, US-Militärfilm · 1962'}}, E, roles=True)
    case('lời trích then chốt của người vai trò hợp lệ (E003) cho qua', not E, '; '.join(E))
    E = []
    PL.key_oton_checks({'otons': {'o1': {'speaker': True}}}, {'o1': {'who': 'Sprecher, US-Militärfilm · 1962'}}, E)
    case('E002: lời trích then chốt của người đọc vô danh vẫn bị bắt', bool(E))

    # who_plan roles
    ot = {
        'o1': {'start': 10, 'dur': 5, 'who': 'Sprecher, US-Militärfilm · 1962'},
        'o2': {'start': 30, 'dur': 5, 'who': 'Sprecher, US-Militärfilm · 1962'},   # cùng người, 15 s sau: không lặp
        'o3': {'start': 40, 'dur': 5, 'who': 'John F. Kennedy · 1962'},
        'o4': {'start': 50, 'dur': 5, 'who': 'Sprecher, US-Militärfilm · 1962'},   # người khác xen giữa: hiện lại
        'o5': {'start': 60, 'dur': 5, 'who': 'Sprecher, BBC-Bericht · 1962'},      # vai trò khác nguồn = người khác
        'o6': {'start': 200, 'dur': 5, 'who': 'Sprecher, BBC-Bericht · 1962'},     # cách > 60 s: hiện lại
    }
    show = TL.who_plan(ot, set(), 60, roles=True)
    case('who_plan E003: lần đầu, người khác xen giữa, khác nguồn, cách > 60 s', show == {'o1', 'o3', 'o4', 'o5', 'o6'}, str(sorted(show)))
    show = TL.who_plan(ot, set(), 60, roles=False)
    case('who_plan E002: người đọc vô danh không hiện (giữ nguyên)', show == {'o3'}, str(sorted(show)))

    # brief người chấm nhận danh sách chú thích (gemini_run.caption_block)
    import json  # noqa: PLC0415
    import tempfile  # noqa: PLC0415
    import gemini_run as GR  # noqa: PLC0415
    with tempfile.TemporaryDirectory() as d:
        ep = Path(d) / 'E003_test'
        (ep / 'build').mkdir(parents=True)
        (ep / 'build' / 'timeline.json').write_text(json.dumps({
            'chapters': [{'id': 'ch01', 'start': 0.0}, {'id': 'ch02', 'start': 100.0}],
            'scenes_ctx': [{'id': 's010', 'ch': 'ch02', 'start': 112.0, 'caption': 'Thor-Start, Cape Canaveral 1959', 'stand_in': 'Thor 1959',
                            'year': 1962}, {'id': 's002', 'ch': 'ch01', 'start': 20.0, 'caption': 'Johnston-Atoll, 1962', 'year': 1962}]}))
        b2 = GR.caption_block(ep, 'ch02')
        bf = GR.caption_block(ep)
    case('brief chương: chú thích của chương, mốc trong chương, đánh dấu hình đứng thay',
         '00:12.0 s010' in b2 and 'HÌNH ĐỨNG THAY' in b2 and 's002' not in b2, b2)
    case('brief bản cuối: mọi chú thích, mốc cả tập', '00:20.0 s002' in bf and '01:52.0 s010' in bf, bf)

    n = sum(R)
    print(f'\n{n}/{len(R)} ĐẠT')
    sys.exit(0 if n == len(R) else 1)


if __name__ == '__main__':
    main()
