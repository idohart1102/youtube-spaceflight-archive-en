"""Thử đồ họa & thẻ v5.9 (Sếp duyệt 2026-12-09, áp từ E008, cờ rz.cards59; card-rules mục 8; research/visual-v59-proto/proposal-qc.md).

  .venv/bin/python core/tests/test_v59.py
Kiểm rz.cards59 / rz.v59_dur, timeline.v59_marks, plan_lint.v59_checks (chữ đặt tay, vòng nét đứt, thẻ hook Cấp 1 ≤ 7,0 s, lần chuyển
cảnh đầu 5,0-6,5 s, va chạm mặt nạ từng điểm ảnh / keepout, chủ thể cách đáy ≥ 180 px, khe chữ ≥ 12 px, đáy 40 px), thẻ Cấp 2 3-6 s,
v59_decl_checks, và băm bộ mẫu tập cũ (render.strip_optin, uses_optin) không đổi. Ảnh PNG thử dựng tay trong thư mục tạm.
"""
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scripts'))
import contact_sheet as CS  # noqa: E402
import gpt_review as GR  # noqa: E402
import plan_lint as PL  # noqa: E402
import render  # noqa: E402
import rz  # noqa: E402
import timeline as TL  # noqa: E402

R = []
FACTS = """| F01 | 12. Dezember 1965, 9:54 Uhr, Startkomplex 19: Gemini 6 tắt máy 1,2 Sekunden sau đánh lửa | NASA |
| F02 | Walter Schirra, 42, Kommandant | NASA |
"""


def case(name, ok, detail=''):
    R.append(ok)
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {name}{': ' + detail if detail else ''}")


def has(L, s):
    return any(s in e for e in L)


HERO = {'start': 6.0, 'dur': 4.5, 'kicker': '12. Dezember 1965 · 9:54 Uhr', 'head': '1,2 Sekunden', 'at': 'tl'}


def sc(i, t, d, **kw):
    return {'id': f's{i:03d}', 'ch': 'ch01', 'start': t, 'end': t + d, 'kind': 'clip', **kw}


def base(hero=HERO, cut=5.7, extra=None):
    s1 = sc(1, cut, 8.0, **({'hero': dict(hero)} if hero else {}))
    return {'cards59': True, 'scenes': [sc(0, 0.0, cut), s1] + (extra or []), 'cards': [], 'otons': [], 'chapters': []}


def lint(epi, plan=None, ep=None, end=600.0):
    E, W = [], []
    PL.v59_checks(ep or Path('/nonexistent/E008_x'), epi, plan or {}, end, FACTS, E, W)
    return E, W


