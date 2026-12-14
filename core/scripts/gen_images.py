"""Tạo ảnh AI qua 9router (cx/gpt-image-2.6-sunburst) theo images.yaml của tập, luôn bám tham chiếu thật.

  .venv/bin/python core/scripts/gen_images.py E001 [--only ai01,ai02] [--redo ai03] [--parallel 3]
Luật (hiến pháp Điều 3 mục 3, sổ tay B.1; Sếp chốt 2026-12-04):
- Chỉ dùng khi không tìm được tư liệu thật. Ảnh phải căn cứ tham chiếu thực tế: refs (ảnh thật, sơ đồ, tài liệu)
  gửi kèm làm ảnh tham chiếu, cộng dữ kiện trong facts.md (facts: [F12]) chèn vào prompt. photoreal bắt buộc có refs.
- kind:
  photoreal    trông như ảnh thật, đúng thời đại → E001: khung dựng gắn nhãn "KI-Illustration"; từ E002 không nhãn trên hình,
               người đăng bật ô nhãn nội dung tổng hợp của YouTube (hiến pháp 4.8 Điều 3 mục 9)
  illustration    minh họa, không giả ảnh chụp → không nhãn
  sabaan          mô hình 3D kỹ thuật có màu vật liệu chuẩn (3D Technical Studio Model, matte-satin,
                  ánh sáng studio 2 nguồn + cool rim-light #8fd3ff, nền trong suốt, không giả ảnh chụp;
                  Sếp chốt 2026-12-13, áp từ E011+, sổ tay B.3/B.5). Với tàu/thiết bị có tên: bắt buộc refs
                  + ghi rõ bảng màu vật liệu thật (trường tùy chọn `materials` hoặc trong `prompt`).
  sabaan_abstract ngoại lệ đơn sắc đất sét trắng, nền trong suốt — CHỈ dùng cho khối trừu tượng không có màu thật
                  (như hộp lọc vuông/lỗ tròn, khối so sánh lực/áp suất).
- Không bịa chi tiết không có trong refs/facts; không gương mặt nhận diện được của người thật; không khoảnh khắc có người chết.
- Không ghi đè ảnh đã có (trừ --redo). Ghi media/img/<id>.png và media/img/manifest.jsonl. Không in key.
Lỗi 9router: giữ lỗi upstream, dừng; không tự chuyển sang tuyến khác (runbook 9router-images).
Sau đó: gpt_review.py asset E001 (GPT 6.2 sol so ảnh với refs và năm).
Luồng v5 (roles_v5, từ E006; model-roles-v5 mục 11.2): model đọc từ roles_v5.image_gen.model; Opus viết ý đồ + prompt trong
images.yaml, NGƯỜI CHẠY MÁY gọi lệnh này với --runner <model id> (ghi vào manifest). Người gọi phải thuộc chuỗi chạy máy của bước
tao_anh và khác người soi (GPT 6.2 sol, nên không là Codex); máy chặn người gọi sai.
"""
import argparse
import base64
import json
import os
import re
import sqlite3
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import roles
import rz

BASE = os.environ.get('NINEROUTER_BASE_URL', 'http://localhost:20128/v1')
MODEL = rz.CFG['models']['image']  # tập v5 đọc roles.image_model(ep) trong main()

TRANSPARENT_KINDS = {'sabaan', 'sabaan_abstract'}

