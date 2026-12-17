"""Phân vai model v5 (Sếp chốt 2026-12-07; research/model-roles-v5.md mục 4.2, 11; docs/pipeline.md mục 12): đọc core/config.yaml
khối roles_v5 thay cho model gán cứng trong từng script. Tập trước roles_v5.from (E004, E005) giữ cách cũ (luật cứng 16).

  .venv/bin/python core/scripts/roles.py show [E006]                 # bảng vai của tập (hoặc của luồng hiện hành)
  .venv/bin/python core/scripts/roles.py runner dung [--skip 1]      # người chạy máy của bước (--skip n: sau n lần lui)
  .venv/bin/python core/scripts/roles.py orchestrator brief [--vidiq] [--gemini-down]
  .venv/bin/python core/scripts/roles.py check                       # bước nào không còn người chạy máy khác người chấm

Luật máy giữ (không quyết nội dung): người chạy máy và người điều phối của một bước luôn khác model với mọi người chấm của bước đó;
Neon High chỉ chấm (không bao giờ có trong chuỗi chạy máy); Opus không có trong chuỗi chạy máy (Opus quyết nội dung, phiên riêng).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import rz

R = rz.CFG.get('roles_v5') or {}
V53 = rz.CFG.get('v53') or {}
V54 = rz.CFG.get('v54') or {}
M = rz.CFG['models']
NEVER_RUN = {M['gemini_high'], M['claude_opus']}  # Neon High chỉ chấm; Opus chỉ quyết nội dung (phiên riêng)
CORE_OPUS_V53 = (
    'loc-de', 'dong-goi', 'brief', 'viet-kich-ban', 'sua-kich-ban',
    'bang-phu', 'ke-hoach-chuong', 'minh-hoa', 'sua-noi-dung', 'thumbnail', 'chot',
)


def applies(ep: Path | None) -> bool:
    """True nếu tập chạy theo phân vai v5. Việc không gắn tập (quét sóng, lọc đề) theo luồng hiện hành: v5."""
    if ep is None:
        return True
    if (rz.status(ep) or {}).get('phan_vai') == 'v5':  # ngoại lệ theo tập: status.py phan-vai (MrBeast/Sếp quyết)
        return True
    return rz.ep_num(ep) >= int(R.get('from', 6)) or rz.ep_num(ep) >= 900  # E9xx: tập giả để thử


def step_cfg(step: str) -> dict:
    steps = R.get('steps') or {}
    if step not in steps:
        sys.exit(f'bước "{step}" không có trong roles_v5.steps ({", ".join(steps)})')
    return steps[step]


def authors(step: str) -> list[str]:
    """Tác giả nội dung của bước (nếu tách bạch khỏi runner cơ học, vd bước dung: Opus 5.5 Medium)."""
    return list(step_cfg(step).get('authors') or [])


def mechanical_runner_ok(step: str) -> list[str]:
    """Model được phép chạy lệnh máy cơ học (render.py, frame_check.py...) dù trùng model người chấm phiên cách ly agy,
    chỉ hợp lệ khi bước khai rõ authors khác model (Điều 8 v1.6.0: tác giả nội dung không tự chấm)."""
    return list(step_cfg(step).get('mechanical_runner_ok') or [])


def graders(step: str) -> list[str]:
    return list(step_cfg(step).get('graders') or [])


def chain(step: str) -> list[str]:
    """Chuỗi người chạy máy của bước: chuỗi chung (hoặc chuỗi riêng như thumbnail) trừ người chấm của bước
    (trừ model được khai mechanical_runner_ok khi tác giả nội dung là model khác) và trừ Neon High/Opus."""
    mr = R.get('machine_runner') or {}
    base = mr.get(step_cfg(step).get('chain') or 'chain') or []
    mech_ok = set(mechanical_runner_ok(step))
    bad = (set(graders(step)) - mech_ok) | NEVER_RUN
    return [m for m in base if m not in bad]


def effort_of(model: str) -> str:
    """Mức của người chạy máy: Codex theo machine_runner.codex.effort, Sonnet theo efforts.sonnet, Gemini theo tên model."""
    mr = R.get('machine_runner') or {}
    if model == (mr.get('codex') or {}).get('model'):
        return str((mr.get('codex') or {}).get('effort', 'medium'))
    if model == M['claude_sonnet']:
        return str((R.get('efforts') or {}).get('sonnet', 'medium'))
    if model.startswith('gemini-'):
        return 'theo tên model'
    return 'medium'


def runner(step: str, skip: int = 0) -> dict:
    """Người chạy máy thứ (skip+1) của bước. skip = số lần đã lui (hỏng 2 lần cùng việc thì lui một bậc, ghi log.md)."""
    c = chain(step)
    if not c:
        sys.exit(f'bước {step}: không còn người chạy máy nào khác người chấm ({graders(step)}); báo MrBeast')
    if skip >= len(c):
        sys.exit(f'bước {step}: đã lui hết chuỗi ({" → ".join(c)}); báo MrBeast')
    m = c[skip]
    return {'step': step, 'model': m, 'effort': effort_of(m), 'chain': c, 'skip': skip}


def orchestrator(step: str | None = None, vidiq: bool = False, gemini_down: bool = False) -> dict:
    """Điều phối tập (v5.3): bắt buộc mở worker trên Antigravity (Gemini 4 Neon Medium); cấm mở 1 phiên dài Claude Sonnet/Opus
    điều phối xuyên suốt tập. Sonnet chỉ dùng đơn bước ngắn khi bước cần vidIQ hoặc Gemini hết hạn mức/chấm chính bước đó."""
    o = R.get('orchestrator') or {}
    d, fb = o.get('default') or {}, o.get('fallback') or {}
    why = ''
    if vidiq:
        why = 'đơn bước ngắn cần vidIQ (vidIQ chỉ nối vào Claude; không mở phiên dài điều phối cả tập)'
    elif gemini_down:
        why = 'đơn bước ngắn do Gemini hết hạn mức hoặc hỏng 2 lần cùng việc'
    elif step and d.get('model') in (set(graders(step)) - set(mechanical_runner_ok(step))):
        why = f'đơn bước ngắn vì {d.get("model")} là người chấm của bước {step}'
    pick = fb if why else d
    return {'model': pick.get('model'), 'effort': pick.get('effort', 'medium'),
            'agent': pick.get('agent', 'claude-short' if why else 'antigravity'),
            'forbid_long_claude': bool(o.get('forbid_long_claude', True)),
            'why': why or 'mặc định (worker Antigravity)'}


def gemini_model(role: str, ep: Path | None, legacy: str) -> str:
    """Model của vai gemini_run.py: tập v5 đọc roles_v5.gemini_roles; tập cũ giữ model của bảng ROLES (legacy)."""
    if not applies(ep):
        return legacy
    key = (R.get('gemini_roles') or {}).get(role)
    if not key:
        return legacy
    return M.get(key, key)


def gpt(ep: Path | None = None) -> tuple[str, str]:
    """(model, effort) của GPT soi hình."""
    if ep is not None and not applies(ep):
        return M['gpt_review'], 'medium'
    return M['gpt_review'], str((R.get('efforts') or {}).get('gpt_review', 'medium'))


def fallback_review_chain(ep: Path | None = None) -> list[str]:
    """F2 v5.2 (v1.6.0 hạ xuống gemini-4-neon-medium): chuỗi dự phòng cho vai soi hình/kiểm chéo (cx/gpt-6.2-sol → gemini-4-neon-medium).
    Áp từ v52.from (E008); tập trước E008 giữ nguyên 1 model chính (không tự chuyển)."""
    primary = gpt(ep)[0]
    if ep is not None and not rz.v52(ep):
        return [primary]
    raw = list((rz.CFG.get('v52') or {}).get('fallback_review') or [primary, M['gemini_med']])
    return raw if raw else [primary]


def fallback_review_model(ep: Path | None = None) -> str | None:
    """Model dự phòng khi model soi hình chính (cx/gpt-6.2-sol) lỗi 2 lần liên tiếp, hoặc None nếu không có."""
    c = fallback_review_chain(ep)
    return c[1] if len(c) > 1 else None


def image_model(ep: Path | None = None) -> str:
    if ep is not None and not applies(ep):
        return M['image']
    return str((R.get('image_gen') or {}).get('model') or M['image'])


def opus_effort(session: str) -> str:
    s = R.get('opus_sessions') or {}
    if session not in s:
        sys.exit(f'phiên Opus "{session}" không có trong roles_v5.opus_sessions ({", ".join(s)})')
    return str(s[session])


def session_spec(session: str) -> dict:
    """Thông tin model + effort của một phiên gói pack.py (v5.3: 11 vai sáng tạo cốt lõi cố định Opus 5.5 Medium)."""
    os_ = R.get('opus_sessions') or {}
    if session in os_:
        return {'session': session, 'model': M['claude_opus'], 'effort': str(os_[session]), 'source': 'roles_v5.opus_sessions', 'step': ''}
    ns = R.get('neon_sessions') or {}
    if session in ns:
        c = ns[session] or {}
        return {'session': session, 'model': str(c.get('model', M['gemini_med'])), 'effort': str(c.get('effort', 'medium')),
                'source': 'roles_v5.neon_sessions', 'step': str(c.get('step', ''))}
    all_k = list(os_) + list(ns)
    sys.exit(f'phiên "{session}" không có trong roles_v5.opus_sessions / neon_sessions ({", ".join(all_k)})')


def check() -> list[str]:
    """Vấn đề cấu hình: bước không còn người chạy máy, người chạy máy trùng người chấm, Neon High/Opus trong chuỗi,
    phiên pack.py (11 vai Opus 5.5 Medium cố định v5.3) trùng khóa hoặc vi phạm Điều 8, điều phối Antigravity và ngưỡng v5.3."""
    P = []
    steps = R.get('steps') or {}
    for st in steps:
        c = chain(st)
        mech_ok = set(mechanical_runner_ok(st))
        auth = set(authors(st))
        gr = set(graders(st))
        if not c:
            P.append(f'bước {st}: không còn người chạy máy khác người chấm')
        if mech_ok & NEVER_RUN:
            P.append(f'bước {st}: mechanical_runner_ok chứa {mech_ok & NEVER_RUN} (Neon High chỉ chấm, Opus chỉ quyết nội dung)')
        if mech_ok and not auth:
            P.append(f'bước {st}: khai mechanical_runner_ok nhưng thiếu authors (tác giả nội dung) để giữ sạch Điều 8')
        if auth & gr:
            P.append(f'bước {st}: tác giả nội dung trùng người chấm ({auth & gr}, vi phạm Điều 8)')
        if mech_ok & auth:
            P.append(f'bước {st}: mechanical_runner_ok trùng tác giả nội dung ({mech_ok & auth}, vi phạm Điều 8)')
        if set(c) & (gr - mech_ok):
            P.append(f'bước {st}: người chạy máy trùng người chấm')
    for k in ('chain', 'thumbnail_chain'):
        bad = set((R.get('machine_runner') or {}).get(k) or []) & NEVER_RUN
        if bad:
            P.append(f'machine_runner.{k} có {bad} (Neon High chỉ chấm, Opus chỉ quyết nội dung)')
    for role, key in (R.get('gemini_roles') or {}).items():
        if key not in M:
            P.append(f'gemini_roles.{role}: khóa models "{key}" không có')
    os_ = R.get('opus_sessions') or {}
    ns = R.get('neon_sessions') or {}
    dup = set(os_) & set(ns)
    if dup:
        P.append(f'opus_sessions và neon_sessions trùng phiên: {sorted(dup)}')
    miss_opus = [k for k in CORE_OPUS_V53 if k not in os_]
    if miss_opus:
        P.append(f'opus_sessions thiếu vai sáng tạo cốt lõi v5.3: {miss_opus}')
    for k, v in os_.items():
        if str(v) == 'high':
            P.append(f'opus_sessions.{k}: mức high (v5.3 cố định toàn bộ 11 vai Opus về medium)')
    if (R.get('efforts') or {}).get('opus', {}).get('high'):
        P.append('efforts.opus.high còn phần tử (v5.3 cố định toàn bộ Opus về medium)')
    orch_d = (R.get('orchestrator') or {}).get('default') or {}
    if orch_d.get('model') != M['gemini_med']:
        P.append(f'orchestrator.default.model phải là {M["gemini_med"]} (v5.3)')
    if orch_d.get('agent') != 'antigravity':
        P.append('orchestrator.default.agent phải là antigravity (v5.3: cấm mở 1 phiên dài Claude điều phối tập)')
    if int(V53.get('max_turns_per_session', 999)) > 35:
        P.append(f'v53.max_turns_per_session = {V53.get("max_turns_per_session")} (> 35, luật cứng chống nổ ngữ cảnh)')
    if int(V53.get('max_chapters_per_session', 99)) > 2:
        P.append(f'v53.max_chapters_per_session = {V53.get("max_chapters_per_session")} (> 2)')
    if int(V53.get('asset_retry_max', 99)) > 2:
        P.append(f'v53.asset_retry_max = {V53.get("asset_retry_max")} (> 2)')
    if int(V53.get('sheet_retry_max', 99)) > 2:
        P.append(f'v53.sheet_retry_max = {V53.get("sheet_retry_max")} (> 2)')
    if V54:
        if V54.get('no_auto_fallback_on_weekly_limit') is not True:
            P.append('v54.no_auto_fallback_on_weekly_limit phải là true (Sếp chốt 2026-12-13: cấm tự đổi model dự phòng khi chạm weekly limit Claude)')
        if V54.get('ban_dich_model') != M['gemini_low']:
            P.append(f'v54.ban_dich_model phải là {M["gemini_low"]} (Neon Low / "Neon Light")')
        if (R.get('gemini_roles') or {}).get('ban-dich') != 'gemini_low':
            P.append('roles_v5.gemini_roles.ban-dich phải trỏ tới gemini_low')
    for k, cfg in ns.items():
        m = (cfg or {}).get('model', '')
        st = (cfg or {}).get('step', '')
        if not m:
            P.append(f'neon_sessions.{k}: thiếu model')
        elif m == M['gemini_high']:
            P.append(f'neon_sessions.{k}: {m} chỉ chấm, không làm phiên (Điều 8)')
        if not st or st not in steps:
            P.append(f'neon_sessions.{k}: step "{st}" không có trong roles_v5.steps')
        elif m in graders(st):
            P.append(f'neon_sessions.{k}: model {m} trùng người chấm bước {st} (vi phạm Điều 8)')
    return P


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['show', 'runner', 'orchestrator', 'check'])
    ap.add_argument('arg', nargs='?')
    ap.add_argument('--skip', type=int, default=0)
    ap.add_argument('--vidiq', action='store_true')
    ap.add_argument('--gemini-down', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'runner':
        r = runner(a.arg or 'giao_kho', a.skip)
        print(f"{r['model']} ({r['effort']}); chuỗi {' → '.join(r['chain'])}")
    elif a.cmd == 'orchestrator':
        o = orchestrator(a.arg, a.vidiq, a.gemini_down)
        print(f"{o['model']} ({o['effort']}): {o['why']}")
    elif a.cmd == 'check':
        P = check()
        print('\n'.join(P) or 'roles_v5: không có vấn đề')
        sys.exit(1 if P else 0)
    else:
        ep = rz.episode_dir(a.arg) if a.arg else None
        if ep is not None and not applies(ep):
            print(f'{ep.name}: trước roles_v5.from ({R.get("from")}), giữ phân vai cũ (luật cứng 16)')
            return
        print(f"Điều phối: {orchestrator()['model']} (mặc định); dự phòng {orchestrator(vidiq=True)['model']}")
        for st in (R.get('steps') or {}):
            print(f"  {st:<10} chạy máy {' → '.join(chain(st)) or '-':<60} chấm {', '.join(graders(st)) or '-'}")
        print(f"GPT soi: {' / '.join(gpt(ep))}; ảnh AI: {image_model(ep)}")
        print('Opus: ' + ', '.join(f'{k} {v}' for k, v in (R.get('opus_sessions') or {}).items()))
        if R.get('neon_sessions'):
            print('Neon (pack): ' + ', '.join(f"{k} {v.get('model')}/{v.get('effort', 'medium')}" for k, v in (R.get('neon_sessions') or {}).items()))


if __name__ == '__main__':
    main()
