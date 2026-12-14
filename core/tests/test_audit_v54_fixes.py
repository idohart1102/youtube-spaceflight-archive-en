"""Test hồi quy cho 7 gói vá T1–T7 (audit-r2 v5.4): X1, X3, X4, X6, X8, X9, X11, X13."""
from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'core' / 'scripts'))

import ban_dich  # noqa: E402
import frame_check  # noqa: E402
import gen_images  # noqa: E402
import ledger_main  # noqa: E402
import pack  # noqa: E402
import plan_lint  # noqa: E402
import runner  # noqa: E402
import rz  # noqa: E402
import status  # noqa: E402


def test_x1_merge_lexicon():
    dst = (
        'entries:\n'
        '  "NASA": "Nasa"\n'
        '\n'
        '# Quy tắc ngữ cảnh bằng regex\n'
        'regex_entries:\n'
        "  '(?<=\\d\\s)Mio\\.(?![\\w-])': Millionen\n"
    )
    src = (
        'entries:\n'
        '  "NASA": "Nasa"\n'
        '  "BepiColombo": "Bepi-Kolombo"\n'
        '\n'
        'regex_entries:\n'
        "  '(?<=\\d\\s)Mio\\.(?![\\w-])': Millionen\n"
        "  '(?<=\\d\\s)Mrd\\.(?![\\w-])': Milliarden\n"
    )
    out1, c1 = ledger_main.merge_lexicon(src, dst, 'entries')
    assert not c1, f'không nên xung đột: {c1}'
    parsed1 = yaml.safe_load(out1)
    assert parsed1['entries']['BepiColombo'] == 'Bepi-Kolombo'
    assert 'BepiColombo' not in (parsed1.get('regex_entries') or {}), 'BepiColombo bị rơi vào regex_entries!'
    assert out1.index('BepiColombo') < out1.index('# Quy tắc ngữ cảnh'), 'phải chèn trước chú thích của khối regex_entries'

    out2, c2 = ledger_main.merge_lexicon(src, out1, 'regex_entries')
    assert not c2
    parsed2 = yaml.safe_load(out2)
    assert parsed2['entries']['BepiColombo'] == 'Bepi-Kolombo'
    assert parsed2['regex_entries'][r'(?<=\d\s)Mrd\.(?![\w-])'] == 'Milliarden'


def test_x3_frame_check_needs_check():
    assert frame_check.needs_check({'kind': 'clip'}) == ''
    assert frame_check.needs_check({'kind': 'clip', 'hero': {'head': '1,2 s'}}) != ''
    assert frame_check.needs_check({'kind': 'clip', 'callouts': [{'text': 'A'}]}) != ''
    assert frame_check.needs_check({'kind': 'clip', 'infocard': {'text': 'X'}}) != ''
    assert frame_check.needs_check({'kind': 'still', 'motion': 'none'}) == ''
    assert frame_check.needs_check({'kind': 'still', 'motion': 'none', 'hero': {'head': 'H'}}) != ''
    assert frame_check.needs_check({'kind': 'still', 'motion': 'none', 'callouts': [{'text': 'C'}]}) != ''
    assert frame_check.needs_check({'kind': 'doc', 'infocard': {'text': 'D'}}) != ''
    assert frame_check.needs_check({'kind': 'black'}) == ''


def test_x4_x8_runner_and_thumb():
    # X4: thumb_layers gọi runner_problem(..., step='thumbnail') chấp nhận Neon Low, chặn grader Neon Medium
    assert gen_images.runner_problem('gemini-4-neon-low', step='thumbnail') == ''
    assert gen_images.runner_problem('gemini-4-neon-medium', step='thumbnail') != ''
    assert runner.check() == [], f'runner.check lỗi: {runner.check()}'

    # X8: runner.cmd bước dung --skip 1 (Sonnet) KHÔNG bị chặn lô 3-4 chương, vẫn có --max-turns 35 và tắt MCP
    c_dung = runner.cmd('dung', 1, 'render --chapter ch01,ch02,ch03')
    assert '--max-turns' in c_dung and c_dung[c_dung.index('--max-turns') + 1] == '35'
    assert '--strict-mcp-config' in c_dung

    # X8: runner.cmd bước thumbnail --skip 1 (Sonnet) giữ MCP (không tiêm --strict-mcp-config rỗng)
    c_thumb = runner.cmd('thumbnail', 1, 'chấm vidIQ thumbnail')
    assert '--strict-mcp-config' not in c_thumb, f'thumbnail Sonnet bị cắt MCP: {c_thumb}'
    assert '--max-turns' in c_thumb and c_thumb[c_thumb.index('--max-turns') + 1] == '35'

    # X8: phiên Opus (runner.claude_cmd) vẫn khóa cứng V1: chặn > 2 chương và tắt MCP
    c_opus = runner.claude_cmd('làm ch01,ch02', chapters='ch01,ch02')
    assert '--strict-mcp-config' in c_opus
    try:
        runner.claude_cmd('làm ch01,ch02,ch03', chapters='ch01,ch02,ch03')
        raise AssertionError('Opus phải bị chặn khi gom 3 chương')
    except SystemExit:
        pass


