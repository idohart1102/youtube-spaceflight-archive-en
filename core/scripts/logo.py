"""Logo góc màn hình (bug) của kênh: tính lúc hiện/ẩn và ghi vào build/episode.json (ô "logo").

Sếp chốt 2026-12-06: mọi tập từ E002 có logo R 3 màu (R trắng, quỹ đạo xanh băng, vệ tinh đỏ) góc phải trên, đậm 80% (Sếp đổi từ 85%, 2026-12-06).
Ảnh, cỡ, lề, độ đậm: bộ áo (core/remotion/src/skins.ts, ô logo). Bộ vẽ: core/remotion/src/components/LogoBug.tsx.
Phương án gốc: research/brand/logo-r/on-video.md.

- BẬT mặc định cho mọi tập. Tắt:
  * cả hệ: config.yaml  brand.logo: false
  * một tập: status.yaml  logo: false  (hoặc edl.json  "logo": false)
  * E001 tắt qua cờ legacy (LOGO_FIRST = 2), giống nhãn KI/Symbolbild.
- Sếp sửa 2026-12-06: logo hiện LIÊN TỤC từ khung đầu tới khung cuối (hook, tên chương, lời trích, sa bàn, màn nguồn,
  end screen). Không ẩn ở đâu, không mờ vào/ra. Phần tử nào đụng góc phải trên thì dời phần tử đó, không dời logo.
  (Luật cũ, E002 bản trong kho: hiện từ chương 1, ẩn ở tên chương, màn nguồn, end screen.)
- timeline.py gọi plan() khi dựng episode.json. Tập đã có episode.json (không chạy lại timeline):
    .venv/bin/python core/scripts/logo.py E002 --write     # ghi ô logo, rồi chạy lại plan_lint.py
- Thêm logo vào tập ĐÃ chấm bản cuối (vd E002): render lại cảnh (cache theo cảnh; cổng chương không đổi vì chữ ký chương
  không tính lớp logo, render.code_sha neutral), ghép --final, rồi máy so bản cũ và bản mới:
    .venv/bin/python core/scripts/logo.py carry E002 --old render/final_nologo.mp4
  Tiếng giống hệt từng mẫu, độ dài khớp, hình ngoài ô logo khớp (sai khác nhỏ do mã hóa lại) thì ghi qa/logo_carry.json:
  các cổng chấm nội dung bản cuối (final, vs-reference) giữ kết quả của bản cũ (sigs.current). render-check vẫn kiểm file mới.
  Sổ lỗi 54.
- Kiểm lớp logo bằng mắt GPT 6.2 sol (sau khi có render/final.mp4):
    .venv/bin/python core/scripts/logo.py sheet E002          # qa/logo/: trang khung tiêu biểu + trang góc phải trên của mọi cảnh
    .venv/bin/python core/scripts/logo.py review E002         # GPT 6.2 sol soi từng trang → qa/logo_check.md
  Trang 0: khung đầy đủ ở giây đầu, cảnh sáng nhất, tối nhất (vùng góc phải trên), tên chương, lời trích, màn nguồn, end screen.
  Trang 1..n: góc phải trên (640x360) giữa mỗi cảnh. Logo đè chữ của tư liệu: báo MrBeast (đổi cảnh), không ẩn logo.
"""
import argparse
import json
import re
from pathlib import Path

import rz

def logo_first() -> int:
    return int((rz.CFG.get('brand') or {}).get('logo_from', 2))


LOGO_FIRST = logo_first()  # DE: E001 giữ bản không logo (2); kênh mới đặt brand.logo_from: 1


def legacy(ep: Path) -> bool:
    m = re.match(r'E(\d{3})', Path(ep).name)
    return bool(m) and int(m.group(1)) < logo_first()


def on(ep: Path) -> bool:
    if legacy(ep) or (rz.CFG.get('brand') or {}).get('logo') is False:
        return False
    if rz.status(ep).get('logo') is False:
        return False
    return rz.load_json(ep / 'edl.json', {}).get('logo', True) is not False


def _merge(rs):
    out = []
    for a, b in sorted(rs):
        if out and a <= out[-1][1] + 0.05:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [[round(a, 3), round(b, 3)] for a, b in out]


BRIGHT = 130  # độ sáng trung bình (0-255) vùng quanh logo; từ mức này logo thêm quầng tối (GPT soi E002: s027/s028/s033 ở 146-155 thiếu tương phản)
REGION = (1680, 20, 1900, 200)  # x0, y0, x1, y1 ở 1080p, vùng quanh logo


