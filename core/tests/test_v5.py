"""Kiểm thử khô luồng v5 (research/model-roles-v5.md 4.2-4.5, 11): không gọi model, không mạng, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_v5.py [<thư mục thử>]

Ca: (1) roles.py: chuỗi người chạy máy theo bước khác người chấm, Neon High/Opus không chạy máy, điều phối Sonnet khi cần vidIQ hoặc
Neon Medium chấm bước đó, tập cũ giữ model cũ; (2) gen_images chặn người gọi sai; (3) gemini_run: bảng ROLES khớp roles_v5.gemini_roles,
khung script.vi.md; (4) candidates.py trên tập giả có video thật (ffmpeg testsrc): số mốc, gộp câu ngắn, mốc '#n', khổ trang, ứng
viên nằm trong đoạn bảng phủ, --more nhãn nối tiếp, --zoom, tờ thay thế không lặp cảnh đang dùng; (5) pack.py: trần token, chặn
file cấm, bỏ phần ưu tiên thấp, chia trang ảnh; (6) facts_xcheck: một lượt mỗi bản facts.md, gộp danh sách nghi;
(7) coverage: cảnh báo nguồn tập trung.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-v5-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


def raises(fn):
    try:
        fn()
    except SystemExit as e:
        return str(e) or True
    return False


M = rz.CFG['models']
import roles  # noqa: E402

# (1) roles
check('1a roles_v5 không có vấn đề cấu hình', not roles.check(), '; '.join(roles.check()))
steps = list(rz.CFG['roles_v5']['steps'])
bad = [s for s in steps if set(roles.chain(s)) & ((set(roles.graders(s)) - set(roles.mechanical_runner_ok(s))) | {M['gemini_high'], M['claude_opus']})]
check('1b mọi bước: người chạy máy khác người chấm (trừ mechanical_runner_ok có authors riêng), không Neon High/Opus', not bad, str(bad))
check('1c bước dựng (GPT soi) bỏ Codex: Neon Medium → Sonnet', roles.chain('dung') == [M['gemini_med'], M['claude_sonnet']], str(roles.chain('dung')))
check('1d thumbnail: Neon Low → Sonnet', roles.chain('thumbnail') == [M['gemini_low'], M['claude_sonnet']])
check('1e lui một bậc ở bước giọng ra Codex Medium', roles.runner('giong', 1)['model'] == M['gpt_review'] and roles.runner('giong', 1)['effort'] == 'medium')
check('1f lui hết chuỗi thì dừng, báo MrBeast', bool(raises(lambda: roles.runner('dung', 2))))
check('1g điều phối mặc định Neon Medium', roles.orchestrator('giong')['model'] == M['gemini_med'])
check('1h điều phối Sonnet khi cần vidIQ / Gemini hỏng / Neon Medium chấm bước đó',
      all(o['model'] == M['claude_sonnet'] for o in (roles.orchestrator('giong', vidiq=True), roles.orchestrator('giong', gemini_down=True),
                                                      roles.orchestrator('brief'))))
e5, e6 = Path('E005_x'), Path('E006_x')
check('1i áp từ E006; E005 giữ cách cũ', not roles.applies(e5) and roles.applies(e6))
check('1j tập cũ giữ model bảng cũ, tập v5 đọc config (v1.6.0: qc-chapter=med, qc-script=high)',
      roles.gemini_model('script-vi', e5, 'cu') == 'cu'
      and roles.gemini_model('qc-chapter', e6, 'cu') == M['gemini_med']
      and roles.gemini_model('qc-script', e6, 'cu') == M['gemini_high'])
check('1k ảnh AI v5 = 9router gpt-image-2.6 sunburst; GPT soi Medium', roles.image_model(e6) == 'cx/gpt-image-2.6-sunburst'
      and roles.gpt(e6) == (M['gpt_review'], 'medium'))
check('1l v5.3: toàn bộ 11 vai sáng tạo Opus 5.5 cố định mức medium, không còn Opus high',
      all(roles.opus_effort(s) == 'medium' for s in rz.CFG['roles_v5']['opus_sessions'])
      and len(rz.CFG['roles_v5']['opus_sessions']) == 11
      and not rz.CFG['roles_v5']['efforts']['opus']['high'])
check('1m v5.3: ke-hoach-chuong và sua-noi-dung cố định Opus 5.5 Medium; điều phối trên Antigravity',
      all(roles.session_spec(s)['model'] == M['claude_opus'] and roles.session_spec(s)['effort'] == 'medium'
          for s in ('ke-hoach-chuong', 'sua-noi-dung'))
      and roles.orchestrator('giong')['agent'] == 'antigravity')

# (2) gen_images
import gen_images  # noqa: E402
check('2 gen_images: thiếu --runner / Codex (người soi) bị chặn, Neon Medium được',
      gen_images.runner_problem('') and gen_images.runner_problem(M['gpt_review']) and not gen_images.runner_problem(M['gemini_med']))

# (3) gemini_run
import gemini_run  # noqa: E402
gr = rz.CFG['roles_v5']['gemini_roles']
mism = [r for r in gemini_run.ROLES if r not in gr or M[gr[r]] != gemini_run.ROLES[r][0]]
check('3a bảng ROLES khớp roles_v5.gemini_roles (cùng vai, cùng model)', not mism and set(gr) == set(gemini_run.ROLES), str(mism))

shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
rz.EPISODES = root / 'episodes'
ep = rz.EPISODES / 'E906_test'
for d in ('qa', 'voice', 'media/raw'):
    (ep / d).mkdir(parents=True)
rz.save_yaml(ep / 'status.yaml', {'step': '4b', 'skin': 'raumzeugen'})
(ep / 'log.md').write_text('')
SCRIPT = """# E906 Skript
---
Im Dezember startet die Raumfähre. Niemand hat es gemerkt. Sieben Menschen sitzen an Bord und warten auf den Countdown der Kontrolle.
Dann zündet das Triebwerk. Man hört es kilometerweit.

