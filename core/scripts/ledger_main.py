"""Đưa sổ chung của một tập lên main ngay sau giao kho (tổng kết E001-E005, A7).

Mỗi tập chạy trên nhánh riêng (luật cứng 16), nên sổ chung ghi ở nhánh tập (docs/kho.md, docs/footage-used.tsv,
docs/music-used.tsv, research/so-dong-goi.md, dòng mới của docs/error-log.md) không tới main cho tới khi có người gộp tay;
tập sau mở từ main thì thiếu dòng (máy lọc trùng tư liệu, xoay vòng tiêu đề/thumbnail đọc sai). Script này mở một worktree
tạm từ origin/main, chép đúng các dòng của tập (không gộp cả nhánh, không đụng core/), commit và push main.

  .venv/bin/python core/scripts/ledger_main.py E006            # chạy thử: in các dòng sẽ đổi
  .venv/bin/python core/scripts/ledger_main.py E006 --push     # commit + push main (MrBeast cho push main Raumfahrt)
  --src <thư mục repo>  lấy sổ từ worktree khác (mặc định: worktree hiện tại)

Dòng sổ lỗi trùng số nhưng khác lỗi ở main (vd nhánh E005 ghi 88 khi main đã có 88): tự đánh số lại sang số trống tiếp theo
(errlog.py tính trên main + mọi nhánh ep/*), in "cũ → mới" và ghi log.md của tập; nhánh tập giữ số cũ, errlog.py check coi là đã giải.
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import rz

def _rel_ledger(key: str, default: str) -> str:
    p = rz.ledger_path(key, default)
    return str(p.relative_to(rz.ROOT)) if p.is_relative_to(rz.ROOT) else default


def _rel_lexicon() -> list[tuple[str, str]]:
    lp = rz.lexicon_path()
    lhp = rz.lexicon_heard_path()
    l_rel = str(lp.relative_to(rz.ROOT)) if lp.is_relative_to(rz.ROOT) else 'core/lexicon.yaml'
    lh_rel = str(lhp.relative_to(rz.ROOT)) if lhp.is_relative_to(rz.ROOT) else 'core/lexicon-heard.yaml'
    return [(l_rel, 'entries'), (l_rel, 'regex_entries'), (lh_rel, 'terms')]


TSV = [_rel_ledger('footage_used', 'docs/footage-used.tsv'), _rel_ledger('music_used', 'docs/music-used.tsv')]
TABLE = [_rel_ledger('kho', 'docs/kho.md'), _rel_ledger('so_dong_goi', 'research/so-dong-goi.md')]
ERRLOG = _rel_ledger('error_log', 'docs/error-log.md')
LEXICON = _rel_lexicon()  # F7 v5.2 + v5.4 + Profile Contract: đọc từ studio-profile.yaml


def git(*args, cwd=None, check=True):
    r = subprocess.run(['git', *args], cwd=cwd or rz.ROOT, capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f'git {" ".join(args)} lỗi: {r.stderr[-400:]}')
    return r


def merge_tsv(src: str, dst: str, code: str) -> str:
    s, d = src.splitlines(), dst.splitlines()
    if not s:
        return dst
    head = d[0] if d else s[0]
    keep = [l for l in d[1:] if l.split('\t', 1)[0] != code]
    mine = [l for l in s[1:] if l.split('\t', 1)[0] == code]
    nl = '\r\n' if '\r\n' in (dst or src) else '\n'  # footage-used.tsv do csv ghi, xuống dòng CRLF
    return nl.join([head, *keep, *mine]) + nl


def merge_table(src: str, dst: str, code: str) -> str:
    """Thay các dòng bảng bắt đầu bằng `| <mã> |` ở main bằng dòng của tập; chưa có thì chèn sau dòng `| E…` cuối của bảng đầu."""
    pat = re.compile(rf'^\|\s*{re.escape(code)}\s*\|')
    mine = [l for l in src.splitlines() if pat.match(l)]
    if not mine:
        return dst
    d = dst.splitlines()
    idx = [i for i, l in enumerate(d) if pat.match(l)]
    if idx:
        d = d[:idx[0]] + mine + [l for i, l in enumerate(d[idx[0]:], idx[0]) if i not in idx]
    else:
        rows = [i for i, l in enumerate(d) if re.match(r'^\|\s*E\d{3}\s*\|', l)]
        at = rows[-1] + 1 if rows else len(d)
        d = d[:at] + mine + d[at:]
    return '\n'.join(d) + '\n'


def merge_errlog(src: str, dst: str, code: str = '', taken: set | None = None) -> tuple[str, list[str]]:
    """Thêm dòng sổ lỗi mới của tập vào main. Dòng đã có trên main (trùng cột 3 Tập/nguồn, ở số nào cũng vậy) thì bỏ qua. Trùng số
    nhưng khác lỗi (nhánh tập ghi số mà main đã dùng; E005 dòng 88) và dòng nhắc tập này: ĐÁNH SỐ LẠI sang số trống tiếp theo
    (tính cả số các nhánh khác đang giữ, `taken`), trả danh sách "cũ → mới" để ghi log. Dòng trùng số của tập khác: main mới hơn."""
    import errlog  # noqa: PLC0415
    num = re.compile(r'^\|\s*(\d+[a-z]?)\s*\|')
    have = {m.group(1): l for l in dst.splitlines() if (m := num.match(l))}
    main_keys = {errlog.key(w) for rs in errlog.rows(dst).values() for _, w, _ in rs}
    used = {int(re.match(r'\d+', n).group()) for n in have} | set(taken or ()) | set(errlog.rows(src))  # số mới không đè số nhánh đang thêm
    new, renum = [], []
    for n, rs in sorted(errlog.rows(src).items()):
        for suf, w, l in rs:
            k, tag = errlog.key(w), f'{n}{suf}'
            if k in main_keys:
                continue
            if tag not in have:
                new.append(l)
                main_keys.add(k)
                used.add(n)
                continue
            if code and code not in l:
                continue
            nn = max(used) + 1
            used.add(nn)
            new.append(num.sub(f'| {nn} |', l, count=1))
            main_keys.add(k)
            renum.append(f'{tag} → {nn}: {w[:80]}')
    if not new:
        return dst, renum
    d = dst.splitlines()
    last = max(i for i, l in enumerate(d) if num.match(l))
    return '\n'.join(d[:last + 1] + new + d[last + 1:]) + '\n', renum


def merge_lexicon(src: str, dst: str, section: str) -> tuple[str, list[str]]:
    """F7 v5.2 + v5.4: gộp core/lexicon.yaml (entries, regex_entries) và core/lexicon-heard.yaml (terms) theo khóa vào main.
    - Khóa mới ở nhánh tập: chèn vào cuối ĐÚNG khối `section:` của main (ngay trước top-level key kế tiếp như `regex_entries:`,
      giữ nguyên chú thích và định dạng cũ của main).
    - Khóa đã có ở main với cùng giá trị (entries/regex_entries: giá trị; terms: ô say): bỏ qua.
    - Khóa trùng nhưng KHÁC giá trị: KHÔNG ghi đè main, trả danh sách cảnh báo xung đột để báo MrBeast."""
    import yaml  # noqa: PLC0415
    s_map = (yaml.safe_load(src) or {}).get(section) or {}
    d_map = (yaml.safe_load(dst) or {}).get(section) or {}
    if not isinstance(s_map, dict):
        return dst, []
    if not isinstance(d_map, dict):
        d_map = {}
    # tìm dòng gốc cho từng khóa CHỈ trong đúng khối `section:` của src để giữ chú thích nếu là một dòng
    top_re = re.compile(r'^([^\s#][^:]*):')
    key_re = re.compile(r'^  (\'[^\']*\'|"[^"]*"|[^#\s][^:]*?):\s+(.*)$')
    src_lines = {}
    in_sec = False
    for l in src.splitlines():
        tm = top_re.match(l)
        if tm:
            in_sec = tm.group(1).strip().strip("'\"") == section
            continue
        if not in_sec:
            continue
        m = key_re.match(l)
        if m:
            k_raw = m.group(1).strip().strip("'\"")
            src_lines[k_raw] = l
    add_lines, conflicts = [], []
    for k, v in s_map.items():
        ks = str(k)
        if ks in d_map:
            dv = d_map[ks]
            if section == 'terms':
                sv_say = (v or {}).get('say') if isinstance(v, dict) else v
                dv_say = (dv or {}).get('say') if isinstance(dv, dict) else dv
                if sv_say != dv_say:
                    conflicts.append(f'{section}.{ks}: main say={dv_say!r} ≠ nhánh say={sv_say!r} (giữ main, báo MrBeast)')
            else:
                if str(dv) != str(v):
                    conflicts.append(f'{section}.{ks}: main={dv!r} ≠ nhánh={v!r} (giữ main, báo MrBeast)')
            continue
        if ks in src_lines:
            add_lines.append(src_lines[ks])
        else:
            dumped = yaml.safe_dump({ks: v}, allow_unicode=True, sort_keys=False, default_flow_style=(section == 'terms')).strip()
            add_lines.extend('  ' + ln for ln in dumped.splitlines())
    if not add_lines:
        return dst, conflicts
    lines = dst.splitlines()
    sec_start = None
    for i, l in enumerate(lines):
        tm = top_re.match(l)
        if tm and tm.group(1).strip().strip("'\"") == section:
            sec_start = i
            break
    if sec_start is None:
        base = dst.rstrip('\n')
        prefix = (base + '\n\n') if base else ''
        return prefix + f'{section}:\n' + '\n'.join(add_lines) + '\n', conflicts
    if lines[sec_start].strip() == f'{section}: {{}}':
        lines[sec_start] = f'{section}:'
    next_top = len(lines)
    for i in range(sec_start + 1, len(lines)):
        if top_re.match(lines[i]):
            next_top = i
            break
    insert_at = next_top
    while insert_at > sec_start + 1 and (lines[insert_at - 1].strip() == '' or lines[insert_at - 1].startswith('#')):
        insert_at -= 1
    out_lines = lines[:insert_at] + add_lines + lines[insert_at:]
    return '\n'.join(out_lines) + '\n', conflicts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--push', action='store_true')
    ap.add_argument('--src', default='')
    a = ap.parse_args()
    code = a.episode.split('_')[0].upper()
    src_root = Path(a.src).resolve() if a.src else rz.ROOT
    git('fetch', 'origin', 'main')
    tmp = Path(tempfile.mkdtemp(prefix='rz-ledger-'))
    wt = tmp / 'main'
    git('worktree', 'add', '--detach', str(wt), 'origin/main')
    try:
        changed, clashes, lex_conflicts = [], [], []
        tsv_list = [_rel_ledger('footage_used', 'docs/footage-used.tsv'), _rel_ledger('music_used', 'docs/music-used.tsv')]
        table_list = [_rel_ledger('kho', 'docs/kho.md'), _rel_ledger('so_dong_goi', 'research/so-dong-goi.md')]
        errlog_rel = _rel_ledger('error_log', 'docs/error-log.md')
        lex_list = _rel_lexicon()
        for rel in tsv_list + table_list + [errlog_rel]:
            sp, dp = src_root / rel, wt / rel
            if not sp.exists():
                continue
            s, d = sp.read_bytes().decode('utf-8'), dp.read_bytes().decode('utf-8') if dp.exists() else ''  # giữ CRLF
            if rel in tsv_list:
                out = merge_tsv(s, d, code)
            elif rel in table_list:
                out = merge_table(s, d, code)
            else:
                import errlog  # noqa: PLC0415
                taken = {n for t in errlog.sources(src_root).values() for n in errlog.rows(t)}
                out, c = merge_errlog(s, d, code, taken)
                clashes += c
            if out != d:
                dp.parent.mkdir(parents=True, exist_ok=True)
                dp.write_bytes(out.encode('utf-8'))
                if rel not in changed:
                    changed.append(rel)
        for rel, sec in lex_list:
            sp, dp = src_root / rel, wt / rel
            if not sp.exists():
                continue
            s, d = sp.read_bytes().decode('utf-8'), dp.read_bytes().decode('utf-8') if dp.exists() else ''
            out, lc = merge_lexicon(s, d, sec)
            lex_conflicts += lc
            if out != d:
                dp.parent.mkdir(parents=True, exist_ok=True)
                dp.write_bytes(out.encode('utf-8'))
                if rel not in changed:
                    changed.append(rel)
        if clashes:
            print('sổ lỗi: đánh số lại dòng trùng số với main (nhánh tập giữ số cũ):')
            for l in clashes:
                print('  ' + l[:160])
        if lex_conflicts:
            print('CẢNH BÁO F7 từ điển phát âm xung đột khóa (không ghi đè main, báo MrBeast):')
            for l in lex_conflicts:
                print('  ' + l[:160])
        if not changed:
            print(f'{code}: sổ chung trên main đã đủ, không có gì đổi')
            return
        print(git('diff', '--stat', cwd=wt).stdout)
        if not a.push:
            print(git('diff', '-U0', cwd=wt).stdout[:6000])
            print('chạy thử: chưa commit. Thêm --push để commit và push main')
            return
        git('add', *changed, cwd=wt)
        git('commit', '-m', f'Sổ chung {code} lên main sau giao kho: {", ".join(changed)}\n\n'
                             f'Chép đúng dòng của {code} (ledger_main.py, tổng kết E001-E005 A7).'
                             + (('\nSổ lỗi đánh số lại: ' + '; '.join(clashes)) if clashes else ''), cwd=wt)
        for _ in range(3):
            if git('push', 'origin', 'HEAD:main', cwd=wt, check=False).returncode == 0:
                print(f'đã push main: {", ".join(changed)}')
                for ep in (src_root / 'episodes').glob(f'{code}_*'):  # ghi nhật ký tập ở worktree nguồn, chỉ khi tập có log.md
                    if (ep / 'log.md').exists():
                        rz.log(ep, f'ledger_main: sổ chung lên main ({", ".join(changed)})'
                               + (f'; sổ lỗi đánh số lại trên main: {"; ".join(clashes)}' if clashes else ''))
                return
            git('pull', '--rebase', 'origin', 'main', cwd=wt)
        sys.exit('push main lỗi 3 lần: báo MrBeast')
    finally:
        git('worktree', 'remove', '--force', str(wt), check=False)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
