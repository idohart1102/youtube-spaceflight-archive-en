"""Kiểm mép cắt PNG nền trong cho sa bàn / minh họa (LUẬT DỰNG SA BÀN, Sếp chốt 2026-12-06; sổ tay B.5). 0 token, chỉ máy.

  .venv/bin/python core/scripts/check_cutout.py file a.png [b.png ...] [--json]    kiểm từng file (file không có nền trong là trượt)
  .venv/bin/python core/scripts/check_cutout.py ep E005 [--soften]                   kiểm mọi PNG lớp/vật của cảnh sa bàn, minh họa
  .venv/bin/python core/scripts/check_cutout.py soften a.png [--out b.png]           làm mềm mép (khử viền, mềm alpha) rồi kiểm lại
  .venv/bin/python core/scripts/check_cutout.py lib-add a.png --id saturn-v-side --subject "Saturn V, nhìn ngang" \
        --method a|b|c --source "<nơi lấy, mã hồ sơ>" --license "PD (NASA)" [--url ...] [--edit "bearbeitet: freigestellt"] \
        [--prompt ... --model ...]                                                   đưa asset ĐẠT vào kho asset chung của niche
  index.yaml của kho ghi `origin` (a → real_cutout, b → nasa3d, c → ai kèm `tool: 9router/<model>`), cùng trường với images.yaml
  của tập: chép asset từ kho vào images.yaml thì chép cả `origin`/`tool`, `license`, `source` (meta_check chỉ coi origin ai là ảnh AI).

Đo trên kênh alpha (không cần model):
- **Nền trong**: không có kênh alpha hoặc alpha đặc toàn ảnh: trượt ở chế độ `file`; ở chế độ `ep` coi là lớp nền đặc, bỏ qua.
- **Viền sáng/tối (halo)**: vành 2 px sát vùng trong suốt sáng (hoặc tối) hơn hẳn phần thân ngay cạnh nó (so cục bộ trong cửa
  sổ 13 px, nên chủ thể trắng như bộ đồ phi hành gia không bị báo nhầm). Tỉ lệ điểm halo > `halo_max` là trượt.
- **Răng cưa**: mép 1 px gần như không có điểm alpha trung gian (mép cứng cắt bằng mặt nạ nhị phân). Tỉ lệ điểm mềm <
  `soft_min` là trượt.
- **Chạm mép khung** (chủ thể bị cắt cụt ở biên ảnh): chỉ cảnh báo.
Ngưỡng ở `core/config.yaml` khối `sabaan_assets`. Kết quả chế độ `ep`: `qa/cutout.json`; `prep_assets.py` gọi `check_episode`
và chặn từ tập `sabaan_assets.from` (E005), tập trước chỉ cảnh báo (E003 cảnh sửa mới, E004 cảnh còn soi: Opus chạy tay).
`--soften` ghi đè file trong tập (ghi log.md: tên file, số đo trước/sau); mép vẫn xấu sau khi làm mềm thì đổi ảnh.
"""
import argparse
import json
import shutil
import sys
from datetime import date
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

import rz

K = rz.CFG.get('sabaan_assets') or {}
HALO_MAX = float(K.get('halo_max', 0.15))
SOFT_MIN = float(K.get('soft_min', 0.15))
TOUCH_WARN = float(K.get('touch_warn', 0.05))
HALO_DL = float(K.get('halo_dl', 0.22))


# ---------- phép hình thái bằng numpy (không cần scipy) ----------
def _shift_max(m: np.ndarray, r: int) -> np.ndarray:
    """Giãn mặt nạ bool r px (lân cận vuông)."""
    out = m.copy()
    for _ in range(r):
        p = np.pad(out, 1, mode='edge')
        out = np.max(np.stack([p[dy:dy + m.shape[0], dx:dx + m.shape[1]] for dy in range(3) for dx in range(3)]), axis=0)
    return out


