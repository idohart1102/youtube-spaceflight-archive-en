"""Id cảnh ổn định và ngoại lệ ảnh ghép không bị chấm lại (sổ lỗi 74, 75); cảnh đã bỏ khỏi edl không làm trang "cũ" (sổ lỗi 48).

  .venv/bin/python core/tests/test_scene_ids.py [<thư mục thử>]

Tập giả E908 trong thư mục thử (không đụng episodes/ thật, không gọi model: GPT giả). Ca:
 (1) scene_ids.match/assign: ghép theo nội dung, theo nguồn + điểm vào, theo chỗ; id đã dùng không cấp lại.
 (2) timeline.py chạy 2 lần: lần 2 edl.json đánh số lại toàn bộ (kiểu script tập sinh lại) và đổi điểm vào của 1 cảnh
     → mọi cảnh không đổi giữ id và h0, edl.json ghi lại id ổn định, contact_sheet.py --stale chỉ đưa 1 cảnh vào trang soi,
     gpt_review sheet chỉ chấm 1 cảnh, lượt trượt không cộng cho cảnh khác.
 (2b) đối chứng --raw-ids (hành vi cũ): cả 6 cảnh mất duyệt.
 (3) cảnh có ngoại lệ còn hiệu lực ở qa/asset_override.md: không vào --stale, không gửi GPT, không cộng lượt;
     cảnh đó đổi nội dung thì ngoại lệ hết hiệu lực và cảnh vào --stale.
"""
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-sceneids-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402
import scene_ids  # noqa: E402
import timeline  # noqa: E402
import contact_sheet as cs  # noqa: E402
import gpt_review as gr  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


# (1) hàm ghép
def d(i, sig, foot=None, ch='ch01', kind='clip', start=0.0):
    return {'id': i, 'sig': sig, 'foot': foot, 'ch': ch, 'kind': kind, 'start': start}


old = [d('s001', 'a', ('clip', 'F01', 1.0), start=0), d('s002', 'b', ('clip', 'F01', 9.0), start=4),
       d('s003', 'c', None, kind='illus', start=8), d('s004', 'z', ('clip', 'F02', 5.0), start=12)]
new = [d('x1', 'a', ('clip', 'F01', 1.0), start=0.5), d('x2', 'b2', ('clip', 'F01', 9.0), start=4.5),
       d('x3', 'c2', None, kind='illus', start=8.4), d('x4', 'n', ('clip', 'F09', 0.0), start=30)]
ids, got = scene_ids.assign(old, new, ['x1', 'x2', 'x3', 's004'], {'s001', 's002', 's003', 's004'})
check('1 ghép: nội dung → s001, nguồn+điểm vào → s002, chỗ (cùng chương/loại, lệch ≤1 s) → s003',
      ids[:3] == ['s001', 's002', 's003'], str(ids))
check('1b cảnh mới không nhận id đã dùng (s004 của cảnh đã bỏ) mà nhận id kế tiếp', ids[3] == 's005', str(ids))
ids2, _ = scene_ids.assign(old, new[:1] + [d('p777', 'q', None, kind='black', start=99)], ['s001', 'p777'], {'s001', 's002'})
check('1c cảnh mới có id edl chưa từng dùng thì giữ id đó', ids2 == ['s001', 'p777'], str(ids2))

# (2) tập giả chạy timeline thật
shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'
ep = rz.EPISODES / 'E908_test'
for sub in ('voice', 'qa', 'media', 'build/public/clips'):
    (ep / sub).mkdir(parents=True, exist_ok=True)
rz.save_yaml(ep / 'status.yaml', {'episode': 'E908', 'step': '4b', 'skin': 'raumzeugen', 'logo': False})
(ep / 'log.md').write_text('')
(ep / 'script.de.md').write_text('notiz\n---\nEins zwei drei vier fünf sechs sieben acht.\n\n[KAPITEL: Weiter]\n'
                                 'Neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn.\n', encoding='utf-8')
