"""Thử luật thẻ thông tin + thanh dòng thời gian chương (Sếp chốt 2026-12-07, phương án A+B, áp từ E006; config infocards;
card-rules mục 7).

  .venv/bin/python core/tests/test_infocards.py
Kiểm plan_lint.infocard_checks, timeline.chapter_bar, render.plan_chunks (băm cảnh tập cũ không đổi), ban_dich._screen_texts,
gemini_run.infocard_block, rz.cards6. Dữ liệu dựng tay, không đọc media, không ghi gì.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scripts'))
import ban_dich as BD  # noqa: E402
import plan_lint as PL  # noqa: E402
import rz  # noqa: E402
import timeline as TL  # noqa: E402

R = []
FACTS = """| F01 | Steve Bales, 26 tuổi, Flugdirektor-Assistent (Guidance Officer) | NASA |
| F02 | 20. Juli 1969, 20:05 UTC Eagle tách khỏi Columbia ở Mondorbit | NASA |
| F03 | Eagle nặng 15 Tonnen, chở 2 Astronauten | NASA |
| F04 | 20:17 UTC Eagle đáp | NASA |
"""


def case(name, ok, detail=''):
    R.append(ok)
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {name}{': ' + detail if detail else ''}")


def sc(i, t, d=8.0, **kw):
    return {'id': f's{i:03d}', 'ch': 'ch01', 'start': t, 'end': t + d, 'kind': 'clip', **kw}


def card(typ, text, start, dur=3.5):
    return {'type': typ, 'text': text, 'start': start, 'dur': dur}


BAR = {'id': 'ch01', 'num': 1, 'title': 'Der Abstieg', 'start': 30.0, 'titleDur': 3.2, 'bar': {'left': '20:05 UTC', 'right': '20:17 UTC'}, 'end': 600}


def run(scenes, otons=None, chapters=None, facts=FACTS, end=600.0, lead=True):
    # cảnh mở s000 ở 0-6 s (lần chuyển cảnh đầu giây 6) để thẻ ở cảnh khác không dính luật "cảnh mở"
    pre = [sc(0, 0, 6.0)] if lead else []
    epi = {'scenes': pre + scenes, 'cards': [], 'otons': otons or [], 'chapters': [BAR] if chapters is None else chapters}
    E, W = [], []
    PL.infocard_checks(epi, end, facts, E, W)
    return E, W


def has(E, s):
    return any(s in e for e in E)


def main():
    K = rz.CFG['infocards']
    case('config infocards.from = 6 (E001-E005 không dựng lại), tập thử E9xx cũng áp',
         K['from'] == 6 and not rz.cards6(Path('E005_x')) and rz.cards6(Path('E006_x')) and rz.cards6(Path('E990_x')))
    case('config trần 4 lớp chữ mỗi 60 s, thẻ 3-4 s, tối đa 10 chữ',
         int(K['layers_per_min']) == 4 and float(K['window']) == 60 and K['dur_min'] == 3.0 and K['dur_max'] == 4.0 and K['words_max'] == 10)

    ok = [sc(1, 40, infocard=card('person', 'Steve Bales · Flugdirektor-Assistent, 26', 40.0)),
          sc(2, 60, infocard=card('time', '20. Juli 1969 · 20:05 UTC · Mondorbit', 60.0)),
          sc(3, 80, infocard=card('craft', 'Eagle · 15 Tonnen · 2 Astronauten', 80.0))]
    E, W = run(ok)
    case('ba thẻ mẫu của Sếp cho qua', not E, '; '.join(E + W))

    E, _ = run([sc(1, 40, infocard=card('ort', 'Houston · 1969', 40.0))])
    case('loại thẻ lạ bị bắt', has(E, 'không hợp lệ'))
    E, _ = run([sc(1, 40, infocard=card('person', 'Steve Bales, Flugdirektor-Assistent der NASA im Kontrollraum von Houston in Texas, 26', 40.0))])
    case('thẻ quá 10 chữ bị bắt', has(E, 'dài'))
    E, _ = run([sc(1, 40, infocard=card('person', 'Steve Bales: Flugdirektor-Assistent, 26', 40.0))])
    case('dấu hai chấm kiểu slide bị bắt', has(E, 'kiểu slide'))
    E, _ = run([sc(1, 40, infocard=card('craft', '1. Eagle · 15 Tonnen', 40.0))])
    case('gạch số "1. Eagle" bị bắt (ngày „20. Juli“ thì không)', has(E, 'kiểu slide'))
    E, _ = run([sc(1, 40, infocard=card('craft', 'Eagle Mondfähre', 40.0))])
    case('thẻ tàu thiếu " · " và con số bị bắt', has(E, '" · "') and has(E, 'con số'))
    E, W = run([sc(1, 40, infocard=card('person', 'Steve Bales · Flugdirektor-Assistent', 40.0))])
    case('thẻ nhân vật thiếu tuổi: cảnh báo, không chặn', not E and has(W, 'tuổi'), '; '.join(E))
    E, _ = run([sc(1, 40, infocard=card('time', '20. Juli 1969 · Fernsehbild', 40.0))])
    case('chữ loại hình "Fernsehbild" trên thẻ bị bắt', has(E, 'loại hình'))
    E, _ = run([sc(1, 40, infocard=card('craft', 'Eagle · 15 Tonnen · KI', 40.0))])
    case('chữ "KI" trên thẻ bị bắt', has(E, 'loại hình hoặc AI'))
    E, _ = run([sc(1, 40, infocard=card('craft', 'Eagle · 15 Tonnen · NASA/JSC', 40.0)), sc(2, 60, infocard=card('time', 'Quelle: NASA · 1969', 60.0))])
    case('tiền tố credit "Quelle:" bị bắt', has(E, 'credit') or has(E, 'nguồn'))

    # thời lượng, gọn trong cảnh
    E, _ = run([sc(1, 40, infocard=card('craft', 'Eagle · 15 Tonnen', 40.0, dur=2.0))])
    case('thẻ hiện 2 s bị bắt (3-4 s)', has(E, 'hiện 2.0 s'))
    E, _ = run([sc(1, 40, infocard=card('craft', 'Eagle · 15 Tonnen', 40.0, dur=5.0))])
    case('thẻ hiện 5 s bị bắt', has(E, 'hiện 5.0 s'))
    E, _ = run([sc(1, 40, 3.0, infocard=card('craft', 'Eagle · 15 Tonnen', 40.0))])
    case('thẻ tràn ra ngoài cảnh 3 s bị bắt', has(E, 'tràn ngoài cảnh'))
    E, _ = run([sc(1, 40, caption='Kontrollraum Houston', infocard=card('craft', 'Eagle · 15 Tonnen', 41.0))])
    case('cảnh có cả chú thích và thẻ bị bắt', has(E, 'cả chú thích và thẻ'))

    # hook 8 s đầu: được có thẻ, nhưng không trên cảnh mở
    E, _ = run([sc(1, 0, 6.0, infocard=card('time', '20. Juli 1969 · 20:05 UTC', 1.0))], lead=False)
    case('thẻ trên cảnh mở (hình ấn tượng nhất) bị bắt', has(E, 'cảnh mở'))
    E, _ = run([sc(1, 6.0, 6.0, infocard=card('time', '20. Juli 1969 · 20:05 UTC', 6.0))], chapters=[])
    case('thẻ lúc 6 s (sau lần chuyển cảnh đầu, trong 8 s đầu) cho qua', not E, '; '.join(E))
    # điểm a Sếp chốt 2026-12-08: thẻ trong 8 s đầu chỉ từ giây 5-8, cảnh mở sạch (cảnh mở ngắn hơn 5 s vẫn không có thẻ trước giây 5)
    E, _ = run([sc(0, 0, 4.0), sc(1, 4.0, 6.0, infocard=card('time', '20. Juli 1969 · 20:05 UTC', 4.2))], lead=False, chapters=[])
    case('thẻ lúc 4,2 s ở cảnh thứ hai (trước giây 5) bị bắt; config hook_from = 5', has(E, 'chỉ từ giây 5') and K['hook_from'] == 5.0,
         '; '.join(E))

    # chồng nhau, trần 4 lớp/phút (tính chung chú thích)
    E, _ = run([sc(1, 40, infocard=card('craft', 'Eagle · 15 Tonnen', 40.0)), sc(2, 48, caption='Kontrollraum Houston')], chapters=[])
    case('thẻ + chú thích cách 8 s cho qua (không chồng)', not E, '; '.join(E))
    E, _ = run([sc(1, 40, 2.5, infocard=card('craft', 'Eagle · 15 Tonnen', 40.0, dur=3.0)), sc(2, 42.5, caption='Kontrollraum Houston')], chapters=[])
    case('thẻ tràn cảnh + chồng chú thích cảnh sau bị bắt', has(E, 'chồng') or has(E, 'tràn'))
    five = [sc(1, 40, infocard=card('craft', 'Eagle · 15 Tonnen', 40.0)),
            sc(2, 50, caption='Kontrollraum Houston'),
            sc(3, 60, infocard=card('person', 'Steve Bales · Flugdirektor-Assistent, 26', 60.0)),
            sc(4, 70, caption='Mondfähre im Mondorbit'),
            sc(5, 80, infocard=card('time', '20. Juli 1969 · 20:17 UTC', 80.0))]
    E, _ = run(five, chapters=[])
    case('5 lớp chữ (3 thẻ + 2 chú thích) trong 60 s bị bắt', has(E, 'tối đa 4 mỗi phút'))
    E, _ = run(five[:4], chapters=[])
    case('4 lớp chữ trong 60 s cho qua', not has(E, 'mỗi phút'), '; '.join(E))
    E, _ = run([sc(1, 40, infocard=card('craft', 'Eagle · 15 Tonnen', 40.0)), sc(2, 52, infocard=card('craft', 'Eagle · 15 Tonnen', 52.0))], chapters=[])
    case('thẻ lặp đúng chữ bị bắt (mốc then chốt 1 lần)', has(E, 'lặp đúng thẻ'))
    E, _ = run([sc(1, 40, infocard=card('craft', 'Eagle · 15 Tonnen', 40.0)), sc(2, 52, infocard=card('craft', 'Eagle · 2 Astronauten', 52.0))], chapters=[])
    case('cùng chủ thể, thông tin mới: cho qua (luật B)', not E, '; '.join(E))

    # tên chương, tiếng gốc
    E, _ = run([sc(1, 30, infocard=card('craft', 'Eagle · 15 Tonnen', 31.0))])
    case('thẻ chồng tên chương bị bắt', has(E, 'chồng tên chương'))
    ot = [{'start': 40.0, 'dur': 5.0, 'sub': '…', 'who': 'Steve Bales · 20. Juli 1969', 'showWho': True}]
    E, _ = run([sc(1, 40, infocard=card('person', 'Steve Bales · Flugdirektor-Assistent, 26', 40.0))], otons=ot, chapters=[])
    case('thẻ nhân vật cùng lúc tên người nói dưới phụ đề bị bắt', has(E, 'tên người nói'))
    ot[0]['showWho'] = False
    E, W = run([sc(1, 40, infocard=card('person', 'Steve Bales · Flugdirektor-Assistent, 26', 40.0))], otons=ot, chapters=[])
    case('thẻ nhân vật cùng phụ đề không hiện tên: cho qua, cảnh báo vị trí', not E and has(W, 'góc trên trái'), '; '.join(E))

    # cổng kiểm sự thật: số và tên phải có trong facts.md
    E, _ = run([sc(1, 40, infocard=card('craft', 'Eagle · 16 Tonnen', 40.0))], chapters=[])
    case('con số không có trong facts.md bị bắt', has(E, '16 không có trong facts.md') or has(E, '16, ') or has(E, ': 16'))
    E, _ = run([sc(1, 40, infocard=card('person', 'Gene Kranz · Flugdirektor, 35', 40.0))], chapters=[])
    case('tên người không có trong facts.md bị bắt', has(E, 'Gene Kranz'))
    E, _ = run([sc(1, 40, infocard=card('time', '20. Juli 1969 · 20:06 UTC', 40.0))], chapters=[])
    case('giờ 20:06 (facts ghi 20:05) bị bắt', has(E, '20:06'))

    # thanh dòng thời gian chương
    E, _ = run([], chapters=[{**BAR, 'bar': None}])
    case('chương 1 thiếu thanh dòng thời gian bị bắt', has(E, 'chưa có thanh'))
    E, _ = run([], chapters=[{**BAR, 'num': 0, 'bar': None}])
    case('chương 0 (mở đầu) không bắt buộc thanh', not E, '; '.join(E))
    E, _ = run([], chapters=[{**BAR, 'bar': {'left': '20:05 UTC', 'right': '20:19 UTC'}}])
    case('mốc thanh không có trong facts.md bị bắt', has(E, '20:19'))
    E, _ = run([], chapters=[{**BAR, 'bar': {'left': '20:05 UTC', 'right': ''}}])
    case('thanh thiếu một đầu bị bắt', has(E, 'rỗng'))

    # khai mà bộ dựng không vẽ: báo lỗi, không bỏ im lặng (Fable 5.2 vòng 1)
    epi_d = {'chapters': [{'id': 'ch01'}, {'id': 'ch02'}]}
    E = []
    PL.infocard_decl_checks({'scenes': [{'id': 's1', 'infocard': {'type': 'craft', 'text': 'Eagle · 15 Tonnen'}}]}, epi_d, False, E)
    case('khai infocard ở tập trước E006 bị bắt', has(E, 'trước E006'))
    E = []
    PL.infocard_decl_checks({'scenes': [{'id': 's1', 'infocard': 'Eagle · 15 Tonnen'}, {'id': 's2', 'infocard': {'type': 'craft', 'txt': 'x'}}],
                             'chapter_bars': {'ch00': {'left': 'a', 'right': 'b'}, 'ch01': {'left': 'a', 'right': 'b'}}}, epi_d, True, E)
    case('infocard không phải dict, khóa lạ, thanh cho ch00 bị bắt; ch01 thì không',
         has(E, 's1: infocard phải là') and has(E, 'khóa lạ') and has(E, 'chapter_bars.ch00') and not has(E, 'chapter_bars.ch01'), '; '.join(E))

    # timeline.chapter_bar: chỉ thêm khóa khi edl.json khai
    chs = [{'id': 'ch00', 'start': 0.0}, {'id': 'ch01', 'start': 30.0}, {'id': 'ch02', 'start': 300.0}]
    b1 = TL.chapter_bar(chs[1], chs, {'ch01': {'left': '20:05 UTC', 'right': '20:17 UTC'}}, 900.0)
    b2 = TL.chapter_bar(chs[2], chs, {'ch01': {'left': 'a', 'right': 'b'}}, 900.0)
    b3 = TL.chapter_bar(chs[2], chs, {'ch02': {'left': '1970', 'right': '1972'}}, 900.0)
    case('chapter_bar: end = đầu chương sau; chương không khai → {}; chương cuối end = hết lời',
         b1 == {'bar': {'left': '20:05 UTC', 'right': '20:17 UTC'}, 'end': 300.0} and b2 == {} and b3['end'] == 900.0, f'{b1} {b2} {b3}')

    # ban_dich: bản dịch có phần thẻ thông tin + thanh dòng thời gian
    plan = {'scenes': [{'id': 's001', 'infocard': {'type': 'person', 'text': 'Steve Bales · Flugdirektor-Assistent, 26'}}],
            'chapter_bars': {'ch01': {'left': '20:05 UTC', 'right': '20:17 UTC'}}}
    st = dict(BD._screen_texts(plan))
    case('ban_dich có mục thẻ thông tin và thanh dòng thời gian',
         st.get('Thẻ thông tin (nhân vật / mốc / tàu-thiết bị)') == ['Steve Bales · Flugdirektor-Assistent, 26']
         and st.get('Thanh dòng thời gian chương') == ['20:05 UTC → 20:17 UTC'], str(st))

    # bộ dựng: thẻ và thanh ở nửa trái / mép dưới, không vào góc logo phải trên
    lab = (HERE.parent / 'remotion' / 'src' / 'components' / 'Labels.tsx').read_text(encoding='utf-8')
    epx = (HERE.parent / 'remotion' / 'src' / 'Episode.tsx').read_text(encoding='utf-8')
    bar_src = lab.split('export const ChapterBar', 1)[1] if 'export const ChapterBar' in lab else ''
    case('bộ dựng: thẻ dùng DocCaption (góc dưới trái, cùng kiểu chữ chú thích), thanh ở mép dưới, không top/right góc logo',
         '<DocCaption text={ic.text}' in epx and 'bottom: 18' in bar_src and 'top:' not in bar_src.split('position: \'absolute\', left: SAFE.x', 1)[1][:80])

    # băm cảnh tập cũ không đổi khi không khai thẻ/thanh (render.plan_chunks chỉ thêm khóa bar khi có)
    rsrc = (HERE.parent / 'scripts' / 'render.py').read_text(encoding='utf-8')
    case('render: khóa bar chỉ thêm khi chương có thanh', "if bars:" in rsrc and "over['bar'] = bars" in rsrc)

    print(f'\n{sum(R)} ĐẠT, {len(R) - sum(R)} KHÔNG ĐẠT')
    return 0 if all(R) else 1


if __name__ == '__main__':
    sys.exit(main())