def dilate(m: np.ndarray, r: int) -> np.ndarray:
    return _shift_max(m, r) if r > 0 else m


def erode(m: np.ndarray, r: int) -> np.ndarray:
    return ~_shift_max(~m, r) if r > 0 else m


def box_sum(x: np.ndarray, r: int) -> np.ndarray:
    """Tổng trong cửa sổ (2r+1)^2 bằng ảnh tích phân."""
    p = np.pad(x, ((r + 1, r), (r + 1, r)), mode='constant').cumsum(0).cumsum(1)
    h, w = x.shape
    k = 2 * r + 1
    return p[k:k + h, k:k + w] - p[:h, k:k + w] - p[k:k + h, :w] + p[:h, :w]


# ---------- đo ----------
def load_rgba(path: Path):
    im = Image.open(path)
    has_alpha = im.mode in ('RGBA', 'LA', 'PA') or (im.mode == 'P' and 'transparency' in im.info)
    arr = np.asarray(im.convert('RGBA'), dtype=np.float32) / 255.0
    return arr, has_alpha


def measure(arr: np.ndarray, has_alpha: bool = True) -> dict:
    """Số đo mép của một ảnh RGBA (0..1). Trả dict: alpha, coverage, halo, halo_light, halo_dark, soft, touch, ring."""
    a = arr[..., 3]
    if not has_alpha or a.min() > 0.98:
        return {'alpha': False}
    clear = a <= 0.02
    solid = a >= 0.98
    cov = float((a > 0.5).mean())
    if cov < 0.002:
        return {'alpha': True, 'coverage': round(cov, 4)}
    L = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
    ring = dilate(clear, 2) & ~clear & (a > 0.15)           # vành ngoài 2 px còn nhìn thấy
    core = erode(solid, 4)                                   # thân chắc, cách mép từ 4 px
    r = 6
    n_core = box_sum(core.astype(np.float32), r)
    s_core = box_sum(np.where(core, L, 0).astype(np.float32), r)
    have = ring & (n_core >= 3)
    loc = np.divide(s_core, n_core, out=np.zeros_like(s_core), where=n_core > 0)
    light = have & (L - loc > HALO_DL) & (L > 0.65)
    dark = have & (loc - L > HALO_DL) & (L < 0.30)
    nh = int(have.sum())
    edge1 = dilate(clear, 1) & ~clear                        # mép 1 px
    soft = float(((a[edge1] > 0.02) & (a[edge1] < 0.95)).mean()) if edge1.any() else 1.0
    border = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])
    return {'alpha': True, 'coverage': round(cov, 4),
            'halo_light': round(float(light.sum()) / nh, 3) if nh else 0.0,
            'halo_dark': round(float(dark.sum()) / nh, 3) if nh else 0.0,
            'halo': round(float((light | dark).sum()) / nh, 3) if nh else 0.0,
            'soft': round(soft, 3), 'touch': round(float((border > 0.5).mean()), 3), 'ring': nh}


def verdict(m: dict, need_alpha: bool = True) -> tuple[str, list, list]:
    """('ĐẠT'|'TRƯỢT'|'NỀN ĐẶC', lỗi, cảnh báo)."""
    if not m.get('alpha'):
        return ('TRƯỢT', ['không có nền trong (kênh alpha đặc hoặc thiếu)'], []) if need_alpha else ('NỀN ĐẶC', [], [])
    if 'halo' not in m:
        return 'TRƯỢT', [f"gần như trống (chủ thể {m.get('coverage', 0):.2%} khung)"], []
    E, W = [], []
    if m['halo'] > HALO_MAX:
        kind = 'sáng/trắng' if m['halo_light'] >= m['halo_dark'] else 'tối'
        E.append(f"viền {kind} quanh chủ thể (halo {m['halo']:.0%} vành mép, tối đa {HALO_MAX:.0%})")
    if m['soft'] < SOFT_MIN:
        E.append(f"mép cứng răng cưa (chỉ {m['soft']:.0%} điểm mép có alpha trung gian, cần từ {SOFT_MIN:.0%})")
    if m['touch'] > TOUCH_WARN:
        W.append(f"chủ thể chạm biên ảnh {m['touch']:.0%} chu vi (có thể bị cắt cụt)")
    return ('TRƯỢT' if E else 'ĐẠT'), E, W