for seg, words in (('ch00_1', 'Eins zwei drei vier fünf sechs sieben acht.'),
                   ('ch01_1', 'Neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn.')):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', '12',
                    str(ep / 'voice' / f'{seg}.mp3')], check=True)
    rz.save_json(ep / 'voice' / f'{seg}.words.json', {'words': [{'w': w, 's': k * 1.4, 'e': k * 1.4 + 1.0}
                                                               for k, w in enumerate(words.split())]})
rz.save_yaml(ep / 'footage.yaml', {f'F0{k}': {'file': f'media/F0{k}.mp4', 'year': 1973, 'title': f'Film {k}'} for k in range(1, 4)})
rz.save_yaml(ep / 'images.yaml', {})
rz.save_yaml(ep / 'oton.yaml', {})
CLIP = SCR / 'tiny.mp4'
subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'color=c=0x1e3c5a:s=320x180:d=30:r=25',
                '-pix_fmt', 'yuv420p', str(CLIP)], check=True)

SC = [('ch00_1', 'F01', 10.0), ('ch00_1+4.0', 'F01', 30.0), ('ch00_1+8.0', 'F02', 5.0),
      ('ch01_1', 'F02', 40.0), ('ch01_1+4.0', 'F03', 2.0), ('ch01_1+8.0', 'F03', 20.0)]


def write_edl(ids, change=None):
    sc = []
    for i, (at, src, tin) in zip(ids, SC):
        if change and i == change[0]:
            tin = change[1]
        sc.append({'id': i, 'at': at, 'kind': 'clip', 'src': src, 'in': tin, 'year': 1973})
    rz.save_json(ep / 'edl.json', {'year': 1973, 'scenes': sc, 'music': [], 'sfx': [], 'bed': [], 'cards': [], 'quotes': []})


def run(mod, *args):
    argv = sys.argv
    sys.argv = [mod.__name__ + '.py', *args]
    try:
        mod.main()
    finally:
        sys.argv = argv


def prep():
    """như prep_assets: mỗi cảnh clip một file clips/<id>.mp4 + meta hash theo nguồn (không theo id)."""
    for c in rz.load_json(ep / 'build' / 'cuts.json'):
        shutil.copy(CLIP, ep / 'build' / 'public' / 'clips' / f"{c['id']}.mp4")
        rz.save_json(ep / 'build' / 'public' / 'clips' / f"{c['id']}.json",
                     {'hash': rz.sha(c['src'], c['in'], c['dur'], c.get('speed', 1.0))})
    # như plan_lint.py + prep_assets.py ĐẠT đúng bản hiện tại (cổng ảnh ghép, sổ lỗi 79)
    import sigs  # noqa: PLC0415
    for g, by in (('plan-lint', 'plan_lint.py'), ('prep-assets', 'prep_assets.py')):
        rz.gate_log(ep, g, 'ĐẠT', by, in_sha=sigs.current(ep, g))


def h0s():
    epi = rz.load_json(ep / 'build' / 'episode.json')
    ctx = {c['id']: c for c in rz.load_json(ep / 'build' / 'timeline.json')['scenes_ctx']}
    return {s['id']: cs.scene_h0(ep, s, ctx[s['id']]) for s in epi['scenes']}


A_IDS = ['s001', 's002', 's003', 's004', 's005', 's006']
write_edl(A_IDS)
run(timeline, 'E908')
prep()
run(cs, 'E908')
H1 = h0s()
check('2 lần 1: 6 cảnh, id như edl', sorted(H1) == A_IDS, str(sorted(H1)))
# GPT đã duyệt cả 6 (như sau một vòng soi)
rz.save_json(ep / 'qa' / 'sheet_ok.json', {i: {'h0': h, 'by': 'x', 'page_sha': 'p'} for i, h in H1.items()})
rz.save_json(ep / 'qa' / 'sheet_rounds.json', {'s002': 1})

