"""Thử máy kiểm "hình kiểu phim tài liệu" (rà khuôn mẫu 2026-12-06, Fable 5.2 vòng 1 SỬA; plan_lint.doc_look_checks, prep_assets).

  .venv/bin/python core/tests/test_doc_look.py
Dữ liệu dựng tay, không đọc media, không ghi gì.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scripts'))
import plan_lint as PL  # noqa: E402
import prep_assets as PA  # noqa: E402
import timeline as TL  # noqa: E402

R = []


def case(name, ok, detail=''):
    R.append(ok)
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {name}{': ' + detail if detail else ''}")


def run(scenes, otons=(), oton=None, plan=None, chapters=()):
    epi = {'scenes': scenes, 'cards': [], 'otons': list(otons), 'chapters': list(chapters)}
    ctx = {s['id']: {'stand_in': s.get('stand_in'), 'src': s.get('src')} for s in scenes}
    pl = plan or {s['id']: s for s in scenes}
    E, W = [], []
    PL.doc_look_checks(epi, ctx, pl, oton or {}, 10 ** 6, E, W)
    return E, W


def sc(i, t, d=4.0, kind='clip', **kw):
    return {'id': f's{i:03d}', 'ch': 'ch01', 'start': t, 'end': t + d, 'kind': kind, **kw}


def main():
    # M1
    E, _ = run([sc(1, 0)], oton={'o01': {'who': 'Sprecher des Films „Starfish Prime Event Interim Report by Commander JTF-8“ · 1962', 'sub': 'x'}})
    case('M1 tên phim dưới phụ đề bị bắt', any('M1' in e for e in E))
    E, _ = run([sc(1, 0)], oton={'o01': {'who': 'John F. Kennedy · 1963', 'sub': 'x'}})
    case('M1 "Tên · năm" cho qua', not any('M1' in e for e in E))
    # M3
    ot = [{'start': 1, 'dur': 8, 'sub': 'Gestern…', 'who': 'John F. Kennedy · 1963'}]
    E, _ = run([sc(1, 0, 10)], otons=ot, oton={'o01': {'sub': 'Gestern…', 'who': 'John F. Kennedy · 1963'}})
    case('M3 tiếng gốc không hình người nói bị bắt', any('M3' in e for e in E))
    E, _ = run([sc(1, 0, 10, speaker_shot=True)], otons=ot, oton={'o01': {'sub': 'Gestern…', 'who': 'John F. Kennedy · 1963'}})
    case('M3 có speaker_shot: cho qua', not any('M3' in e for e in E))
    E, _ = run([sc(1, 0, 10)], otons=ot, oton={'o01': {'sub': 'Gestern…', 'who': 'John F. Kennedy · 1963', 'speaker_absent': 'chỉ có bản ghi âm'}})
    case('M3 speaker_absent có lý do: cho qua', not any('M3' in e for e in E))
    E, _ = run([sc(1, 0, 10)], otons=[{'start': 1, 'dur': 8, 'sub': 'x', 'who': ''}])
    case('M3 người đọc vô danh: miễn', not any('M3' in e for e in E))
    # M4
    E, _ = run([sc(1, 0, 3, push=True)] + [sc(i, 10 * i, 8) for i in range(2, 8)])
    case('M4 push trên cảnh 3 s bị bắt', any('push trên cảnh' in e for e in E))
    E, _ = run([sc(i, 10 * i, 8, push=True) for i in range(1, 4)] + [sc(i, 10 * i, 8) for i in range(4, 8)])
    case('M4 3/7 clip push (> 20%) bị bắt', any('clip có push' in e for e in E))
    # M7
    E, _ = run([sc(1, 0, 6, kind='doc')])
    case('M7 tài liệu không focus bị bắt', any('M7' in e for e in E))
    E, _ = run([sc(1, 0, 6, kind='doc', focus={'at': 0.8, 'x': .5, 'y': .3, 'scale': 2.4})])
    case('M7 tài liệu focus 2,4 trong 0,8 s: cho qua', not any('M7' in e for e in E))
    E, _ = run([sc(i, 7 * i, 6, kind='doc', focus={'at': 7 * i + .5, 'x': .5, 'y': .3, 'scale': 2.4}) for i in range(1, 4)])
    case('M7 3 cảnh tài liệu một chương bị bắt', any('cảnh tài liệu (' in e for e in E))
    # M9
    sc9 = [sc(i, 4 * i, 4, src='F08', stand_in='Lehrfilm') for i in range(1, 5)] + [sc(i, 4 * i, 4, src='F01') for i in range(5, 30)]
    E, _ = run(sc9)
    case('M9 4 cảnh đứng thay liền cùng nguồn bị bắt', any('liền nhau cùng nguồn' in e for e in E))
    case('M9 một nguồn đứng thay > 8% bị bắt', any('đứng thay 1' in e and 'F08' in e for e in E), '; '.join(E))
    # M6
    _, W = run([sc(1, 0, 4, caption='Tightrope, November 1962')], chapters=[{'id': 'ch02', 'start': 0, 'titleDur': 3.2}])
    case('M6 nhãn trùng tên chương: cảnh báo', any('M6' in w for w in W))
    # tên người nói + ngày (Sếp chốt 2026-12-06): lần đầu, then chốt, quay lại sau người khác hoặc > 60 s
    K = 'John F. Kennedy · 26. Juli 1963'
    ots = {'o01': {'start': 10, 'dur': 8, 'who': K}, 'o02': {'start': 30, 'dur': 6, 'who': K},
           'o03': {'start': 50, 'dur': 6, 'who': 'Sprecher des Films'}, 'o04': {'start': 70, 'dur': 6, 'who': K},
           'o05': {'start': 90, 'dur': 6, 'who': K}, 'o06': {'start': 200, 'dur': 6, 'who': K}, 'o07': {'start': 210, 'dur': 5, 'who': K}}
    sh = TL.who_plan(ots, {'o07'})
    case('tên: lần đầu hiện (o01)', 'o01' in sh)
    case('tên: cùng người nói tiếp trong 60 s không hiện (o02, o05)', 'o02' not in sh and 'o05' not in sh, str(sorted(sh)))
    case('tên: người đọc vô danh không hiện (o03)', 'o03' not in sh)
    case('tên: quay lại sau người khác nói hiện (o04)', 'o04' in sh)
    case('tên: quay lại sau > 60 s hiện (o06)', 'o06' in sh)
    case('tên: lời trích then chốt hiện (o07)', 'o07' in sh)
    E = []
    PL.key_oton_checks({'otons': {f'o0{i}': {'speaker': True} for i in range(1, 5)}}, {f'o0{i}': {'who': K} for i in range(1, 5)}, E)
    case('then chốt: 4 > trần 3 bị bắt', any('tối đa 3' in e for e in E))
    E = []
    PL.key_oton_checks({'otons': {'o03': {'speaker': True}, 'o09': {'speaker': True}}}, {'o03': {'who': 'Sprecher des Films'}}, E)
    case('then chốt: id lạ và người vô danh bị bắt', len(E) == 2, '; '.join(E))
    # N1
    case('N1 chọn khung cắt chặt hơn', PA.tighter('704:480:8:0', '676:480:22:0') == '676:480:22:0')
    case('N1 cắt thêm mép 1%', PA.inset('704:480:8:0') == '692:472:14:4')
    case('N1 không cắt nguồn 16:9', PA.inset('iw:ih:0:0') == 'iw:ih:0:0')
    bad = sum(1 for x in R if not x)
    print(f'\n{len(R) - bad}/{len(R)} ĐẠT')
    raise SystemExit(1 if bad else 0)


if __name__ == '__main__':
    main()