[KAPITEL: Die Reparatur]
Der Arm greift das Teleskop. Man muss nur wissen, was man austauscht, und dann arbeitet die Crew stundenlang im Laderaum.

Ein Diagramm zeigt den Fehler im Spiegel sehr genau und sehr deutlich.

Die Crew arbeitet lange und hart im Laderaum heute. Die Crew ist müde nach so vielen Stunden im All.
"""
(ep / 'script.de.md').write_text(SCRIPT, encoding='utf-8')
(ep / 'promise.md').write_text('# Lời hứa\nTitel: Test\n', encoding='utf-8')
vi_ok = ('Nói trước.\n# E906 – Bản lược tiếng Việt\nTiêu đề: „Test“ (thử). Khoảng 1 phút.\n\n**Mở đầu.** Tàu cất cánh.\n\n'
         '**Chương 1 – Sửa chữa.** Tay máy bắt kính.\n')
check('3b khung script.vi.md: đúng khung qua, thiếu chương thì báo', not gemini_run.vi_frame_problems(ep, vi_ok)
      and gemini_run.vi_frame_problems(ep, vi_ok.replace('**Chương 1 – Sửa chữa.** Tay máy bắt kính.\n', '')))
check('3c vi_clean bỏ lời dẫn trước dòng đầu', gemini_run.vi_clean(vi_ok).startswith('# E906'))

# (4) candidates trên video thật
vid = ep / 'media' / 'raw' / 'F01.mp4'
subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'testsrc=size=640x360:rate=10', '-t', '60',
                '-pix_fmt', 'yuv420p', str(vid)], check=True)
rz.save_yaml(ep / 'footage.yaml', {'F01': {'file': 'media/raw/F01.mp4', 'title': 'Test', 'year': 1993, 'kind': 'video', 'license': 'PD'},
                                   'F02': {'file': 'media/raw/F01.mp4', 'title': 'Test 2', 'year': 1993, 'kind': 'video', 'license': 'PD'}})
shots = {f'F01@{t:.1f}': {'src': 'F01', 'start': float(t), 'end': float(t + 5), 'vat': f'cảnh {t}', 'chat_luong': 4, 'dep': 5, 'motion': True,
                          'hong': '', 'chu': '', 'short': False} for t in range(0, 60, 5)}
rz.save_json(ep / 'qa' / 'shots.json', shots)
(ep / 'coverage.md').write_text('| Đoạn | Lời | Tư liệu | Loại | Ghi chú |\n|---|---|---|---|---|\n'
                                '| ch00_1 | x | F01 0:00-0:40 | đúng | |\n| ch00_2 | x | F01 0:20-0:30 | đúng | |\n'
                                '| ch01_1 | x | F01 0:30-0:50 | đúng | |\n| ch01_2 | x | a: sa bàn gương | minh họa | F01 |\n', encoding='utf-8')
sc = rz.parse_script(SCRIPT)
for ch in sc['chapters']:
    for it in ch['items']:
        if it['type'] == 'seg':
            ws = rz.seg_text(it).split()
            rz.save_json(ep / 'voice' / f"{it['id']}.words.json", {'words': [{'w': w, 's': i * 0.45, 'e': i * 0.45 + 0.4} for i, w in enumerate(ws)]})
import candidates  # noqa: E402
ms = candidates.mocs(ep, 'ch00')
check('4a câu ngắn "Niemand hat es gemerkt." gộp vào mốc trước', any('Raumfähre. Niemand hat es gemerkt.' in m[3] for m in ms), str([m[3][:30] for m in ms]))
ms1 = candidates.mocs(ep, 'ch01')
check('4b mốc trùng từ đầu câu có #n (timeline.py)', any(m[4] == 'ch01_3:Die#2' for m in ms1), str([m[4] for m in ms1]))
items, pages, hows, illus, empty = candidates.cmd_chapter(ep, 'ch00', remote=False)
check('4c mỗi trang 1 mốc, ≤ 3 ứng viên, đủ khung từ file', len(pages) == len(ms) and all(len(i['cands']) <= 3 for i in items)
      and hows.get('file', 0) > 0 and not hows.get('thiếu'), str(hows))
W = 3 * candidates.FW + 4 * candidates.GAP
check('4d khổ trang ~1440 px ngang (khung 470), ≤ ~1.800 token', all(abs(p['size'][0] - W) <= 2 and p['tokens'] <= 1800 for p in pages),
      str([p['size'] for p in pages]))
inside = all(0 <= c['start'] and c['end'] <= 40.01 for i in items for c in i['cands'])
check('4e ứng viên nằm trong đoạn bảng phủ đã gán (F01 0:00-0:40)', inside)
it1, pg1, _, il1, em1 = candidates.cmd_chapter(ep, 'ch01', remote=False)
check('4f đoạn minh họa không có trang, ghi ở chỉ mục', il1 and il1[0][0] == 'ch01_2' and all(i['seg'] != 'ch01_2' for i in it1))
idx = json.loads((ep / 'qa' / 'candidates' / 'ch00' / 'index.json').read_text())
moc = idx['pages'][0]['moc']
candidates.cmd_more(ep, moc, '', '', remote=False)
idx = json.loads((ep / 'qa' / 'candidates' / 'ch00' / 'index.json').read_text())
tags = [c['tag'] for c in idx['more'][0]['cands']]
check('4g --more: ứng viên chưa hiện, nhãn nối tiếp (D…)', tags and tags[0] == candidates.TAGS[len(idx['pages'][0]['cands'])], str(tags))
candidates.cmd_zoom(ep, f'{moc}/A/2', remote=False)
check('4h --zoom ghi khung 1280 px', any(p.name.startswith('zoom_') for p in (ep / 'qa' / 'candidates' / 'ch00').iterdir()))
rz.save_json(ep / 'edl.json', {'scenes': [{'id': 'p001', 'at': 'ch00_1', 'kind': 'clip', 'src': 'F01', 'in': 2.0},
                                          {'id': 'p002', 'at': 'ch00_2', 'kind': 'clip', 'src': 'F01', 'in': 21.0}]})
(ep / 'qa' / 'sheet_review.md').write_text('## Cần sửa (1)\n| Trang | Cảnh | Lỗi | Cách sửa |\n|---|---|---|---|\n'
                                           '| page_01 | p002 | sai vật | đổi cảnh |\n\n## Đạt (1)\np001\n', encoding='utf-8')
ri, rp, rh, rm = candidates.cmd_replace(ep, list(candidates.review_rows(ep)), remote=False)
alt = [c for c in ri[0]['cands'][1:]] if ri else []
check('4i tờ thay thế: lấy cảnh từ bảng "Cần sửa", có cảnh hiện tại + ứng viên khác, không trùng cảnh đang dùng',
      len(rp) == 1 and ri[0]['id'] == 'p002' and alt and all(not (c['start'] <= 21.0 <= c['end']) and not (c['start'] <= 2.0 <= c['end']) for c in alt)
      and 'sai vật' in ri[0]['head'], str([(c['sid']) for c in alt]))

# (5) pack
import pack  # noqa: E402
a = type('A', (), {'session': 'ke-hoach-chuong', 'chapter': 'ch00', 'add': []})()
parts = pack.build(ep, a)
dropped = pack.fit(parts, pack.MAX)
out, total = pack.write(ep, a, parts, dropped)
txt = out.read_text()
check('5a gói kế hoạch cảnh ≤ 60k, ghi đúng claude-opus-5-5 mức medium (v5.3), có trang ảnh và mốc giọng',
      total <= pack.MAX and f"Model {M['claude_opus']}, mức **medium**" in txt
      and 'page_01.jpg' in txt and '{ch00_1.s1 @' in txt and '35 lượt/phiên' in txt, f'{total}')
a_vb = type('A', (), {'session': 'viet-kich-ban', 'chapter': '', 'add': []})()
p_vb = pack.build(ep, a_vb)
o_vb, _ = pack.write(ep, a_vb, p_vb, pack.fit(p_vb, pack.MAX))
check('5a2 gói phiên Opus (viet-kich-ban) ghi đúng claude-opus-5-5 mức medium',
      f"Model {M['claude_opus']}, mức **medium**" in o_vb.read_text())
check('5b không đưa nguyên edl.json / gates / log / phiếu chấm', all(raises(lambda p=p: pack.read(ep, p)) for p in
      ('@edl.json', '@qa/gates.jsonl', '@log.md', '@qa/qc-chapter_ch00_v1.md', '@qa/sheet_review.md')))
parts = [{'label': 'a', 'pri': 1, 'text': 'x' * 2800, 'imgs': [], 'tokens': 1000}, {'label': 'b', 'pri': 3, 'text': 'y' * 28000, 'imgs': [], 'tokens': 10000}]
d = pack.fit(parts, 5000)
check('5c quá trần: bỏ phần ưu tiên thấp trước', parts[1]['tokens'] == 0 and parts[0]['tokens'] == 1000 and d)
parts = [{'label': 't', 'pri': 1, 'text': 'x', 'imgs': [], 'tokens': 10000},
         {'label': 'i', 'pri': 1, 'text': '', 'imgs': [(Path(f'p{k}.jpg'), 1700) for k in range(40)], 'tokens': 68000}]
g = pack.split_images(parts, pack.MAX)
check('5d ảnh quá trần: chia phần, mỗi phần ≤ trần', len(g) == 2 and all(sum(p['tokens'] for p in x) <= pack.MAX for x in g))

# (6) facts_xcheck
import facts_xcheck  # noqa: E402
(ep / 'facts.md').write_text('| Mã | Dữ kiện | Nguồn |\n|---|---|---|\n| F01 | Phóng 02/12/1993 09:27 UTC | [N] |\n| F02 | Nặng 295 kg | [N] |\n',
                             encoding='utf-8')
(ep / 'qa' / 'fact-check_v1.md').write_text('| Mã dòng | Kết quả | Bằng chứng | Ghi chú |\n|---|---|---|---|\n| F01 | ĐÚNG | x | ok |\n'
                                            '| F02 | **NGHI** | x | nguồn ghi 290 kg |\n', encoding='utf-8')
sha = rz.file_sha(ep / 'facts.md')
# phiếu Neon chỉ được gộp khi cổng facts đã chấm đúng bản facts.md hiện tại (audit trước E006, chạy thử E990)
import sigs  # noqa: E402
rz.gate_log(ep, 'facts', 'ĐẠT', rz.CFG['models']['gemini_med'], ep / 'qa' / 'fact-check_v1.md', score=90.0,
            in_sha=sigs.current(ep, 'facts'))
with (ep / 'qa' / 'facts_xcheck.jsonl').open('w') as f:
    f.write(json.dumps({'facts_sha': sha, 'rows': [{'id': 'F01', 'kind': 'ngày', 'issue': 'giờ EST?', 'fix': 'đối chiếu'}]}) + '\n')
check('6a một lượt mỗi bản facts.md: bản đã kiểm thì không gọi GPT lại', bool(raises(lambda: facts_xcheck.gpt_pass(ep))))
facts_xcheck.merge(ep)
nghi = (ep / 'qa' / 'facts_nghi.md').read_text()
check('6b gộp danh sách nghi Neon + GPT theo mã dòng', '| F01 |' in nghi and 'giờ EST?' in nghi and '| F02 |' in nghi and 'NGHI' in nghi)
check('6c bảng gộp không lệch cột (đầu dòng facts có cột nguồn; chạy thử E990)',
      all(l.count('|') == 5 for l in nghi.splitlines() if l.startswith('| F')) and '[N]' not in nghi.split('## ')[0])

# (7) coverage nguồn tập trung
import coverage  # noqa: E402
ss = coverage.segs(ep)
rows = coverage.parse_table(ep)
w = coverage.concentration(ep, ss, rows)
check('7a một nguồn > 40% chương thì cảnh báo', any(x[0] == 'ch00' and x[1] == 'F01' for x in w), str(w))
rows2 = dict(rows)
rows2['ch00_1'] = {**rows['ch00_1'], 'refs': 'F01 0:00-0:10; F02 0:10-0:20'}
rows2['ch00_2'] = {**rows['ch00_2'], 'refs': 'F02 0:20-0:30'}
w2 = coverage.concentration(ep, ss, rows2, limit=0.9)
check('7b dưới ngưỡng thì không cảnh báo', not [x for x in w2 if x[0] == 'ch00'], str(w2))

# (8) quyền người chạy máy, cấp mã tập
import runner  # noqa: E402
check('8a runner_perms: mọi script có thật, không lệnh cấm, đủ bước roles_v5', not runner.check(), '; '.join(runner.check()))
al = runner.agy_settings('tu_lieu')['permissions']['allow']
check('8b agy tu_lieu: có footage.py, không git commit/override/resume', any('footage.py' in x for x in al)
      and not any(k in x for x in al for k in ('git commit', 'override', 'resume', 'signoff')))
ca = runner.codex_args('tu_lieu')
check('8c Codex lui: workspace-write, mạng, thêm thư mục .git', 'workspace-write' in ca and 'sandbox_workspace_write.network_access=true' in ca
      and '--add-dir' in ca)
c = runner.cmd('dung', 0, 'x')
check('8d người chạy máy bước dựng = agy Neon Medium; lui 1 = Sonnet (không Codex)', c[0] == 'agy' and M['gemini_med'] in c
      and runner.cmd('dung', 1, 'x')[0] == 'claude')
import new_episode  # noqa: E402
rz_root0 = rz.ROOT
rz.ROOT = root
(root / 'docs').mkdir(exist_ok=True)
(root / 'docs' / 'kho.md').write_text('| Mã |\n|---|\n| E005 | x |\n', encoding='utf-8')
(rz.EPISODES / 'E004_x').mkdir(exist_ok=True)
(rz.EPISODES / 'E950_gia').mkdir(exist_ok=True)
code = new_episode.next_code()
rz.ROOT = rz_root0
check('8e cấp mã tập: nhìn episodes + kho, bỏ tập giả E9xx', code == 'E006', code)

# 9. ngoại lệ phan_vai theo tập
import roles  # noqa: E402
import status as status_cli  # noqa: E402
import argparse  # noqa: E402
rz_root9 = rz.ROOT
rz.ROOT = SCR / 'root9'
e5 = rz.ROOT / 'episodes' / 'E005_thu'
e5.mkdir(parents=True)
rz.save_yaml(e5 / 'status.yaml', {'step': 'x'})
e7 = rz.ROOT / 'episodes' / 'E007_thu'
e7.mkdir(parents=True)
check('9a E005 không khai → không v5', roles.applies(e5) is False)
check('9b E007 không khai → v5 như cũ', roles.applies(e7) is True)
check('9c thiếu "Sếp quyết"/"MrBeast quyết" → chặn', bool(raises(lambda: status_cli.cmd_phan_vai(argparse.Namespace(episode=str(e5), reason='cho chạy')))))
check('9d chặn rồi vẫn không v5, chưa ghi', roles.applies(e5) is False and not rz.status(e5).get('phan_vai'))
status_cli.cmd_phan_vai(argparse.Namespace(episode=str(e5), reason='Sếp quyết 2026-12-07: E005 chạy v5 các bước còn lại'))
check('9e có lý do → E005 v5, status.yaml phan_vai, log', roles.applies(e5) is True and rz.status(e5).get('phan_vai') == 'v5'
      and 'phan-vai' in (e5 / 'log.md').read_text(encoding='utf-8'))
rz.save_yaml(e7 / 'status.yaml', {'phan_vai': 'v4'})
check('9f giá trị khác v5 không bật cho tập số nhỏ, tập khác E005 không đổi', roles.applies(rz.ROOT / 'episodes' / 'E005_thu') and roles.applies(e7))
rz.ROOT = rz_root9

print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT')
sys.exit(1 if BAD else 0)