def _region_lum(ep: Path, s: dict) -> float:
    """Độ sáng lớn nhất của vùng quanh logo trong cảnh (đo trên tư liệu đã chuẩn bị ở build/public, trước khi dựng)."""
    import subprocess  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    from PIL import Image  # noqa: PLC0415
    pub = ep / 'build' / 'public'
    src = s.get('src')
    x0, y0, x1, y1 = REGION
    if not src or not (pub / src).exists() or s['kind'] == 'sabaan':
        return 0.0
    if s['kind'] == 'clip':
        d = s['end'] - s['start']
        vals = []
        for t in (0.2, d / 2, max(0.2, d - 0.3)):
            r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{t:.2f}', '-i', str(pub / src), '-frames:v', '1',
                                '-vf', 'scale=1920:1080', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True)
            if len(r.stdout) == 1920 * 1080 * 3:
                vals.append(float(np.frombuffer(r.stdout, np.uint8).reshape(1080, 1920, 3)[y0:y1, x0:x1].mean()))
        return max(vals or [0.0])
    im = Image.open(pub / src).convert('RGB')  # ảnh tĩnh: phủ kín khung theo anchor (gần đúng, chưa tính máy quay chậm)
    k = max(1920 / im.width, 1080 / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)))
    ax, ay = (s.get('anchor') or {}).get('x', 0.5), (s.get('anchor') or {}).get('y', 0.5)
    ox, oy = round((im.width - 1920) * ax), round((im.height - 1080) * ay)
    return float(np.asarray(im.crop((ox + x0, oy + y0, ox + x1, oy + y1))).mean())


def plan(ep: Path, epi: dict):
    """Ô "logo" của episode.json: {start, end, hide, boost} (giây tuyệt đối) hoặc None nếu tắt.
    Sếp sửa 2026-12-06: logo phủ cả video, hide luôn rỗng. boost: cảnh có vùng quanh logo sáng (từ BRIGHT): quầng tối."""
    if not on(ep):
        return None
    dur = epi['duration']
    boost = [[s['start'], s['end']] for s in epi['scenes'] if _region_lum(ep, s) >= BRIGHT]
    return {'start': 0.0, 'end': round(dur, 3), 'hide': [], 'boost': [[round(a, 3), round(b, 3)] for a, b in boost]}


def plan_v1(ep: Path, epi: dict):
    """Luật cũ (E002 bản trong kho, 2026-12-06 sáng): hiện từ chương 1, ẩn ở tên chương, lời trích, sa bàn, màn nguồn,
    end screen. Giữ để đối chiếu, không dùng."""
    if not on(ep):
        return None
    chs = sorted(epi.get('chapters', []), key=lambda c: c['start'])
    end = (epi.get('endscreen') or {}).get('start', epi['duration'])
    start = chs[0]['start'] if chs else 0.0
    hide = [[c['start'], c['start'] + c.get('titleDur', 3.2)] for c in chs]
    hide += [[q['start'], q['start'] + q['dur']] for q in epi.get('quotes') or []]
    if epi.get('sources'):
        hide.append([epi['sources']['start'], epi['sources']['start'] + epi['sources']['dur']])
    manual = set(rz.load_json(ep / 'edl.json', {}).get('logo_hide') or [])
    hide += [[s['start'], s['end']] for s in epi['scenes'] if s['kind'] == 'sabaan' or s['id'] in manual]
    boost = [[s['start'], s['end']] for s in epi['scenes'] if start <= s['start'] < end and _region_lum(ep, s) >= BRIGHT]
    return {'start': round(start, 3), 'end': round(end, 3), 'hide': _merge([r for r in hide if r[0] < end]),
            'boost': [[round(a, 3), round(b, 3)] for a, b in boost]}


# ---------- chuyển kết quả cổng bản cuối khi chỉ thêm lớp logo ----------
CARRY_GATES = ('final', 'vs-reference')
BOX_PAD = 24  # px quanh ô logo (bóng mềm, mờ vào/ra)


def carried(ep: Path, fsha: str) -> str:
    """Mã băm file bản cuối mà cổng nội dung xét: bản cũ nếu bản hiện tại chỉ khác lớp logo (qa/logo_carry.json)."""
    seen = set()
    m = rz.load_json(ep / 'qa' / 'logo_carry.json', {})
    while fsha in m and fsha not in seen:
        seen.add(fsha)
        fsha = m[fsha]['from']
    return fsha