def png(path, w, h, box):
    """PNG nền trong w x h, vật đặc (alpha 255) trong hộp box = (x0, y0, x1, y1)."""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rectangle(box, fill=(200, 200, 200, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def main():
    V = rz.CFG['v59']
    case('config v59.from = 8; cards59 tắt ở E007, bật ở E008 và tập thử E9xx',
         V['from'] == 8 and not rz.cards59(Path('E007_x')) and not rz.cards59(Path('E001_x')) and rz.cards59(Path('E008_x'))
         and rz.cards59(Path('E990_x')))
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        e6_on = root / 'E006_optin'
        e6_on.mkdir()
        (e6_on / 'status.yaml').write_text('cards59: true\n', encoding='utf-8')
        e7_on = root / 'E007_optin'
        e7_on.mkdir()
        (e7_on / 'status.yaml').write_text('cards59: true\n', encoding='utf-8')
        e6_def = root / 'E006_default'
        e6_def.mkdir()
        (e6_def / 'status.yaml').write_text('stage: draft\n', encoding='utf-8')
        e8_off = root / 'E008_optout'
        e8_off.mkdir()
        (e8_off / 'status.yaml').write_text('cards59: false\n', encoding='utf-8')
        case('opt-in status.yaml cards59: true bật v5.9 cho tập giả E006/E007',
             rz.cards59(e6_on) and rz.cards59(e7_on))
        case('tập giả E006 có status.yaml không khai cards59 mặc định vẫn False',
             not rz.cards59(e6_def))
        case('status.yaml cards59: false tắt rõ v5.9 kể cả trên E008',
             not rz.cards59(e8_off))
    case('config: thẻ 3-6 s, hook_cut 5,0-6,5 s, hook ≤ 7,0 s, chủ thể ≥ 180 px, đáy 40 px, khe 12 px',
         V['card_dur'] == [3.0, 6.0] and V['hook_cut'] == [5.0, 6.5] and V['hook_card_by'] == 7.0
         and V['sabaan_min_bottom_px'] == 180 and V['bottom_safe_px'] == 40 and V['text_gap_px'] == 12)
    # thời lượng thẻ tự tính 3-6 s
    case('v59_dur: chữ ngắn kẹp 3,0 s, chữ dài kẹp 6,0 s, giữa = 2 + ký tự/15',
         rz.v59_dur('Gemini 6') == 3.0 and rz.v59_dur('x' * 120) == 6.0 and rz.v59_dur('x' * 30) == 4.0)
    case('v59_dur hero: tối thiểu 3,5 s', rz.v59_dur('ab', 'hero') == 3.5)
    A = lambda v, sid: float(v) + 100.0  # noqa: E731
    m = TL.v59_marks({'ax': 1, 'at': 2, 'until': 5, 'text': 'X'}, A, 's1')
    case('timeline.v59_marks đổi at, until ra giây tuyệt đối, giữ tọa độ', m == {'ax': 1, 'at': 102.0, 'until': 105.0, 'text': 'X'})

    # (b) thẻ hook Cấp 1
    E, W = lint(base())
    case('tập mẫu đủ thẻ hook (cut 5,7 s, Cấp 1 bật 6,0 s): không lỗi', not E, '; '.join(E))
    E, _ = lint(base(hero=None))
    case('thiếu thẻ hook Cấp 1 → chặn', has(E, 'thiếu thẻ hook Cấp 1'))
    E, _ = lint(base(hero={**HERO, 'start': 7.4}))
    case('thẻ hook bật 7,4 s (> 7,0 s) → chặn', has(E, 'thiếu thẻ hook Cấp 1'))
    E, _ = lint(base(hero={**HERO, 'start': 5.8}))
    case('thẻ hook bật trước cut + 0,3 s → chặn', has(E, 'bật từ lần chuyển cảnh đầu'))
    epi = base()
    epi['scenes'][0]['hero'] = {**HERO, 'start': 2.0}
    E, _ = lint(epi)
    case('thẻ Cấp 1 trên cảnh mở → chặn (cảnh mở sạch)', has(E, 'trên cảnh mở'))
    E, _ = lint(base(hero={**HERO, 'head': '2,4 Sekunden'}))
    case('số trên thẻ Cấp 1 ngoài facts.md → chặn', has(E, 'không có trong facts.md'))
    E, _ = lint(base(hero={**HERO, 'head': 'X' * 30}))
    case('dòng chính Cấp 1 > 28 ký tự → chặn', has(E, 'dòng chính 30 ký tự'))
    epi = base()
    epi['otons'] = [{'start': 6.5, 'dur': 2.0, 'sub': 'x', 'who': ''}]
    E, _ = lint(epi)
    case('Cấp 1 chồng phụ đề tiếng gốc → chặn', has(E, 'chồng phụ đề tiếng gốc'))
    epi = base(extra=[sc(2, 13.7, 300.0, hero={**HERO, 'start': 100.0}), sc(3, 313.7, 200.0, hero={**HERO, 'start': 200.0})])
    E, _ = lint(epi)
    case('hai thẻ Cấp 1 ngoài hook cách < 120 s → chặn', has(E, 'cách dưới 120 s'))

    # lần chuyển cảnh đầu 5,0-6,5 s khi cards59 (pace_checks), 5-8 s tập cũ
    for cut, on, want in ((7.5, True, True), (7.5, False, False), (6.0, True, False)):
        epi = {'cards59': True} if on else {}
        epi['scenes'] = [sc(0, 0.0, cut), sc(1, cut, 10.0)]
        E, W = [], []
        PL.pace_checks(epi, {}, 600.0, E, W)
        case(f'lần chuyển cảnh đầu {cut} s, cards59={on} → {"chặn" if want else "đạt"}', has(E, 'lần chuyển cảnh đầu') == want, '; '.join(E))

    # (a) chữ đặt tay, vòng nét đứt, hình học chú thích
    il = {'method': 'a', 'items': [{'tag': 'text', 'x': 100, 'y': 100, 'text': 'TURBINE'},
                                   {'tag': 'circle', 'x': 500, 'y': 500, 'r': 40, 'dashed': True},
                                   {'tag': 'circle', 'x': 600, 'y': 500, 'r': 40}], 'layers': []}
    E, _ = lint(base(extra=[sc(2, 13.7, 8.0, kind='illus', illus=il)]))
    case('illus tag "text" → chặn (chữ đặt tay)', has(E, 'chữ đặt tay "TURBINE"'))
    case('illus circle dashed → chặn; circle liền không chặn', sum('vòng tròn nét đứt' in e for e in E) == 1)
    good = {'ax': 900, 'ay': 500, 'ex': 1000, 'ey': 400, 'lx': 1080, 'text': 'Turbine'}
    calls = [good, {**good, 'ex': 1000, 'ey': 470, 'text': 'Schräg'}, {**good, 'text': 'X' * 25, 'ey': 250, 'ay': 350}]
    il = {'method': 'a', 'items': [], 'layers': [], 'callouts': calls}
    E, _ = lint(base(extra=[sc(2, 13.7, 8.0, kind='illus', illus=il)]))
    case('chú thích đúng 45° không báo góc', not has(E, 'chú thích "Turbine": đoạn chéo'))
    case('chú thích lệch 45° → chặn', has(E, 'chú thích "Schräg": đoạn chéo'))
    case('chú thích > 22 ký tự → chặn', has(E, 'dòng chính ≤ 22'))
    case('3 chú thích cùng lúc (> 2) → chặn', has(E, '3 chú thích kỹ thuật cùng lúc'))
    calls2 = [{**good, 'at': 13.7, 'until': 16.0}, {**good, 'at': 14.0, 'until': 16.0, 'ey': 250, 'ay': 350},
              {**good, 'at': 16.5, 'ey': 700, 'ay': 800}]
    E, _ = lint(base(extra=[sc(2, 13.7, 8.0, kind='illus', illus={'method': 'a', 'items': [], 'layers': [], 'callouts': calls2})]))
    case('3 chú thích nối tiếp (until) tối đa 2 cùng lúc → không chặn mật độ', not has(E, 'cùng lúc') and not has(E, 'mỗi cảnh'), '; '.join(E))

    # (c) va chạm mặt nạ từng điểm ảnh / keepout
    with tempfile.TemporaryDirectory() as td:
        ep = Path(td) / 'E008_test'
        img = ep / 'build' / 'public' / 'img'
        # vật hình chữ L xoay: bbox chiếm cả góc nhưng phần trên phải trống (mặt nạ từng điểm, không phải bbox)
        png(img / 'ship.png', 800, 600, (0, 300, 800, 600))
        ly = {'src': 'img/ship.png', 'x': 0.5, 'y': 0.5, 'w': 800 / 1920, 'h': 600 / 1080}  # khung 560-1360 x 240-840 px; vật ở y 540-840
        free = {'ax': 900, 'ay': 560, 'ex': 1000, 'ey': 460, 'lx': 1080, 'text': 'Tank'}  # hộp nhãn ở y ~430-490, trong bbox, ngoài vật
        il = {'method': 'c', 'items': [], 'layers': [ly], 'callouts': [free]}
        E, W = lint(base(extra=[sc(2, 13.7, 8.0, kind='illus', illus=il)]), ep=ep)
        case('nhãn trong bbox nhưng ngoài mặt nạ vật → không báo đè', not has(E, 'đè vật'), '; '.join(E + W))
        on_obj = {'ax': 700, 'ay': 800, 'ex': 800, 'ey': 700, 'lx': 880, 'text': 'Tank'}
        il = {'method': 'c', 'items': [], 'layers': [ly], 'callouts': [on_obj]}
        E, _ = lint(base(extra=[sc(2, 13.7, 8.0, kind='illus', illus=il)]), ep=ep)
        case('hộp nhãn nằm trên vật → chặn (LỖI NẶNG)', has(E, 'đè vật'))
        case('đoạn ngang đường dẫn chạm vật → chặn', has(E, 'đoạn ngang đường dẫn'))
        case('chủ thể minh họa xuống tới 840 px (cách đáy 240 px) không báo', not has(E, 'cách đáy ≥'))
        low = {'src': 'img/ship.png', 'x': 0.5, 'y': 0.72, 'w': 800 / 1920, 'h': 600 / 1080}  # vật y ~778-1078
        il = {'method': 'c', 'items': [], 'layers': [low]}
        E, _ = lint(base(extra=[sc(2, 13.7, 8.0, kind='illus', illus=il)]), ep=ep)
        case('chủ thể minh họa cách đáy < 180 px → chặn', has(E, 'cách đáy ≥ 180 px'))
        sab = {'items': [{'src': 'img/ship.png', 'x': 0.5, 'y': 0.8, 'w': 0.3, 'at': 14.0}], 'marks': []}
        E, _ = lint(base(extra=[sc(2, 13.7, 8.0, kind='sabaan', sabaan=sab)]), ep=ep)
        case('chủ thể sa bàn cách đáy < 180 px → chặn', has(E, 'chủ thể sa bàn/minh họa xuống tới'))
        # thẻ Cấp 2 đè vật trên ảnh tư liệu có keepout
        s2 = sc(2, 13.7, 8.0, kind='still', infocard={'type': 'person', 'text': 'Walter Schirra · Kommandant, 42', 'start': 14.0, 'dur': 4.0})
        E, _ = lint(base(extra=[s2]), plan={'s002': {'id': 's002', 'keepout': [[0, 900, 700, 990]]}}, ep=ep)
        case('thẻ Cấp 2 đè vùng keepout → chặn', has(E, 'thẻ "Walter Schirra · Kommandant, 42" đè vật'))
        E, _ = lint(base(extra=[s2]), plan={'s002': {'id': 's002', 'keepout': [[900, 200, 1500, 700]]}}, ep=ep)
        case('thẻ Cấp 2 ngoài vùng keepout → đạt', not has(E, 'đè vật'), '; '.join(E))
    # khe chữ ≥ 12 px, đáy 40 px
    c1 = {'ax': 900, 'ay': 500, 'ex': 1000, 'ey': 400, 'lx': 1080, 'text': 'Tank A'}
    c2 = {**c1, 'ay': 540, 'ey': 440, 'text': 'Tank B'}
    E, _ = lint(base(extra=[sc(2, 13.7, 8.0, kind='illus', illus={'method': 'a', 'items': [], 'layers': [], 'callouts': [c1, c2]})]))
    case('hai hộp chữ cách < 12 px → chặn', has(E, 'hai hộp chữ cách'))
    c3 = {'ax': 900, 'ay': 940, 'ex': 1000, 'ey': 1040, 'lx': 1080, 'text': 'Boden'}
    E, _ = lint(base(extra=[sc(2, 13.7, 8.0, kind='illus', illus={'method': 'a', 'items': [], 'layers': [], 'callouts': [c3]})]))
    case('chữ xuống vùng 40 px đáy → chặn', has(E, 'px đáy (thanh YouTube)'))
    hb = dict(HERO, at='bl')
    s2 = sc(2, 13.7, 8.0, infocard={'type': 'person', 'text': 'Walter Schirra · Kommandant, 42', 'start': 14.0, 'dur': 4.0},
            hero={**hb, 'start': 14.5})
    E, _ = lint(base(extra=[s2]))
    case('thẻ Cấp 1 dưới trái cùng lúc thẻ Cấp 2 → hai hộp chữ chồng → chặn', has(E, 'hai hộp chữ cách'))

    # thẻ Cấp 2 3-6 s (infocard_checks) theo cờ episode.json
    def ic_run(dur, on):
        epi = {'scenes': [sc(0, 0.0, 6.0), sc(1, 6.0, 10.0, infocard={'type': 'person', 'text': 'Walter Schirra · Kommandant, 42',
                                                                         'start': 6.5, 'dur': dur})],
               'cards': [], 'otons': [], 'chapters': [], **({'cards59': True} if on else {})}
        E, W = [], []
        PL.infocard_checks(epi, 600.0, FACTS, E, W)
        return has(E, 'hiện')
    case('thẻ Cấp 2 5,5 s: chặn ở tập cũ (3-4 s), đạt từ E008 (3-6 s)', ic_run(5.5, False) and not ic_run(5.5, True))
    case('thẻ Cấp 2 6,5 s: chặn cả từ E008', ic_run(6.5, True))
    case('thẻ Cấp 2 2,5 s (cảnh co quá ngắn): chặn từ E008', ic_run(2.5, True))

    # khai khóa v5.9 ở tập cũ → báo, không bỏ im lặng
    E = []
    PL.v59_decl_checks({'scenes': [{'id': 's001', 'hero': {}}, {'id': 's002', 'illus': {'callouts': [{}]}}]}, False, E)
    case('E007 khai hero / illus.callouts → chặn (bộ dựng không vẽ)', len(E) == 2)
    E = []
    PL.v59_decl_checks({'scenes': [{'id': 's001', 'hero': {}}]}, True, E)
    case('E008 khai hero → không báo', not E)

    # băm bộ mẫu tập cũ không đổi
    src = render.REM / 'src'
    v59f = [src / 'components' / 'V59.tsx', src / 'components' / 'Callout.tsx']
    case('V59.tsx, Callout.tsx là file chọn bật [optin:file]: không vào code_sha',
         all(f.exists() and render.strip_optin(f.name, f.read_bytes()) == b'' for f in v59f))
    left = []
    for f in (src / 'Episode.tsx', src / 'types.ts', src / 'components' / 'Illus.tsx'):
        b = render.strip_optin(f.name, f.read_bytes()).decode()
        left += [f'{f.name}: {w}' for w in ('cards59', 'V59', 'Callout', 'hero59', 'brackets', 'Hero59') if w in b]
    case('mọi dòng v5.9 trong Episode.tsx/types.ts/Illus.tsx mang dấu [optin] (bỏ ra thì về đúng bản cũ)', not left, ', '.join(left))
    s = {'id': 's001', 'kind': 'clip'}
    case('uses_optin: tập cũ (không cards59) giữ băm cũ, tập cards59 băm thêm optin_sha',
         not render.uses_optin({}, s) and render.uses_optin({'cards59': True}, s))

    # bản sửa contact_sheet.py (v5.9 Remotion cho mọi cảnh có phần tử v5.9 + burn_bar đáy 40 px) và gpt_review.py V59_SEVERE
    s_plain = sc(10, 10.0, 5.0, kind='clip')
    s_hero = sc(11, 5.7, 6.3, kind='clip', hero=dict(HERO))
    s_ic = sc(12, 20.0, 8.0, kind='still', infocard={'type': 'person', 'text': 'Walter Schirra · Kommandant, 42', 'start': 24.5, 'dur': 3.0})
    s_cap = sc(13, 30.0, 6.0, kind='doc', caption='Startkomplex 19')
    s_cal = sc(14, 40.0, 5.0, kind='still', callouts=[{'ax': 900, 'ay': 500, 'ex': 1000, 'ey': 400, 'lx': 1080, 'text': 'Tank'}])
    s_brk = sc(15, 50.0, 5.0, kind='still', brackets=[{'x': 800, 'y': 400, 'w': 200, 'h': 200}])
    s_ill = sc(16, 60.0, 6.0, kind='illus')
    case('contact_sheet.use_remotion: cards59=False chỉ chụp illus',
         CS.use_remotion(s_ill, False) and not any(CS.use_remotion(x, False) for x in (s_plain, s_hero, s_ic, s_cap, s_cal, s_brk)))
    case('contact_sheet.use_remotion: cards59=True chụp illus + mọi cảnh có hero/infocard/caption/callouts/brackets',
         all(CS.use_remotion(x, True) for x in (s_ill, s_hero, s_ic, s_cap, s_cal, s_brk)) and not CS.use_remotion(s_plain, True))

    t_hero = CS.remotion_times(s_hero)
    t_ic = CS.remotion_times(s_ic)
    t_ill = CS.remotion_times(s_ill)
    case('contact_sheet.remotion_times: khớp expected_frames và lấy trúng giữa thẻ hero/infocard',
         len(t_hero) == CS.expected_frames(s_hero) == 4
         and any(6.0 <= s_hero['start'] + t <= 10.5 for t in t_hero)
         and len(t_ic) == CS.expected_frames(s_ic) == 1
         and 24.5 <= s_ic['start'] + t_ic[0] <= 27.5
         and len(t_ill) == 3)

    from PIL import Image
    def _ink(im, box):
        return sum(1 for x in range(box[0], box[2]) for y in range(box[1], box[3]) if sum(im.getpixel((x, y))) > 200)
    bar_spec = {'left': '20:05 UTC', 'right': '20:17 UTC'}
    im_old = CS.burn_bar(Image.new('RGB', (CS.TW, CS.TH), (0, 0, 0)), bar_spec, v59=False)
    im_v59 = CS.burn_bar(Image.new('RGB', (CS.TW, CS.TH), (0, 0, 0)), bar_spec, v59=True)
    # 40 px trên 1080p = 7 px trên TH=189: bản v5.9 giữ trống 7 px đáy và vẽ thanh ở dải trên (TH-16..TH-7)
    case('contact_sheet.burn_bar(v59=True): giữ trống vùng 40 px đáy (7 px trên 189p), vẽ thanh phía trên',
         _ink(im_old, (0, CS.TH - 6, CS.TW, CS.TH)) > 20
         and _ink(im_v59, (0, CS.TH - 7, CS.TW, CS.TH)) == 0
         and _ink(im_v59, (0, CS.TH - 16, CS.TW, CS.TH - 7)) > 20)

    with tempfile.TemporaryDirectory() as td:
        ep_cs = Path(td) / 'E006_cs'
        (ep_cs / 'build' / 'public').mkdir(parents=True)
        rz.save_json(ep_cs / 'build' / 'episode.json', {
            'cards59': True,
            'chapters': [{'id': 'ch01', 'num': 1, 'title': 'X', 'start': 0.0, 'end': 30.0, 'bar': bar_spec}],
        })
        rem_img = Path(td) / 'rem.jpg'
        Image.new('RGB', (CS.TW, CS.TH), (10, 40, 10)).save(rem_img, quality=95)
        got_rem = CS.grab(ep_cs, s_hero, 4, illus={s_hero['id']: [rem_img]}, v59=True)[0]
        got_bar = CS.grab(ep_cs, {'id': 's999', 'ch': 'ch01', 'kind': 'black', 'start': 5.0, 'end': 9.0}, 3)[0]
        # cảnh chụp bằng Remotion giữ nguyên khung Remotion (không vẽ đè burn_bar/burn_caption PIL); cảnh thường có cards59 vẽ burn_bar ở 40 px
        case('contact_sheet.grab: cảnh trong illus dùng thẳng ảnh Remotion; cảnh thường cards59 dùng burn_bar 40 px',
             _ink(got_rem, (0, CS.TH - 16, CS.TW, CS.TH)) == 0
             and _ink(got_bar, (0, CS.TH - 7, CS.TW, CS.TH)) == 0
             and _ink(got_bar, (0, CS.TH - 16, CS.TW, CS.TH - 7)) > 20)

    case('gpt_review.V59_SEVERE: ghi rõ ChapterBar59 cố định 40 px, không bắt lỗi trên ảnh ghép thu nhỏ 336×189',
         'ChapterBar59' in GR.V59_SEVERE and '336×189' in GR.V59_SEVERE and 'KHÔNG bắt lỗi độ cao 40 px' in GR.V59_SEVERE)
    print(f'\n{sum(R)}/{len(R)} ĐẠT')
    return 0 if all(R) else 1


if __name__ == '__main__':
    sys.exit(main())