STYLE = {
    'photoreal': ('Photorealistic archival-style photograph, historically accurate for the year {year}: equipment, materials, '
                  'clothing, film grain and color rendition typical of {year} photography. Match the reference images exactly '
                  'in shapes, proportions, markings and layout; invent nothing that is not visible in the references or stated '
                  'in the facts. No text, no logos except those visible in the references, no watermark. '
                  'Never show a recognizable face of a real person; people only from behind, in silhouette or out of focus.'),
    'illustration': ('Clean documentary illustration, clearly an illustration / 3D technical diorama scene and strictly NOT a '
                     'photograph (no film grain, no lens flare, no fake photographic backdrop), muted palette on dark navy '
                     'background (#05080f), ice-blue accents (#8fd3ff). Technically accurate to the references and facts. '
                     'No text, no logos, no watermark, no recognizable faces.'),
    'sabaan': ('3D Technical Studio Model of a single real aerospace/engineering object, clean matte-satin surface finish '
               'with historically accurate real-world material colors (e.g. matte white ceramic/thermal coating, muted satin '
               'gold MLI thermal insulation foil, cobalt-blue solar arrays with fine cell grid, dark metallic/graphite '
               'thrusters and structural hardware). Soft two-point studio lighting plus a subtle cool ice-blue rim-light '
               '(#8fd3ff) along the silhouette edges so the model integrates cleanly onto a dark navy diorama (#05080f). '
               'Clearly 100% a 3D technical studio model / diorama piece — strictly NOT a photograph or real footage: '
               'no film grain, no lens flare, no photorealistic space backdrop, no motion blur. '
               'Isolated on a fully transparent background, nothing else in frame, the whole object completely inside the '
               'frame with clean margin. Shape, proportions, component count, markings and real material colors strictly '
               'faithful to the attached reference images and facts. No text, no labels, no watermark.'),
    'sabaan_abstract': ('A single abstract conceptual object (no real-world material color, e.g. geometric block, filter box, '
                        'force/pressure diagram block) sculpted from smooth matte white clay in a minimalist monochrome '
                        '3D technical studio model style. Soft two-point studio light with subtle cool ice-blue rim-light '
                        '(#8fd3ff), strictly NOT a photograph (no film grain, no lens flare, no fake photographic backdrop). '
                        'Isolated on a fully transparent background, nothing else in frame, the whole object completely '
                        'inside the frame with clean margin. No text, no labels, no watermark.'),
}


def key():
    k = os.environ.get('NINEROUTER_API_KEY', '').strip()
    if k:
        return k
    db = Path.home() / '.9router/db/data.sqlite'
    con = sqlite3.connect(f'file:{db}?mode=ro', uri=True)
    row = con.execute('select key from apiKeys where isActive=1 order by createdAt limit 1').fetchone()
    con.close()
    return row[0] if row else ''


def facts_lines(ep, ids):
    if not ids:
        return ''
    txt = (ep / 'facts.md').read_text(encoding='utf-8') if (ep / 'facts.md').exists() else ''
    out = []
    for i in ids:
        m = re.search(rf'^.*\b{re.escape(i)}\b.*$', txt, re.M)
        if m:
            out.append(m.group(0).strip()[:400])
    return '\n'.join(out)


def build_prompt(ep: Path, job: dict) -> str:
    """Dựng prompt hoàn chỉnh theo STYLE[kind], trường materials (bảng màu vật liệu thật), facts.md và refs."""
    kind = job.get('kind', 'photoreal')
    year = job.get('year', '')
    prompt = STYLE[kind].format(year=year) + '\n\nScene: ' + job['prompt'].strip()
    mats = job.get('materials')
    if mats:
        mat_txt = ', '.join(str(x).strip() for x in mats if str(x).strip()) if isinstance(mats, list) else str(mats).strip()
        if mat_txt:
            prompt += '\n\nTrue-to-life material color palette (reproduce accurately in clean matte-satin 3D studio finish): ' + mat_txt
    fl = facts_lines(ep, job.get('facts'))
    if fl:
        prompt += '\n\nVerified facts to respect (from the research file):\n' + fl
    refs = job.get('refs') or []
    if refs:
        if kind == 'sabaan':
            prompt += (f'\n\nUse the {len(refs)} attached reference image(s) as the ground truth for exact geometry, '
                       'proportions, component layout, markings, and real-world material colors.')
        else:
            prompt += f'\n\nUse the {len(refs)} attached reference image(s) as the ground truth for what the objects look like.'
    return prompt


