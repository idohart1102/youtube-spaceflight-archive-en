"""Ngoại lệ Opus cho cổng asset (qa/asset_override.md) và thumbnail-gpt (qa/gates.jsonl). Không gọi model.

  .venv/bin/python core/tests/test_gate_override.py

Khớp tên + mã băm hiện tại thì qua cổng; đổi ảnh, lệch mã, sai tên, thiếu lý do thì vẫn chặn.
"""
import argparse
import os
import re
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / 'core' / 'scripts'))
os.environ['RZ_CORE_ANY'] = '1'
import rz  # noqa: E402
import sigs  # noqa: E402
import status  # noqa: E402

BAD = []


def check(name, cond, detail=''):
    print(('ĐẠT  ' if cond else 'TRƯỢT ') + name + (f'  [{detail}]' if detail and not cond else ''))
    if not cond:
        BAD.append(name)


with tempfile.TemporaryDirectory() as d:
    ep = Path(d) / 'E999_thu'
    for sub in ('media/img', 'qa', 'goi-dang/thumb'):
        (ep / sub).mkdir(parents=True)
    img = ep / 'media' / 'img' / 'subj_mond.png'
    img.write_bytes(b'mond-1')
    (ep / 'images.yaml').write_text('subj_mond: {file: media/img/subj_mond.png, prompt: x, origin: ai, tool: 9router/m}\n', encoding='utf-8')
    (ep / 'qa' / 'asset_check.md').write_text(f'| subj_mond.png@{rz.file_sha(img, 10)} | LOẠI | x |\n', encoding='utf-8')
    ov = ep / 'qa' / 'asset_override.md'

    def row(name, h, why='soát khung dựng thật, MrBeast duyệt'):
        ov.write_text(f'# Ngoại lệ\n| cảnh | h0 | lý do |\n|---|---|---|\n| {name} | {h} | {why} |\n', encoding='utf-8')

    check('1a chưa có ngoại lệ: chặn', not sigs.state(ep, 'asset')[0] and sigs.asset_missing(ep) == ['subj_mond'])
    h = rz.file_sha(img, 10)
    row('subj_mond.png', h)
    ok, why = sigs.state(ep, 'asset')
    check('1b đúng tên + đúng mã băm: qua cổng', ok and 'ngoại lệ' in why, why)
    row('subj_mond.png', rz.file_sha(img))
    check('1c mã băm 12 ký tự cũng nhận', sigs.asset_missing(ep) == [])
    for label, args in (('sai mã', ('subj_mond.png', '0' * 10)), ('mã quá ngắn', ('subj_mond.png', h[:8])),
                        ('sai tên', ('subj_erde.png', h)), ('thiếu .png', ('subj_mond', h)), ('thiếu lý do', ('subj_mond.png', h, ' '))):
        row(*args)
        check(f'1d {label}: vẫn chặn', sigs.asset_missing(ep) == ['subj_mond'])
    row('subj_mond.png', h)
    scene_cap = re.findall(r'^\|\s*s\w+\s*\|\s*[0-9a-f]{6,}\s*\|', ov.read_text(encoding='utf-8'), re.M)  # render.sheet_gate
    check('1e dòng ảnh không tính vào trần ngoại lệ ảnh ghép', not scene_cap, scene_cap)
    img.write_bytes(b'mond-2')
    check('1f đổi ảnh sau khi ghi ngoại lệ: chặn lại', sigs.asset_missing(ep) == ['subj_mond'] and not sigs.state(ep, 'asset')[0])

    t1 = ep / 'goi-dang' / 'thumb' / 'PA1-a.jpg'
    t2 = ep / 'goi-dang' / 'thumb' / 'PA2-b.jpg'
    t1.write_bytes(b'thumb-1')
    t2.write_bytes(b'thumb-2')
    check('2a chưa chấm, chưa ngoại lệ: chặn', not sigs.state(ep, 'thumbnail-gpt')[0])
    real = rz.episode_dir
    rz.episode_dir = lambda _: ep
    try:
        status.cmd_override(argparse.Namespace(episode='E999', gate='thumbnail-gpt', by='opus',
                                               reason='MrBeast duyệt giữ phong cách Sếp chốt'))
    finally:
        rz.episode_dir = real
    ok, why = sigs.state(ep, 'thumbnail-gpt')
    check('2b status.py override đúng bộ hiện tại: qua cổng', ok and why == 'ngoại lệ Opus' and sigs.thumbs_missing(ep) == [], why)
    rz.gate_log(ep, 'thumbnail-gpt', 'KHÔNG ĐẠT', rz.CFG['models']['gpt_review'], in_sha=sigs.current(ep, 'thumbnail-gpt'))
    check('2c lượt GPT ghi lại sau đó trên cùng bộ: ngoại lệ vẫn hiệu lực', sigs.state(ep, 'thumbnail-gpt')[0])
    t1.rename(t1.with_name('PA1-a-vidiq90-vi-thu.jpg'))
    check('2d đổi tên theo điểm vidIQ (cùng nội dung): vẫn qua', sigs.state(ep, 'thumbnail-gpt')[0])
    t2.write_bytes(b'thumb-2-moi')
    check('2e đổi một file: chặn cả bộ', not sigs.state(ep, 'thumbnail-gpt')[0] and len(sigs.thumbs_missing(ep)) == 2)
    t2.write_bytes(b'thumb-2')
    t2.rename(t2.with_name('PA2-c.jpg'))
    check('2f đổi tên gốc file: chặn', not sigs.state(ep, 'thumbnail-gpt')[0])

print(f'\n{"TRƯỢT " + str(len(BAD)) if BAD else "ĐẠT hết"}')
sys.exit(1 if BAD else 0)