def _audio_md5(p):
    import subprocess  # noqa: PLC0415
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', str(p), '-map', '0:a', '-f', 'md5', '-'], capture_output=True, text=True)
    return r.stdout.strip()


def _frame(p, t):
    import subprocess  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    r = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{t:.3f}', '-i', str(p), '-frames:v', '1', '-f', 'rawvideo',
                        '-pix_fmt', 'rgb24', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(1080, 1920, 3).astype(np.int16)


def carry(ep: Path, old: Path, n: int = 60):
    import numpy as np  # noqa: PLC0415
    new = ep / 'render' / 'final.mp4'
    epi = rz.load_json(ep / 'build' / 'episode.json')
    d_old, d_new = rz.duration(old), rz.duration(new)
    bad = []
    if abs(d_old - d_new) > 0.05:
        bad.append(f'độ dài {d_new:.3f} s khác bản cũ {d_old:.3f} s')
    a_old, a_new = _audio_md5(old), _audio_md5(new)
    if a_old != a_new:
        bad.append('tiếng khác bản cũ (giải mã ra mẫu không trùng)')
    # ô logo theo bộ áo (đọc từ skins.ts không tiện: dùng thông số mặc định của on-video.md, cộng lề BOX_PAD)
    x0, y1 = 1920 - 52 - 88 - BOX_PAD, 44 + 88 + BOX_PAD
    worst, worst_t, inside = 0.0, 0.0, []
    for k in range(n):
        t = 0.5 + (min(d_old, d_new) - 1.0) * k / (n - 1)
        fa, fb = _frame(old, t), _frame(new, t)
        diff = np.abs(fa - fb).mean(axis=2)
        mask = np.ones_like(diff, bool)
        mask[:y1, x0:] = False
        out_d = float(diff[mask].mean())
        inside.append(float(diff[~mask].mean()))
        if out_d > worst:
            worst, worst_t = out_d, t
    if worst > 2.0:
        bad.append(f'hình ngoài ô logo khác bản cũ (sai khác trung bình {worst:.2f}/255 ở {worst_t:.1f} s)')
    rec = {'from': rz.file_sha(old), 'from_file': old.name, 'ts': rz.now(), 'duration': [round(d_old, 3), round(d_new, 3)],
           'audio_md5_equal': a_old == a_new, 'frames': n, 'max_mean_diff_outside_logo': round(worst, 3),
           'mean_diff_inside_logo': round(sum(inside) / len(inside), 2), 'logo': epi.get('logo'), 'bad': bad}
    print(json.dumps(rec, ensure_ascii=False, indent=1))
    if bad:
        raise SystemExit('KHÔNG chuyển kết quả cổng: ' + '; '.join(bad))
    p = ep / 'qa' / 'logo_carry.json'
    m = rz.load_json(p, {})
    m[rz.file_sha(new)] = rec
    rz.save_json(p, m)
    rz.log(ep, f"logo: bản cuối {rz.file_sha(new)} chỉ khác bản {rec['from']} ở lớp logo (tiếng trùng, hình ngoài ô logo lệch tối đa "
               f"{worst:.2f}/255): cổng {', '.join(CARRY_GATES)} giữ kết quả bản cũ (sổ lỗi 54)")
    print(f'đã ghi {p}')


# ---------- ảnh ghép kiểm logo ----------
CROP = (1280, 0, 1920, 360)  # góc phải trên ở 1080p


def _grab(video, t):
    from PIL import Image  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    return Image.fromarray(_frame(video, t).astype(np.uint8))


