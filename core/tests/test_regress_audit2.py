"""Test hồi quy bổ sung của audit trước E006 (2026-12-07): sổ lỗi 5, 6, 22, 42/47, 59 lên mức "máy chặn + có test".

  .venv/bin/python core/tests/test_regress_audit2.py
Dựng tập giả trong thư mục tạm (rz.ROOT đổi sang đó), không đọc media thật, không gọi model, tự xóa thư mục tạm khi xong.
"""
import argparse
import json
import shutil
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scripts'))
import contact_sheet as CS  # noqa: E402
import plan_lint as PL  # noqa: E402
import rz  # noqa: E402
import sigs  # noqa: E402
import status  # noqa: E402

R = []


def case(name, ok, detail=''):
    R.append(ok)
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {name}{': ' + detail if detail else ''}")


def has(E, s):
    return any(s in e for e in E)


def epi_of(cards=(), otons=(), chapters=()):
    scenes = [{'id': f's{i:03d}', 'ch': 'ch01', 'start': i * 10.0, 'end': i * 10.0 + 10.0, 'kind': 'clip'} for i in range(60)]
    return {'scenes': scenes, 'cards': list(cards), 'otons': list(otons), 'chapters': list(chapters), 'quotes': [],
            'duration': 620.0, 'endscreen': {'start': 600.0}}


TL = {'sources_start': 600.0, 'segs': {'v1': {'words': [{'w': w, 's': 100.0 + k * 0.3} for k, w in
                                                         enumerate('die Mondfähre wiegt fünfzehn Tonnen beim Abstieg'.split())]}}}


def main():
    scr = Path(tempfile.mkdtemp(prefix='rz-regress2-'))
    try:
        run(scr)
    finally:
        shutil.rmtree(scr, ignore_errors=True)
    print(f'\n{sum(R)} ĐẠT, {len(R) - sum(R)} KHÔNG ĐẠT')
    return 0 if all(R) else 1


