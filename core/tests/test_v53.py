"""Kiểm thử khô luật phân vai & tốc độ cố định v5.3 (Sếp duyệt 2026-12-11, áp từ E010+): không gọi mạng/model, không đụng episodes/ thật.

  .venv/bin/python core/tests/test_v53.py
Kiểm:
1. Phân vai cố định v5.3: điều phối Antigravity (Neon Medium), 11 vai Opus 5.5 Medium, chống nổ ngữ cảnh (pack.py chặn > 2 chương, ghi ≤ 35 lượt/phiên).
2. plan_lint --auto-fix: nhịp < 1 s, > 3 cảnh < 2 s, đẩy vật chính khỏi đáy < 180 px, chồng lấn thẻ/callout/dashed-circle v5.9, trường chuẩn;
   idempotent (chạy lần 2 = 0 sửa); báo rõ đã sửa vs cần AI; test CLI --dry-run và --auto-fix trên tập tạm.
3. Siết trần asset (cứng 2 lượt kể cả --force → tự đánh dấu fallback NASA/đồ họa tối giản ở gen_images và gpt_review asset) và
   sheet-run (tách LỖI NẶNG chặn vs cảnh báo nhẹ không chặn; cứng trần 2 lượt chuyển vòng chấm chương Neon High, không dựng can_sep;
   gemini_run.sheet_handoff_block đưa danh sách cảnh chuyển giao vào qc-chapter).
4. Song song 3-4 chương cùng lúc: candidates, render, frame_check, gemini_run chặn > 4 chương và hỗ trợ lô 3-4 chương.
5. Tự động bỏ qua vidIQ khi hết credit/quota (--error / --balance / --pending → thumb_hold_vidiq=true + lý do trong status.yaml,
   không dựng can_sep, sigs.vidiq_state ĐẠT cho phép giao kho, ghi điểm bù tự gỡ cờ).
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
SCR = Path(tempfile.mkdtemp(prefix='rz-v53-')).resolve()
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'

import candidates  # noqa: E402
import gemini_run  # noqa: E402
import gen_images  # noqa: E402
import gpt_review  # noqa: E402
import pack  # noqa: E402
import plan_lint  # noqa: E402
import roles  # noqa: E402
import rz  # noqa: E402
import sigs  # noqa: E402
import status  # noqa: E402

OK, BAD = [], []


def check(name: str, cond, detail: str = ''):
    (OK if cond else BAD).append(name)
    print(('ĐẠT  ' if cond else 'TRƯỢT') + f' {name}' + (f' ({detail})' if detail and not cond else ''))


def raises_exit(fn):
    try:
        fn()
    except SystemExit as e:
        return str(e) or True
    return False


def make_png(path: Path, w: int, h: int, box: tuple[int, int, int, int]):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rectangle(box, fill=(210, 210, 220, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


def make_jpg(path: Path, color=(40, 60, 90)):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new('RGB', (320, 180), color).save(path, quality=85)


# =====================================================================
# 1. Phân vai cố định v5.3 + chống nổ ngữ cảnh
# =====================================================================
M = rz.CFG['models']
V53 = rz.CFG.get('v53') or {}
check('1a rz.v53 tắt ở E009, bật ở E010 và E910', not rz.v53(Path('E009_x')) and rz.v53(Path('E010_x')) and rz.v53(Path('E910_x')))
check('1b config v53 đủ tham số cốt lõi',
      V53.get('from') == 10 and V53.get('max_turns_per_session') == 35 and V53.get('max_chapters_per_session') == 2
      and V53.get('parallel_chapters_max') == 4 and V53.get('asset_retry_max') == 2 and V53.get('sheet_retry_max') == 2
      and V53.get('vidiq_auto_skip_on_empty') is True)
check('1c roles.check() sạch 0 vấn đề', not roles.check(), '; '.join(roles.check()))
core11 = {'loc-de', 'brief', 'viet-kich-ban', 'sua-kich-ban', 'bang-phu', 'ke-hoach-chuong',
          'minh-hoa', 'sua-noi-dung', 'thumbnail', 'dong-goi', 'chot'}
check('1d đúng 11 vai sáng tạo cố định Opus 5.5 Medium',
      set(rz.CFG['roles_v5']['opus_sessions']) == core11
      and all(roles.session_spec(s)['model'] == M['claude_opus'] and roles.session_spec(s)['effort'] == 'medium' for s in core11))
orch = roles.orchestrator('dung')
check('1e điều phối tập mặc định Antigravity + Neon Medium + cấm phiên dài Claude',
      orch['model'] == M['gemini_med'] and orch['agent'] == 'antigravity' and orch['forbid_long_claude'] is True)
check('1f pack.parse_chapters cho phép 1-2 chương, chặn >= 3 chương (chống nổ ngữ cảnh)',
      pack.parse_chapters('ch01') == ['ch01'] and pack.parse_chapters('ch01,ch02') == ['ch01', 'ch02']
      and bool(raises_exit(lambda: pack.parse_chapters('ch01,ch02,ch03'))))

# =====================================================================
# 2. plan_lint --auto-fix (an toàn, idempotent, báo rõ sửa vs cần AI)
# =====================================================================
ep_fix = SCR / 'E010_autofix'
for d in ('build/public/img', 'media/img', 'qa'):
    (ep_fix / d).mkdir(parents=True, exist_ok=True)
rz.save_yaml(ep_fix / 'status.yaml', {'code': 'E010', 'step': '4b-ke-hoach', 'skin': 'raumzeugen', 'can_sep': False})
(ep_fix / 'log.md').write_text('', encoding='utf-8')
(ep_fix / 'facts.md').write_text('| F01 | 12. Dezember 1965 · 9:54 Uhr · 1,2 Sekunden | NASA |\n', encoding='utf-8')
make_png(ep_fix / 'build' / 'public' / 'img' / 'rocket.png', 400, 400, (40, 40, 360, 380))
make_png(ep_fix / 'build' / 'public' / 'img' / 'probe.png', 400, 400, (50, 50, 350, 370))

bad_plan = {
    'year': 1965,
    'scenes': [
        # s001 mở đầu 5.6s
        {'id': 's001', 'at': 0.0, 'kind': 'clip', 'src': 'F01', 'in': 0.0, 'label': 'symbolbild', 'short_ok': True, 'push': True},
        # s002 có thẻ hero bật quá sớm (< 5.6+0.3) + infocard chồng góc dưới trái + khóa lạ trong infocard + ch sai
        {'id': 's002', 'ch': 'ch99', 'at': 5.6, 'kind': 'clip', 'src': 'F01', 'in': 10.0,
         'hero': {'at': 0.0, 'dur': 8.0, 'kicker': '12. Dezember 1965 · 9:54 Uhr', 'head': '1,2 Sekunden', 'pos': 'bl'},
         'infocard': {'type': 'time', 'text': '12. Dezember 1965 ·  9:54 Uhr', 'at': 0.0, 'dur': 8.0, 'stray_key': 1}},
        # s003 cảnh < 1s (0.6s) -> tự gộp vào s002
        {'id': 's003', 'at': 12.0, 'kind': 'clip', 'src': 'F01', 'in': 20.0},
        # s004..s007: 4 cảnh < 2s liền nhau (1.4s mỗi cảnh) -> gộp 1 cặp để phá chuỗi <= 3
        {'id': 's004', 'at': 12.6, 'kind': 'clip', 'src': 'F01', 'in': 25.0, 'label': 'ki'},
        {'id': 's005', 'at': 14.0, 'kind': 'clip', 'src': 'F01', 'in': 30.0},
        {'id': 's006', 'at': 15.4, 'kind': 'clip', 'src': 'F01', 'in': 35.0},
        {'id': 's007', 'at': 16.8, 'kind': 'clip', 'src': 'F01', 'in': 40.0},
        # s008 illus thiếu method + thiếu illus_reason (cần AI) + lớp PNG xuống quá đáy (<180px) + circle dashed + callout lệch 45° & đè đáy 40px
        {'id': 's008', 'at': 18.2, 'kind': 'illus', 'illus': {
            'layers': [{'img': 'rocket', 'x': 0.5, 'y': 0.86, 'w': 0.25, 'h': 0.35}],
            'items': [{'tag': 'circle', 'x': 960, 'y': 500, 'r': 55, 'dashed': True}],
            'callouts': [{'ax': 960, 'ay': 500, 'ex': 1020, 'ey': 1030, 'lx': 1040, 'text': 'TRIEBWERK'}],
        }},
        # s009 sabaan xuống quá đáy + caption trùng lặp
        {'id': 's009', 'at': 26.0, 'kind': 'sabaan', 'caption': 'Startkomplex 19', 'sabaan': {
            'items': [{'img': 'probe', 'x': 0.5, 'y': 0.88, 'w': 0.22, 'at': 26.0}],
            'marks': [],
        }},
        {'id': 's010', 'at': 34.0, 'kind': 'clip', 'src': 'F01', 'in': 50.0, 'caption': 'Startkomplex 19'},
    ],
    'cards': [{'text': 'Testkarte', 'at': 20.0, 'dur': 3.0, 'pos': 'tr'}],
}

def synth_epi(pl: dict) -> tuple[dict, dict]:
    scs = []
    raw = pl['scenes']
    for i, s in enumerate(raw):
        st = float(s['at'])
        en = float(raw[i + 1]['at']) if i + 1 < len(raw) else 45.0
        es = {'id': s['id'], 'ch': 'ch01', 'start': st, 'end': en, 'kind': s['kind']}
        if s.get('caption'):
            es['caption'] = s['caption']
        if s.get('infocard'):
            ic = s['infocard']
            d0 = float(ic['dur']) if 'dur' in ic else rz.v59_dur(ic.get('text', ''))
            es['infocard'] = {'type': ic.get('type'), 'text': ic.get('text', ''), 'start': st + float(ic.get('at', 0.0)), 'dur': min(d0, en - st)}
        if s.get('hero'):
            h = s['hero']
            hd = float(h['dur']) if 'dur' in h else rz.v59_dur(h.get('head', ''), 'hero')
            es['hero'] = {'start': st + float(h.get('at', 0.0)), 'dur': min(hd, en - st), 'kicker': h['kicker'], 'head': h['head'], 'at': h.get('pos', 'bl')}
        if s.get('kind') == 'illus':
            il = s['illus']
            es['illus'] = {
                'method': il.get('method', 'a'),
                'items': list(il.get('items') or []),
                'layers': [{**{k: v for k, v in ly.items() if k != 'img'}, 'src': f"img/{ly['img']}.png"} for ly in il.get('layers') or []],
                'callouts': list(il.get('callouts') or []),
                'brackets': list(il.get('brackets') or []),
            }
        if s.get('kind') == 'sabaan':
            sb = s['sabaan']
            es['sabaan'] = {'items': [{**{k: v for k, v in it.items() if k != 'img'}, 'src': f"img/{it['img']}.png"} for it in sb.get('items') or []], 'marks': []}
        scs.append(es)
    tl = {'sources_start': 45.0, 'chapters': [{'id': 'ch01', 'start': 0.0, 'title': 'Start'}],
          'segs': {}, 'otons': {}, 'scenes_ctx': [{'id': s['id'], 'ch': 'ch01', 'start': s['start'], 'end': s['end'], 'kind': s['kind']} for s in scs]}
    epi = {'cards59': True, 'duration': 63.0, 'scenes': scs, 'chapters': [{'id': 'ch01', 'num': 1, 'start': 0.0, 'title': 'Start', 'titleDur': 3.2}],
           'cards': list(pl.get('cards') or []), 'otons': [], 'endscreen': {'start': 45.0}}
    return epi, tl

epi1, tl1 = synth_epi(bad_plan)
fixed1, applied1, skipped1 = plan_lint.auto_fix_edl(ep_fix, bad_plan, epi1, tl1, {}, {})
check('2a auto_fix_edl tự sửa nhiều lỗi cơ học', len(applied1) >= 12, f'applied={len(applied1)}: {applied1}')
check('2b auto_fix_edl không bịa illus_reason mà báo cần AI', any('illus_reason' in x for x in skipped1), str(skipped1))
f_by_id = {s['id']: s for s in fixed1['scenes']}
check('2c bỏ label cấm (symbolbild/ki), short_ok, push < 6s, ch sai, stray_key infocard',
      'label' not in f_by_id['s001'] and 'short_ok' not in f_by_id['s001'] and 'push' not in f_by_id['s001']
      and 'ch' not in f_by_id['s002'] and 'stray_key' not in f_by_id['s002']['infocard']
      and 'label' not in f_by_id['s004'])
check('2d bỏ caption trùng ở s010, đổi cards pos tr → tl',
      'caption' not in f_by_id['s010'] and fixed1['cards'][0]['pos'] == 'tl')
check('2e gộp cảnh < 1 s (s003) và phá chuỗi > 3 cảnh < 2 s (s004..s007)',
      's003' not in f_by_id and len([i for i in ('s004', 's005', 's006', 's007') if i in f_by_id]) == 3)
check('2f đổi circle dashed → brackets, bổ sung illus.method, đẩy rocket & probe khỏi đáy < 180 px',
      f_by_id['s008']['illus']['method'] == 'b'
      and not any(it.get('dashed') for it in f_by_id['s008']['illus']['items'])
      and len(f_by_id['s008']['illus'].get('brackets') or []) == 1
      and f_by_id['s008']['illus']['layers'][0]['y'] < 0.70
      and f_by_id['s009']['sabaan']['items'][0]['y'] < 0.70)
check('2g hero hook bật ≥ cut+0.3 và lật bl → tl tránh infocard',
      f_by_id['s002']['hero']['at'] >= 0.3 and f_by_id['s002']['hero']['pos'] == 'tl')
# kiểm idempotent: chạy lại trên kết quả vừa sửa
epi2, tl2 = synth_epi(fixed1)
fixed2, applied2, skipped2 = plan_lint.auto_fix_edl(ep_fix, fixed1, epi2, tl2, {}, {})
check('2h auto_fix_edl idempotent (lần 2 sửa 0 mục)', applied2 == [], f'lần 2 vẫn sửa: {applied2}')
# kiểm v59_checks sau auto_fix trên s008 & s009 không còn lỗi đáy 180px, dashed circle, hay callout góc/đáy
E_v59, W_v59 = [], []
plan_lint.v59_checks(ep_fix, epi2, {s['id']: s for s in fixed1['scenes']}, 45.0, (ep_fix / 'facts.md').read_text(), E_v59, W_v59)
check('2i sau auto_fix không còn lỗi đáy 180px / vòng nét đứt / callout 45° / đáy 40px',
      not any(k in e for e in E_v59 for k in ('vòng tròn nét đứt', 'cách đáy', 'đoạn chéo', '40 px đáy', 'chạm hộp logo')),
      '; '.join(E_v59))
# test CLI --auto-fix --dry-run trên bản copy tạm (không sửa file gốc)
rz.save_json(ep_fix / 'edl.json', bad_plan)
rz.save_json(ep_fix / 'build' / 'episode.json', epi1)
rz.save_json(ep_fix / 'build' / 'timeline.json', tl1)
rz.save_json(ep_fix / 'build' / 'cuts.json', [])
rz.save_json(ep_fix / 'build' / 'audio_plan.json', {'music': [], 'sfx': []})
r_dry = subprocess.run([sys.executable, str(REPO / 'core' / 'scripts' / 'plan_lint.py'), str(ep_fix), '--auto-fix', '--dry-run'],
                       capture_output=True, text=True)
check('2j CLI plan_lint --auto-fix --dry-run chạy sạch không ghi đè edl.json',
      r_dry.returncode == 0 and '[TỰ SỬA]' in r_dry.stdout and '[CẦN AI]' in r_dry.stdout
      and rz.load_json(ep_fix / 'edl.json') == bad_plan, r_dry.stderr or r_dry.stdout[:200])
# test CLI --auto-fix thật trên bản copy tạm có giọng thật + timeline.py chạy end-to-end (chạy 2 lần kiểm idempotent)
ep_cli = SCR / 'E010_autofix_cli'
for d in ('build/public/img', 'media/img', 'media/raw', 'qa', 'voice'):
    (ep_cli / d).mkdir(parents=True, exist_ok=True)
rz.save_yaml(ep_cli / 'status.yaml', {'code': 'E010', 'step': '4b-ke-hoach', 'skin': 'raumzeugen', 'can_sep': False})
(ep_cli / 'log.md').write_text('', encoding='utf-8')
(ep_cli / 'facts.md').write_text('| F01 | 12. Dezember 1965 · 9:54 Uhr · 1,2 Sekunden | NASA |\n', encoding='utf-8')
(ep_cli / 'script.de.md').write_text(
    '# E010 Skript\n---\nDer Countdown läuft im Kontrollraum von Cape Canaveral.\n\n'
    '[KAPITEL: Start]\nDie Triebwerke zünden und schalten nach eins Komma zwei Sekunden wieder ab.\n',
    encoding='utf-8',
)
subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', '22',
                '-q:a', '9', str(ep_cli / 'voice' / 'ch00_1.mp3')], check=True)
subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', '22',
                '-q:a', '9', str(ep_cli / 'voice' / 'ch01_1.mp3')], check=True)
rz.save_json(ep_cli / 'voice' / 'ch00_1.words.json', {'words': [{'w': w, 's': i * 2.0, 'e': i * 2.0 + 1.5}
                                                                for i, w in enumerate('Der Countdown läuft im Kontrollraum von Cape Canaveral.'.split())]})
rz.save_json(ep_cli / 'voice' / 'ch01_1.words.json', {'words': [{'w': w, 's': i * 1.5, 'e': i * 1.5 + 1.2}
                                                                for i, w in enumerate('Die Triebwerke zünden und schalten nach eins Komma zwei Sekunden wieder ab.'.split())]})
make_png(ep_cli / 'build' / 'public' / 'img' / 'rocket.png', 400, 400, (40, 40, 360, 380))
make_png(ep_cli / 'build' / 'public' / 'img' / 'probe.png', 400, 400, (50, 50, 350, 370))
make_png(ep_cli / 'media' / 'img' / 'rocket.png', 400, 400, (40, 40, 360, 380))
make_png(ep_cli / 'media' / 'img' / 'probe.png', 400, 400, (50, 50, 350, 370))
make_jpg(ep_cli / 'media' / 'raw' / 'I01.jpg')
rz.save_yaml(ep_cli / 'footage.yaml', {'F01': {'file': 'media/raw/I01.jpg', 'kind': 'image', 'year': 1965, 'license': 'PD'}})
rz.save_yaml(ep_cli / 'images.yaml', {'rocket': {'origin': 'real_cutout', 'source': 'NASA', 'license': 'PD'},
                                      'probe': {'origin': 'real_cutout', 'source': 'NASA', 'license': 'PD'}})
rz.save_yaml(ep_cli / 'oton.yaml', {})
cli_plan = {
    'year': 1965,
    'scenes': [
        {'id': 's001', 'at': 0.0, 'kind': 'still', 'src': 'F01', 'label': 'symbolbild', 'short_ok': True},
        {'id': 's002', 'at': 5.6, 'kind': 'still', 'src': 'F01',
         'hero': {'at': 0.0, 'dur': 8.0, 'kicker': '12. Dezember 1965 · 9:54 Uhr', 'head': '1,2 Sekunden', 'pos': 'bl'},
         'infocard': {'type': 'time', 'text': '12. Dezember 1965 ·  9:54 Uhr', 'at': 0.0, 'dur': 8.0, 'stray_key': 1}},
        {'id': 's003', 'at': 12.0, 'kind': 'still', 'src': 'F01'},
        {'id': 's004', 'at': 12.6, 'kind': 'still', 'src': 'F01', 'label': 'ki'},
        {'id': 's005', 'at': 14.0, 'kind': 'still', 'src': 'F01'},
        {'id': 's006', 'at': 15.4, 'kind': 'still', 'src': 'F01'},
        {'id': 's007', 'at': 16.8, 'kind': 'still', 'src': 'F01'},
        {'id': 's008', 'at': 18.2, 'kind': 'illus', 'illus': {
            'layers': [{'img': 'rocket', 'x': 0.5, 'y': 0.86, 'w': 0.25, 'h': 0.35}],
            'items': [{'tag': 'circle', 'x': 960, 'y': 500, 'r': 55, 'dashed': True}],
            'callouts': [{'ax': 960, 'ay': 500, 'ex': 1020, 'ey': 1030, 'lx': 1040, 'text': 'TRIEBWERK'}],
        }},
    ],
    'chapter_bars': {'ch01': {'left': '9:54 Uhr', 'right': '9:55 Uhr'}},
}
rz.save_json(ep_cli / 'edl.json', cli_plan)
r_tl0 = subprocess.run([sys.executable, str(REPO / 'core' / 'scripts' / 'timeline.py'), str(ep_cli)], capture_output=True, text=True)
check('2k0 timeline.py dựng bản đầu cho tập tạm CLI', r_tl0.returncode == 0, r_tl0.stderr or r_tl0.stdout)
r_fix1 = subprocess.run([sys.executable, str(REPO / 'core' / 'scripts' / 'plan_lint.py'), str(ep_cli), '--auto-fix'],
                        capture_output=True, text=True)
md_fix1 = (ep_cli / 'qa' / 'plan_lint.md').read_text(encoding='utf-8') if (ep_cli / 'qa' / 'plan_lint.md').exists() else ''
edl_after1 = rz.load_json(ep_cli / 'edl.json')
check('2k CLI plan_lint --auto-fix lần 1 tự sửa edl.json + chạy lại timeline.py + ghi báo cáo đã sửa vs cần AI',
      '[ĐÃ TỰ SỬA]' in md_fix1 and '## Tự sửa cơ học (--auto-fix)' in md_fix1
      and '## Lỗi (còn cần AI/người sửa)' in md_fix1 and edl_after1 != cli_plan, r_fix1.stderr or md_fix1[:400])
r_fix2 = subprocess.run([sys.executable, str(REPO / 'core' / 'scripts' / 'plan_lint.py'), str(ep_cli), '--auto-fix'],
                        capture_output=True, text=True)
md_fix2 = (ep_cli / 'qa' / 'plan_lint.md').read_text(encoding='utf-8') if (ep_cli / 'qa' / 'plan_lint.md').exists() else ''
check('2l CLI plan_lint --auto-fix lần 2 idempotent (0 mục tự sửa, edl.json giữ nguyên)',
      'Không có lỗi cơ học nào cần tự sửa (idempotent)' in md_fix2 and rz.load_json(ep_cli / 'edl.json') == edl_after1,
      r_fix2.stderr or md_fix2[:400])

# =====================================================================
# 3. Siết trần asset & sheet-run (v5.3)
# =====================================================================
ep_cap = SCR / 'E010_caps'
for d in ('media/img', 'qa/sheet', 'build/public/clips'):
    (ep_cap / d).mkdir(parents=True, exist_ok=True)
rz.save_yaml(ep_cap / 'status.yaml', {'code': 'E010', 'step': '4c-4d-dung', 'skin': 'raumzeugen', 'can_sep': False})
(ep_cap / 'log.md').write_text('', encoding='utf-8')
rz.save_yaml(ep_cap / 'images.yaml', {'ai01': {'kind': 'sabaan', 'origin': 'ai', 'tool': '9router/cx/gpt-image-2.6-sunburst', 'prompt': 'probe'}})
(ep_cap / 'media' / 'img' / 'manifest.jsonl').write_text(
    '\n'.join(json.dumps({'id': 'ai01', 'outcome': 'success'}) for _ in range(2)) + '\n', encoding='utf-8')
errs_a, _ = gen_images.check_retry_cap(ep_cap, ['ai01'], force='thử ép lần 3')
fb_db = rz.load_json(ep_cap / 'qa' / 'asset_fallback.json', {})
imgs_after = rz.load_yaml(ep_cap / 'images.yaml')
check('3a E010 asset cứng trần 2 lượt kể cả --force + tự đánh dấu fallback NASA/đồ họa tối giản',
      len(errs_a) == 1 and 'TRẦN CỨNG' in errs_a[0]
      and fb_db.get('ai01', {}).get('fallback') == 'nasa_real_or_minimal'
      and imgs_after['ai01'].get('fallback') == 'nasa_real_or_minimal'
      and 'v5.3 asset fallback tự động' in (ep_cap / 'log.md').read_text(encoding='utf-8'), str(errs_a))

# 3b. gpt_review.is_sheet_blocking: phân tách LỖI NẶNG vs cảnh báo nhẹ
check('3b is_sheet_blocking: major chặn, minor không chặn, từ khóa lỗi nặng luôn chặn',
      gpt_review.is_sheet_blocking({'verdict': 'SỬA', 'severity': 'major', 'issue': 'sai tàu'}) is True
      and gpt_review.is_sheet_blocking({'verdict': 'SỬA', 'severity': 'minor', 'issue': 'hơi tối nhẹ ở góc'}) is False
      and gpt_review.is_sheet_blocking({'verdict': 'SỬA', 'severity': 'minor', 'issue': 'LỖI NẶNG v5.9: chữ đè vật'}) is True
      and gpt_review.is_sheet_blocking({'verdict': 'ĐẠT', 'severity': 'none', 'issue': ''}) is False)

# 3c. do_sheet v5.3: cảnh báo nhẹ không chặn + chạm trần 2 lượt chuyển vòng chấm chương Neon High (không dựng can_sep)
make_jpg(ep_cap / 'qa' / 'sheet' / 'page_01.jpg')
import contact_sheet  # noqa: E402
epi_sh = {'episode': 'E010', 'duration': 20.0, 'endscreen': {'start': 18.0},
          'scenes': [
              {'id': 's001', 'ch': 'ch01', 'start': 0.0, 'end': 6.0, 'kind': 'still', 'src': 'img/a.png'},
              {'id': 's002', 'ch': 'ch01', 'start': 6.0, 'end': 12.0, 'kind': 'still', 'src': 'img/b.png'},
          ]}
make_png(ep_cap / 'build' / 'public' / 'img' / 'a.png', 100, 100, (10, 10, 90, 90))
make_png(ep_cap / 'build' / 'public' / 'img' / 'b.png', 100, 100, (10, 10, 90, 90))
tl_sh = {'scenes_ctx': [{'id': 's001', 'ch': 'ch01', 'start': 0.0, 'end': 6.0, 'kind': 'still', 'line': 'A'},
                        {'id': 's002', 'ch': 'ch01', 'start': 6.0, 'end': 12.0, 'kind': 'still', 'line': 'B'}]}
rz.save_json(ep_cap / 'edl.json', {'scenes': [{'id': 's001', 'at': 0.0, 'kind': 'still', 'src': 'a'},
                                              {'id': 's002', 'at': 6.0, 'kind': 'still', 'src': 'b'}]})
rz.save_json(ep_cap / 'build' / 'episode.json', epi_sh)
rz.save_json(ep_cap / 'build' / 'timeline.json', tl_sh)
rz.save_json(ep_cap / 'build' / 'cuts.json', [])
h1 = contact_sheet.scene_h0(ep_cap, epi_sh['scenes'][0], tl_sh['scenes_ctx'][0])
h2 = contact_sheet.scene_h0(ep_cap, epi_sh['scenes'][1], tl_sh['scenes_ctx'][1])
rz.save_json(ep_cap / 'qa' / 'sheet' / 'manifest.json', {'s001': {'page': 1, 'h0': h1, 'row': 0}, 's002': {'page': 1, 'h0': h2, 'row': 1}})
# s002 đã trượt 1 lượt trước đó → lượt này là lượt 2/2 → tự chuyển vòng chấm chương Neon High
rz.save_json(ep_cap / 'qa' / 'sheet_rounds.json', {'s002': 1})
orig_pre, orig_un, orig_call = contact_sheet.preflight, gpt_review.unusable, gpt_review.call_with_fallback
contact_sheet.preflight = lambda _ep: []
gpt_review.unusable = lambda _ep, _m, _b, _p: {}
gpt_review.call_with_fallback = lambda *args, **kw: (
    {'scenes': [
        {'id': 's001', 'verdict': 'SỬA', 'severity': 'minor', 'issue': 'màu hơi tối nhẹ', 'fix': 'tăng sáng nhẹ'},
        {'id': 's002', 'verdict': 'SỬA', 'severity': 'major', 'issue': 'sai tàu ở góc trái', 'fix': 'đổi ảnh tàu đúng'},
    ]},
    'cx/gpt-6.2-sol', False,
)
try:
    gpt_review.do_sheet(argparse.Namespace(pages='', jobs=1), ep_cap)
finally:
    contact_sheet.preflight, gpt_review.unusable, gpt_review.call_with_fallback = orig_pre, orig_un, orig_call

ok_sh = rz.load_json(ep_cap / 'qa' / 'sheet_ok.json', {})
ho_sh = rz.load_json(ep_cap / 'qa' / 'sheet_handoff.json', {})
rev_md = (ep_cap / 'qa' / 'sheet_review.md').read_text(encoding='utf-8')
check('3c sheet-run v5.3: minor tự qua (minor_warn), major lượt 2/2 chuyển vòng chấm chương, không dựng can_sep',
      ok_sh.get('s001', {}).get('minor_warn') == 'màu hơi tối nhẹ'
      and ok_sh.get('s002', {}).get('handoff_chapter_qc') is True
      and 's002' in ho_sh
      and not rz.status(ep_cap).get('can_sep')
      and '## Cảnh báo nhẹ' in rev_md and '## Chuyển vòng chấm chương' in rev_md
      and rz.gates(ep_cap)[-1]['verdict'] == 'ĐẠT', rev_md[:300])
check('3d open_sheet_rows và candidates.review_rows bỏ qua minor & handoff',
      gpt_review.open_sheet_rows(ep_cap) == {} and candidates.review_rows(ep_cap) == {})
hb = gemini_run.sheet_handoff_block(ep_cap, 'ch01')
check('3e gemini_run.sheet_handoff_block đưa s001 (minor) và s002 (handoff) vào prompt qc-chapter',
      's001' in hb and 's002' in hb and 'CHUYỂN TỪ ẢNH GHÉP' in hb, hb)

# =====================================================================
# 4. Song song 3-4 chương cùng lúc (chặn > 4 chương)
# =====================================================================
check('4a gemini_run.run_parallel_chapters chặn > 4 chương',
      bool(raises_exit(lambda: gemini_run.run_parallel_chapters(
          argparse.Namespace(role='qc-chapter', episode=str(ep_cap), parallel=4, timeout=60, note='', full=False, measure=False, fallback=False),
          ['ch01', 'ch02', 'ch03', 'ch04', 'ch05']))))
r_cand5 = subprocess.run([sys.executable, str(REPO / 'core' / 'scripts' / 'candidates.py'), str(ep_cap), '--chapter', 'ch01,ch02,ch03,ch04,ch05'],
                         capture_output=True, text=True)
check('4b candidates.py chặn > 4 chương cùng lúc', r_cand5.returncode != 0 and 'tối đa 4 chương' in (r_cand5.stderr + r_cand5.stdout))

# =====================================================================
# 5. Tự động bỏ qua vidIQ khi hết credit/quota (thumb_hold_vidiq=true, không can_sep)
# =====================================================================
check('5a is_vidiq_quota_exhausted nhận diện đúng lỗi hết credit/quota/402/429',
      status.is_vidiq_quota_exhausted('HTTP 402 Payment Required: insufficient credits')
      and status.is_vidiq_quota_exhausted('Error 429 quota exceeded')
      and status.is_vidiq_quota_exhausted('Hết credit vidIQ trong gói')
      and not status.is_vidiq_quota_exhausted('File not found: PA1.jpg'))

ep_vq = SCR / 'E010_vidiq'
(ep_vq / 'goi-dang' / 'thumb').mkdir(parents=True, exist_ok=True)
(ep_vq / 'qa').mkdir(parents=True, exist_ok=True)
rz.save_yaml(ep_vq / 'status.yaml', {'code': 'E010', 'step': '5-thumbnail', 'skin': 'raumzeugen', 'can_sep': False})
(ep_vq / 'log.md').write_text('', encoding='utf-8')
make_jpg(ep_vq / 'goi-dang' / 'thumb' / 'PA1-probe.jpg')
make_jpg(ep_vq / 'goi-dang' / 'thumb' / 'PA2-impact.jpg')

# Test tự động bỏ qua qua --error
status.cmd_vidiq(argparse.Namespace(episode=str(ep_vq), score=None, thumb=None, pending=False,
                                    error='HTTP 402: insufficient credits', balance=None, need=10, reason='', vong3=''))
st_vq = rz.status(ep_vq)
vok, vwhy = sigs.vidiq_state(ep_vq)
check('5b status.py vidiq --error hết credit tự gắn thumb_hold_vidiq=true + lý do, không dựng can_sep',
      st_vq.get('thumb_hold_vidiq') is True and 'insufficient credits' in (st_vq.get('thumb_hold_vidiq_reason') or '')
      and not st_vq.get('can_sep') and vok is True, str((st_vq, vok, vwhy)))

# Test tự động bỏ qua qua --balance 0
ep_vq2 = SCR / 'E010_vidiq_bal'
(ep_vq2 / 'goi-dang' / 'thumb').mkdir(parents=True, exist_ok=True)
(ep_vq2 / 'qa').mkdir(parents=True, exist_ok=True)
rz.save_yaml(ep_vq2 / 'status.yaml', {'code': 'E010', 'step': '5-thumbnail', 'skin': 'raumzeugen', 'can_sep': False})
(ep_vq2 / 'log.md').write_text('', encoding='utf-8')
make_jpg(ep_vq2 / 'goi-dang' / 'thumb' / 'PA1-probe.jpg')
status.cmd_vidiq(argparse.Namespace(episode=str(ep_vq2), score=None, thumb=None, pending=False,
                                    error='', balance=0, need=10, reason='', vong3=''))
st_vq2 = rz.status(ep_vq2)
check('5c status.py vidiq --balance 0 tự gắn thumb_hold_vidiq=true, không dựng can_sep, cho qua cổng',
      st_vq2.get('thumb_hold_vidiq') is True and not st_vq2.get('can_sep') and sigs.vidiq_state(ep_vq2)[0] is True)

# Test lỗi không phải hết credit vẫn dừng báo lỗi rõ
check('5d lỗi vidIQ khác (không phải hết credit) không bị nuốt im lặng',
      bool(raises_exit(lambda: status.cmd_vidiq(argparse.Namespace(
          episode=str(ep_vq2), score=None, thumb=None, pending=False,
          error='Invalid image format', balance=None, need=10, reason='', vong3='')))))

# Test chấm bù điểm đạt tự gỡ cờ thumb_hold_vidiq
status.cmd_vidiq(argparse.Namespace(episode=str(ep_vq2), score=86, thumb='PA1-probe.jpg', pending=False,
                                    error='', balance=None, need=10, reason='', vong3=''))
st_vq2_after = rz.status(ep_vq2)
check('5e chấm bù vidIQ đạt tự gỡ thumb_hold_vidiq và vidiq_pending',
      st_vq2_after.get('thumb_hold_vidiq') is False and not st_vq2_after.get('thumb_hold_vidiq_reason')
      and st_vq2_after.get('vidiq_pending') is None, str(st_vq2_after))

shutil.rmtree(SCR, ignore_errors=True)
print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT')
sys.exit(1 if BAD else 0)
