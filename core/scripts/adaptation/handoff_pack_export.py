"""Xuất gói Handoff Pack chiều DE → EN ở chế độ 100% READ-ONLY (Final v7.0 Phụ lục C).

  .venv/bin/python core/scripts/adaptation/handoff_pack_export.py \
      --src-ep "/path/to/8. niche Raumfahrt/episodes/E011_slug" \
      --out "/tmp/handoff_E011" [--upload-drive] [--cleanup-local]

NGUYÊN TẮC ZERO-INTERFERENCE:
- TUYỆT ĐỐI chỉ đọc từ thư mục tập DE (không ghi, không đổi mtime, không tạo file tạm trong repo Đức).
- Chạy ngay sau khi tập DE có `qa/signoff.json` và TRƯỚC `deliver.py --purge-due`.
- Đóng gói: `script.de.md`, `edl.json`, `footage.yaml` (giữ tags V5, P0x V9), `oton.yaml` (kèm kiểm tra
  `transcript_orig` nguyên văn tiếng Anh NASA — cấm dịch ngược từ phụ đề Đức), `media/oton/` thô,
  `media_used/` (chỉ tư liệu được edl/oton tham chiếu), `saban_assets/` (PNG 3D + sidecar), và `manifest.json` (MD5).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import rz  # noqa: E402


def _guard_rclone(dest: str) -> None:
    if os.environ.get('RZ_TEST_NO_REAL_DRIVE') == '1' and not str(dest).startswith(':local:'):
        sys.exit(f'CHẶN AN TOÀN TEST: cấm gọi rclone tới Drive thật ({dest}) khi RZ_TEST_NO_REAL_DRIVE=1')


def _safe_rmtree_pack(out_dir: Path, expected_ep: str) -> None:
    """Rào chắn chống xóa nhầm khi --cleanup-local: chỉ xóa khi out_dir chứa đúng manifest.json vừa xuất."""
    resolved = out_dir.resolve()
    forbidden = {Path('/').resolve(), Path.home().resolve()}
    if resolved in forbidden or len(resolved.parts) < 3:
        sys.exit(f'CHẶN AN TOÀN: từ chối xóa thư mục gốc/hệ thống {resolved}')
    mf = resolved / 'manifest.json'
    if not mf.is_file():
        sys.exit(f'CHẶN AN TOÀN: {resolved} không có manifest.json, không xóa')
    data = _load_json_ro(mf)
    if data.get('source_episode') != expected_ep or data.get('direction') != 'DE->EN':
        sys.exit(f'CHẶN AN TOÀN: manifest.json tại {resolved} không khớp gói vừa xuất ({expected_ep}), không xóa')
    shutil.rmtree(resolved)


def _md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def _load_yaml_ro(path: Path) -> dict:
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding='utf-8')) or {}


def _load_json_ro(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding='utf-8'))


def _collect_referenced_ids(edl: dict, oton: dict) -> tuple[set[str], set[str]]:
    """Trả (footage_refs, image_refs) được tham chiếu thật trong edl.json và oton.yaml."""
    foot_refs: set[str] = set()
    img_refs: set[str] = set()
    for s in edl.get('scenes') or []:
        if s.get('src'):
            foot_refs.add(str(s['src']))
        if s.get('img'):
            img_refs.add(str(s['img']))
        for it in (s.get('sabaan') or {}).get('items') or []:
            if it.get('img'):
                img_refs.add(str(it['img']))
        for ly in (s.get('illus') or {}).get('layers') or []:
            if ly.get('img'):
                img_refs.add(str(ly['img']))
            if ly.get('src'):
                img_refs.add(Path(str(ly['src'])).stem)
        for ly in (s.get('illus') or {}).get('under') or []:
            if ly.get('img'):
                img_refs.add(str(ly['img']))
    for o in (oton or {}).values():
        if isinstance(o, dict) and o.get('src'):
            foot_refs.add(str(o['src']))
    return foot_refs, img_refs


def export_handoff_pack(src_ep: Path, out_dir: Path, allow_unsigned: bool = False,
                        upload_drive: bool = False, drive_base: str = 'youtube-drive:00_Space_Studio_Shared/handoff_packs',
                        cleanup_local: bool = False) -> dict:
    src_ep = Path(src_ep).resolve()
    out_dir = Path(out_dir).resolve()
    if not src_ep.is_dir():
        sys.exit(f'không thấy thư mục tập DE nguồn: {src_ep}')
    # Bảo đảm out_dir không nằm bên trong repo nguồn DE
    try:
        out_dir.relative_to(src_ep.parent.parent)
        sys.exit(f'CHẶN ZERO-INTERFERENCE: thư mục xuất {out_dir} không được nằm trong repo nguồn DE')
    except ValueError:
        pass

    if not allow_unsigned and not (src_ep / 'qa' / 'signoff.json').exists():
        sys.exit(f'{src_ep.name}: chưa có qa/signoff.json (chỉ xuất Handoff Pack sau khi DE chốt signoff)')

    req_files = ('script.de.md', 'edl.json', 'footage.yaml', 'oton.yaml')
    miss = [f for f in req_files if not (src_ep / f).exists()]
    if miss:
        sys.exit(f'{src_ep.name}: thiếu file nguồn để xuất Handoff Pack: {", ".join(miss)}')

    edl = _load_json_ro(src_ep / 'edl.json')
    foot = _load_yaml_ro(src_ep / 'footage.yaml')
    oton = _load_yaml_ro(src_ep / 'oton.yaml')
    imgs = _load_yaml_ro(src_ep / 'images.yaml')

    out_dir.mkdir(parents=True, exist_ok=True)
    for f in ('script.de.md', 'edl.json', 'footage.yaml', 'oton.yaml', 'images.yaml', 'facts.md', 'status.yaml'):
        sp = src_ep / f
        if sp.exists():
            shutil.copy2(sp, out_dir / f)

    # Kiểm tra nguyên tắc transcript_orig cho tiếng gốc (cấm dịch ngược từ phụ đề Đức)
    oton_warnings: list[str] = []
    for oid, o in (oton or {}).items():
        if isinstance(o, dict) and not str(o.get('transcript_orig') or '').strip():
            oton_warnings.append(f'{oid}: chưa có transcript_orig (cần chép nguyên văn từ băng gốc NASA, CẤM dịch ngược từ phụ đề DE)')

    # 1. Chép media/oton/ thô
    oton_copied: list[str] = []
    src_oton_dir = src_ep / 'media' / 'oton'
    if src_oton_dir.is_dir():
        dst_oton_dir = out_dir / 'media' / 'oton'
        dst_oton_dir.mkdir(parents=True, exist_ok=True)
        for p in sorted(src_oton_dir.rglob('*')):
            if p.is_file():
                rel = p.relative_to(src_oton_dir)
                dst = dst_oton_dir / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, dst)
                oton_copied.append(str(Path('media/oton') / rel))

    # 2. Chép media_used/ (chỉ tư liệu tham chiếu trong edl.json và oton.yaml; giữ cấu trúc thư mục con để tránh ghi đè trùng tên)
    foot_refs, img_refs = _collect_referenced_ids(edl, oton)
    media_copied: list[str] = []
    media_missing: list[str] = []
    for fid in sorted(foot_refs):
        entry = foot.get(fid)
        if not isinstance(entry, dict) or not entry.get('file'):
            continue
        rel_f = Path(str(entry['file']))
        sp = src_ep / rel_f
        if not sp.is_file():
            media_missing.append(f'{fid}: {entry["file"]}')
            continue
        dst = out_dir / 'media_used' / rel_f
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(sp, dst)
        media_copied.append(str(dst.relative_to(out_dir)))

    # 3. Chép saban_assets/ (ảnh PNG 3D + sidecar .meta.yaml nếu có)
    saban_copied: list[str] = []
    for iid in sorted(img_refs):
        cand_files = [src_ep / 'media' / 'img' / f'{iid}.png', src_ep / 'media' / 'img' / iid]
        if iid in imgs and isinstance(imgs[iid], dict) and imgs[iid].get('file'):
            cand_files.insert(0, src_ep / str(imgs[iid]['file']))
        if iid in foot and isinstance(foot[iid], dict) and foot[iid].get('file'):
            cand_files.insert(0, src_ep / str(foot[iid]['file']))
        found = next((p for p in cand_files if p.is_file()), None)
        if found:
            dst = out_dir / 'saban_assets' / found.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(found, dst)
            saban_copied.append(str(dst.relative_to(out_dir)))
            sidecar = found.with_suffix('.meta.yaml')
            if sidecar.is_file():
                shutil.copy2(sidecar, dst.with_suffix('.meta.yaml'))
                saban_copied.append(str(dst.with_suffix('.meta.yaml').relative_to(out_dir)))

    # Tính MD5 toàn bộ file trong gói
    files_md5: dict[str, str] = {}
    for p in sorted(out_dir.rglob('*')):
        if p.is_file() and p.name != 'manifest.json':
            files_md5[str(p.relative_to(out_dir))] = _md5_file(p)

    manifest = {
        'direction': 'DE->EN',
        'read_only_export': True,
        'source_episode': src_ep.name,
        'source_code': src_ep.name.split('_')[0],
        'exported_at': dt.datetime.now().isoformat(timespec='seconds'),
        'counts': {
            'oton_files': len(oton_copied),
            'media_used': len(media_copied),
            'saban_assets': len(saban_copied),
            'media_missing': len(media_missing),
        },
        'media_missing': media_missing,
        'oton_warnings': oton_warnings,
        'files_md5': files_md5,
    }
    (out_dir / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    if upload_drive:
        dest = f"{drive_base.rstrip('/')}/{src_ep.name}"
        _guard_rclone(dest)
        with rz.heavy_slot('handoff-upload', manifest['source_code']):
            r = subprocess.run(['rclone', 'copy', str(out_dir), dest], capture_output=True, text=True)
            if r.returncode != 0:
                sys.exit(f'rclone copy Handoff Pack lỗi: {r.stderr[-300:]}')
            chk = subprocess.run(['rclone', 'lsjson', '--hash', '--hash-type', 'MD5', '-R', dest], capture_output=True, text=True)
            if chk.returncode != 0:
                sys.exit(f'không xác minh được Handoff Pack trên Drive (rclone lsjson rc={chk.returncode}); giữ lại bản local {out_dir}')
            remote_md5 = {x['Path']: (x.get('Hashes') or {}).get('md5', '').lower()
                          for x in json.loads(chk.stdout) if not x.get('IsDir')}
            missing_r = [k for k in files_md5 if k not in remote_md5]
            if missing_r:
                sys.exit(f'Handoff Pack thiếu file trên Drive (giữ bản local): {missing_r[:10]}')
            bad = [k for k, v in files_md5.items() if remote_md5.get(k) and remote_md5[k] != v]
            if bad:
                sys.exit(f'MD5 Handoff Pack trên Drive không khớp (giữ bản local): {bad[:10]}')
        manifest['drive_dest'] = dest
        if cleanup_local:
            _safe_rmtree_pack(out_dir, src_ep.name)
            manifest['local_cleaned'] = True

    return manifest


def main():
    ap = argparse.ArgumentParser(description='Xuất Handoff Pack DE → EN (100% read-only)')
    ap.add_argument('--src-ep', required=True, help='thư mục tập DE nguồn (chỉ đọc)')
    ap.add_argument('--out', required=True, help='thư mục xuất tạm ngoài repo DE')
    ap.add_argument('--allow-unsigned', action='store_true', help='cho phép xuất khi chưa có qa/signoff.json (chỉ khi test)')
    ap.add_argument('--upload-drive', action='store_true', help='đẩy lên Drive 00_Space_Studio_Shared/handoff_packs bằng rclone copy')
    ap.add_argument('--drive-base', default='youtube-drive:00_Space_Studio_Shared/handoff_packs')
    ap.add_argument('--cleanup-local', action='store_true', help='xóa gói tạm local sau khi đẩy Drive và đối chiếu MD5 xong')
    a = ap.parse_args()
    res = export_handoff_pack(Path(a.src_ep), Path(a.out), allow_unsigned=a.allow_unsigned,
                              upload_drive=a.upload_drive, drive_base=a.drive_base, cleanup_local=a.cleanup_local)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