def run(scr):
    # chạy thử E990: render_thumb không cắt/zoom, không lấy khung video → file cắt trung gian ngoài nhap.yaml
    sys.path.insert(0, str(HERE.parents[1] / '.agents' / 'skills' / 'dong-goi' / 'scripts'))
    import render_thumb as RT  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415
    im = Image.new('RGB', (400, 200), (0, 0, 0))
    im.paste(Image.new('RGB', (300, 200), (200, 120, 60)), (50, 0))
    im.save(scr / 'bars.png')
    a = RT.load_source({'image': str(scr / 'bars.png'), 'trim_bars': True})
    b = RT.load_source({'image': str(scr / 'bars.png'), 'trim_bars': True, 'crop': [0.5, 0.0, 1.0, 0.5]})
    case('render_thumb: trim_bars bỏ dải đen, crop cắt theo phân số (không cần file trung gian)',
         a.size == (300, 200) and b.size == (150, 100), f'{a.size} {b.size}')

    # chạy thử E990: --restore-chunks rồi --final ghép lại ra file khác vài byte, cổng final mất ĐẠT oan dù không đổi hình nào
    import render as RD  # noqa: PLC0415
    epf = scr / 'E990_final'
    for d in ('qa', 'render', 'build/audio', 'build/chunks'):
        (epf / d).mkdir(parents=True)
    rz.save_yaml(epf / 'status.yaml', {'core_ver': 'v1'})
    (epf / 'render' / 'final.mp4').write_bytes(b'final-1')
    (epf / 'build' / 'audio' / 'master.wav').write_bytes(b'audio-1')
    ch = [{'id': 's001', 'ch': 'ch01', 'from': 0, 'to': 99, 'out': str(epf / 'build/chunks/s001__final_aa.mp4')}]
    man = {'final_sha': rz.file_sha(epf / 'render' / 'final.mp4', 16), 'core_ver': 'v1', 'audio_sha': rz.file_sha(epf / 'build/audio/master.wav', 16),
           'chunks': [{'id': 's001', 'ch': 'ch01', 'from': 0, 'to': 99, 'name': 's001__final_aa.mp4'}]}
    rz.save_json(epf / 'qa' / 'final_chunks.json', man)
    A, F = epf / 'build/audio/master.wav', epf / 'render/final.mp4'
    same = bool(RD.final_unchanged(epf, ch, A, F))
    ch2 = [dict(ch[0], out=str(epf / 'build/chunks/s001__final_bb.mp4'))]
    diff_scene = not RD.final_unchanged(epf, ch2, A, F)
    A.write_bytes(b'audio-2')
    diff_audio = not RD.final_unchanged(epf, ch, A, F)
    case('render --final giữ bản cuối khi cảnh, âm thanh, core như bản đã kê; đổi cảnh hay âm thanh thì ghép lại',
         same and diff_scene and diff_audio, f'{same} {diff_scene} {diff_audio}')
    A.write_bytes(b'audio-1')
    rz.save_yaml(epf / 'status.yaml', {'core_ver': 'v2'})
    diff_core = not RD.final_unchanged(epf, ch, A, F)
    rz.save_yaml(epf / 'status.yaml', {'core_ver': 'v1'})
    rz.save_json(epf / 'qa' / 'final_chunks.json', {k: v for k, v in man.items() if k != 'audio_sha'})
    old_man = not RD.final_unchanged(epf, ch, A, F)
    rz.save_json(epf / 'qa' / 'final_chunks.json', man)
    back = bool(RD.final_unchanged(epf, ch, A, F))
    RD.mark_final_stale(epf, ['s009__final_zz.mp4'])
    other = bool(RD.final_unchanged(epf, ch, A, F))
    RD.mark_final_stale(epf, ['s001__final_aa.mp4'])  # đoạn cùng băm render lại (xóa file hỏng rồi --chapter)
    stale = not RD.final_unchanged(epf, ch, A, F)
    case('render --final: đổi core_ver, manifest cũ thiếu audio_sha, hay đoạn cảnh của bản cuối bị render lại → ghép lại',
         diff_core and old_man and back and other and stale, f'{diff_core} {old_man} {back} {other} {stale}')
    rd = epf / 'qa' / 'review'
    rd.mkdir(parents=True)
    no_parts = not RD.parts_ok(epf, F)
    for k in (1, 2, 3):
        for x in ('mp4', 'mp3'):
            (rd / f'part_{k}.{x}').write_bytes(b'p')
    rz.save_json(rd / 'parts.json', {'final_sha': rz.file_sha(F, 16)})
    ok_parts = RD.parts_ok(epf, F)
    (rd / 'part_2.mp4').unlink()
    case('render --final giữ bản cuối vẫn tạo lại 3 đoạn 480p khi qa/review bị dọn (qc-final chấm lại không vòng cụt)',
         no_parts and ok_parts and not RD.parts_ok(epf, F), f'{no_parts} {ok_parts}')
    import inspect as _insp  # noqa: PLC0415
    src = _insp.getsource(RD.main)
    case('render.main: nhánh giữ bản cuối gọi parts_ok/make_parts trước khi thoát',
         src.index('parts_ok(ep, out)') < src.index('concat(chunks, audio, out, 0'), '')

    # chạy thử E990: số vẽ trên minh họa ("1201") không có trong facts.md mà không máy nào bắt
    epx = {'scenes': [{'id': 's019', 'illus': {'items': [{'tag': 'text', 'text': '1201'}, {'tag': 'text', 'text': '1202'},
                                                          {'tag': 'text', 'text': 'GO'}]}},
                      {'id': 's020', 'sabaan': {'items': [{'tag': 'label', 'label': '15 km'}]}}]}
    E, W = [], []
    PL.drawn_text_facts(epx, '| F03 | Mã 1202 | x |\n| F04 | 15 km | y |', E, W, True)
    case('số trên chữ minh họa không có trong facts.md bị chặn (từ E006), số có trong facts thì qua',
         len(E) == 1 and '1201' in E[0] and not W, '; '.join(E + W))
    E, W = [], []
    PL.drawn_text_facts(epx, '', E, W, False)
    case('tập trước E006: chỉ cảnh báo', not E and len(W) == 3, '; '.join(W))
    # chạy thử E990: hai mảnh ~8 s của cùng một cú máy (danh mục cũ không có group) được coi là cùng cảnh gốc
    import shots as SH  # noqa: PLC0415
    db = {'F05@75.0': {'src': 'F05', 'start': 75.0, 'end': 83.2, 'split': False},
          'F05@83.2': {'src': 'F05', 'start': 83.2, 'end': 89.66, 'split': True},
          'F05@89.7': {'src': 'F05', 'start': 89.66, 'end': 96.12, 'split': True},
          'F05@96.1': {'src': 'F05', 'start': 96.12, 'end': 99.0, 'split': False}}
    import checks as CK  # noqa: PLC0415
    base = (1 << 200) - 12345
    cam = [base ^ (1 << i) for i in range(6)]  # camera đứng yên: khung lệch vài bit
    pan = [base ^ ((1 << 80) - 1) << (i * 20) for i in range(6)]  # cảnh đổi liên tục: lệch hàng chục bit
    case('look_alike: hai mảnh cú máy đứng yên giống nhau; mảnh phim đổi cảnh không giống',
         CK.look_alike(cam[:3], cam[3:]) and not CK.look_alike(pan[:3], pan[3:]) and not CK.look_alike(None, cam),
         f'{[CK._dist(a, b, None) for a, b in zip(pan[:3], pan[3:])]}')
    case('shot_root: mảnh sau của cùng cú máy về mảnh đầu; cảnh thật khác giữ mã riêng',
         SH.shot_root(db, 'F05@89.7') == 'F05@83.2' and SH.shot_root(db, 'F05@83.2') == 'F05@83.2'
         and SH.shot_root(db, 'F05@96.1') == 'F05@96.1' and SH.shot_root(db, 'F05@75.0') == 'F05@75.0',
         str([SH.shot_root(db, k) for k in db]))

    # chạy thử E990: gen_images tạo ảnh 9router xong không khai origin/tool, meta_check cảnh báo "thiếu trường origin"
    import gen_images as GI  # noqa: PLC0415
    epi = scr / 'img-ep'
    epi.mkdir()
    (epi / 'images.yaml').write_text("ai01:\n  kind: illustration\n  prompt: 'x'\nai02: {kind: illustration, prompt: y}\n"
                                     "cut1: {kind: illustration, origin: real_cutout}\n", encoding='utf-8')
    sha0 = rz.images_yaml_sha(epi / 'images.yaml')
    got = GI.mark_origin(epi, ['ai01', 'ai02', 'cut1'])
    y = rz.load_yaml(epi / 'images.yaml')
    case('gen_images tự khai origin ai + tool cho ảnh vừa tạo, không đụng mục đã khai, mã băm cổng giữ',
         got == ['ai01', 'ai02'] and y['ai01'].get('origin') == 'ai' and str(y['ai02'].get('tool', '')).startswith('9router/')
         and y['cut1']['origin'] == 'real_cutout' and rz.images_yaml_sha(epi / 'images.yaml') == sha0, f'{got} {y}')

    # chạy thử E990: gemini_run.stage_media không chép thumbnail cho vai qc-thumbnail (vòng chép nằm nhầm trong nhánh lexicon)
    import gemini_run as GR  # noqa: PLC0415
    ept = scr / 'thumb-ep'
    (ept / 'goi-dang' / 'thumb').mkdir(parents=True)
    for n in ('PA1-a-vidiq87.jpg', 'PA2-b-vidiq85.jpg', 'PA2-b-vidiq85-check.jpg'):
        (ept / 'goi-dang' / 'thumb' / n).write_bytes(b'x')
    runt = scr / 'thumb-run'
    runt.mkdir()
    kind = GR.ROLES['qc-thumbnail'][3]
    names = GR.stage_media(ept, kind, runt, None)
    got = sorted(x.name for x in runt.iterdir())
    case('qc-thumbnail: người chấm nhận đủ 2 phương án (không kèm tờ kiểm)',
         got == ['PA1-a-vidiq87.jpg', 'PA2-b-vidiq85.jpg'] and len(names) == 2, f'{kind} {got}')
    import inspect  # noqa: PLC0415
    import re as _re  # noqa: PLC0415
    branch = set(_re.findall(r"kind == '(\w+)'", inspect.getsource(GR.stage_media)))
    need = {v[3] for v in GR.ROLES.values() if len(v) > 3 and v[3]}
    case('mọi loại media của vai chấm có nhánh chép riêng trong stage_media', need <= branch, f'thiếu {need - branch}')

    # chạy thử E990: mốc từ làm tròn ms (31.833) < mốc cảnh 31.833333 → chữ đầu cảnh sau lọt vào lời cảnh trước trên ảnh ghép
    import timeline as TLM  # noqa: PLC0415
    tl = {'segs': {'a': {'words': [{'w': 'geben.', 's': 29.72}]}, 'b': {'words': [{'w': 'Steve', 's': 31.833}, {'w': 'Bales', 's': 32.373}]}}}
    tl2 = {'segs': {'a': {'words': [{'w': 'vor', 's': 9.5}, {'w': 'Bales', 's': 10.020}]}}}
    g = TLM.grid(10.020)
    case('ảnh ghép: mốc cảnh làm tròn lên khung (10,020 → 10,0333) vẫn không kéo chữ neo về cảnh trước (Fable vòng 3)',
         TLM.words_in(tl2, 0, g) == 'vor' and TLM.words_in(tl2, g, 20) == 'Bales', f'{g} {TLM.words_in(tl2, 0, g)!r}')
    case('ảnh ghép: lời cảnh trước không lấn chữ đầu của cảnh sau (mốc làm tròn ms)',
         TLM.words_in(tl, 26.333, 31.833333) == 'geben.' and TLM.words_in(tl, 31.833333, 40.0) == 'Steve Bales',
         TLM.words_in(tl, 26.333, 31.833333) + ' | ' + TLM.words_in(tl, 31.833333, 40.0))

    # sổ lỗi 5: ảnh ghép lấy khung hai phía mỗi điểm cắt (khung sát đầu và sát cuối mỗi cảnh)
    for d, n in ((4.0, 3), (12.0, 4), (1.2, 3)):
        t = CS.frame_times(d, n)
        case(f'L5 cảnh {d} s, {n} khung: có khung sát đầu và sát cuối cảnh', t[0] <= 0.25 and t[-1] >= d - 0.5 and all(0 <= x < d for x in t), str(t))

    # sổ lỗi 6: thẻ chép lời, đè tiếng gốc, ngân sách, khoảng cách
    E, W = [], []
    PL.card_checks(epi_of(cards=[{'at': 100.0, 'dur': 4.0, 'text': 'Mondfähre fünfzehn Tonnen'}]), TL, 10.0, E, W)
    case('L6 thẻ chép lại lời đang đọc bị bắt', has(W, 'chép lại lời'), '; '.join(E + W))
    E, W = [], []
    PL.card_checks(epi_of(cards=[{'at': 200.0, 'dur': 4.0, 'text': '15 Tonnen'}], otons=[{'start': 201.0, 'dur': 5.0}]), TL, 10.0, E, W)
    case('L6 thẻ đè phụ đề tiếng gốc bị bắt', has(E, 'đè phụ đề tiếng gốc'))
    E, W = [], []
    PL.card_checks(epi_of(cards=[{'at': 200.0, 'dur': 4.0, 'text': 'A'}, {'at': 210.0, 'dur': 4.0, 'text': 'B'}]), TL, 16.0, E, W)
    case('L6 hai thẻ cách 10 s bị bắt (card-rules 3.5)', has(E, 'cách 10 s'))
    E, W = [], []
    PL.card_checks(epi_of(cards=[{'at': 40.0 * k + 20, 'dur': 3.0, 'text': f'T{k}'} for k in range(14)]), TL, 10.0, E, W)
    case('L6 vượt ngân sách thẻ bị bắt', has(E, 'vượt ngân sách'))
    E, W = [], []
    PL.card_checks(epi_of(cards=[{'at': 200.0, 'dur': 2.0, 'text': 'A'}]), TL, 16.0, E, W)
    case('L6 thẻ ở lại 2 s bị bắt (≥ 2,5 s)', has(E, 'tối thiểu 2,5 s'))

    # sổ lỗi 42/47: thẻ đè tên chương; tên chương có Kapitel
    ch = {'id': 'ch01', 'num': 1, 'title': 'Der Abstieg', 'start': 100.0, 'titleDur': 3.2}
    E, W = [], []
    PL.card_checks(epi_of(cards=[{'at': 102.0, 'dur': 4.0, 'text': '15 Tonnen'}], chapters=[ch]), TL, 16.0, E, W)
    case('L47 thẻ hiện lúc tên chương còn trên hình bị bắt', has(E, 'tên chương ch01 còn trên hình'))
    E, W = [], []
    PL.card_checks(epi_of(cards=[{'at': 106.0, 'dur': 4.0, 'text': '15 Tonnen'}], chapters=[ch]), TL, 16.0, E, W)
    case('L47 thẻ cách tên chương ≥ 1,5 s cho qua', not has(E, 'tên chương'), '; '.join(E))
    E, W = [], []
    PL.card_checks(epi_of(chapters=[{**ch, 'title': 'Kapitel 1: Der Abstieg'}]), TL, 16.0, E, W)
    case('L47 tên chương có "Kapitel" bị bắt', has(E, 'Kapitel'))

    # sổ lỗi 22: sửa âm thanh ở một chương không làm chương khác mất ĐẠT (chữ ký chương theo mục âm thanh trong chương)
    rz.ROOT = scr
    rz.EPISODES = scr / 'episodes'
    ep = rz.EPISODES / 'E991_thu'
    (ep / 'build').mkdir(parents=True)
    scenes = [{'id': 's001', 'ch': 'ch01', 'start': 0.0, 'end': 10.0, 'kind': 'black'},
              {'id': 's002', 'ch': 'ch02', 'start': 10.0, 'end': 20.0, 'kind': 'black'}]
    epi = {'scenes': scenes, 'chapters': [], 'cards': [], 'otons': [], 'quotes': [], 'sources': None,
           'endscreen': {'start': 20.0}, 'duration': 20.0, 'skin': 'raumzeugen', 'grain': 0.06}
    rz.save_json(ep / 'build' / 'episode.json', epi)

    def plan(v2_text):
        rz.save_json(ep / 'build' / 'audio_plan.json', {'duration': 20.0, 'music': [], 'sfx': [], 'bed': [], 'oton': [],
                                                        'voice': [{'file': 'voice/v1.mp3', 'start': 1.0, 'dur': 5.0},
                                                                  {'file': f'voice/{v2_text}.mp3', 'start': 12.0, 'dur': 5.0}]})
    plan('v2')
    a1, a2 = sigs.chapter_sig(ep, 'ch01'), sigs.chapter_sig(ep, 'ch02')
    plan('v2b')  # đổi đoạn giọng của ch02
    b1, b2 = sigs.chapter_sig(ep, 'ch01'), sigs.chapter_sig(ep, 'ch02')
    case('L22 đổi giọng ch02: chữ ký ch01 giữ nguyên, ch02 đổi', a1 == b1 and a2 != b2, f'{a1} {b1} {a2} {b2}')

    # sổ lỗi 24/28: dời cả cảnh theo thời gian (sửa giọng ở đầu tập) không đổi chữ ký / băm cảnh
    import render  # noqa: PLC0415
    c1, _ = render.plan_chunks(ep, epi, 'final')
    sh = {**epi, 'scenes': [{**x, 'start': x['start'] + 2.0, 'end': x['end'] + 2.0} for x in scenes], 'duration': 22.0, 'endscreen': {'start': 22.0}}
    c2, _ = render.plan_chunks(ep, sh, 'final')
    case('L24 cảnh dời 2 s: chữ ký và băm cảnh giữ nguyên (mốc tương đối)', [c['sig'] for c in c1] == [c['sig'] for c in c2]
         and [c['hash'] for c in c1] == [c['hash'] for c in c2])
    # sổ lỗi 54: lớp logo vào băm tên file cache, không vào chữ ký cổng chương
    lg = {**epi, 'logo': {'start': 0.0, 'end': 20.0, 'hide': []}}
    c3, _ = render.plan_chunks(ep, lg, 'final')
    case('L54 bật logo: chữ ký (sig) giữ nguyên, băm file cache (hash) đổi', [c['sig'] for c in c1] == [c['sig'] for c in c3]
         and all(a['hash'] != b['hash'] for a, b in zip(c1, c3)))
    # sổ lỗi 27: ghép bản cuối từ cache không lệch tiếng/hình (không edit list, khung đủ)
    ch = ep / 'build' / 'chunks'
    ch.mkdir(parents=True, exist_ok=True)
    parts = []
    for i in range(2):
        f = ch / f'c{i}.mp4'
        rz.ff('-f', 'lavfi', '-i', f'testsrc2=size=320x180:rate={render.FPS}', '-frames:v', 30, '-c:v', 'libx264', '-bf', 2, '-g', 30,
              '-pix_fmt', 'yuv420p', f)
        parts.append({'out': str(f), 'from': i * 30, 'to': i * 30 + 29})
    wav = ep / 'build' / 'a.wav'
    rz.ff('-f', 'lavfi', '-i', 'sine=frequency=440:sample_rate=48000', '-t', 2.0, '-ac', 2, wav)
    out = ep / 'render' / 'f.mp4'
    render.concat(parts, wav, out, 0.0, 2.0)
    nf = render.frames_of(out)
    import subprocess  # noqa: PLC0415
    v0 = float(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=start_time', '-of', 'csv=p=0',
                               str(out)], capture_output=True, text=True).stdout.strip().strip(',') or 0)
    sd = subprocess.run(['ffmpeg', '-v', 'info', '-i', str(out), '-map', '0:a', '-af', 'silencedetect=noise=-50dB:d=0.01', '-f', 'null', '-'],
                        capture_output=True, text=True).stderr
    import re as _re  # noqa: PLC0415
    se = [float(x) for x in _re.findall(r'silence_end: ([0-9.]+)', sd)]
    lead = se[0] if se and _re.search(r'silence_start: 0(\.0+)?\b', sd) else 0.0
    # khoảng lặng đo được = bù adelay + mồi bộ mã AAC 1024 mẫu (21,3 ms ở 48 kHz, không có edit list nên không bị cắt): lệch còn lại
    # 0-25 ms, dưới ngưỡng nhận ra lệch tiếng-hình; bỏ adelay thì lead ≈ 0,021 < v0 và ca này trượt (sổ lỗi 27: lệch 67 ms)
    case('L27 render.concat: hình bắt đầu trễ (B-frame) thì tiếng có khoảng lặng bù tương ứng ở đầu (lệch 0-25 ms), đủ 60 khung, dài 2 s',
         nf == 60 and v0 > 0.01 and 0 <= lead - v0 <= 0.025 and abs(rz.duration(out) - 2.0) < 0.1, f'nf={nf} v0={v0} lead={lead}')

    # chạy thử E990: bảng gộp facts không lấy phiếu Neon của bản facts cũ (Neon và GPT chạy song song)
    import facts_xcheck  # noqa: PLC0415
    (ep / 'facts.md').write_text('| Mã | Dữ kiện | Nguồn |\n|---|---|---|\n| F01 | 20. Juli 1969 | [A]; [B] |\n', encoding='utf-8')
    (ep / 'qa').mkdir(exist_ok=True)
    (ep / 'qa' / 'fact-check_v1.md').write_text('| F01 | NGHI | x | ngày cũ sai |\n', encoding='utf-8')
    med = rz.CFG['models']['gemini_med']
    rz.gate_log(ep, 'facts', 'KHÔNG ĐẠT', med, ep / 'qa' / 'fact-check_v1.md', score=60, in_sha='bancu', rnd=1)
    n0, f0 = facts_xcheck.neon_rows(ep)
    rz.gate_log(ep, 'facts', 'ĐẠT', med, ep / 'qa' / 'fact-check_v1.md', score=90, in_sha=sigs.current(ep, 'facts'), rnd=2)
    n1, f1 = facts_xcheck.neon_rows(ep)
    case('E990 facts_xcheck: phiếu Neon của bản facts cũ không vào bảng gộp; phiếu đúng bản thì vào',
         n0 == {} and 'chưa chấm bản facts này' in (f0 or '') and 'F01' in n1, f'{n0} {f0} {n1} {f1}')

    # chạy thử E990: bản lược script.vi.md tóm bản kịch bản cũ thì signoff cảnh báo (không chặn)
    (ep / 'script.de.md').write_text('[KAPITEL: A]\nSatz eins.\n', encoding='utf-8')
    (ep / 'script.vi.md').write_text('E990\n', encoding='utf-8')
    w0 = rz.vi_stale(ep)
    rz.save_json(ep / 'qa' / 'script_vi.json', {'de_sha': rz.file_sha(ep / 'script.de.md')})
    w1 = rz.vi_stale(ep)
    (ep / 'script.de.md').write_text('[KAPITEL: A]\nSatz eins, neu.\n', encoding='utf-8')
    w2 = rz.vi_stale(ep)
    case('E990 bản lược: không ghi bản đã tóm → cảnh báo; khớp → im; sửa kịch bản sau đó → cảnh báo bản cũ',
         bool(w0) and w1 is None and 'bản kịch bản cũ' in (w2 or ''), f'{w0} | {w1} | {w2}')
    case('E990 bản lược: signoff gọi vi_stale, gemini_run ghi de_sha',
         'rz.vi_stale(ep)' in (HERE.parent / 'scripts' / 'status.py').read_text(encoding='utf-8')
         and "'de_sha'" in (HERE.parent / 'scripts' / 'gemini_run.py').read_text(encoding='utf-8'))

    # chạy thử E990: kill gemini_run/facts_xcheck thì agy/codex con không được mồ côi (đốt hạn mức, ghi phiếu bản cũ)
    import subprocess as sp
    import time as _t
    tag = f'rz-orphan-{os.getpid()}'
    kid = ('import sys, subprocess; sys.path.insert(0, sys.argv[1]); import rz; '
           'subprocess.run([sys.executable, "-c", "import time; time.sleep(37)", sys.argv[2]])')
    pr = sp.Popen([sys.executable, '-c', kid, str(HERE.parent / 'scripts'), tag])
    _t.sleep(1.5)
    pr.terminate()
    pr.wait(timeout=10)
    _t.sleep(0.3)
    left = sp.run(['pgrep', '-f', tag], capture_output=True, text=True).stdout.strip()
    if left:
        sp.run(['pkill', '-f', tag])
    case('E990 SIGTERM tiến trình Python nhập rz → tiến trình con bị kill theo (không mồ côi)', not left, left)

    # MrBeast quyết 2026-12-08 (audit mục 6.1, Sếp chốt 2026-12-07): mã kỹ thuật trong tiêu đề / chữ thumbnail kèm chữ giải thích
    bc = {t: sigs.bare_codes(t) for t in ('1202', '1202?', 'DER 1202', 'MONDLANDUNG: ALARM 1202', 'ALARM 1202 (báo động 1202)', 'AS-506?',
                                          'Challenger STS-51-L', '1.450 KM ZU SEHEN', '400 km', '1969',
                                          'Apollo 11: Der 26-Jährige, der trotz Alarm „Go“ sagte', 'CO2 IM TANK',
                                          'Das wichtigste Teleskop der Welt war blind – wegen 2 Mikrometern')}
    want = {'1202': ['1202'], '1202?': ['1202'], 'DER 1202': ['1202'], 'AS-506?': ['AS-506']}
    case('tiêu đề/chữ thumbnail: mã/số kỹ thuật đứng một mình bị bắt; có từ giải thích, đơn vị, năm, tiêu đề E001-E005 thì qua',
         all(bc[t] == want.get(t, []) for t in bc), str(bc))
    import meta_check as MC  # noqa: PLC0415
    import inspect as _i2  # noqa: PLC0415
    case('meta_check và status.thumb-offer gọi bare_codes, chặn từ CODE_TEXT_FROM (E006)',
         'sigs.bare_codes(title)' in _i2.getsource(MC.main) and 'sigs.bare_codes(t)' in _i2.getsource(status.cmd_thumb_offer)
         and sigs.CODE_TEXT_FROM == 6, '')
    ct = sp.run([sys.executable, str(Path(__file__).resolve().parents[2] / '.agents/skills/dong-goi/scripts/check_title.py'),
                 'Apollo 11: Warum der Alarm 1202 fast alles beendet hätte', '--anchor', 'Apollo 11', '--thumb', '1202?', '--topic', '1202'],
                capture_output=True, text=True)
    case('check_title.py: chữ thumbnail "1202?" bị LỖI, tiêu đề có „Alarm 1202“ thì không', ct.returncode == 1
         and "'1202' đứng một mình trên thumbnail" in ct.stdout and 'trong tiêu đề' not in ct.stdout, ct.stdout)

    # mục 8: số vẽ trên minh họa: lối khai num_ok, dấu nghìn, mốc giờ cắt ngắn
    facts = '| F01 | 20:17:40 UTC, 20. Juli 1969 | x |\n| F02 | Abstand 400 000 km | y |'
    epn = {'scenes': [{'id': 's001', 'illus': {'items': [{'tag': 'text', 'text': '400.000 km'}, {'tag': 'text', 'text': '20:17'},
                                                         {'tag': 'text', 'text': 'Maßstab 1:1', 'num_ok': 'tỉ lệ bản vẽ, không phải dữ kiện'},
                                                         {'tag': 'text', 'text': 'T-10', 'num_ok': 'ngắn'}]}}]}
    E2, W2 = [], []
    PL.drawn_text_facts(epn, facts, E2, W2, True)
    case('minh họa: 400.000 = 400 000, 20:17 khớp 20:17:40, num_ok có lý do thì chỉ cảnh báo; num_ok quá ngắn vẫn chặn',
         len(E2) == 1 and 'T-10' in E2[0] and len(W2) == 1 and '1:1' in W2[0], f'{E2} {W2}')

    # mục 8: mix_audio bị kill thì dừng ffmpeg con và xóa file dở
    import mix_audio as MX  # noqa: PLC0415
    killed = []

    class FakeP:
        def __init__(self, cmd):
            Path(cmd[-1]).write_bytes(b'x')
            self.n = 0

        def poll(self):
            return None

        def wait(self):
            self.n += 1
            if self.n == 1:
                raise SystemExit(143)
            return -9

        def kill(self):
            killed.append(1)
    real_popen = MX.subprocess.Popen
    MX.subprocess.Popen = FakeP
    wav = scr / 'mx_out.wav'
    try:
        MX.ff_guarded(['-f', 'lavfi', '-i', 'anullsrc'], wav, 5)
        got = 'không thoát'
    except SystemExit:
        got = 'thoát'
    finally:
        MX.subprocess.Popen = real_popen
    case('mix_audio: SIGTERM lúc chờ ffmpeg → kill ffmpeg con, xóa file dở, rồi thoát', got == 'thoát' and killed and not wav.exists(),
         f'{got} {killed} {wav.exists()}')
    case('ngưỡng hai mảnh cùng cú máy ở config (v3.same_shot_dhash), plan_lint đọc config',
         rz.CFG['v3'].get('same_shot_dhash') == 32 and "rz.CFG['v3'].get('same_shot_dhash'" in _i2.getsource(PL.main), '')

    # Sếp duyệt 2026-12-08 (B4): đề ước tư liệu thật < 75% phải kèm sàn đề nghị trong phiếu đề, Sếp duyệt cùng đề
    import phieu_de as PD  # noqa: PLC0415
    PH = ("""# Phiếu đề thử
## Xếp hạng
### #1 Apollo 11 – 7/10
- **Độ phủ tư liệu thật (ước tính)**: **85-90%**, 6 phút đầu ~95%.
### #2 Sojus 11 – 6/10
- **Độ phủ tư liệu thật (ước tính)**: **55-60%**, 6 phút đầu ~65%.
{san}
### Dự phòng: Galileo – 5/10
- **Độ phủ tư liệu thật**: 80-85%.
## Đã loại lượt này
- Mars 3 (Sternenakte đã làm): 30%
""")
    e0, _ = PD.check(PH.format(san=''))
    e1, n1 = PD.check(PH.format(san='- **Sàn đề nghị**: cả tập 55%, 6 phút đầu 55%, mỗi đoạn 6 phút sau 50%'))
    e2, _ = PD.check(PH.format(san='- **Sàn đề nghị**: cả tập 45%, 6 phút đầu 55%'))
    e3, _ = PD.check('### #1 X\n- Góc kể: ...\n')
    case('phiếu đề: đề ước < 75% thiếu sàn đề nghị bị chặn; có đủ 3 mức thì qua; mức < 50% hoặc thiếu mức bị chặn; thiếu dòng ước bị chặn',
         bool(len(e0) == 1 and '#2' in e0[0] and not e1 and n1 and len(e2) == 2 and e3), f'{e0} | {e1} | {e2} | {e3}')
    real_p = Path(__file__).resolve().parents[2] / 'research' / 'phieu-de-2026-12-06.md'
    if real_p.exists():
        real = real_p.read_text(encoding='utf-8')
        case('phiếu đề thật 2026-12-06 (E003-E005) qua máy kiểm', not PD.check(real)[0], str(PD.check(real)[0]))
    php = scr / 'phieu.md'
    php.write_text(PH.format(san='- **Sàn đề nghị**: cả tập 55%, 6 phút đầu 55%, mỗi đoạn 6 phút sau 50%'), encoding='utf-8')
    ov = PD.floor_override(php, '2', 'Sếp, 2026-12-08, phieu.md')
    case('mở tập từ đề #2: floor_override ghi đúng sàn Sếp duyệt cùng đề, hợp lệ với rz.floor_problem; đề #1 (≥ 75%) dùng sàn chung',
         bool(ov) and ov['video_min_total'] == 0.55 and ov['video_min_window'] == 0.5 and not rz.floor_problem(ov)
         and PD.floor_override(php, '1', 'x') is None, str(ov))
    php.write_text(PH.format(san=''), encoding='utf-8')
    try:
        PD.floor_override(php, '2', 'Sếp, 2026-12-08')
        blocked = False
    except SystemExit:
        blocked = True
    case('mở tập từ đề ước < 75% mà phiếu thiếu sàn: new_episode không mở', blocked)

    # Sếp duyệt 2026-12-08 (B2): luật Sếp mới mặc định áp từ tập mở sau; upgrade-core --kind sep chỉ khi Sếp ghi rõ tập đó
    epu = scr / 'E996_up'
    (epu / 'qa').mkdir(parents=True)
    rz.save_yaml(epu / 'status.yaml', {'core_ver': 'old'})
    res = {}
    for tag, reason in (('chung', 'MrBeast quyết 2026-12-08: luật thẻ mới của Sếp'),
                        ('ro', 'MrBeast quyết 2026-12-08: Sếp ghi rõ áp cho E996 luật thẻ mới')):
        try:
            status.cmd_upgrade_core(argparse.Namespace(episode=str(epu), kind='sep', reason=reason))
            res[tag] = 'nâng'
        except SystemExit as e:
            res[tag] = 'chặn' if 'tập mở sau' in str(e) else str(e)
    case('upgrade-core --kind sep: không ghi rõ tập thì chặn, Sếp ghi rõ áp cho tập đó thì nâng', res == {'chung': 'chặn', 'ro': 'nâng'}, str(res))

    # Sếp duyệt 2026-12-08 (B7): xóa media sớm hơn 12 giờ khi video trên Drive, md5 khớp, ổ < 30 GB; A9 chặn cứng ổ < 10 GB (hạ từ 20 GB)
    import deliver as DL  # noqa: PLC0415
    epd = scr / 'E995_del'
    (epd / 'render').mkdir(parents=True)
    (epd / 'render' / 'final.mp4').write_bytes(b'video')
    st0 = {'drive_link': 'kho:E995', 'drive_video': 'T.mp4'}
    real_md5 = DL.drive_md5
    try:
        DL.drive_md5 = lambda d: {'T.mp4': DL.local_md5(epd / 'render' / 'final.mp4')}
        ok_low = bool(DL.early_ok(epd, st0, 25.0, 30))
        no_disk = not DL.early_ok(epd, st0, 45.0, 30)
        DL.drive_md5 = lambda d: {'T.mp4': '0' * 32}
        no_md5 = not DL.early_ok(epd, st0, 25.0, 30)
        rec = bool(DL.early_ok(epd, dict(st0, drive_md5_ok='2026-12-08T10:00'), 25.0, 30))
        no_drive = not DL.early_ok(epd, {}, 10.0, 30)
    finally:
        DL.drive_md5 = real_md5
    case('xóa sớm: được khi ổ < 30 GB và md5 khớp (hoặc đã đối chiếu lúc giao); không khi ổ đủ, md5 lệch, chưa lên Drive',
         ok_low and no_disk and no_md5 and rec and no_drive, f'{ok_low} {no_disk} {no_md5} {rec} {no_drive}')
    heavy_cfg = (rz.CFG.get('v4') or {}).get('heavy') or {}
    cfg_ok = heavy_cfg.get('disk_free_min_gb') == 10 and heavy_cfg.get('disk_low_gb') == 30 and heavy_cfg.get('swap_max_gb') == 8.0
    try:
        rz.disk_block(8.0, heavy_cfg, 'render')
        hard = False
    except SystemExit as e:
        hard = '< 10 GB' in str(e)
    try:
        rz.disk_block(8.0, {}, 'render')
        hard_def = False
    except SystemExit as e:
        hard_def = '< 10 GB' in str(e)
    rz.disk_block(10.0, heavy_cfg, 'render')
    rz.disk_block(15.0, {}, 'render')
    ready_ok = not rz.heavy_ready({'ram_free_gb': 8.0, 'swap_used_gb': 5.5, 'disk_free_gb': 15.0}) and \
               '> 8.0' in rz.heavy_ready({'ram_free_gb': 8.0, 'swap_used_gb': 8.5, 'disk_free_gb': 15.0}) and \
               '< 10' in rz.heavy_ready({'ram_free_gb': 8.0, 'swap_used_gb': 0.0, 'disk_free_gb': 8.0})
    case('hàng đợi nặng chặn cứng khi ổ < 10 GB sau khi tự dọn (A9 sau B7, hạ 20→10 GB), swap_max_gb = 8.0, ổ ≥ 10 GB thì chạy, cảnh báo vẫn 30 GB',
         cfg_ok and hard and hard_def and ready_ok, f'{cfg_ok} {hard} {hard_def} {ready_ok}')

    # chạy thử E990: giọng đọc đúng mà máy so giọng chặn (đoạn 10 từ: "Zwanzigster" ↔ "20.", "Eagle" ↔ "Igel" đã thử tên đạt)
    import voice
    nw = {w: voice.num_word(w) for w in ('zwanzigster', 'erste', 'dritten', 'einundzwanzig', 'zehnte', 'beste', 'gute', 'leiste')}
    case('E990 so giọng: số thứ tự/số đếm viết bằng chữ chuẩn hóa thành số, từ thường không bị đổi',
         nw == {'zwanzigster': '20', 'erste': '1', 'dritten': '3', 'einundzwanzig': '21', 'zehnte': '10',
                'beste': None, 'gute': None, 'leiste': None}, str(nw))
    W = [{'w': x, 's': i * 0.5, 'e': i * 0.5 + 0.4} for i, x in
         enumerate('20. Juli 1969. Die Landefähre Igel sinkt dem Mond entgegen.'.split())]
    orig = 'Zwanzigster Juli 1969. Die Landefähre Eagle sinkt dem Mond entgegen.'
    real_ht = voice.heard_phrases
    try:
        voice.heard_phrases = lambda: set()
        r0, s0 = voice.compare('', orig, W)
        voice.heard_phrases = lambda: {('eagle',)}
        r1, s1 = voice.compare('', orig, W)
        # Fable vòng 3: sổ thật có "Samuel und Ruth Neff", "Ariel 1", "Houstoner Zeit", "live" → từ thường không được nới
        HP = real_ht({'Samuel und Ruth Neff': {'say': None}, 'Ariel 1': {'say': None}, 'Houstoner Zeit': {'say': None},
                                  'live': {'say': None}, 'Eagle': {'say': 'Iegel'}}, {})
        voice.heard_phrases = lambda: HP
        W3 = [{'w': x, 's': i * 0.5, 'e': i * 0.5 + 0.4} for i, x in enumerate('Das war kein Fehler und Ariel 1 flog.'.split())]
        r3, s3 = voice.compare('', 'Das war ein Fehler und Ariel 1 flog.', W3)
    finally:
        voice.heard_phrases = real_ht
    case('so giọng: tên đã thử khớp NGUYÊN CỤM, bỏ mục chữ thường và mục hết hiệu lực (say đổi); "ein → kein" không được nới',
         ('eagle',) not in HP and ('live',) not in HP and ('ariel', '1') in HP and r3 < 1.0
         and any(x['script'] == 'ein' for x in s3), f'{HP} {r3} {s3}')
    W4 = [{'w': x, 's': i * 0.5, 'e': i * 0.5 + 0.4} for i, x in enumerate('Die drei Stufe zündet.'.split())]
    r4, s4 = voice.compare('', 'Die dritte Stufe zündet.', W4)
    case('so giọng: số thứ tự đọc thành số đếm ("dritte" ↔ "drei") vẫn khớp nhưng vào danh sách nghi nhẹ',
         r4 == 1.0 and any(x['kind'] == 'số viết bằng chữ khác dạng' and not x['crit'] for x in s4), f'{r4} {s4}')
    case('E990 so giọng: tên chưa thử vẫn là "khác"; tên đã thử đạt mà Whisper chép khác thì tính khớp, vẫn vào danh sách nghi',
         abs(r0 - 0.9) < 1e-9 and r1 == 1.0 and any('Whisper chép khác' in x['kind'] and not x['crit'] for x in s1), f'{r0} {r1} {s1}')
    W2 = [dict(w) for w in W]
    W2[0]['w'] = '21.'
    r2, s2 = voice.compare('', orig, W2)
    case('E990 so giọng: số đọc sai vẫn là nghi nặng', r2 < 1.0 and any(x['crit'] for x in s2), str(s2))

    # chạy thử E990: cột lời của coverage.md cũ sau khi sửa kịch bản → GPT soi theo chữ cũ
    import coverage
    (ep / 'script.de.md').write_text('[KAPITEL: A]\nEin einzelner Mann muss entscheiden.\n', encoding='utf-8')
    sid = coverage.segs(ep)[0][0]
    (ep / 'coverage.md').write_text('# x\n\n| Đoạn | Lời (đầu đoạn) | Tư liệu | Loại | Ghi chú |\n|---|---|---|---|---|\n'
                                   f'| {sid} | Ein einzelner Mann muss entscheiden.… | I07 | đúng | n |\n', encoding='utf-8')
    c0 = coverage.refresh_lines(ep)
    (ep / 'script.de.md').write_text('[KAPITEL: A]\nEin junger Ingenieur muss antworten.\n', encoding='utf-8')
    c1 = coverage.refresh_lines(ep)
    row = coverage.parse_table(ep)[sid]
    case('E990 coverage: cột lời ghi lại theo kịch bản hiện tại, giữ tư liệu/loại/ghi chú; không đổi thì không ghi',
         c0 == [] and c1 == [sid] and row['line'].startswith('Ein junger Ingenieur') and row['refs'] == 'I07'
         and row['kind'] == 'đúng' and row['note'] == 'n', f'{c0} {c1} {row}')

    # chạy thử E990: plan_lint.main chết vì biến `cards` còn sót sau khi tách card_checks; máy bắt tên không định nghĩa
    import undef_names
    bad = ep / 'hong.py'
    bad.write_text('def card_checks(x):\n    cards = sorted(x)\n    return cards\n\n\ndef main():\n    card_checks([])\n'
                   '    print(len(cards))\n', encoding='utf-8')
    hit = undef_names.check([bad])
    clean = undef_names.check()
    case('E990 undef_names: bắt biến sót sau khi tách hàm; core/scripts hiện không còn tên lạ; doctor gọi',
         any('"cards"' in x for x in hit) and clean == []
         and 'undef_names.check()' in (HERE.parent / 'scripts' / 'doctor.py').read_text(encoding='utf-8'), f'{hit} {clean}')

    # chạy thử E990: mảnh chia đều của cảnh gốc dài (split) không phải điểm cắt; điểm cắt thật vẫn chặn
    import shots
    db = {'F03@0.0': {'src': 'F03', 'start': 0.0, 'end': 7.9, 'split': True, 'vat': 'a'},
          'F03@7.9': {'src': 'F03', 'start': 7.9, 'end': 15.8, 'split': True, 'vat': 'b'},
          'F05@0.0': {'src': 'F05', 'start': 0.0, 'end': 5.2, 'split': False, 'vat': 'c'},
          'F05@5.2': {'src': 'F05', 'start': 5.2, 'end': 10.8, 'split': False, 'vat': 'd'},
          'F06@0.0': {'src': 'F06', 'start': 0.0, 'end': 6.0, 'split': True, 'group': 'F06@0.0', 'vat': 'e'},
          'F06@6.0': {'src': 'F06', 'start': 6.0, 'end': 12.0, 'split': True, 'group': 'F06@6.0', 'vat': 'f'},
          'F07@0.0': {'src': 'F07', 'start': 0.0, 'end': 7.9, 'split': True, 'vat': 'g'},
          'F07@7.9': {'src': 'F07', 'start': 7.9, 'end': 15.8, 'split': True}}
    r = [shots.within(db, 'F03', 5.0, 11.0), shots.within(db, 'F05', 3.0, 8.0), shots.within(db, 'F06', 4.0, 8.0),
         shots.within(db, 'F07', 5.0, 9.0), shots.within(db, 'F05', 0.5, 5.0)]
    case('E990 danh mục cảnh: vắt mảnh chia đều của cùng cảnh gốc thì được; điểm cắt thật, khác nhóm, mảnh chưa mô tả thì không',
         r == ['F03@0.0', None, None, None, 'F05@0.0'], str(r))

    # chạy thử E990: khung images.yaml/oton.yaml kết bằng "{}" nên Opus thêm mục theo hướng dẫn là YAML hỏng
    import yaml
    bad_t = []
    for nm in ('footage.yaml', 'images.yaml', 'oton.yaml'):
        t = (HERE.parent / 'templates' / 'episode' / nm).read_text(encoding='utf-8')
        try:
            d = yaml.safe_load(t + '\nx01:\n  kind: illustration\n')
            if not (isinstance(d, dict) and 'x01' in d):
                bad_t.append(nm)
        except yaml.YAMLError:
            bad_t.append(nm)
    case('E990 khung tập: thêm mục vào cuối footage/images/oton.yaml vẫn là YAML hợp lệ', not bad_t, str(bad_t))

    # chạy thử E990: lớp PNG minh họa ghi pixel (560, 800) thay vì phân số khung → lớp ra ngoài khung, ảnh ghép chỉ còn nền xám
    import plan_lint
    E9 = []
    plan_lint.layer_unit_checks({'s003': {'id': 's003', 'illus': {'layers': [{'img': 'cut14', 'x': 560, 'y': 180, 'w': 800},
                                                                            {'img': 'ai01', 'x': 0.5, 'y': 0.5, 'w': 1.1}]}}}, E9)
    case('E990 plan_lint: lớp minh họa ghi pixel là lỗi, lớp ghi phân số khung thì qua',
         len(E9) == 1 and 'cut14' in E9[0] and 'phân số khung' in E9[0], str(E9))

    # chạy thử E990: nhãn SVG đặt lên lớp chủ thể bị che (Illus vẽ SVG dưới chủ thể)
    W9 = []
    sub = {'s003': {'id': 's003', 'illus': {'layers': [{'img': 'zz', 'x': 0.5, 'y': 0.5, 'w': 0.45}],
                                            'items': [{'tag': 'text', 'x': 1045, 'y': 546, 'text': '1202'},
                                                      {'tag': 'text', 'x': 100, 'y': 100, 'text': 'ngoài'}]}}}
    plan_lint.label_under_subject(ep, sub, W9)
    sub['s003']['illus']['layers'][0]['role'] = 'bg'
    W10 = []
    plan_lint.label_under_subject(ep, sub, W10)
    case('E990 plan_lint: nhãn nằm trên lớp chủ thể thì cảnh báo bị che; chủ thể khai role bg thì không',
         len(W9) == 1 and '1202' in W9[0] and W10 == [], f'{W9} {W10}')

    # chạy thử E990: ảnh tĩnh trong ảnh ghép phải phủ kín khung như bản render (cover + anchor), không dải đen
    import contact_sheet as _cs
    from PIL import Image as _Im
    tall = _Im.new('RGB', (400, 1200), (200, 200, 200))
    for yy in range(0, 120):
        for xx in range(400):
            tall.putpixel((xx, yy), (255, 0, 0))
    a0 = _cs.cover(tall, {'x': 0.5, 'y': 0.0})
    a1 = _cs.cover(tall, None)
    case('E990 ảnh ghép: ảnh tĩnh phủ kín khung (không dải đen), anchor y=0 giữ phần trên',
         a0.size == (_cs.TW, _cs.TH) and a0.getpixel((2, 2)) == (255, 0, 0) and a1.getpixel((2, 2)) != (255, 0, 0)
         and min(a1.getpixel((1, _cs.TH // 2))) > 100, f'{a0.getpixel((2, 2))} {a1.getpixel((2, 2))}')

    # sổ lỗi 59: ngoại lệ do MrBeast quyết ghi đúng người quyết và chép nguyên kết luận cổng
    (ep / 'qa').mkdir(exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', {'step': '4e'})
    old_current = sigs.current
    sigs.current = lambda e, g: 'abc123'
    old_valid = rz._record_valid
    rz._record_valid = lambda e, g: False
    try:
        with open(ep / 'qa' / 'gates.jsonl', 'w', encoding='utf-8') as f:
            f.write(json.dumps({'gate': 'final', 'verdict': 'KHÔNG ĐẠT', 'score': 78, 'round': 3, 'note': 'ch04 nhịp chậm',
                                'in_sha': 'abc123', 'by': 'gemini', 'ts': rz.now()}) + '\n')
        ns = argparse.Namespace(by='mrbeast', gate='final', reason='Sếp quyết 2026-12-07: cho qua')
        try:
            status.override_sep(ns, ep, True)
            case('L59 --by mrbeast mà lý do ghi "Sếp quyết" bị từ chối', False)
        except SystemExit as e:
            case('L59 --by mrbeast mà lý do ghi "Sếp quyết" bị từ chối', 'MrBeast quyết' in str(e), str(e))
        ns.reason = 'MrBeast quyết 2026-12-07: cho qua bản cuối'
        status.override_sep(ns, ep, True)
        g = [json.loads(x) for x in (ep / 'qa' / 'gates.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()][-1]
        case('L59 sổ ghi đúng người quyết (MrBeast) và chép nguyên "KHÔNG ĐẠT" của cổng',
             g['gate'] == 'override:final' and g.get('by') == rz.BY_MRBEAST and 'KHÔNG ĐẠT, 78 điểm' in (g.get('note') or ''), str(g))
    finally:
        sigs.current = old_current
        rz._record_valid = old_valid


if __name__ == '__main__':
    sys.exit(main())
