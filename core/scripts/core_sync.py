"""Đồng bộ Bộ Máy Lõi (Vendored Release Snapshot) từ repo `space-studio-core` sang repo kênh.

  .venv/bin/python core/scripts/core_sync.py --from "../space-studio-core" --to v1.0.0-rc1 --target . [--link-runtime] [--dry-run]

Nguyên tắc (Phương án Final v7.0 Phụ lục A):
- KHÔNG dùng git submodule (tránh hỏng git worktree add/remove, ledger_main.py, sigs.code_sha_at).
- Chép bản chụp sạch (`git archive`) của tag/commit chỉ định vào:
    * `<target>/core/` (remotion/, rules/, scripts/, templates/, tests/, tools/, config.defaults.yaml, policy.yaml, runner_perms.yaml, requirements.txt)
    * `<target>/.agents/skills/` (+ đảm bảo nối tắt `<target>/.claude/skills -> ../.agents/skills`)
- LOẠI TRỪ tuyệt đối (không bao giờ ghi đè hoặc xóa): `lexicon*.yaml`, `core/config.yaml`, `core/remotion/node_modules`.
- Ghi `<target>/core/.core-manifest.json` (`tag`, `commit_sha`, `synced_at`, `excluded`, `files_sha256`) để `doctor.py --strict`
  kiểm khớp SHA từng file và cảnh báo nếu tụt sau tag Lõi > 1 phiên bản phụ.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

CORE_DIRS = ('assets', 'remotion', 'rules', 'scripts', 'templates', 'tests', 'tools')
CORE_FILES = ('config.defaults.yaml', 'policy.yaml', 'runner_perms.yaml', 'requirements.txt')
EXCLUDED_NAMES = {'lexicon.yaml', 'lexicon-heard.yaml', 'lexicon-en.yaml', 'lexicon-heard-en.yaml'}


def _is_excluded(rel_path: str) -> bool:
    p = Path(rel_path)
    if p.name in EXCLUDED_NAMES or (p.name.startswith('lexicon') and p.suffix == '.yaml'):
        return True
    if '__pycache__' in p.parts or p.suffix == '.pyc':
        return True
    if 'node_modules' in p.parts:
        return True
    if rel_path in ('core/config.yaml', 'core/.core-manifest.json'):
        return True
    return False


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _git(repo: Path, *args: str) -> str:
    r = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f'git {" ".join(args)} lỗi tại {repo}: {r.stderr.strip()}')
    return r.stdout.strip()


def _archive_map(core_repo: Path, ref: str) -> dict[str, tuple[bytes, int]]:
    """Đọc toàn bộ file mục tiêu từ `git archive <ref>` thành {rel_in_target: (bytes, mode)}."""
    r = subprocess.run(['git', '-C', str(core_repo), 'archive', '--format=tar', ref], capture_output=True)
    if r.returncode != 0:
        sys.exit(f'git archive {ref} lỗi: {r.stderr.decode("utf-8", "ignore").strip()}')
    out: dict[str, tuple[bytes, int]] = {}
    with tarfile.open(fileobj=io.BytesIO(r.stdout), mode='r:') as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            parts = Path(m.name).parts
            if not parts:
                continue
            top = parts[0]
            if top in CORE_DIRS:
                rel = str(Path('core') / m.name)
            elif m.name in CORE_FILES:
                rel = str(Path('core') / m.name)
            elif top == 'skills':
                rel = str(Path('.agents') / m.name)
            else:
                continue
            if _is_excluded(rel):
                continue
            fh = tf.extractfile(m)
            if fh is None:
                continue
            out[rel] = (fh.read(), m.mode)
    return out


def link_runtime(target: Path, dry_run: bool = False) -> list[str]:
    """Nối symlink `.venv` -> `~/.space-studio/runtime/.venv` và `core/remotion/node_modules` -> `~/.space-studio/runtime/nm_<hash>`."""
    actions: list[str] = []
    rt = Path.home() / '.space-studio' / 'runtime'
    venv_src = rt / '.venv'
    venv_dst = target / '.venv'
    if venv_src.exists():
        actions.append(f'.venv -> {venv_src}')
        if not dry_run:
            if venv_dst.is_symlink() or venv_dst.is_file():
                venv_dst.unlink()
            if not venv_dst.exists():
                venv_dst.symlink_to(venv_src)
    plock = target / 'core' / 'remotion' / 'package-lock.json'
    if plock.exists():
        h = hashlib.sha256(plock.read_bytes()).hexdigest()[:12]
        nm_src = rt / f'nm_{h}' / 'node_modules'
        if not nm_src.exists() and (rt / f'nm_{h}').exists():
            nm_src = rt / f'nm_{h}'
        nm_dst = target / 'core' / 'remotion' / 'node_modules'
        if nm_src.exists():
            actions.append(f'core/remotion/node_modules -> {nm_src}')
            if not dry_run:
                if nm_dst.is_symlink() or nm_dst.is_file():
                    nm_dst.unlink()
                elif nm_dst.is_dir():
                    shutil.rmtree(nm_dst)
                nm_dst.symlink_to(nm_src)
        else:
            actions.append(f'CẢNH BÁO: chưa có {nm_src} (chạy npm ci dưới heavy.lock để tạo)')
    return actions


def sync_core(core_repo: Path, ref: str, target: Path, dry_run: bool = False, do_link_runtime: bool = False) -> dict:
    core_repo = core_repo.resolve()
    target = target.resolve()
    if not (core_repo / '.git').exists():
        sys.exit(f'không thấy repo Git space-studio-core tại {core_repo}')
    commit_sha = _git(core_repo, 'rev-parse', f'{ref}^{{commit}}')
    tag_name = ref
    if ref in ('HEAD', 'main') or re_is_sha(ref):
        desc = subprocess.run(['git', '-C', str(core_repo), 'describe', '--tags', '--exact-match', commit_sha],
                              capture_output=True, text=True).stdout.strip()
        tag_name = desc or ref
    wanted = _archive_map(core_repo, commit_sha)
    if not wanted:
        sys.exit(f'không có file lõi nào trong {core_repo}@{ref}')

    # tìm file cũ cần dọn trong các thư mục do Lõi quản lý (trừ ngoại lệ)
    managed_roots = [target / 'core' / d for d in CORE_DIRS] + [target / '.agents' / 'skills']
    stale: list[Path] = []
    for mr in managed_roots:
        if not mr.exists():
            continue
        for p in sorted(mr.rglob('*')):
            if p.is_dir() or p.is_symlink():
                continue
            rel = str(p.relative_to(target))
            if _is_excluded(rel):
                continue
            if rel not in wanted:
                stale.append(p)

    files_sha: dict[str, str] = {}
    written = 0
    for rel, (data, mode) in sorted(wanted.items()):
        files_sha[rel] = _sha256_bytes(data)
        dst = target / rel
        if dry_run:
            if not dst.exists() or dst.read_bytes() != data:
                written += 1
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() or dst.read_bytes() != data:
            dst.write_bytes(data)
            if mode & 0o111:
                os.chmod(dst, mode & 0o777)
            written += 1

    if not dry_run:
        for p in stale:
            p.unlink(missing_ok=True)
        # đảm bảo .claude/skills -> ../.agents/skills
        c_skills = target / '.claude' / 'skills'
        c_skills.parent.mkdir(parents=True, exist_ok=True)
        if c_skills.is_symlink():
            if os.readlink(c_skills) != '../.agents/skills':
                c_skills.unlink()
                c_skills.symlink_to('../.agents/skills')
        elif not c_skills.exists():
            c_skills.symlink_to('../.agents/skills')

    manifest = {
        'tag': tag_name,
        'commit_sha': commit_sha,
        'synced_at': dt.datetime.now().isoformat(timespec='seconds'),
        'source_repo': core_repo.name,
        'excluded': ['lexicon*.yaml', 'core/config.yaml', 'core/remotion/node_modules'],
        'files_count': len(files_sha),
        'files_sha256': files_sha,
    }
    mp = target / 'core' / '.core-manifest.json'
    if not dry_run:
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    rt_links = link_runtime(target, dry_run=dry_run) if do_link_runtime else []
    return {
        'tag': tag_name,
        'commit_sha': commit_sha,
        'files_total': len(files_sha),
        'files_written': written,
        'files_removed': len(stale),
        'runtime_links': rt_links,
        'dry_run': dry_run,
    }


def re_is_sha(ref: str) -> bool:
    return len(ref) >= 7 and all(c in '0123456789abcdef' for c in ref.lower())


def main():
    ap = argparse.ArgumentParser(description='Đồng bộ Vendored Release Snapshot từ space-studio-core sang repo kênh')
    ap.add_argument('--from', dest='src', required=True, help='đường dẫn tới repo space-studio-core')
    ap.add_argument('--to', dest='ref', default='HEAD', help='tag hoặc commit của space-studio-core (vd v1.0.0-rc1)')
    ap.add_argument('--target', default='.', help='thư mục repo kênh đích')
    ap.add_argument('--link-runtime', action='store_true', help='nối symlink .venv và core/remotion/node_modules từ ~/.space-studio/runtime')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    res = sync_core(Path(a.src), a.ref, Path(a.target), dry_run=a.dry_run, do_link_runtime=a.link_runtime)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