def gen(ep, iid, job, k, runner=''):
    out_dir = ep / 'media' / 'img'
    target = out_dir / f'{iid}.png'
    kind = job.get('kind', 'photoreal')
    refs = [ep / r for r in job.get('refs', [])]
    missing = [str(r) for r in refs if not r.exists()]
    if missing:
        return {'id': iid, 'outcome': 'error', 'error': f'thiếu ảnh tham chiếu {missing}'}
    if kind == 'photoreal' and not refs:
        return {'id': iid, 'outcome': 'error', 'error': 'photoreal phải có refs (Sếp chốt 2026-12-04)'}
    year = job.get('year', '')
    prompt = build_prompt(ep, job)
    is_tr = kind in TRANSPARENT_KINDS
    body = {'model': MODEL, 'prompt': prompt, 'size': job.get('size', '1024x1024' if is_tr else '1536x1024')}
    body.update({'background': 'transparent', 'output_format': 'png'} if is_tr else {'background': 'opaque'})
    if refs:
        body['images'] = [base64.b64encode(p.read_bytes()).decode() for p in refs]
    req = urllib.request.Request(BASE + '/images/generations', data=json.dumps(body).encode(),
                                 headers={'content-type': 'application/json', 'authorization': 'Bearer ' + k}, method='POST')
    t0 = time.monotonic()
    rec = {'id': iid, 'kind': kind, 'model': MODEL, 'runner': runner or None, 'prompt': prompt, 'refs': job.get('refs', []), 'year': year, 'ts': rz.now()}
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            payload = json.loads(r.read())
        target.write_bytes(base64.b64decode(payload['data'][0]['b64_json']))
        rec.update(outcome='success', sha=rz.file_sha(target))
    except urllib.error.HTTPError as e:
        rec.update(outcome='error', http=e.code, error=e.read()[:400].decode('utf-8', 'replace'))
    except Exception as e:  # noqa: BLE001
        rec.update(outcome='error', error=str(e)[:400])
    rec['seconds'] = round(time.monotonic() - t0, 1)
    with (out_dir / 'manifest.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')
    return {k2: v for k2, v in rec.items() if k2 != 'prompt'}


def mark_origin(ep, ids):
    """Mục vừa tạo thành công mà chưa khai `origin` thì khai `origin: ai`, `tool: 9router/<model>` (chạy thử E990: thiếu là
    meta_check/status cảnh báo, người chạy phải nhớ gọi images_origin.py). Chèn chữ như images_origin.py, mã băm cổng giữ nguyên."""
    import images_origin  # noqa: PLC0415
    p = ep / 'images.yaml'
    imgs = rz.load_yaml(p) or {}
    todo = [i for i in ids if isinstance(imgs.get(i), dict) and not imgs[i].get('origin')]
    if not todo:
        return []
    text, sha0 = p.read_text(encoding='utf-8'), rz.images_yaml_sha(p)
    for i in todo:
        text = images_origin.insert(text, i, [('origin', 'ai'), ('tool', f'9router/{MODEL}')])
    tmp = p.with_name(f'.{p.name}.origin.tmp')
    tmp.write_text(text, encoding='utf-8')
    got = rz.load_yaml(tmp) or {}
    if any((got.get(i) or {}).get('origin') != 'ai' for i in todo) or rz.images_yaml_sha(tmp) != sha0:
        tmp.unlink()
        print('CẢNH BÁO: không tự khai được origin, chạy images_origin.py --apply')
        return []
    tmp.replace(p)
    rz.log(ep, 'gen_images.py: khai origin ai ' + ', '.join(todo) + f' (9router/{MODEL})')
    return todo


def runner_problem(runner: str, step: str = 'tao_anh') -> str:
    """'' nếu người gọi hợp lệ cho bước `step` (thuộc chuỗi, khác người soi/chấm); ngược lại lý do."""
    ok = roles.chain(step)
    if not runner:
        return f'luồng v5: thiếu --runner (người chạy máy gọi 9router; chuỗi bước {step}: {" → ".join(ok)})'
    if runner in roles.graders(step):
        return f'{runner} là người soi/chấm của bước {step}: không được tự gọi tạo ảnh (người làm không tự chấm)'
    if runner not in ok:
        return f'{runner} không thuộc chuỗi người chạy máy của bước {step} ({" → ".join(ok)})'
    return ''


def asset_retry_limit(ep=None) -> int:
    if ep is not None and rz.v53(ep):
        return int((rz.CFG.get('v53') or {}).get('asset_retry_max', 2))
    return int((rz.CFG.get('v52') or {}).get('asset_retry_max', 2))


def asset_attempts(ep) -> dict[str, int]:
    """F6 v5.2 / v5.3: đếm số lượt tạo thành công của từng asset AI từ media/img/manifest.jsonl."""
    mf = ep / 'media' / 'img' / 'manifest.jsonl'
    counts: dict[str, int] = {}
    if not mf.exists():
        return counts
    for line in mf.read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get('id') and r.get('outcome') == 'success':
            counts[r['id']] = counts.get(r['id'], 0) + 1
    return counts


