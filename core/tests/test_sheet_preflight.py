"""Ảnh ghép và soi ảnh ghép chỉ chạy trên build đã chuẩn bị xong; lượt chấm khung trống không tính; huỷ lượt oan (sổ lỗi 79).

  .venv/bin/python core/tests/test_sheet_preflight.py [<thư mục thử>]

Tái hiện E005 (2026-12-06): worker nối prep_assets → contact_sheet → gpt_review trong cùng lệnh; prep_assets từ chối, ảnh ghép
thiếu khung (ô đỏ), GPT chấm "nền đỏ, thiếu logo R" là SỬA, máy cộng lượt trượt. Tập giả E910 (timeline thật, GPT giả). Ca:
 (1) timeline ghi build/plan_src.json; chưa có plan-lint/prep-assets ĐẠT → contact_sheet và gpt_review từ chối, mã thoát khác 0,
     không ghi trang, không gọi GPT.
 (2) prep_assets.py thoát lỗi → ghi cổng prep-assets KHÔNG ĐẠT đúng bản; plan-lint ĐẠT mà prep-assets trượt → vẫn từ chối.
 (3) đủ cổng → chạy được; edl.json đổi sau timeline hoặc build nháp → từ chối.
 (4) thiếu clip → contact_sheet từ chối, trang cũ giữ nguyên; clip hỏng (ô khung lỗi) → từ chối, không ghi trang.
 (5) gpt_review: trang dựng bằng bản cũ (manifest không có vị trí hàng) hoặc trang có ô đỏ → từ chối, không gọi GPT, lượt giữ.
 (6) cảnh thành thiếu media lúc chấm → bỏ kết quả GPT, không cộng lượt, không ghi duyệt, phiếu ghi "Không tính lượt".
 (7) void-round: giảm đúng 1 lượt cảnh bị oan, ghi log.md và sheet_rounds_void.jsonl; không huỷ quá số lượt SỬA, cảnh 0 lượt,
     thiếu lý do, sai trang thì từ chối không đổi gì; sheet_ok giữ nguyên; CLI --dry-run không đổi gì.
 (8) không đổi băm: h0 không phụ thuộc plan_src.json; sig plan-lint không gồm plan_src.json.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCR = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp(prefix='rz-sheetpre-'))).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402
import sigs  # noqa: E402
import timeline  # noqa: E402
import prep_assets  # noqa: E402
import contact_sheet as cs  # noqa: E402
import gpt_review as gr  # noqa: E402
from PIL import Image  # noqa: E402

OK, BAD = [], []


def check(name, cond, detail=''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


shutil.rmtree(SCR / 'root', ignore_errors=True)
root = SCR / 'root'
(root / 'episodes').mkdir(parents=True)
rz.ROOT = root
rz.EPISODES = root / 'episodes'
ep = rz.EPISODES / 'E910_test'
for sub in ('voice', 'qa', 'media', 'build/public/clips'):
    (ep / sub).mkdir(parents=True, exist_ok=True)
rz.save_yaml(ep / 'status.yaml', {'episode': 'E910', 'step': '4b', 'skin': 'raumzeugen', 'logo': False})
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
ROWS = [('s001', 'ch00_1', 'F01', 10.0), ('s002', 'ch00_1+4.0', 'F01', 30.0), ('s003', 'ch00_1+8.0', 'F02', 5.0),
        ('s004', 'ch01_1', 'F02', 40.0), ('s005', 'ch01_1+4.0', 'F03', 2.0), ('s006', 'ch01_1+8.0', 'F03', 20.0)]


def edl(rows=ROWS):
    rz.save_json(ep / 'edl.json', {'year': 1973, 'scenes': [{'id': i, 'at': at, 'kind': 'clip', 'src': s, 'in': t, 'year': 1973}
                                                           for i, at, s, t in rows],
                                   'music': [], 'sfx': [], 'bed': [], 'cards': [], 'quotes': []})


def run(mod, *args):
    """Chạy main() của script; trả mã thoát (0 nếu không SystemExit) và lời báo lỗi."""
    argv = sys.argv
    sys.argv = [mod.__name__ + '.py', *args]
    try:
        mod.main()
        return 0, ''
    except SystemExit as e:
        return (0 if e.code in (0, None) else (e.code if isinstance(e.code, int) else 1)), str(e.code)
    finally:
        sys.argv = argv


def prep_files():
    """như prep_assets đã cắt clip (không ghi cổng)."""
    for c in rz.load_json(ep / 'build' / 'cuts.json'):
        shutil.copy(CLIP, ep / 'build' / 'public' / 'clips' / f"{c['id']}.mp4")
        rz.save_json(ep / 'build' / 'public' / 'clips' / f"{c['id']}.json",
                     {'hash': rz.sha(c['src'], c['in'], c['dur'], c.get('speed', 1.0)),
                      'spec': {k: c.get(k) for k in ('src', 'in', 'dur', 'speed')}})


def gate(g, verdict='ĐẠT'):
    rz.gate_log(ep, g, verdict, {'plan-lint': 'plan_lint.py', 'prep-assets': 'prep_assets.py'}[g], in_sha=sigs.current(ep, g))


def pages():
    return {p.name: rz.file_sha(p) for p in sorted((ep / 'qa' / 'sheet').glob('page_*.jpg'))}


calls = []


def fake_codex(prompt, imgs, schema):
    ids = prompt.split('bỏ qua, không trả): ')[1].split('.')[0].split(', ')
    calls.append(ids)
    return {'scenes': [{'id': i, 'verdict': 'SỬA' if i in FAIL else 'ĐẠT', 'severity': 'major' if i in FAIL else 'none',
                        'issue': 'thử', 'fix': 'thử'} for i in ids]}


FAIL = set()
gr.codex = fake_codex
gr.rules = lambda: 'LUẬT (thử)'


class A:
    pages = ''
    jobs = 1


def sheet():
    try:
        gr.do_sheet(A, ep)
        return 0, ''
    except SystemExit as e:
        return (0 if e.code in (0, None) else 1), str(e.code)


# (1)
edl()
run(timeline, 'E910')
ps = rz.load_json(ep / 'build' / 'plan_src.json', {})
check('1 timeline ghi build/plan_src.json (băm edl.json, không nháp)',
      ps.get('edl_sha') == rz.file_sha(ep / 'edl.json') and ps.get('draft') is False, str(ps))
prep_files()
rc, msg = run(cs, 'E910')
check('1b contact_sheet từ chối khi plan_lint/prep_assets chưa ĐẠT (mã thoát ≠ 0, nêu cả hai)',
      rc != 0 and 'plan_lint.py chưa ĐẠT' in msg and 'prep_assets.py chưa ĐẠT' in msg, f'{rc} {msg}')
check('1c không ghi trang ảnh ghép nào', pages() == {}, str(pages()))
rc, msg = sheet()
check('1d gpt_review sheet từ chối, không gọi GPT', rc != 0 and 'KHÔNG soi' in msg and calls == [], f'{rc} {msg} {calls}')

# (2)
gate('plan-lint')
rc, msg = run(prep_assets, 'E910')  # nguồn media/F0x.mp4 không có → prep_assets thoát lỗi
last = [g for g in rz.gates(ep) if g['gate'] == 'prep-assets'][-1:]
check('2 prep_assets thoát lỗi → ghi cổng prep-assets KHÔNG ĐẠT đúng bản hiện tại',
      rc != 0 and last and last[0]['verdict'] == 'KHÔNG ĐẠT' and last[0]['in_sha'] == sigs.current(ep, 'prep-assets'),
      f'{rc} {last}')
rc, msg = run(cs, 'E910')
check('2b plan-lint ĐẠT nhưng prep-assets trượt → contact_sheet vẫn từ chối',
      rc != 0 and 'prep_assets.py chưa ĐẠT' in msg and 'plan_lint.py chưa' not in msg, msg)

# (3)
gate('prep-assets')
rc, msg = run(cs, 'E910')
man = rz.load_json(ep / 'qa' / 'sheet' / 'manifest.json', {})
check('3 đủ cổng → contact_sheet chạy, manifest có vị trí hàng và số ô',
      rc == 0 and len(man) == 6 and all('row' in v and 'n' in v for v in man.values()), f'{rc} {msg} {man}')
P0 = pages()
edl_txt = (ep / 'edl.json').read_text(encoding='utf-8')
(ep / 'edl.json').write_text(edl_txt.replace('"in": 2.0', '"in": 3.0'), encoding='utf-8')
rc, msg = run(cs, 'E910')
check('3b edl.json đổi sau timeline → từ chối (build không phải của edl hiện tại)',
      rc != 0 and 'edl.json đã đổi sau lần timeline.py' in msg, msg)
(ep / 'edl.json').write_text(edl_txt, encoding='utf-8')
rz.save_json(ep / 'build' / 'plan_src.json', {**ps, 'draft': True, 'plan': 'edl_nhap.json'})
rc, msg = run(cs, 'E910')
check('3c build nháp → từ chối', rc != 0 and 'NHÁP' in msg, msg)
rz.save_json(ep / 'build' / 'plan_src.json', ps)
rc, msg = run(cs, 'E910')
check('3d trả edl/plan_src về đúng bản đã chuẩn bị → chạy lại được', rc == 0, msg)
P0 = pages()

# (4)
c3 = ep / 'build' / 'public' / 'clips' / 's003.mp4'
c3.rename(c3.with_suffix('.bak'))
rc, msg = run(cs, 'E910', '--only', 's003')
check('4 thiếu clip s003 → contact_sheet từ chối, nêu cảnh', rc != 0 and 's003' in msg and 'thiếu clip' in msg, msg)
check('4b trang cũ giữ nguyên', pages() == P0)
c3.write_bytes(b'not a video')
rc, msg = run(cs, 'E910')
check('4c clip hỏng (ô khung lỗi) → từ chối, nêu ô trống', rc != 0 and 's003' in msg and 'khung trống' in msg, msg)
check('4d không ghi/xóa trang nào khi có ô trống', pages() == P0, f'{pages()} {P0}')
c3.unlink()
c3.with_suffix('.bak').rename(c3)

# (5) gpt_review trên trang không dùng được
FAIL.update({'s002', 's003'})
man = rz.load_json(ep / 'qa' / 'sheet' / 'manifest.json')
legacy = {k: {kk: vv for kk, vv in v.items() if kk not in ('row', 'n')} for k, v in man.items()}
rz.save_json(ep / 'qa' / 'sheet' / 'manifest.json', legacy)
rc, msg = sheet()
check('5 trang dựng bằng contact_sheet cũ → gpt_review từ chối, không gọi GPT',
      rc != 0 and 'bản cũ' in msg and calls == [] and not (ep / 'qa' / 'sheet_rounds.json').exists(), f'{rc} {msg} {calls}')
rz.save_json(ep / 'qa' / 'sheet' / 'manifest.json', man)
pg = ep / 'qa' / 'sheet' / f"page_{man['s003']['page']:02d}.jpg"
keep = pg.read_bytes()
im = Image.open(pg).convert('RGB')
y = 8 + man['s003']['row'] * (cs.TH + 14)
for k in range(3):
    im.paste(Image.new('RGB', (cs.TW, cs.TH), cs.BLANK_RGB), (cs.LEFT + k * (cs.TW + 8), y))
im.save(pg, quality=86)
rc, msg = sheet()
check('5b trang có ô đỏ (khung lỗi) ở s003 → gpt_review từ chối, nêu s003, không gọi GPT',
      rc != 0 and 's003' in msg and calls == [] and not (ep / 'qa' / 'sheet_rounds.json').exists(), f'{rc} {msg} {calls}')
pg.write_bytes(keep)

# (6) thiếu media lúc chấm: bỏ kết quả, không cộng lượt
real_unusable = gr.unusable
n_call = []


def unusable_late(ep_, man_, by_id, pgs):
    n_call.append(1)
    return {} if len(n_call) == 1 else {'s003': 'thiếu clip clips/s003.mp4 (thử: mất giữa lượt chấm)'}


gr.unusable = unusable_late
rc, msg = sheet()
gr.unusable = real_unusable
rounds = rz.load_json(ep / 'qa' / 'sheet_rounds.json', {})
ok = rz.load_json(ep / 'qa' / 'sheet_ok.json', {})
rv = (ep / 'qa' / 'sheet_review.md').read_text(encoding='utf-8')
check('6 GPT có chấm s003 nhưng s003 thiếu media lúc chấm → không cộng lượt; s002 trượt thật cộng 1',
      rc == 0 and rounds == {'s002': 1}, f'{rc} {msg} {rounds}')
check('6b s003 không được ghi duyệt; cảnh ĐẠT khác vẫn ghi', 's003' not in ok and {'s001', 's004', 's005', 's006'} <= set(ok), str(ok))
check('6c phiếu ghi mục "Không tính lượt" có s003', 'Không tính lượt' in rv and 's003' in rv.split('Không tính lượt')[1], rv[-400:])
jl = [json.loads(x) for x in (ep / 'qa' / 'gpt_review.jsonl').read_text(encoding='utf-8').splitlines()]
check('6d bản ghi soi đánh dấu voided và không complete', any((r.get('voided') or {}).get('s003') and not r['complete'] for r in jl),
      str(jl)[-300:])

# (7) void-round: lượt oan kiểu E005 (lượt cũ đã cộng cho s003 dù khung trống)
rz.save_json(ep / 'qa' / 'sheet_rounds.json', {'s002': 1, 's003': 3})
recs = [{'ts': rz.now(), 'model': 'x', 'mode': 'sheet', 'page': 'page_09.jpg', 'page_sha': 'aa', 'complete': True,
         'scenes': [{'id': 's003', 'verdict': 'SỬA', 'severity': 'major', 'issue': 'Cả ba khung chỉ có nền đỏ sẫm, thiếu logo R',
                     'fix': 'x'}]},
        {'ts': rz.now(), 'model': 'x', 'mode': 'sheet', 'page': 'page_08.jpg', 'page_sha': 'bb', 'complete': True,
         'scenes': [{'id': 's003', 'verdict': 'SỬA', 'severity': 'major', 'issue': 'nội dung', 'fix': 'x'}]}]
with (ep / 'qa' / 'gpt_review.jsonl').open('a', encoding='utf-8') as f:
    for r in recs:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
ok0 = (ep / 'qa' / 'sheet_ok.json').read_text(encoding='utf-8')


def void(ids, reason='khung trống do chạy ảnh ghép khi prep_assets từ chối', pages_=(), dry=False):
    try:
        return gr.void_rounds(ep, ids, reason, pages_, dry=dry), ''
    except SystemExit as e:
        return None, str(e.code)


out, msg = void(['s003'], pages_=['page_09'])
r = rz.load_json(ep / 'qa' / 'sheet_rounds.json')
check('7 void-round s003 --page page_09: 3 → 2, s002 không đổi', out == {'s003': (3, 2)} and r == {'s002': 1, 's003': 2}, f'{out} {msg} {r}')
check('7b ghi log.md và qa/sheet_rounds_void.jsonl', 'void-round' in (ep / 'log.md').read_text(encoding='utf-8')
      and (ep / 'qa' / 'sheet_rounds_void.jsonl').exists())
check('7c sheet_ok giữ nguyên (duyệt đã ĐẠT không đổi)', (ep / 'qa' / 'sheet_ok.json').read_text(encoding='utf-8') == ok0)
out, msg = void(['s003'], pages_=['page_01'])
check('7d sai trang (lượt mới nhất của trang không chấm s003 SỬA) → từ chối', out is None and 'page_01' in msg, msg)
out, msg = void(['s001'])
check('7e cảnh 0 lượt / không có bản ghi SỬA → từ chối, không đổi gì', out is None
      and rz.load_json(ep / 'qa' / 'sheet_rounds.json') == {'s002': 1, 's003': 2}, msg)
out, msg = void(['s003'], reason='  ')
check('7f thiếu lý do → từ chối', out is None and 'reason' in msg, msg)
out, msg = void(['s003'])  # còn 1 bản ghi SỬA (page_08) chưa huỷ → được
out2, msg2 = void(['s003'])  # 2 bản ghi SỬA (page_08, page_09), bản voided ở ca 6 không tính → đã huỷ 2
check('7g không huỷ quá số lượt SỬA đã ghi (2 lần huỷ, lần 3 từ chối)', out == {'s003': (2, 1)} and out2 is None
      and 'đã huỷ 2' in msg2 and rz.load_json(ep / 'qa' / 'sheet_rounds.json')['s003'] == 1, f'{out} {msg} | {out2} {msg2}')
before = (ep / 'qa' / 'sheet_rounds.json').read_text(encoding='utf-8')
cli = subprocess.run([sys.executable, '-c', f'''
import os, sys; sys.path.insert(0, {str(REPO / "core" / "scripts")!r}); os.environ["RZ_CORE_ANY"] = "1"
import rz; from pathlib import Path
rz.ROOT = Path({str(root)!r}); rz.EPISODES = rz.ROOT / "episodes"
import gpt_review as gr; sys.argv = ["gpt_review.py", "void-round", "E910", "s002", "--reason", "thử", "--dry-run"]; gr.main()'''],
                     capture_output=True, text=True)
check('7h CLI void-round --dry-run: mã 0, in 1→0, không đổi sheet_rounds',
      cli.returncode == 0 and 's002 1→0' in cli.stdout and (ep / 'qa' / 'sheet_rounds.json').read_text(encoding='utf-8') == before,
      cli.stdout + cli.stderr[-300:])

# (8) không đổi băm
epi = rz.load_json(ep / 'build' / 'episode.json')
ctx = {c['id']: c for c in rz.load_json(ep / 'build' / 'timeline.json')['scenes_ctx']}
h_a = {s['id']: cs.scene_h0(ep, s, ctx[s['id']]) for s in epi['scenes']}
pl_a = sigs.current(ep, 'plan-lint')
(ep / 'build' / 'plan_src.json').rename(ep / 'build' / 'plan_src.bak')
h_b = {s['id']: cs.scene_h0(ep, s, ctx[s['id']]) for s in epi['scenes']}
check('8 h0 không phụ thuộc plan_src.json; sig plan-lint không đổi', h_a == h_b and sigs.current(ep, 'plan-lint') == pl_a)
check('8b thiếu plan_src.json (build của timeline bản cũ) → ảnh ghép từ chối, chỉ cách chạy timeline',
      'timeline.py' in cs.build_src_problem(ep))

print(f'\n{len(OK)} đạt, {len(BAD)} trượt')
sys.exit(1 if BAD else 0)