def test_x6_fallback_double_lock():
    with tempfile.TemporaryDirectory(prefix='rz-x6-') as td:
        ep = Path(td) / 'E912_x6'
        ep.mkdir()
        imgs = {
            'ai_fb': {'origin': 'ai', 'tool': '9router/test', 'fallback': 'nasa_real_or_minimal', 'rejected': 'quá trần'},
            'ai_ok': {'origin': 'ai', 'tool': '9router/test'},
        }
        (ep / 'images.yaml').write_text(yaml.safe_dump(imgs, allow_unicode=True), encoding='utf-8')
        # 1. Chưa qua 4b (edl rỗng): KHÔNG được bỏ qua ai_fb
        (ep / 'edl.json').write_text(json.dumps({'scenes': []}), encoding='utf-8')
        orig0, _ = rz.image_origins(ep)
        assert 'ai_fb' in orig0, 'trước 4b không được bỏ qua fallback'

        # 2. Đã qua 4b nhưng edl.json VẪN tham chiếu ai_fb: KHÔNG bỏ qua & plan_lint phải báo lỗi
        edl_used = {'scenes': [{'id': 's001', 'kind': 'ai', 'src': 'ai_fb'}]}
        (ep / 'edl.json').write_text(json.dumps(edl_used), encoding='utf-8')
        orig1, _ = rz.image_origins(ep)
        assert 'ai_fb' in orig1, 'còn tham chiếu trong edl.json thì không được bỏ qua'
        errs = []
        plan_lint.fallback_rejected_image_checks(edl_used, imgs, errs)
        assert errs and 'ai_fb' in errs[0], f'plan_lint phải chặn cảnh dùng ảnh fallback/rejected: {errs}'

        # 3. Đã thay sang ảnh thật trong edl.json: rz.image_origins bỏ qua ai_fb & plan_lint sạch lỗi
        edl_clean = {'scenes': [{'id': 's001', 'kind': 'clip', 'src': 'F01'}]}
        (ep / 'edl.json').write_text(json.dumps(edl_clean), encoding='utf-8')
        orig2, _ = rz.image_origins(ep)
        assert 'ai_fb' not in orig2 and 'ai_ok' in orig2
        errs2 = []
        plan_lint.fallback_rejected_image_checks(edl_clean, imgs, errs2)
        assert not errs2, f'không còn tham chiếu thì phải sạch: {errs2}'


def test_x9_pack_oton_and_rules():
    with tempfile.TemporaryDirectory(prefix='rz-x9-') as td:
        ep = Path(td) / 'E913_x9'
        (ep / 'build').mkdir(parents=True)
        edl = {
            'scenes': [
                {'id': 's010', 'at': 'ch02_1:Start', 'kind': 'clip', 'src': 'F01'},
                {'id': 's011', 'at': 'o01', 'kind': 'clip', 'src': 'F02'},
                {'id': 's020', 'at': 'ch03_1:Ende', 'kind': 'clip', 'src': 'F03'},
            ]
        }
        epi = {
            'scenes': [
                {'id': 's010', 'ch': 'ch02', 'start': 10.0, 'end': 15.0, 'kind': 'clip'},
                {'id': 's011', 'ch': 'ch02', 'start': 15.0, 'end': 22.0, 'kind': 'clip'},
                {'id': 's020', 'ch': 'ch03', 'start': 22.0, 'end': 30.0, 'kind': 'clip'},
            ]
        }
        (ep / 'edl.json').write_text(json.dumps(edl), encoding='utf-8')
        (ep / 'build' / 'episode.json').write_text(json.dumps(epi), encoding='utf-8')
        out = pack.edl_chapter(ep, 'ch02')
        assert 's010' in out and 's011' in out and 's020' not in out, f'pack.edl_chapter rơi o01: {out}'
        assert pack.count_scenes_for_chapters(ep, ['ch02']) == 2

    rules = pack.title_thumb_rules_core()
    assert '### 2.1 ' in rules and '### 3.8 ' in rules, 'thiếu mục 2.1 hoặc 3.8 E008'
    assert len(rules) < 16000, f'trích luật quá dài: {len(rules)}'