def mark_asset_fallback(ep: Path, iid: str, attempts: int, reason: str = '') -> dict:
    """v5.3 (áp từ E010+) & Cấm SVG (từ E011+): quá trần 2 lượt ảnh AI không đạt → tự động đánh dấu fallback sang ảnh thật PD/CC/Wikimedia
    hoặc ảnh thật NASA/ESA xóa nền (cấm rơi về nền đen + hình vẽ SVG/vòng tròn trống; ghi qa/asset_fallback.json, images.yaml, log.md)."""
    fb_path = ep / 'qa' / 'asset_fallback.json'
    db = rz.load_json(fb_path, {}) or {}
    why = reason or f'vượt trần cứng {attempts}/{asset_retry_limit(ep)} lượt ảnh AI (v5.3)'
    rec = {
        'id': iid,
        'attempts': attempts,
        'fallback': 'nasa_real_or_minimal',
        'options': ['ảnh thật PD/CC/Wikimedia (tư liệu thật)', 'ảnh thật NASA/ESA xóa nền (PNG nền trong, lưu kho asset_library)'],
        'reason': why,
        'ts': rz.now(),
    }
    already = db.get(iid, {}).get('fallback') == 'nasa_real_or_minimal'
    db[iid] = rec
    rz.save_json(fb_path, db)
    img_p = ep / 'images.yaml'
    if img_p.exists():
        imgs = rz.load_yaml(img_p) or {}
        if isinstance(imgs.get(iid), dict) and imgs[iid].get('fallback') != 'nasa_real_or_minimal':
            imgs[iid]['fallback'] = 'nasa_real_or_minimal'
            imgs[iid].setdefault('rejected', f'{why} → chuyển fallback sang ảnh thật PD/CC/Wikimedia hoặc ảnh thật NASA/ESA xóa nền (cấm SVG)')
            rz.save_yaml(img_p, imgs)
    if not already:
        rz.log(ep, f'v5.3 asset fallback tự động: {iid} ({attempts} lượt AI không đạt) → chuyển sang ảnh thật PD/CC/Wikimedia hoặc ảnh thật NASA/ESA xóa nền, cấm SVG ({why})')
    return rec


def check_retry_cap(ep, todo: list[str], force: str = '') -> tuple[list[str], list[str]]:
    """F6 v5.2 (E008-E009) & v5.3 (E010+) & Cấm SVG (E011+): kiểm trần 2 lượt/ảnh AI.
    - E008-E009 (F6): chặn khi >= 2 lượt, cho phép --force "<lý do>".
    - E010+ (v5.3): TRẦN CỨNG 2 lượt (không cho --force lặp vô tận); vượt trần tự động đánh dấu fallback sang ảnh thật PD/CC/Wikimedia
      hoặc ảnh thật NASA/ESA xóa nền (cấm rơi về nền đen + hình vẽ SVG/vòng tròn trống; qa/asset_fallback.json + images.yaml)."""
    if not rz.v52(ep):
        return [], []
    is_v53 = rz.v53(ep)
    lim = asset_retry_limit(ep)
    att = asset_attempts(ep)
    errs, warns = [], []
    for iid in todo:
        n = att.get(iid, 0)
        if n >= lim:
            if is_v53:
                mark_asset_fallback(ep, iid, n, f'đã chạm trần cứng {n}/{lim} lượt ảnh AI (v5.3)')
                errs.append(f'{iid}: đã tạo {n}/{lim} lượt (TRẦN CỨNG {lim} lượt/ảnh AI, v5.3 — không cho lặp thêm'
                            f'{", bỏ qua --force" if force else ""}): ĐÃ TỰ ĐỘNG ĐÁNH DẤU FALLBACK sang ảnh thật PD/CC/Wikimedia '
                            'hoặc ảnh thật NASA/ESA xóa nền, cấm rơi về nền đen + SVG (xem qa/asset_fallback.json & images.yaml)')
            elif force:
                warns.append(f'{iid}: đã tạo {n}/{lim} lượt, chạy thêm bằng --force ({force})')
            else:
                errs.append(f'{iid}: đã tạo {n}/{lim} lượt (trần {lim} lượt/asset, F6 v5.2): đổi phương án theo sổ tay B.5 '
                            '(ảnh thật PD/CC/Wikimedia, ảnh thật NASA/ESA xóa nền, hoặc mô hình 3D NASA); thật sự cần tạo thêm thì --force "<lý do>"')
        elif n == lim - 1:
            warns.append(f'{iid}: lượt tạo thứ {n + 1}/{lim} (lượt cuối trước khi tự động fallback sang ảnh thật PD/CC/Wikimedia hoặc ảnh thật NASA/ESA xóa nền)')
    return errs, warns


