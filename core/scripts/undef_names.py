"""Bắt tên dùng mà không định nghĩa trong core/scripts/*.py (thay pyflakes, máy không cài linter).

  .venv/bin/python core/scripts/undef_names.py            # in tên lạ theo file:dòng; mã thoát 1 nếu có
Chạy thử E990 (audit trước E006): tách card_checks khỏi plan_lint.main để còn biến `cards` ở main, plan_lint chết khi chạy tập
thật; test đơn vị không đi qua main nên không bắt. doctor.py gọi check() và báo như một vấn đề.
Cách làm: symtable của từng hàm; tên được đọc mà là global (không gán trong hàm, không phải tham số) phải có ở cấp module
(gán, import, def, class, global) hoặc là builtin. Không xét `from x import *` (file có thì bỏ qua) và tên trong chuỗi.
"""
from __future__ import annotations

import builtins
import re
import symtable
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXTRA_OK = {'__file__', '__name__', '__doc__', '__spec__', '__builtins__', '__loader__', '__package__', '__path__'}


def _walk(t):
    yield t
    for c in t.get_children():
        yield from _walk(c)


def check_file(p: Path) -> list[str]:
    src = p.read_text(encoding='utf-8')
    if re.search(r'^\s*from\s+\S+\s+import\s+\*', src, re.M):
        return []
    try:
        top = symtable.symtable(src, str(p), 'exec')
    except SyntaxError as e:
        return [f'{p.name}:{e.lineno}: lỗi cú pháp {e.msg}']
    mod = {s.get_name() for s in top.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}
    known = mod | set(dir(builtins)) | EXTRA_OK
    out = []
    for t in _walk(top):
        if t.get_type() == 'module':
            continue
        for s in t.get_symbols():
            if not s.is_referenced() or s.is_assigned() or s.is_parameter() or s.is_imported() or s.is_namespace():
                continue
            n = s.get_name()
            if (s.is_global() or s.is_declared_global()) and n not in known:
                out.append(f'{p.name}:{t.get_lineno()}: hàm {t.get_name()} dùng tên "{n}" không định nghĩa ở đâu')
    return out


def check(paths=None) -> list[str]:
    out = []
    for p in sorted(paths or HERE.glob('*.py')):
        out += check_file(p)
    return out


if __name__ == '__main__':
    P = check([Path(x) for x in sys.argv[1:]] or None)
    print('\n'.join(P) or 'không có tên lạ')
    sys.exit(1 if P else 0)