def test_x11_ban_dich_v59():
    plan = {
        'cards': [],
        'scenes': [
            {
                'id': 's002',
                'hero': {'kicker': '20. Oktober 2018', 'head': '7 Jahre Flugzeit', 'sub': 'Kourou'},
                'callouts': [{'text': 'SONNENSEGEL', 'sub': '30 Meter'}],
                'illus': {'callouts': [{'text': 'TRIEBWERK'}]},
            }
        ],
    }
    secs = dict(ban_dich._screen_texts(plan))
    assert any('7 Jahre Flugzeit' in x for x in secs.get('Thẻ hook / Cấp 1 (HeroCard)', []))
    co = secs.get('Chú thích kỹ thuật (Callouts v5.9)', [])
    assert any('SONNENSEGEL' in x for x in co) and any('TRIEBWERK' in x for x in co)


def test_x13_small_bugs():
    # X13.1: check_title.py bắt " - " kể cả khi tiêu đề không có từ ghép \S-\S
    ct = REPO / '.agents' / 'skills' / 'dong-goi' / 'scripts' / 'check_title.py'
    r_bad = subprocess.run([sys.executable, str(ct), 'Apollo 13 - Warum 56 Stunden alles änderten', '--anchor', 'Apollo 13'],
                           capture_output=True, text=True)
    assert r_bad.returncode != 0 and "Dùng ' - '" in (r_bad.stdout + r_bad.stderr), r_bad.stdout + r_bad.stderr
    r_ok = subprocess.run([sys.executable, str(ct), 'Apollo 13 – Warum Hin- und Rückflug fast scheiterten', '--anchor', 'Apollo 13'],
                          capture_output=True, text=True)
    assert "Dùng ' - '" not in (r_ok.stdout + r_ok.stderr), r_ok.stdout + r_ok.stderr

    # X13.2: status.claude_tokens khử trùng message.id theo rank cao nhất (không lấy dòng đầu output_tokens=1)
    with tempfile.TemporaryDirectory(prefix='rz-x13-tok-') as td:
        fake_home = Path(td)
        proj = fake_home / '.claude' / 'projects' / status.re.sub(r'[^A-Za-z0-9]', '-', str(rz.ROOT))
        proj.mkdir(parents=True)
        now = dt.datetime(2026, 12, 13, 10, 0, 0, tzinfo=dt.timezone.utc)
        rows = [
            {'timestamp': '2026-12-13T10:01:00Z', 'message': {'id': 'msg_1', 'usage': {'input_tokens': 10, 'cache_read_input_tokens': 100, 'output_tokens': 1}}},
            {'timestamp': '2026-12-13T10:01:05Z', 'message': {'id': 'msg_1', 'usage': {'input_tokens': 10, 'cache_read_input_tokens': 100, 'output_tokens': 320}}},
            {'timestamp': '2026-12-13T10:02:00Z', 'message': {'id': 'msg_2', 'usage': {'input_tokens': 5, 'cache_creation_input_tokens': 50, 'output_tokens': 80}}},
        ]
        (proj / 'sess.jsonl').write_text('\n'.join(json.dumps(x) for x in rows) + '\n', encoding='utf-8')
        old_home = os.environ.get('HOME')
        try:
            os.environ['HOME'] = str(fake_home)
            tot = status.claude_tokens(now, now + dt.timedelta(minutes=5))
        finally:
            if old_home is None:
                os.environ.pop('HOME', None)
            else:
                os.environ['HOME'] = old_home
        assert tot['luot'] == 2 and tot['dau_ra'] == 400, f'dedup dau_ra sai: {tot}'

    # X13.3: plan_lint auto_fix_edl chuyển circle dashed color: red → brackets tone: danger (bỏ color/until)
    with tempfile.TemporaryDirectory(prefix='rz-x13-pl-') as td:
        ep = Path(td) / 'E914_x13'
        ep.mkdir()
        (ep / 'status.yaml').write_text('code: E914\ncards59: true\n', encoding='utf-8')
        plan0 = {
            'scenes': [{
                'id': 's005', 'at': 10.0, 'kind': 'illus', 'illus_reason': 'test',
                'illus': {
                    'method': 'a',
                    'items': [{'tag': 'circle', 'dashed': True, 'x': 500, 'y': 400, 'r': 80, 'at': 11.0, 'until': 14.0, 'color': 'red'}],
                },
            }]
        }
        epi = {'cards59': True, 'scenes': [{'id': 's005', 'ch': 'ch01', 'start': 10.0, 'end': 16.0, 'kind': 'illus'}]}
        tl = {'sources_start': 20.0, 'chapters': []}
        fixed, applied, _ = plan_lint.auto_fix_edl(ep, plan0, epi, tl, {}, {})
        brs = fixed['scenes'][0]['illus'].get('brackets') or []
        assert len(brs) == 1 and brs[0].get('tone') == 'danger' and brs[0].get('at') == 11.0
        assert 'color' not in brs[0] and 'until' not in brs[0], f'không được chép color/until: {brs[0]}'


if __name__ == '__main__':
    for name, fn in list(globals().items()):
        if name.startswith('test_') and callable(fn):
            fn()
            print(f'PASS {name}')
    print('ALL audit_v54_fixes tests PASS')