def auto_soften(ep, ok_items: list[dict], jobs: dict) -> list[str]:
    """F6 v5.2: tự động chạy check_cutout --soften ngay sau gen_images cho asset nền trong / sa bàn."""
    import check_cutout  # noqa: PLC0415
    done = []
    for r in ok_items:
        iid = r['id']
        job = jobs.get(iid) or {}
        target = ep / 'media' / 'img' / f'{iid}.png'
        if not target.exists():
            continue
        want_alpha = job.get('kind') in TRANSPARENT_KINDS or bool(job.get('transparent')) or job.get('background') == 'transparent'
        chk = check_cutout.check_file(target, need_alpha=False)
        if not (want_alpha or chk['metrics'].get('alpha')):
            continue
        if chk['verdict'] == 'TRƯỢT' and chk['metrics'].get('alpha') and 'halo' in chk['metrics']:
            before, after = check_cutout.soften_file(target, target)
            msg = (f'gen_images auto-soften (F6): media/img/{iid}.png halo '
                   f"{before['metrics']['halo']:.0%}→{after['metrics']['halo']:.0%}, "
                   f"mép mềm {before['metrics']['soft']:.0%}→{after['metrics']['soft']:.0%} ({after['verdict']})")
            rz.log(ep, msg)
            print(msg)
            done.append(iid)
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--only', default='')
    ap.add_argument('--redo', default='')
    ap.add_argument('--parallel', type=int, default=3)
    ap.add_argument('--runner', default=os.environ.get('RZ_RUNNER', ''), help='luồng v5: model id người chạy máy gọi lệnh (bắt buộc từ E006)')
    ap.add_argument('--force', default='', help='F6 v5.2: lý do vượt trần asset_retry_max khi thật sự cần tạo thêm')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    global MODEL  # noqa: PLW0603
    MODEL = roles.image_model(ep)
    if roles.applies(ep):
        why = runner_problem(a.runner)
        if why:
            raise SystemExit(why)
    jobs = rz.load_yaml(ep / 'images.yaml')
    (ep / 'media' / 'img').mkdir(parents=True, exist_ok=True)
    only = set(filter(None, a.only.split(',')))
    redo = set(filter(None, a.redo.split(',')))
    # chỉ mục ảnh AI có prompt; ảnh thật cắt nền / mô hình 3D NASA (origin real_cutout, nasa3d) không bao giờ tạo bằng 9router
    jobs = {i: v for i, v in jobs.items() if isinstance(v, dict) and v.get('prompt') and rz.image_origin(i, v)[0] == 'ai'}
    todo = [i for i in jobs if (not only or i in only) and (i in redo or not (ep / 'media' / 'img' / f'{i}.png').exists())]
    if not todo:
        print('không có ảnh cần tạo')
        return
    cap_errs, cap_warns = check_retry_cap(ep, todo, force=a.force)
    for w in cap_warns:
        print(f'CẢNH BÁO F6: {w}')
    if cap_errs:
        raise SystemExit('CHẶN F6 (trần lượt asset AI):\n- ' + '\n- '.join(cap_errs))
    k = key()
    with ThreadPoolExecutor(a.parallel) as ex:
        res = list(ex.map(lambda i: gen(ep, i, jobs[i], k, a.runner), todo))
    ok = [r for r in res if r.get('outcome') == 'success']
    mark_origin(ep, [r['id'] for r in ok])
    auto_soften(ep, ok, jobs)
    st = rz.status(ep)
    cost = st.get('cost') or {}
    cost['images'] = int(cost.get('images') or 0) + len(ok)
    rz.set_status(ep, cost=cost)
    for r in res:
        print(json.dumps(r, ensure_ascii=False))
    if len(ok) < len(res):
        raise SystemExit(f'{len(res) - len(ok)} ảnh lỗi; giữ lỗi upstream, không tự đổi tuyến (runbook 9router-images)')


if __name__ == '__main__':
    main()