# lần 2: script tập sinh lại edl đánh số khác hẳn (s101..s106), đổi điểm vào của cảnh thứ 4 (s004 cũ)
B_IDS = ['s101', 's102', 's103', 's104', 's105', 's106']
write_edl(B_IDS, change=('s104', 44.0))
run(timeline, 'E908')
prep()
edl_ids = [s['id'] for s in rz.load_json(ep / 'edl.json')['scenes']]
H2 = h0s()
check('2b edl.json ghi lại id ổn định (s001..s006), không phải s101..s106', edl_ids == A_IDS, str(edl_ids))
same = [i for i in A_IDS if H1[i] == H2.get(i)]
check('2c 5 cảnh không đổi giữ nguyên h0 (giữ duyệt), chỉ s004 đổi h0', same == ['s001', 's002', 's003', 's005', 's006'], str(same))
run(cs, 'E908', '--stale')
man = rz.load_json(ep / 'qa' / 'sheet' / 'manifest.json')
newp = max(v['page'] for v in man.values())
on_new = sorted(k for k, v in man.items() if v['page'] == newp)
check('2d contact_sheet --stale: trang mới chỉ có 1 cảnh (s004)', on_new == ['s004'], str(on_new))

calls = []


def fake_codex(prompt, imgs, schema):
    ids = prompt.split('bỏ qua, không trả): ')[1].split('.')[0].split(', ')
    calls.append(ids)
    return {'scenes': [{'id': i, 'verdict': 'SỬA', 'severity': 'major', 'issue': 'thử', 'fix': 'thử'} for i in ids]}


gr.codex = fake_codex
gr.jlog = lambda ep, rec: None
gr.rules = lambda: "LUẬT (thử)"


class A:
    pages = ''
    jobs = 1


gr.do_sheet(A, ep)
rounds = rz.load_json(ep / 'qa' / 'sheet_rounds.json')
check('2e gpt_review sheet chỉ gửi s004 cho GPT', calls == [['s004']], str(calls))
check('2f lượt trượt chỉ cộng cho s004; s002 giữ 1 lượt cũ', rounds == {'s002': 1, 's004': 1}, str(rounds))
ok = rz.load_json(ep / 'qa' / 'sheet_ok.json')
check('2g 5 cảnh không đổi vẫn có duyệt đúng h0 hiện tại', all(ok.get(i, {}).get('h0') == H2[i] for i in same), str(ok.keys()))
rz.set_status(ep, can_sep=False)

# (2b) đối chứng hành vi cũ: --raw-ids, edl đánh số lại → cả 6 cảnh mất duyệt
saved = SCR / '_keep'
shutil.rmtree(saved, ignore_errors=True)
shutil.copytree(ep, saved, symlinks=True)  # bản giữ lại; chạy đối chứng trên bản trong episodes/ rồi trả về
write_edl(['s201', 's202', 's203', 's204', 's205', 's206'])
run(timeline, 'E908', '--raw-ids')
prep()
okr = rz.load_json(ep / 'qa' / 'sheet_ok.json')
lost = [i for i, h in h0s().items() if (okr.get(i) or {}).get('h0') != h]
check('2h đối chứng --raw-ids (hành vi cũ): đánh số lại làm cả 6 cảnh mất duyệt', len(lost) == 6, str(lost))
shutil.rmtree(ep)
shutil.move(str(saved), str(ep))

# (3) ngoại lệ
H = h0s()
ok = rz.load_json(ep / 'qa' / 'sheet_ok.json')
ok.pop('s004', None)
rz.save_json(ep / 'qa' / 'sheet_ok.json', ok)
rz.save_json(ep / 'qa' / 'sheet_rounds.json', {'s004': 2})
(ep / 'qa' / 'asset_override.md').write_text('# Ngoại lệ\n| Cảnh | h0 | Lý do |\n|---|---|---|\n'
                                             f"| s004 | {H['s004']} | thử: không có phim hợp pháp khác |\n", encoding='utf-8')