def sheet(ep: Path):
    from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415
    import numpy as np  # noqa: PLC0415
    video = ep / 'render' / 'final.mp4'
    epi = rz.load_json(ep / 'build' / 'episode.json')
    lg = epi.get('logo')
    if not lg:
        raise SystemExit('tập này không có logo (E001 hoặc cờ tắt)')
    out = ep / 'qa' / 'logo'
    out.mkdir(parents=True, exist_ok=True)
    for p in out.glob('*.jpg'):
        p.unlink()
    font = ImageFont.truetype(str(rz.CORE / 'remotion/public/fonts/IBMPlexMono-Bold.ttf'), 22)

    def vis(t):
        return lg['start'] <= t <= lg['end'] and not any(a <= t <= b for a, b in lg['hide'])

    # góc phải trên giữa mỗi cảnh có logo
    crops = []
    for s in epi['scenes']:
        t = round((s['start'] + s['end']) / 2, 2)
        if not vis(t):
            continue
        im = _grab(video, t)
        c = im.crop(CROP)
        lum = float(np.asarray(c.convert('L'), float)[: 200, 400:].mean())
        crops.append((s['id'], t, c, lum, im))
    # trang 0: khung đầy đủ tiêu biểu
    pick = [('giây đầu (phải hiện)', 0.1, None)]
    by = sorted(crops, key=lambda x: x[3])
    pick += [(f'{x[0]} sáng nhất ({x[3]:.0f})', x[1], x[4]) for x in by[-3:][::-1]]
    pick += [(f'{x[0]} tối nhất ({x[3]:.0f})', x[1], x[4]) for x in by[:2]]
    ch = [c for c in epi['chapters']][:2]
    pick += [(f'tên chương {c["num"]} (phải hiện)', round(c['start'] + 1.6, 2), None) for c in ch]
    for q in (epi.get('quotes') or [])[:1]:
        pick.append(('lời trích (phải hiện)', round(q['start'] + q['dur'] / 2, 2), None))
    if epi.get('sources'):
        pick.append(('màn nguồn (phải hiện)', round(epi['sources']['start'] + epi['sources']['dur'] / 2, 2), None))
    pick.append(('end screen (phải hiện)', round(epi['endscreen']['start'] + 5, 2), None))
    W, H = 960, 540
    page = Image.new('RGB', (W * 2, (H + 36) * ((len(pick) + 1) // 2)), (20, 20, 20))
    d = ImageDraw.Draw(page)
    for k, (name, t, im) in enumerate(pick):
        im = im or _grab(video, t)
        x, y = (k % 2) * W, (k // 2) * (H + 36)
        page.paste(im.resize((W, H)), (x, y + 36))
        d.text((x + 8, y + 6), f'{name} @ {int(t // 60)}:{t % 60:04.1f}', fill=(255, 230, 0), font=font)
    page.save(out / 'page_00.jpg', quality=88)
    # trang góc phải trên: 4 cột x 5 hàng
    per, cw, chh = 20, 480, 270
    for n in range(0, len(crops), per):
        grp = crops[n:n + per]
        pg = Image.new('RGB', (cw * 4, (chh + 30) * ((len(grp) + 3) // 4)), (20, 20, 20))
        d = ImageDraw.Draw(pg)
        for k, (sid, t, c, _, _) in enumerate(grp):
            x, y = (k % 4) * cw, (k // 4) * (chh + 30)
            pg.paste(c.resize((cw, chh)), (x, y + 30))
            d.text((x + 6, y + 4), f'{sid} @ {int(t // 60)}:{t % 60:04.1f}', fill=(255, 230, 0), font=font)
        pg.save(out / f'page_{n // per + 1:02d}.jpg', quality=88)
    rz.save_json(out / 'manifest.json', {'final_sha': rz.file_sha(video), 'scenes': [c[0] for c in crops], 'ts': rz.now()})
    print(f'{out}: trang 0 ({len(pick)} khung) + {(len(crops) + per - 1) // per} trang góc ({len(crops)} cảnh)')


SCHEMA_LOGO = {
    'type': 'object', 'additionalProperties': False, 'required': ['items', 'size_ok', 'note'],
    'properties': {'items': {'type': 'array', 'items': {
        'type': 'object', 'additionalProperties': False, 'required': ['id', 'verdict', 'issue'],
        'properties': {'id': {'type': 'string'}, 'verdict': {'type': 'string', 'enum': ['ĐẠT', 'SỬA']}, 'issue': {'type': 'string'}}}},
        'size_ok': {'type': 'boolean'}, 'note': {'type': 'string'}}}

PROMPT_LOGO = (
    'Bạn soi lớp logo góc màn hình của một video tài liệu YouTube tiếng Đức (kênh Raumzeugen), ảnh 1080p. Logo kênh là chữ R trắng, '
    'quỹ đạo xanh băng, chấm vệ tinh đỏ, đậm 80%, đặt ở góc phải trên (cạnh 88 px, lề phải 52, lề trên 44). Luật: logo phải hiện rõ '
    'trên cảnh sáng lẫn tối; không được đè lên chữ, số, chú thích có sẵn trong tư liệu hay chữ đồ họa; không đụng vùng nút YouTube '
    '(thanh điều khiển ở dưới, watermark kênh góc phải dưới, nút thẻ "i" sát mép phải trên, tức logo phải cách mép phải đủ xa); '
    'logo phải HIỆN ở MỌI khung, kể cả giây đầu, tên chương, lời trích toàn màn, màn nguồn và end screen (thiếu logo là lỗi); '
    'nếu chữ đồ họa của kênh đụng logo thì là lỗi của chữ đồ họa. {kind} '
    'Mỗi ô có nhãn vàng "<id> @ mốc". Trả JSON: items = mỗi ô một dòng (id lấy đúng chữ trước dấu @; trang khung tiêu biểu dùng cả nhãn), '
    'verdict ĐẠT hoặc SỬA, issue ngắn bằng tiếng Việt (rỗng nếu ĐẠT). size_ok: logo có cỡ và độ đậm hợp lý (đọc được, không lấn tư liệu). '
    'note: nhận xét chung ngắn. Không bỏ sót ô nào.')


def review(ep: Path):
    import gpt_review  # noqa: PLC0415
    from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415
    d = ep / 'qa' / 'logo'
    man = rz.load_json(d / 'manifest.json')
    if man.get('final_sha') != rz.file_sha(ep / 'render' / 'final.mp4'):
        raise SystemExit('ảnh ghép vẽ từ bản cuối cũ: chạy lại logo.py sheet')
    pages = sorted(d.glob('page_*.jpg'))

    def one(p):
        kind = ('Trang này là các khung đầy đủ tiêu biểu (giây đầu, cảnh sáng, tối, tên chương, màn nguồn, end screen).' if p.name == 'page_00.jpg'
                else 'Trang này là ô cắt góc phải trên (640x360 của khung 1080p, phóng 0,75) giữa từng cảnh; logo nằm ở góc phải trên mỗi ô.')
        return p, gpt_review.codex(PROMPT_LOGO.format(kind=kind), [p], SCHEMA_LOGO)

    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, pages))
    bad, lines = [], [f"# Soi lớp logo ({gpt_review.MODEL}), bản cuối {man['final_sha']}, {rz.now()}", '']
    for p, r in res:
        gpt_review.jlog(ep, {'mode': 'logo', 'page': p.name, 'page_sha': rz.file_sha(p), 'final_sha': man['final_sha'], 'result': r})
        lines.append(f"## {p.name}: cỡ/độ đậm {'ổn' if r.get('size_ok') else 'CẦN CHỈNH'}. {r.get('note', '')}")
        for it in r.get('items', []):
            if it['verdict'] != 'ĐẠT':
                bad.append((p.name, it))
                lines.append(f"- SỬA {it['id']}: {it['issue']}")
        lines.append(f"- {sum(1 for it in r.get('items', []) if it['verdict'] == 'ĐẠT')} ô ĐẠT")
        lines.append('')
    (ep / 'qa' / 'logo_check.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))
    print(f'{len(bad)} ô cần sửa' if bad else 'mọi ô ĐẠT')


def main():
    import sys  # noqa: PLC0415
    if len(sys.argv) > 2 and sys.argv[1] in ('sheet', 'review'):
        ep = rz.episode_dir(sys.argv[2])
        return sheet(ep) if sys.argv[1] == 'sheet' else review(ep)
    if len(sys.argv) > 1 and sys.argv[1] == 'carry':
        ap = argparse.ArgumentParser()
        ap.add_argument('cmd')
        ap.add_argument('episode')
        ap.add_argument('--old', required=True, help='bản cuối không logo, tương đối với thư mục tập')
        a = ap.parse_args()
        ep = rz.episode_dir(a.episode)
        return carry(ep, ep / a.old)
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--write', action='store_true', help='ghi ô logo vào build/episode.json')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    p = ep / 'build' / 'episode.json'
    epi = rz.load_json(p)
    lg = plan(ep, epi)
    print(json.dumps(lg, ensure_ascii=False) if lg else 'logo TẮT (E001/cờ tắt)')
    if a.write and epi.get('logo') != lg:
        epi['logo'] = lg
        rz.save_json(p, epi)
        print(f'đã ghi {p}; chạy lại plan_lint.py {rz.code_of(ep)}')


if __name__ == '__main__':
    main()
