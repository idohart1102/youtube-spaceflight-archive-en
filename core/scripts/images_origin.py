"""Khai trường nguồn `origin` cho từng mục images.yaml (sổ lỗi 80). 0 token, chỉ máy.

  .venv/bin/python core/scripts/images_origin.py E005            xem: nguồn hiện khai, máy đề xuất, vấn đề
  .venv/bin/python core/scripts/images_origin.py E005 --apply    ghi đề xuất vào các mục CHƯA có origin (ghi log.md)
  .venv/bin/python core/scripts/images_origin.py E005 --set sab-x=nasa3d [--set ai01=ai --tool ai01=9router/<model>] --apply

`origin`: real_cutout (ảnh thật PD/CC cắt nền) | nasa3d (mô hình 3D NASA chụp ra PNG) | ai (ảnh 9router, kèm `tool`).
Thiếu `origin` thì meta_check/script_check/status coi mục đó là ảnh AI (an toàn) và cảnh báo.
Máy đề xuất (Opus soát lại trước khi --apply):
- ai: có `prompt`, `kind: photoreal`, `method: c` (minh họa cách c = 9router) hoặc chữ "9router"; tool = 9router/<model của mục
  hoặc models.image trong config>.
- nasa3d: `method: d` (minh họa cách d = 3D) hoặc mục footage `src` có cờ `nasa3d`.
- real_cutout: có `src` trỏ footage.yaml (hoặc `source`/`url`) và có `license`, không dấu hiệu AI.
- không rõ: không đề xuất, Opus khai tay bằng --set.
Ghi bằng chèn chữ (giữ chú thích, giữ kiểu dòng): dòng `{...}` thêm `, origin: X` trước `}`; mục nhiều dòng thêm dòng `  origin: X`.
Mã băm cổng plan-lint / prep-assets bỏ qua origin/tool (rz.images_yaml_sha) nên khai thêm không làm hỏng cổng đã ĐẠT;
không đụng băm render cảnh.
"""
import argparse
import re
import sys

import rz


def suggest(name: str, it: dict, foot: dict) -> tuple[str, str]:
    """(origin, tool) đề xuất, hoặc ('', '') nếu không rõ."""
    it = it if isinstance(it, dict) else {}
    blob = ' '.join(str(it.get(k) or '') for k in ('tool', 'model', 'note', 'source')).lower()
    if it.get('prompt') or it.get('kind') == 'photoreal' or str(it.get('method')) == 'c' or '9router' in blob:
        return 'ai', it.get('tool') or f"9router/{it.get('model') or rz.CFG['models']['image']}"
    f = foot.get(it.get('src')) or {}
    if str(it.get('method')) == 'd' or f.get('nasa3d'):
        return 'nasa3d', ''
    if it.get('license') and (f or it.get('source') or it.get('url')):
        return 'real_cutout', ''
    return '', ''


def insert(text: str, name: str, fields: list[tuple[str, str]]) -> str:
    """Chèn các trường vào mục `name` của images.yaml dạng chữ. Lỗi nếu không tìm được mục."""
    add = [(k, v) for k, v in fields if v]
    m = re.search(rf'^({re.escape(name)}|"{re.escape(name)}"|\'{re.escape(name)}\'):[ \t]*(\{{.*\}})[ \t]*$', text, re.M)
    if m:
        a, b = m.span(2)
        body = m.group(2)
        extra = ''.join(f', {k}: {v if re.fullmatch(r"[\w./-]+", v) else chr(34) + v + chr(34)}' for k, v in add)
        return text[:a] + body[:-1].rstrip() + extra + '}' + text[b:]
    m = re.search(rf'^({re.escape(name)}|"{re.escape(name)}"|\'{re.escape(name)}\'):[ \t]*\n([ \t]+)\S', text, re.M)
    if m:
        ind = m.group(2)
        pos = m.end(1) + text[m.end(1):].index('\n') + 1
        lines = ''.join(f'{ind}{k}: {v if re.fullmatch(r"[\w./-]+", v) else chr(34) + v + chr(34)}\n' for k, v in add)
        return text[:pos] + lines + text[pos:]
    raise SystemExit(f'{name}: không tìm được mục trong images.yaml để chèn (khai tay)')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('episode')
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--set', action='append', default=[], help='tên=real_cutout|nasa3d|ai (đè đề xuất)')
    ap.add_argument('--tool', action='append', default=[], help='tên=9router/<model> cho mục ai')
    a = ap.parse_args()
    ep = rz.episode_dir(a.episode)
    p = ep / 'images.yaml'
    imgs = rz.load_yaml(p) or {}
    foot = rz.load_yaml(ep / 'footage.yaml') or {}
    force = dict(x.split('=', 1) for x in a.set)
    tools = dict(x.split('=', 1) for x in a.tool)
    for k, v in force.items():
        if v not in rz.IMG_ORIGINS:
            raise SystemExit(f'--set {k}={v}: origin phải là {" | ".join(rz.IMG_ORIGINS)}')
        if k not in imgs:
            raise SystemExit(f'--set {k}: không có trong images.yaml')
    text = p.read_text(encoding='utf-8') if p.exists() else ''
    sha0 = rz.images_yaml_sha(p)
    todo, unknown = [], []
    for k, it in imgs.items():
        cur = (it or {}).get('origin') if isinstance(it, dict) else None
        o, t = suggest(str(k), it, foot)
        if k in force:
            o, t = force[k], tools.get(k) or (t if force[k] == 'ai' else '')
        print(f"{str(k):24} khai: {cur or '—':12} đề xuất: {o or '(không rõ)':12} {t}")
        if cur:
            continue
        if o:
            todo.append((str(k), o, t if o == 'ai' else ''))
        else:
            unknown.append(str(k))
    _, probs = rz.image_origins(ep)
    for x in probs:
        print('  ! ' + x)
    if unknown:
        print('Không rõ nguồn (khai tay bằng --set tên=...): ' + ', '.join(unknown))
    if not a.apply:
        print(f'{len(todo)} mục sẽ ghi; chạy lại với --apply')
        return
    for k, o, t in todo:
        text = insert(text, k, [('origin', o), ('tool', t)])
    if todo:
        tmp = p.with_name(f'.{p.name}.origin.tmp')
        tmp.write_text(text, encoding='utf-8')
        got = rz.load_yaml(tmp)
        bad = [k for k, o, _ in todo if (got.get(k) or {}).get('origin') != o]
        if bad or rz.images_yaml_sha(tmp) != sha0:
            tmp.unlink()
            raise SystemExit(f'chèn lỗi (mục {bad or "?"} hoặc mã băm đổi); không ghi')
        tmp.replace(p)
        rz.log(ep, 'images_origin.py: khai origin ' + ', '.join(f'{k}={o}' for k, o, _ in todo) + ' (sổ lỗi 80)')
    print(f'đã ghi {len(todo)} mục; còn {len(unknown)} mục không rõ')
    sys.exit(1 if unknown else 0)


if __name__ == '__main__':
    main()