check('3 overridden(): s004 có ngoại lệ còn hiệu lực', cs.overridden(ep, H) == {'s004'}, str(cs.overridden(ep, H)))
out = subprocess.run([sys.executable, '-c', f'''
import os, sys; sys.path.insert(0, {str(REPO / "core" / "scripts")!r}); os.environ["RZ_CORE_ANY"] = "1"
import rz; from pathlib import Path
rz.ROOT = Path({str(root)!r}); rz.EPISODES = rz.ROOT / "episodes"
import contact_sheet as cs; sys.argv = ["contact_sheet.py", "E908", "--stale"]; cs.main()'''], capture_output=True, text=True)
check('3b contact_sheet --stale bỏ cảnh có ngoại lệ (không còn cảnh nào cần soi)', 'mọi cảnh đã duyệt' in out.stdout,
      out.stdout + out.stderr[-300:])
calls.clear()
gr.do_sheet(A, ep)
check('3c gpt_review sheet không gửi cảnh có ngoại lệ, không cộng lượt (s004 giữ 2)',
      calls == [] and rz.load_json(ep / 'qa' / 'sheet_rounds.json') == {'s004': 2},
      f"{calls} {rz.load_json(ep / 'qa' / 'sheet_rounds.json')}")
# cảnh đổi nội dung: ngoại lệ hết hiệu lực
write_edl(A_IDS, change=('s004', 50.0))
run(timeline, 'E908')
prep()
H3 = h0s()
check('3d s004 đổi nội dung: ngoại lệ hết hiệu lực', cs.overridden(ep, H3) == set(), str(cs.overridden(ep, H3)))
run(cs, 'E908', '--stale')
man = rz.load_json(ep / 'qa' / 'sheet' / 'manifest.json')
newp = max(v['page'] for v in man.values())
check('3e s004 đổi nội dung thì vào lại --stale (một mình)', sorted(k for k, v in man.items() if v['page'] == newp) == ['s004'])

# (4) sổ lỗi 48 (E002): cảnh đã xóa khỏi edl.json vẫn nằm trong qa/sheet/manifest.json → gpt_review sheet báo "trang vẽ nội dung
# cũ" dù vừa chạy --stale (cur.get(id) là None khác h0). Nay cảnh không còn trong kế hoạch bị bỏ khỏi stale/want.
H4 = h0s()
rz.save_json(ep / 'qa' / 'sheet_ok.json', {i: {'h0': h, 'by': 'x', 'page_sha': 'p'} for i, h in H4.items()})
(ep / 'qa' / 'asset_override.md').unlink()
write_edl(A_IDS[:5], change=('s004', 50.0))  # bỏ s006 (cảnh cuối), các cảnh khác giữ nguyên
run(timeline, 'E908')
prep()
check('4 bỏ s006 khỏi edl: manifest ảnh ghép vẫn còn s006', 's006' in rz.load_json(ep / 'qa' / 'sheet' / 'manifest.json'))
H5 = h0s()
check('4a bỏ cảnh cuối: chỉ cảnh liền trước (s005, kéo dài tới cuối) đổi h0', sorted(i for i in H5 if H5[i] != H4.get(i)) == ['s005'])
run(cs, 'E908', '--stale')  # như sổ lỗi 48: đã chạy --stale mà gpt_review vẫn báo trang cũ
calls.clear()
try:
    gr.do_sheet(A, ep)
    err48 = ''
except SystemExit as e:
    err48 = str(e)
check('4b sau --stale, gpt_review sheet không báo "vẽ nội dung cũ" vì cảnh đã bỏ (s006), chỉ gửi s005 (sổ lỗi 48)',
      'nội dung cũ' not in err48 and calls == [['s005']], err48 + str(calls))

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT')
sys.exit(1 if BAD else 0)
