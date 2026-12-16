"""Quyền người chạy máy theo bước & cổng chuẩn gọi Claude Code `claude -p` (luồng v5 / v5.4; core/runner_perms.yaml).

  .venv/bin/python core/scripts/runner.py settings dung --for agy        # JSON cho `agy --settings` (Gemini worker, chỉ đọc git)
  .venv/bin/python core/scripts/runner.py settings dung --for claude     # JSON permissions cho Sonnet 5.5 (Bash(...:*))
  .venv/bin/python core/scripts/runner.py codex tu_lieu                  # cờ codex exec khi phải lui: ghi .git + mạng
  .venv/bin/python core/scripts/runner.py cmd giong --ep E006 [--skip 1] -- "<lời giao việc>"   # lệnh đầy đủ cho người chạy máy của bước
  .venv/bin/python core/scripts/runner.py claude --ep E011 --session ke-hoach-chuong --chapter ch01,ch02 -- "<lời giao việc>"
  .venv/bin/python core/scripts/runner.py check                           # mọi script trong danh sách có thật, mọi bước roles_v5 có danh sách

V1 v5.4 (Sếp chốt 2026-12-13, áp từ E011+):
- Cổng chuẩn `runner.py claude` ép mặc định `--max-turns 35` (bỏ mức 25 từng cắt ngang 6 phiên Opus ở E010),
  tắt MCP không cần thiết bằng `--strict-mcp-config --mcp-config '{"mcpServers":{}}'` (trừ khi truyền `--mcp-config`),
  từ chối chạy nếu gom > 2 chương cho 1 phiên Opus, và tự nhận diện lỗi `weekly limit` / `rate limit` tuần từ stdout/stderr
  để thoát với mã riêng `WEEKLY_LIMIT_EXIT=75` kèm hướng dẫn dừng sạch checkpoint báo Sếp (TUYỆT ĐỐI không tự đổi model).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import roles
import rz

P = rz.load_yaml(rz.CORE / 'runner_perms.yaml') or {}
EMPTY_MCP = '{"mcpServers":{}}'
VIDIQ_MCP_STEPS = {'thumbnail'}  # chỉ bước cần vidIQ MCP mới giữ MCP khi người chạy máy là Sonnet
WEEKLY_LIMIT_EXIT = 75  # EX_TEMPFAIL: chạm giới hạn tuần Claude — dừng sạch checkpoint, báo Sếp, TUYỆT ĐỐI không tự đổi model
OPUS_BUDGET_EXIT = 76   # v1.2.0: chạm trần cứng quỹ lượt gọi Opus mỗi tập (mặc định 600 lượt) — dừng cứng can_sep báo Sếp
WEEKLY_LIMIT_PATS = (
    re.compile(r'weekly\s+(?:usage\s+)?limit', re.I),
    re.compile(r"you(?:'ve| have)\s+hit\s+your\s+(?:weekly\s+)?limit", re.I),
    re.compile(r'(?:usage|quota|rate)\s+limit.*?(?:week|resets?\b)', re.I),
    re.compile(r'out\s+of\s+extra\s+usage', re.I),
    re.compile(r'hit\s+your\s+limit\s*[·\-–,:]?\s*resets?', re.I),
)
RESET_HINT_PAT = re.compile(r'(resets?\s+[^\n.;]{3,80})', re.I)
CHAPTER_LIST_PAT = re.compile(r'(?:--chapter(?:s)?\s+|chương\s+)((?:ch\d\d\s*[,/+&]\s*){2,}ch\d\d)', re.I)


def _v54_claude_cfg() -> dict:
    return (rz.CFG.get('v54') or {}).get('claude_runner') or {}


def _max_chapters_per_session() -> int:
    v54_pb = (rz.CFG.get('v54') or {}).get('pack_batch') or {}
    v53 = rz.CFG.get('v53') or {}
    return int(v54_pb.get('max_chapters', v53.get('max_chapters_per_session', 2)))


def detect_weekly_limit(text: str) -> dict | None:
    """Nhận diện lỗi weekly limit / quota tuần Claude từ stdout/stderr của `claude -p`. Trả None nếu không khớp."""
    if not text:
        return None
    for pat in WEEKLY_LIMIT_PATS:
        m = pat.search(text)
        if m:
            rm = RESET_HINT_PAT.search(text)
            return {'matched': m.group(0), 'reset_hint': rm.group(1).strip() if rm else ''}
    return None


def validate_opus_chapters(chapters: str = '', prompt: str = '') -> list[str]:
    """Chặn gom > 2 chương cho 1 phiên Opus (V1 v5.4 / v5.3)."""
    lim = _max_chapters_per_session()
    chs = [c.strip() for c in str(chapters or '').split(',') if c.strip()]
    if len(chs) > lim:
        sys.exit(f'CHẶN V1 (v5.4): 1 phiên Opus chỉ nhận tối đa {lim} chương (đang truyền {len(chs)}: {", ".join(chs)}).')
    if prompt:
        m = CHAPTER_LIST_PAT.search(prompt)
        if m:
            found = re.findall(r'ch\d\d', m.group(1), re.I)
            uniq = list(dict.fromkeys(x.lower() for x in found))
            if len(uniq) > lim:
                sys.exit(f'CHẶN V1 (v5.4): prompt yêu cầu gom {len(uniq)} chương ({", ".join(uniq)}) > tối đa {lim} chương/phiên Opus.')
    return chs


def claude_cmd(prompt: str, model: str = '', effort: str = '', max_turns: int | None = None,
               mcp_config: str = '', settings: dict | None = None, chapters: str = '',
               enforce_opus_chapters: bool = True, allow_mcp: bool = False) -> list[str]:
    """Dựng lệnh `claude -p` chuẩn v5.4: mặc định --max-turns 35, --strict-mcp-config (rỗng nếu không cần MCP),
    chặn > 2 chương/phiên Opus (`enforce_opus_chapters=True`), tuyệt đối không gắn --fallback-model."""
    if enforce_opus_chapters:
        validate_opus_chapters(chapters, prompt)
    cc = _v54_claude_cfg()
    turns = int(max_turns if max_turns is not None else cc.get('max_turns', 35))
    if turns < 1 or turns > 35:
        sys.exit(f'CHẶN V1 (v5.4): --max-turns={turns} ngoài khoảng [1, 35] (mặc định chuẩn 35, luật chống nổ ngữ cảnh ≤ 35).')
    m = model or rz.CFG['models']['claude_opus']
    eff = effort or 'medium'
    args = ['claude', '--model', m, '--effort', eff, '--max-turns', str(turns)]
    if mcp_config:
        args += ['--strict-mcp-config', '--mcp-config', mcp_config]
    elif not allow_mcp and cc.get('strict_mcp_empty', True):
        args += ['--strict-mcp-config', '--mcp-config', EMPTY_MCP]
    if settings is not None:
        args += ['--settings', json.dumps(settings, ensure_ascii=False)]
    args += ['-p', prompt]
    return args


def write_weekly_limit_checkpoint(ep: Path | None, info: dict, session: str = '', chapters: str = '') -> Path | None:
    """Ghi checkpoint dừng sạch vào HANDOFF.md & log.md khi chạm weekly limit Claude (KHÔNG tự đổi model)."""
    reset = info.get('reset_hint') or 'chưa rõ giờ reset (xem thông báo Claude CLI)'
    block = (
        f"\n## CHECKPOINT DỪNG SẠCH — Claude weekly limit ({rz.now()})\n"
        f"- Lý do dừng: chạm giới hạn tuần Claude (`{info.get('matched')}`). **KHÔNG tự chuyển model dự phòng** (luật v5.4).\n"
        f"- Phiên đang dở: `{session or 'claude-p'}`" + (f" · chương `{chapters}`" if chapters else '') + '\n'
        f"- Giờ reset dự kiến: {reset}\n"
        "- Hành động: báo Sếp/MrBeast để Sếp tự duyệt chờ reset hoặc chỉ định model thay thế.\n"
    )
    if ep is not None and ep.exists():
        hf = ep / 'HANDOFF.md'
        prev = hf.read_text(encoding='utf-8') if hf.exists() else f'# HANDOFF {rz.code_of(ep)}\n'
        hf.write_text(prev.rstrip() + '\n' + block, encoding='utf-8')
        rz.log(ep, f"DỪNG SẠCH weekly limit Claude ({session or 'claude'} {chapters}): {info.get('matched')} ({reset}) — không tự đổi model")
        return hf
    hf = rz.ROOT / 'cache' / 'HANDOFF_en_quota.md'
    hf.parent.mkdir(parents=True, exist_ok=True)
    prev = hf.read_text(encoding='utf-8') if hf.exists() else '# HANDOFF EN QUOTA\n'
    hf.write_text(prev.rstrip() + '\n' + block, encoding='utf-8')
    return hf


def _detect_ep_mode(ep: Path | None, mode: str = '') -> str:
    if mode in ('adapt', 'standalone'):
        return mode
    if ep is not None and (Path(ep) / 'adaptation').is_dir():
        return 'adapt'
    return 'standalone'


def check_en_quota_guard(ep: Path | None = None, mode: str = '', session: str = '', chapters: str = '',
                         quota_fn=None) -> tuple[bool, dict | None]:
    """Chốt chặn B4 chạy thực trước MỌI phiên Claude của kênh phụ (priority == 'secondary'):
    quỹ_7_ngày + $140 + đệm_EN ($35 adapt / $60 standalone) <= $1.000. Vượt -> ghi checkpoint sạch & trả (False, eq)."""
    if rz.profile().get('priority') != 'secondary':
        return True, None
    import doctor  # noqa: PLC0415
    q = (quota_fn or doctor.claude_quota)()
    eq = doctor.en_quota_guard(q, mode=_detect_ep_mode(ep, mode))
    if not eq['ok']:
        info = {'matched': f"EN rolling 7-day quota cap (${eq['projected_usd']:,.2f} > ${eq['cap_usd']:,.0f})",
                'reset_hint': f"chờ quỹ 7 ngày giảm dưới ${eq['cap_usd'] - eq['de_reserve_usd'] - eq['en_buffer_usd']:,.0f}"}
        write_weekly_limit_checkpoint(ep, info, session=session, chapters=chapters)
        print(
            f"\n[DỪNG SẠCH — CHỐT BẢO VỆ QUỸ TUẦN EN (mã thoát {WEEKLY_LIMIT_EXIT})]\n"
            f"- {eq['detail']}\n"
            '- TUYỆT ĐỐI KHÔNG tự đổi model thay Opus 5.5 Medium (luật v5.4 + chốt bảo vệ DE).\n',
            file=sys.stderr,
        )
        return False, eq
    return True, eq


def check_opus_turn_budget(ep: Path | None, session: str = '', chapters: str = '',
                           budget_fn=None) -> tuple[bool, dict | None]:
    """Space Studio Core v1.2.0: cảnh báo sớm (>= 400 lượt) và dừng cứng (>= 600 lượt) quỹ lượt gọi Opus của một tập.
    Khi chạm ngưỡng dừng cứng: tự đặt can_sep=true, ghi checkpoint vào HANDOFF.md + log.md và trả (False, info) để thoát mã 76."""
    if ep is None or not (Path(ep) / 'status.yaml').exists():
        return True, None
    if budget_fn is not None:
        ob = budget_fn(ep)
    else:
        import status as _status  # noqa: PLC0415
        ob = _status.opus_turn_budget(ep)
    if ob['level'] == 'STOP':
        msg = (f'opus-budget quá trần {ob["turns"]}/{ob["hard_stop"]} lượt Opus trong 1 tập (v1.2.0) — '
               f'dừng cứng báo Sếp (mở thêm: status.py resume {rz.code_of(ep)} --gate opus-budget --by sep --reason "Sếp quyết <ngày>: ...")')
        rz.set_status(ep, can_sep=True, can_sep_reason=msg, opus_turns_used=ob['turns'])
        hf = Path(ep) / 'HANDOFF.md'
        prev = hf.read_text(encoding='utf-8') if hf.exists() else f'# HANDOFF {rz.code_of(ep)}\n'
        hf.write_text(
            prev.rstrip() + '\n\n'
            f'## DỪNG CỨNG QUỸ LƯỢT OPUS — v1.2.0 ({rz.now()})\n'
            f'- Đã dùng: **{ob["turns"]}/{ob["hard_stop"]}** lượt Opus (ngưỡng cảnh báo {ob["warn"]}, dừng cứng {ob["hard_stop"]}).\n'
            f'- Phiên bị chặn: `{session or "claude-p"}`' + (f' · chương `{chapters}`' if chapters else '') + '\n'
            f'- Hành động: báo Sếp rà nguyên nhân lặp; nếu Sếp cho chạy tiếp: '
            f'`status.py resume {rz.code_of(ep)} --gate opus-budget --by sep --reason "Sếp quyết <ngày>: <lý do>"`\n',
            encoding='utf-8',
        )
        rz.log(ep, f'DỪNG CỨNG quỹ lượt Opus (v1.2.0): {ob["detail"]} (phiên {session or "claude"} {chapters})')
        print(f'\n[DỪNG CỨNG — QUỸ LƯỢT OPUS MỖI TẬP (mã thoát {OPUS_BUDGET_EXIT})]\n- {msg}\n', file=sys.stderr)
        return False, ob
    if ob['level'] == 'WARN':
        print(f'[CẢNH BÁO QUỸ LƯỢT OPUS v1.2.0] {rz.code_of(ep)}: {ob["detail"]} — kiểm tra vòng lặp sớm trước khi chạm trần {ob["hard_stop"]}!',
              file=sys.stderr)
        st = rz.status(ep)
        if not st.get('opus_turns_warned'):
            rz.set_status(ep, opus_turns_warned=True, opus_turns_used=ob['turns'])
            rz.log(ep, f'CẢNH BÁO quỹ lượt Opus (v1.2.0): {ob["detail"]} — rà vòng lặp sớm')
    return True, ob


def _record_opus_session(ep: Path | None, session: str, chapters: str, model: str, max_turns: int, rc: int) -> None:
    """Ghi nhận nhật ký phiên Opus vào qa/opus_turns.jsonl (chỉ để thống kê phiên; lượt thực đo ưu tiên từ claude_tokens)."""
    if ep is None or not Path(ep).exists():
        return
    if model != rz.CFG['models']['claude_opus']:
        return
    q = Path(ep) / 'qa'
    q.mkdir(parents=True, exist_ok=True)
    rec = {'ts': rz.now(), 'session': session or 'claude', 'chapters': chapters, 'model': model,
           'max_turns': max_turns, 'turns': 1, 'rc': rc}
    with (q / 'opus_turns.jsonl').open('a', encoding='utf-8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')


def run_claude(prompt: str, ep: Path | None = None, session: str = '', chapters: str = '',
               model: str = '', effort: str = '', max_turns: int | None = None,
               mcp_config: str = '', timeout: int = 1800, runner_fn=None,
               mode: str = '', quota_fn=None, budget_fn=None) -> int:
    """Chạy `claude -p` qua cổng chuẩn v5.4 + v1.2.0; chặn trước bằng opus_turn_budget (mã 76) & en_quota_guard (mã 75),
    và nhận diện weekly limit thoát mã 75 kèm checkpoint, không tự đổi model."""
    if session and not model:
        sp = roles.session_spec(session)
        model = sp['model']
        effort = effort or sp['effort']
    eff_model = model or rz.CFG['models']['claude_opus']
    if eff_model == rz.CFG['models']['claude_opus']:
        ok_b, _ = check_opus_turn_budget(ep, session=session, chapters=chapters, budget_fn=budget_fn)
        if not ok_b:
            return OPUS_BUDGET_EXIT
    ok_q, _ = check_en_quota_guard(ep=ep, mode=mode, session=session, chapters=chapters, quota_fn=quota_fn)
    if not ok_q:
        return WEEKLY_LIMIT_EXIT
    c = claude_cmd(prompt, model=eff_model, effort=effort, max_turns=max_turns, mcp_config=mcp_config, chapters=chapters)
    exec_fn = runner_fn or (lambda argv: subprocess.run(argv, capture_output=True, text=True, timeout=timeout))
    r = exec_fn(c)
    out = getattr(r, 'stdout', '') or ''
    err = getattr(r, 'stderr', '') or ''
    rc = int(getattr(r, 'returncode', 0))
    cc = _v54_claude_cfg()
    used_mt = int(max_turns if max_turns is not None else cc.get('max_turns', 35))
    _record_opus_session(ep, session, chapters, eff_model, used_mt, rc)
    if out:
        print(out, end='' if out.endswith('\n') else '\n')
    if err:
        print(err, file=sys.stderr, end='' if err.endswith('\n') else '\n')
    hit = detect_weekly_limit(out + '\n' + err)
    if hit:
        write_weekly_limit_checkpoint(ep, hit, session=session, chapters=chapters)
        reset = hit.get('reset_hint') or 'xem thông báo Claude'
        print(
            f'\n[DỪNG SẠCH — WEEKLY LIMIT CLAUDE (mã thoát {WEEKLY_LIMIT_EXIT})]\n'
            f'- Phát hiện: {hit["matched"]} ({reset})\n'
            '- Luật v5.4 (Sếp chốt 2026-12-13): TUYỆT ĐỐI KHÔNG tự đổi model dự phòng.\n'
            '- Ghi HANDOFF.md (chương đã xong / đang dở + giờ reset) và báo Sếp để Sếp quyết chờ reset hay đổi model.',
            file=sys.stderr,
        )
        return WEEKLY_LIMIT_EXIT
    return rc


def prefixes(step: str) -> list[str]:
    steps = P.get('steps') or {}
    if step not in steps:
        sys.exit(f'bước "{step}" không có trong core/runner_perms.yaml ({", ".join(steps)})')
    py = P.get('py', '.venv/bin/python core/scripts/')
    out = list(P.get('read') or []) + (list(P.get('media') or []) if step in (P.get('media_steps') or []) else []) + list(steps[step])
    return [x.replace('{py}', py) for x in out]


def agy_settings(step: str) -> dict:
    return {'permissions': {'allow': [f'command({p} *)' for p in prefixes(step)] + [f'command({p})' for p in prefixes(step)]}}


def claude_settings(step: str) -> dict:
    return {'permissions': {'allow': [f'Bash({p}:*)' for p in prefixes(step)], 'deny': ['Bash(git push:*)', 'Bash(git reset --hard:*)']}}


def git_common() -> str:
    try:
        return subprocess.run(['git', '-C', str(rz.ROOT), 'rev-parse', '--path-format=absolute', '--git-common-dir'],
                              capture_output=True, text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return str(rz.ROOT / '.git')


def codex_args(step: str) -> list[str]:
    mr = (rz.CFG.get('roles_v5') or {}).get('machine_runner') or {}
    cx = mr.get('codex') or {}
    base = os.environ.get('NINEROUTER_BASE_URL', 'http://localhost:20128/v1').rstrip('/')
    return ['codex', 'exec', '-m', cx.get('model', rz.CFG['models']['gpt_review']),
            '-c', 'model_provider=ninerouter', '-c', 'model_providers.ninerouter.name=9router',
            '-c', f'model_providers.ninerouter.base_url={base}', '-c', 'model_providers.ninerouter.env_key=NINEROUTER_API_KEY',
            '-c', f"model_reasoning_effort={cx.get('effort', 'medium')}",
            '-s', 'workspace-write', '-c', 'sandbox_workspace_write.network_access=true', '--add-dir', git_common(),
            '--skip-git-repo-check', '-C', str(rz.ROOT)]


def cmd(step: str, skip: int, prompt: str, ep: Path | None = None, mode: str = '',
        quota_fn=None, vidiq_probe_fn=None) -> list[str]:
    r = roles.runner(step, skip)
    m = r['model']
    if m.startswith('gemini-'):
        return ['agy', '--model', m, '--settings', json.dumps(agy_settings(step), ensure_ascii=False), '--mode', 'accept-edits', '-p', prompt]
    if m == rz.CFG['models']['gpt_review']:
        return codex_args(step) + [prompt]
    ok_q, _ = check_en_quota_guard(ep=ep, mode=mode, session=step, quota_fn=quota_fn)
    if not ok_q:
        sys.exit(WEEKLY_LIMIT_EXIT)
    is_opus = m == rz.CFG['models']['claude_opus']
    allow_mcp = (not is_opus and step in VIDIQ_MCP_STEPS)
    if allow_mcp and rz.profile().get('priority') == 'secondary':
        import doctor  # noqa: PLC0415
        v_ok, v_why = doctor.vidiq_en_allowed(need_credits=10, probe_fn=vidiq_probe_fn)
        if not v_ok:
            print(f'CẢNH BÁO vidIQ kênh phụ: {v_why}', file=sys.stderr)
            allow_mcp = False
    return claude_cmd(prompt, model=m, effort=r.get('effort') or 'medium', settings=claude_settings(step),
                      enforce_opus_chapters=is_opus, allow_mcp=allow_mcp)


def check() -> list[str]:
    P_ = []
    py = P.get('py', '.venv/bin/python core/scripts/')
    for st, lst in (P.get('steps') or {}).items():
        for x in lst:
            x = x.replace('{py}', py)
            if x.startswith(py):
                f = rz.ROOT / x[len('.venv/bin/python '):].split()[0]
                if not f.exists():
                    P_.append(f'{st}: {x} (không có file)')
            elif x.startswith(('python3 .agents', '.venv/bin/python .agents', 'uv run')):
                f = rz.ROOT / next(w for w in x.split() if w.startswith('.agents'))
                if not f.exists():
                    P_.append(f'{st}: {x} (không có file)')
            for bad in ('override', 'resume', 'signoff', 'upgrade-core', 'floor', 'git push', 'git commit'):
                if bad in x:
                    P_.append(f'{st}: {x} (người chạy máy không được: {bad})')
    for st in ((rz.CFG.get('roles_v5') or {}).get('steps') or {}):
        if st not in (P.get('steps') or {}):
            P_.append(f'roles_v5.steps.{st}: chưa có danh sách quyền trong core/runner_perms.yaml')
    return P_


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('action', choices=['settings', 'codex', 'cmd', 'check', 'claude'])
    ap.add_argument('step', nargs='?')
    ap.add_argument('--for', dest='who', choices=['agy', 'claude'], default='agy')
    ap.add_argument('--ep', default='')
    ap.add_argument('--skip', type=int, default=0)
    ap.add_argument('--session', default='', help='tên phiên Opus trong roles_v5.opus_sessions (vd ke-hoach-chuong)')
    ap.add_argument('--chapter', default='', help='chương truyền cho phiên Opus (tối đa 2 chương, V1 v5.4)')
    ap.add_argument('--model', default='', help='ghi đè model cho `runner.py claude`')
    ap.add_argument('--effort', default='', help='mức effort cho `runner.py claude` (mặc định medium)')
    ap.add_argument('--max-turns', type=int, default=None, help='số lượt tối đa (mặc định 35 theo V1 v5.4)')
    ap.add_argument('--mcp-config', default='', help='file/JSON MCP khi bước thật sự cần MCP (mặc định tắt sạch MCP)')
    ap.add_argument('--mode', choices=['', 'adapt', 'standalone'], default='', help='chế độ tập EN để tính đệm quỹ tuần Claude ($35/$60)')
    ap.add_argument('--dry-run', action='store_true', help='chỉ in lệnh `claude -p` chuẩn, không chạy')
    ap.add_argument('prompt', nargs='*')
    a = ap.parse_args()
    if a.action == 'check':
        p = check()
        print('\n'.join(p) or 'runner_perms: không có vấn đề')
        sys.exit(1 if p else 0)
    if a.action == 'claude':
        parts = ([a.step] if a.step else []) + list(a.prompt)
        prompt = ' '.join(parts).strip()
        if not prompt:
            sys.exit('runner.py claude cần prompt')
        ep = rz.episode_dir(a.ep) if a.ep else None
        if a.dry_run:
            model = a.model
            effort = a.effort
            if a.session and not model:
                sp = roles.session_spec(a.session)
                model = sp['model']
                effort = effort or sp['effort']
            print(shlex.join(claude_cmd(prompt, model=model, effort=effort, max_turns=a.max_turns,
                                        mcp_config=a.mcp_config, chapters=a.chapter)))
            return
        rc = run_claude(prompt, ep=ep, session=a.session, chapters=a.chapter, model=a.model,
                        effort=a.effort, max_turns=a.max_turns, mcp_config=a.mcp_config, mode=a.mode)
        sys.exit(rc)
    if not a.step:
        sys.exit('cần tên bước (roles_v5.steps / runner_perms.steps)')
    if a.action == 'settings':
        print(json.dumps(agy_settings(a.step) if a.who == 'agy' else claude_settings(a.step), ensure_ascii=False, indent=1))
    elif a.action == 'codex':
        print(shlex.join(codex_args(a.step)))
    else:
        ep = rz.episode_dir(a.ep) if a.ep else None
        prompt = ' '.join(a.prompt) or f'Bước {a.step} của tập {a.ep}: đọc HANDOFF.md và skill của bước, chỉ làm việc máy (4.4).'
        print(shlex.join(cmd(a.step, a.skip, prompt, ep=ep, mode=a.mode)))


if __name__ == '__main__':
    main()