def check_file(path: Path, need_alpha: bool = True) -> dict:
    arr, ha = load_rgba(path)
    m = measure(arr, ha)
    v, E, W = verdict(m, need_alpha)
    return {'file': str(path), 'verdict': v, 'errors': E, 'warnings': W, 'metrics': m}


# ---------- làm mềm mép ----------
def soften_arr(arr: np.ndarray, grow: int = 1, blur: float = 1.0) -> np.ndarray:
    """Khử viền: màu vành mép lấy theo màu thân gần nhất (cửa sổ 13 px), co alpha `grow` px, làm mềm alpha bằng Gauss."""
    a = arr[..., 3]
    clear = a <= 0.02
    core = erode(a >= 0.98, 3)
    out = arr.copy()
    n = box_sum(core.astype(np.float32), 6)
    band = dilate(clear, 3) & ~clear & (n > 0)
    for c in range(3):
        s = box_sum(np.where(core, arr[..., c], 0).astype(np.float32), 6)
        out[..., c] = np.where(band, s / np.maximum(n, 1), arr[..., c])
    keep = erode(a > 0.5, grow)
    a8 = Image.fromarray((np.where(keep, a, 0) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(blur))
    out[..., 3] = np.minimum(np.asarray(a8, dtype=np.float32) / 255.0, np.where(keep, 1.0, a))
    return out


def soften_file(src: Path, dst: Path) -> tuple[dict, dict]:
    arr, ha = load_rgba(src)
    before = check_file(src)
    best = None
    for grow, blur in ((1, 1.0), (2, 1.2), (3, 1.5)):
        res = soften_arr(arr, grow, blur)
        m = measure(res, True)
        v, E, W = verdict(m)
        best = (res, {'file': str(dst), 'verdict': v, 'errors': E, 'warnings': W, 'metrics': m, 'grow': grow, 'blur': blur})
        if v == 'ĐẠT':
            break
    Image.fromarray((np.clip(best[0], 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(dst)
    return before, best[1]


# ---------- theo tập ----------
def episode_pngs(ep: Path) -> dict:
    """{tên asset: file} của mọi lớp PNG cảnh minh họa và vật sa bàn trong edl.json, giải tên như prep_assets.py."""
    edl = rz.load_json(ep / 'edl.json', {}) or {}
    imgs = rz.load_yaml(ep / 'images.yaml') or {}
    foot = rz.load_yaml(ep / 'footage.yaml') or {}
    names = set()
    for s in edl.get('scenes', []):
        for it in (s.get('sabaan') or {}).get('items', []):
            if it.get('img'):
                names.add(str(it['img']))
        for ly in (s.get('illus') or {}).get('layers', []):
            if ly.get('img'):
                names.add(str(ly['img']))
    out = {}
    for n in sorted(names):
        if n in imgs:
            out[n] = ep / 'media' / 'img' / f'{n}.png'
        elif n in foot and foot[n].get('file'):
            out[n] = ep / foot[n]['file']
        else:
            out[n] = None
    return out


def blocking(ep: Path) -> bool:
    return rz.ep_num(ep) >= int(K.get('from', 10 ** 6))


def check_episode(ep: Path, soften: bool = False) -> dict:
    """Kiểm mọi PNG sa bàn/minh họa của tập, ghi qa/cutout.json. Trả {'rows': [...], 'errors': [...], 'warnings': [...]}."""
    rows, E, W = [], [], []
    for name, f in episode_pngs(ep).items():
        if f is None or not f.exists() or f.suffix.lower() != '.png':
            if f is None or not f.exists():
                E.append(f'{name}: thiếu file PNG ({f.relative_to(ep) if f else "không khai trong images.yaml/footage.yaml"})')
            continue
        r = check_file(f, need_alpha=False)
        if soften and r['verdict'] == 'TRƯỢT' and r['metrics'].get('alpha') and 'halo' in r['metrics']:
            before, after = soften_file(f, f)
            rz.log(ep, f"check_cutout --soften: {f.relative_to(ep)} halo {before['metrics']['halo']:.0%}→{after['metrics']['halo']:.0%}, "
                       f"mép mềm {before['metrics']['soft']:.0%}→{after['metrics']['soft']:.0%} ({after['verdict']})")
            r = {**after, 'file': str(f), 'softened': True}
        r['name'] = name
        rows.append(r)
        E += [f'{name}: {e}' for e in r['errors']]
        W += [f'{name}: {w}' for w in r['warnings']]
    (ep / 'qa').mkdir(exist_ok=True)
    rz.save_json(ep / 'qa' / 'cutout.json', {'ts': rz.now(), 'rows': rows, 'errors': E, 'warnings': W})
    return {'rows': rows, 'errors': E, 'warnings': W}


# ---------- kho asset chung (per-asset sidecar + asset_lib.lock + rclone copy + trần cache ≤ 2 GB) ----------
def lib_dir() -> Path:
    import os  # noqa: PLC0415
    if os.environ.get('RZ_ASSET_LIB'):
        return Path(os.environ['RZ_ASSET_LIB']).expanduser()
    raw = str(rz.CFG['paths']['asset_library'])
    p = Path(raw).expanduser()
    return p if p.is_absolute() else (rz.HUB / p)


def lib_remote() -> str:
    return str((rz.CFG.get('paths') or {}).get('shared_asset_remote') or 'youtube-drive:00_Space_Studio_Shared/asset_library')


def lib_cache_max_gb() -> float:
    return float((rz.CFG.get('paths') or {}).get('shared_asset_cache_max_gb', 2.0))


def _guard_rclone_lib(remote: str) -> None:
    import os  # noqa: PLC0415
    if os.environ.get('RZ_TEST_NO_REAL_DRIVE') == '1' and not str(remote).startswith(':local:'):
        raise SystemExit(f'CHẶN AN TOÀN TEST: cấm gọi rclone kho asset tới Drive thật ({remote}) khi RZ_TEST_NO_REAL_DRIVE=1')


def _remote_png_names(remote: str) -> set[str] | None:
    """Liệt kê tên file đã có thật trên remote Drive qua `rclone lsjson`; trả None nếu không xác minh được (KHÔNG xóa local)."""
    import os  # noqa: PLC0415
    import subprocess  # noqa: PLC0415
    if os.environ.get('RZ_TEST_NO_REAL_DRIVE') == '1' and not str(remote).startswith(':local:'):
        return None
    try:
        r = subprocess.run(['rclone', 'lsjson', remote], capture_output=True, text=True, timeout=30)
        if r.returncode != 0:
            return None
        return {str(x.get('Name') or '') for x in json.loads(r.stdout) if not x.get('IsDir')}
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def _asset_lib_lock():
    """Khóa ghi kho asset chung tại ~/.space-studio/locks/asset_lib.lock (chống race condition khi nhiều kênh ghi cùng lúc)."""
    import contextlib  # noqa: PLC0415
    import fcntl  # noqa: PLC0415

    @contextlib.contextmanager
    def _cm():
        lp = rz.asset_lib_lock_path()
        lp.parent.mkdir(parents=True, exist_ok=True)
        with open(lp, 'a', encoding='utf-8') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)

    return _cm()


def lib_entries(d: Path | None = None) -> dict:
    """Đọc toàn bộ metadata kho asset từ các sidecar <asset_id>.meta.yaml (ưu tiên) + tương thích ngược index.yaml cũ."""
    d = d or lib_dir()
    out = dict(rz.load_yaml(d / 'index.yaml') or {}) if (d / 'index.yaml').exists() else {}
    if d.exists():
        for mp in sorted(d.glob('*.meta.yaml')):
            aid = mp.name[:-len('.meta.yaml')]
            meta = rz.load_yaml(mp) or {}
            if isinstance(meta, dict):
                out[aid] = meta
    return out


def lib_prune_cache(max_gb: float | None = None, d: Path | None = None,
                    remote_files: set[str] | None = None, verify_remote: bool = True) -> list[str]:
    """Giữ dung lượng cache local kho asset ≤ max_gb (mặc định 2.0 GB).
    CHỐT AN TOÀN B5 (bảo vệ tuyệt đối asset DE):
    1) CHỈ xét các PNG có file sidecar `<id>.meta.yaml` đi kèm (tuyệt đối không đụng PNG cũ của DE chỉ ghi trong index.yaml);
    2) CHỈ được xóa khi đã xác nhận file tồn tại thật trên remote Drive (`rclone lsjson` hoặc `remote_files`);
       không xác minh được hoặc chưa đẩy lên Drive thì TUYỆT ĐỐI không xóa."""
    d = d or lib_dir()
    lim_bytes = int((lib_cache_max_gb() if max_gb is None else float(max_gb)) * (2 ** 30))
    if not d.exists():
        return []
    removed: list[str] = []
    with _asset_lib_lock():
        all_pngs = sorted((p for p in d.glob('*.png') if p.is_file()), key=lambda p: p.stat().st_mtime)
        total = sum(p.stat().st_size for p in all_pngs)
        if total <= lim_bytes:
            return []
        confirmed = remote_files
        if confirmed is None and verify_remote:
            confirmed = _remote_png_names(lib_remote())
        if confirmed is None:
            print('CẢNH BÁO lib_prune_cache: không xác minh được danh sách file trên remote Drive, bỏ qua xóa để bảo vệ dữ liệu', file=sys.stderr)
            return []
        for p in all_pngs:
            if total <= lim_bytes:
                break
            if not p.with_suffix('.meta.yaml').exists():
                continue  # bảo vệ tuyệt đối asset cũ (DE index.yaml)
            if p.name not in confirmed:
                continue  # chưa xác nhận có trên Drive thì tuyệt đối không xóa
            sz = p.stat().st_size
            p.unlink(missing_ok=True)
            total -= sz
            removed.append(p.name)
    return removed


def lib_push(aid: str = '', dry_run: bool = False) -> list[str]:
    """Đẩy asset mới lên Drive bằng `rclone copy` (CHỈ THÊM MỚI, CẤM `rclone sync` có cờ xóa; bỏ qua index.yaml)."""
    import subprocess  # noqa: PLC0415
    d = lib_dir()
    remote = lib_remote()
    _guard_rclone_lib(remote)
    cmd = ['rclone', 'copy']
    if dry_run:
        cmd.append('--dry-run')
    if aid:
        files = [d / f'{aid}.png', d / f'{aid}.meta.yaml']
        miss = [str(p) for p in files if not p.exists()]
        if miss:
            raise SystemExit('thiếu file asset để đẩy Drive: ' + ', '.join(miss))
        for p in files:
            r = subprocess.run([*cmd, str(p), remote], capture_output=True, text=True)
            if r.returncode != 0:
                raise SystemExit(f'rclone copy lỗi ({p.name}): {r.stderr[-300:]}')
        return [p.name for p in files]
    cmd += ['--include', '*.png', '--include', '*.meta.yaml', '--exclude', 'index.yaml', str(d), remote]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'rclone copy kho asset lỗi: {r.stderr[-300:]}')
    return [f'{d} -> {remote}']


def lib_pull(aid: str = '', dry_run: bool = False) -> list[str]:
    """Kéo asset từ Drive về cache local bằng `rclone copy` (không bao giờ xóa local) rồi giữ trần cache ≤ 2 GB."""
    import subprocess  # noqa: PLC0415
    d = lib_dir()
    d.mkdir(parents=True, exist_ok=True)
    remote = lib_remote()
    _guard_rclone_lib(remote)
    cmd = ['rclone', 'copy']
    if dry_run:
        cmd.append('--dry-run')
    if aid:
        cmd += ['--include', f'{aid}.png', '--include', f'{aid}.meta.yaml', remote, str(d)]
    else:
        cmd += ['--include', '*.png', '--include', '*.meta.yaml', '--exclude', 'index.yaml', remote, str(d)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f'rclone copy kéo kho asset lỗi: {r.stderr[-300:]}')
    if not dry_run:
        lib_prune_cache(d=d)
    return [f'{remote} -> {d}']


def lib_add(src: Path, aid: str, subject: str, method: str, source: str, license_: str, url: str = '', edit: str = '',
            prompt: str = '', model: str = '', named: bool = False, episode: str = '', refs: str = '', review_ok: bool = False) -> Path:
    """Chép asset ĐẠT vào kho chung dưới khóa ~/.space-studio/locks/asset_lib.lock + ghi per-asset sidecar
    `<aid>.meta.yaml` (và cập nhật local index.yaml cho tương thích ngược). Không ghi đè id đã có."""
    if method not in ('a', 'b', 'c'):
        raise SystemExit('--method: a = ảnh thật cắt nền, b = mô hình 3D NASA chụp ra PNG, c = 9router')
    if not source or not license_:
        raise SystemExit('cần --source và --license (luật sa bàn mục 6)')
    if method == 'c' and not (prompt and model):
        raise SystemExit('asset 9router cần --prompt và --model')
    if method == 'c' and named and not (refs and review_ok):
        raise SystemExit('asset 9router của tàu/thiết bị thật có tên cần --refs (ảnh/bản vẽ gốc) và --review-ok (soi "đúng chi tiết" ĐẠT) '
                         '(luật sa bàn mục 3, Sếp chốt 2026-12-07)')
    r = check_file(src)
    if r['verdict'] != 'ĐẠT':
        raise SystemExit(f"{src.name} chưa ĐẠT kiểm mép: {'; '.join(r['errors'])}")
    d = lib_dir()
    d.mkdir(parents=True, exist_ok=True)
    with _asset_lib_lock():
        meta_p = d / f'{aid}.meta.yaml'
        idx_p = d / 'index.yaml'
        idx = rz.load_yaml(idx_p) or {}
        if meta_p.exists() or aid in idx:
            raise SystemExit(f'id {aid} đã có trong kho ({(idx.get(aid) or {}).get("file", f"{aid}.png")}); chọn id khác')
        dst = d / f'{aid}.png'
        shutil.copy2(src, dst)
        entry = {k: v for k, v in {
            'id': aid, 'file': dst.name, 'subject': subject,
            'method': {'a': 'ảnh thật cắt nền', 'b': 'mô hình 3D NASA', 'c': '9router'}[method],
            'origin': {'a': 'real_cutout', 'b': 'nasa3d', 'c': 'ai'}[method],  # cùng trường images.yaml (sổ lỗi 80)
            'tool': f'9router/{model}' if method == 'c' else '',
            'source': source, 'url': url, 'license': license_, 'edit': edit, 'prompt': prompt, 'model': model,
            'refs': refs, 'named': named, 'real_footage': method in ('a', 'b'), 'from_episode': episode,
            'channel': rz.default_channel(), 'added': date.today().isoformat(),
            'cutout': {k2: r['metrics'][k2] for k2 in ('halo', 'soft')}}.items() if v not in ('', None)}
        rz.save_yaml(meta_p, entry)
        idx[aid] = {k: v for k, v in entry.items() if k != 'id'}
        rz.save_yaml(idx_p, idx)
    lib_prune_cache(d=d)
    return dst


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('file')
    p.add_argument('files', nargs='+')
    p.add_argument('--json', action='store_true')
    p = sub.add_parser('ep')
    p.add_argument('episode')
    p.add_argument('--soften', action='store_true')
    p = sub.add_parser('soften')
    p.add_argument('file')
    p.add_argument('--out')
    p = sub.add_parser('lib-add')
    p.add_argument('file')
    p.add_argument('--id', required=True)
    p.add_argument('--subject', required=True)
    p.add_argument('--method', required=True)
    p.add_argument('--source', default='')
    p.add_argument('--license', default='')
    p.add_argument('--url', default='')
    p.add_argument('--edit', default='')
    p.add_argument('--prompt', default='')
    p.add_argument('--model', default='')
    p.add_argument('--named', action='store_true', help='chủ thể là tàu/thiết bị thật có tên')
    p.add_argument('--refs', default='', help='ảnh/bản vẽ tham chiếu (vật có tên)')
    p.add_argument('--review-ok', action='store_true', help='soi "đúng chi tiết" đã ĐẠT')
    p.add_argument('--episode', default='')
    sub.add_parser('lib-list')
    p = sub.add_parser('lib-push')
    p.add_argument('--id', default='')
    p.add_argument('--dry-run', action='store_true')
    p = sub.add_parser('lib-pull')
    p.add_argument('--id', default='')
    p.add_argument('--dry-run', action='store_true')
    p = sub.add_parser('lib-prune-cache')
    p.add_argument('--max-gb', type=float, default=None)
    a = ap.parse_args()
    if a.cmd == 'file':
        res = [check_file(Path(f)) for f in a.files]
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=1))
        else:
            for r in res:
                print(f"{r['verdict']:7} {r['file']}  {'; '.join(r['errors'] + r['warnings'])}")
        sys.exit(1 if any(r['verdict'] != 'ĐẠT' for r in res) else 0)
    if a.cmd == 'ep':
        ep = rz.episode_dir(a.episode)
        r = check_episode(ep, a.soften)
        for row in r['rows']:
            print(f"{row['verdict']:8} {row['name']}  {'; '.join(row['errors'] + row['warnings'])}")
        print(f"{len(r['rows'])} PNG, {len(r['errors'])} lỗi (qa/cutout.json)")
        sys.exit(1 if r['errors'] else 0)
    if a.cmd == 'soften':
        src = Path(a.file)
        dst = Path(a.out) if a.out else src
        before, after = soften_file(src, dst)
        print(f"{before['verdict']} → {after['verdict']}  {dst}  {'; '.join(after['errors'] + after['warnings'])}")
        sys.exit(0 if after['verdict'] == 'ĐẠT' else 1)
    if a.cmd == 'lib-add':
        dst = lib_add(Path(a.file), a.id, a.subject, a.method, a.source, a.license, a.url, a.edit, a.prompt, a.model, a.named,
                      a.episode, a.refs, a.review_ok)
        print(f'đã vào kho asset: {dst} (+ {dst.with_suffix(".meta.yaml").name})')
    if a.cmd == 'lib-list':
        for k, v in sorted(lib_entries().items()):
            print(f"{k:28} {v.get('origin', '?'):12} {v.get('license', '')}  {v.get('subject', '')}")
    if a.cmd == 'lib-push':
        print('đã đẩy (rclone copy):', ', '.join(lib_push(a.id, a.dry_run)))
    if a.cmd == 'lib-pull':
        print('đã kéo (rclone copy):', ', '.join(lib_pull(a.id, a.dry_run)))
    if a.cmd == 'lib-prune-cache':
        rem = lib_prune_cache(a.max_gb)
        print(f'dọn cache kho asset: xóa {len(rem)} PNG cũ ({", ".join(rem[:10])})')


if __name__ == '__main__':
    main()
