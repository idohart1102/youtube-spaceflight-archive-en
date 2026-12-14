"""Tính dòng thời gian của tập từ kịch bản + giọng + tiếng gốc + kế hoạch cảnh (edl.json).

  .venv/bin/python core/scripts/timeline.py E001
Ghi:
  build/timeline.json     vị trí từng đoạn giọng, tiếng gốc, chương, mốc từng từ tuyệt đối
  build/episode.json      dữ liệu cho bộ mẫu Remotion (core/remotion/src/types.ts)
  build/audio_plan.json   kế hoạch trộn âm cho mix_audio.py
  build/cuts.json         danh sách cắt clip cho prep_assets.py
  goi-dang/de.srt         phụ đề CC tiếng Đức (lời đọc + phụ đề tiếng gốc)
  goi-dang/chapters.txt   mốc chương cho mô tả video
  build/scene_ids.json    id cảnh đã từng dùng (không cấp lại)
Id cảnh ổn định (scene_ids.py, sổ lỗi 74): cảnh không đổi giữ id của lần dựng trước dù edl.json sinh lại đánh số khác;
id đổi thì edl.json được ghi lại với id ổn định. --raw-ids: dùng id như edl.json (hành vi cũ).
Chạy nháp (sổ lỗi 78): --plan <edl nháp> (đọc nháp thay edl.json, ngụ ý --draft) hoặc --draft (edl.json đang là nháp): build/ vẫn
ghi để đo, nhưng không ghi lại edl, không đổi bản đồ id của edl chính (build/scene_ids.json 'main', 'seen'). Ghép id luôn ưu tiên
bản đã soi gần nhất của edl chính (qa/scene_map.json), nên trả edl chính về rồi chạy lại thì cảnh không đổi giữ id cũ.

Cú pháp mốc "at" trong edl.json:
  "ch01_2:Knall"        đầu từ đầu tiên trong đoạn ch01_2 bắt đầu bằng "Knall" (không phân biệt hoa thường)
  "ch01_2:Knall#2"      lần xuất hiện thứ 2
  "ch01_2:Knall$"       cuối từ đó
  "ch01_2" / "ch01_2$"  đầu / cuối đoạn
  "o01" / "o01$"        đầu / cuối tiếng gốc o01
  "ch03"                đầu chương ch03 (đoạn giọng đầu tiên của chương)
  "end"                 hết lời (trước màn hình nguồn)
  Thêm "+0.4" hoặc "-0.3" vào cuối để lệch giây (BẮT BUỘC có phần thập phân, vd "+1.0": "Apollo-13" là chữ, không phải lệch 13 giây).
  Số thuần (12.5) là giây tuyệt đối (tránh dùng).
"""
import argparse
import re
import sys

import logo
import rz
import motion_auto
import scene_ids

T = rz.CFG['timeline']
FPS = rz.CFG['render']['fps']



def words_in(tl, st, en, eps=None):
    """Lời đọc rơi vào [st, en). Mốc từ làm tròn tới ms còn mốc cảnh làm tròn về khung gần nhất (grid, lệch tới nửa khung):
    so có dung sai nửa khung, kẻo chữ đầu của cảnh sau lọt vào lời cảnh trước trên ảnh ghép (chạy thử E990; Fable vòng 3:
    dung sai 10 ms cũ không đủ khi lưới làm tròn lên 13 ms)."""
    eps = 0.5 / FPS + 0.001 if eps is None else eps
    return ' '.join(w['w'] for sg in tl['segs'].values() for w in sg['words'] if st - eps <= w['s'] < en - eps)


def v59_marks(x, A, sid):
    """Chú thích kỹ thuật / khung 4 góc v5.9: mốc at, until (neo theo lời như sa bàn) đổi ra giây tuyệt đối."""
    return {**x, **{k: A(x[k], sid) for k in ('at', 'until') if k in x}}


def grid(x, up=False):
    """Đưa mốc giây về lưới khung hình. Mọi đoạn giọng bắt đầu ở khung nguyên và mọi mốc neo cũng làm tròn theo khung,
    nên khi phía trước dời thời gian thì mọi khoảng cách phía sau giữ nguyên tính theo khung: cache cảnh, duyệt ảnh ghép
    và chữ ký chương không đổi (QC vòng 2)."""
    import math
    f = math.ceil(x * FPS - 1e-6) if up else round(x * FPS)
    return round(f / FPS, 6)


def align_script(text, wwords):
    """Gán mốc Whisper cho từng chữ GỐC của kịch bản (phụ đề và mốc neo dùng chữ gốc, không dùng chữ Whisper)."""
    import difflib
    toks = text.split()
    a = [rz.norm_word(t) for t in toks]
    b = [rz.norm_word(w['w']) for w in wwords]
    sm = difflib.SequenceMatcher(a=a, b=b, autojunk=False)
    times = [None] * len(toks)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal':
            for k in range(i2 - i1):
                times[i1 + k] = (wwords[j1 + k]['s'], wwords[j1 + k]['e'])
        elif j2 > j1 and i2 > i1:  # chia đều khoảng thời gian của cụm khác chữ
            s0, e0 = wwords[j1]['s'], wwords[j2 - 1]['e']
            n = i2 - i1
            for k in range(n):
                times[i1 + k] = (s0 + (e0 - s0) * k / n, s0 + (e0 - s0) * (k + 1) / n)
    last = (0.0, 0.0)
    for k in range(len(times)):  # chữ Whisper bỏ sót: lấy mốc chữ trước
        times[k] = times[k] or (last[1], last[1] + 0.05)
        last = times[k]
    return [{'w': t, 's': round(x[0], 3), 'e': round(x[1], 3)} for t, x in zip(toks, times)]


class Anchors:
    def __init__(self, tl):
        self.tl = tl

    def __call__(self, ref, what=''):
        if isinstance(ref, (int, float)):
            return float(ref)
        m = re.match(r'^(.*?)([+-]\d+\.\d+)?$', str(ref).strip())
        base, off = m.group(1), float(m.group(2) or 0)
        return grid(self._base(base, what) + off)

    def _base(self, b, what):
        tl = self.tl
        if b == 'end':
            return tl['speech_end']
        if b in tl['otons']:
            return tl['otons'][b]['start']
        if b.endswith('$') and b[:-1] in tl['otons']:
            o = tl['otons'][b[:-1]]
            return o['start'] + o['dur']
        if re.fullmatch(r'ch\d\d', b):
            for c in tl['chapters']:
                if c['id'] == b:
                    return c['start']
        seg, _, word = b.partition(':')
        end = False
        if seg.endswith('$') and not word:
            seg, end = seg[:-1], True
        if seg not in tl['segs']:
            sys.exit(f'mốc "{b}" ({what}): không có đoạn/tiếng gốc/chương "{seg}"')
        s = tl['segs'][seg]
        if not word:
            return s['start'] + (s['dur'] if end else 0)
        if word.endswith('$'):
            word, end = word[:-1], True
        n = 1
        if '#' in word:
            word, n = word.split('#')[0], int(word.split('#')[1])
        q = rz.norm_word(word)
        hits = [w for w in s['words'] if rz.norm_word(w['w']).startswith(q)]
        if len(hits) < n:
            sys.exit(f'mốc "{b}" ({what}): không thấy từ "{word}" lần {n} trong {seg}. '
                     f'Từ có: {" ".join(w["w"] for w in s["words"][:40])}')
        return hits[n - 1]['e' if end else 's']


def place(ep, sc, oton):
    """Xếp đoạn giọng, tiếng gốc, khoảng lặng nối tiếp nhau."""
    vdir = ep / 'voice'
    t = T['lead_in']
    segs, otons, chapters = {}, {}, []
    first = True
    for ch in sc['chapters']:
        if not first:
            t = grid(t + T['chapter_gap'], up=True)
        ch_start = None
        prev = None
        for it in ch['items']:
            if it['type'] == 'seg':
                if prev == 'seg':
                    t = grid(t + T['seg_gap'], up=True)
                mp3 = vdir / f"{it['id']}.mp3"
                wj = rz.load_json(vdir / f"{it['id']}.words.json")
                if not mp3.exists() or not wj:
                    sys.exit(f'thiếu giọng hoặc mốc từ của {it["id"]}: chạy voice.py')
                d = rz.duration(mp3)
                t = grid(t, up=True)  # đặt đoạn lên lưới khung TRƯỚC khi tính mốc từng từ (cả khi ngay sau tiếng gốc)
                words = [{'w': w['w'], 's': round(t + w['s'], 3), 'e': round(t + w['e'], 3)}
                         for w in align_script(rz.seg_text(it), wj['words'])]
                segs[it['id']] = {'ch': ch['id'], 'start': t, 'dur': round(d, 3), 'file': f'voice/{it["id"]}.mp3',
                                  'words': words, 'text': rz.seg_text(it)}
                ch_start = t if ch_start is None else ch_start
                t += d
            elif it['type'] == 'oton':
                o = oton.get(it['id'])
                if not o:
                    sys.exit(f'[O-TON {it["id"]}] chưa khai trong oton.yaml')
                t = grid(t + T['oton_pad'], up=True)
                otons[it['id']] = {**o, 'start': t, 'dur': float(o['dur'])}
                ch_start = t if ch_start is None else ch_start
                t += float(o['dur']) + T['oton_pad']
            else:
                t = grid(t + it['sec'], up=True)
            prev = it['type']
        chapters.append({'id': ch['id'], 'num': ch['num'], 'title': ch['title'], 'start': round(ch_start or t, 3)})
        first = False
    speech_end = grid(t, up=True)
    return {'segs': segs, 'otons': otons, 'chapters': chapters, 'speech_end': speech_end}


def speech_intervals(tl):
    iv = [[s['start'], s['start'] + s['dur']] for s in tl['segs'].values()]
    iv += [[o['start'], o['start'] + o['dur']] for o in tl['otons'].values()]
    return sorted(iv)


def srt_time(x):
    h, r = divmod(x, 3600)
    m, s = divmod(r, 60)
    return f'{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)):03d}'


def make_srt(tl):
    cues = []
    for s in tl['segs'].values():
        line, start = [], None
        for w in s['words']:
            start = w['s'] if start is None else start
            line.append(w)
            txt = ' '.join(x['w'] for x in line)
            end_sent = re.search(r'[.!?…:]["“]?$', w['w']) and not re.fullmatch(r'\d+\.', w['w'])
            if len(txt) >= 38 or end_sent or w is s['words'][-1]:
                cues.append((start, w['e'], txt))
                line, start = [], None
    for o in tl['otons'].values():
        cues.append((o['start'], o['start'] + o['dur'], f"{o['sub']} ({o.get('who', '').split('·')[0].strip()})"))
    cues.sort()
    out = []
    for i, (a, b, txt) in enumerate(cues, 1):
        out.append(f'{i}\n{srt_time(a)} --> {srt_time(max(b, a + 0.8))}\n{txt}\n')
    return '\n'.join(out)


ANON_WHO = re.compile(r'sprecher|erzähler|kommentar|des films|narrator', re.I)
# người nói không rõ tên ghi bằng vai trò (Sếp chốt 2026-12-06, từ E003): "Sprecher, US-Militärfilm · 1962", "Reporter, CBS · 1969"
ROLE_WHO = re.compile(r'^\s*(sprecher(in)?|erzähler(in)?|kommentator(in)?|kommentar|reporter(in)?|moderator(in)?|korrespondent(in)?|'
                      r'ansager(in)?|stimme|narrator|off-sprecher(in)?)\b', re.I)


def who_key(who: str, roles: bool = False):
    """Khóa người nói: tên (trước '·' và dấu phẩy đầu). roles=True (từ E003): người vô danh ghi vai trò + nguồn là một người nói,
    khóa = "vai trò, nguồn" (người đọc lời của hai phim khác nhau là hai người). None = không hiện tên."""
    w = str(who or '').strip()
    if not w:
        return None
    head = w.split('·')[0].strip().lower()
    if roles and ROLE_WHO.search(w):
        return re.sub(r'\s+', ' ', head) if ',' in head else None
    if ANON_WHO.search(w):
        return None
    return head.split(',')[0].strip()


def who_plan(otons: dict, key_ids, gap: float = 60.0, roles: bool = False) -> set:
    """Khối tiếng gốc nào hiện tên người nói + ngày dưới khối phụ đề đầu tiên (Sếp chốt 2026-12-06):
    lần đầu người đó nói; lời trích then chốt (edl.json otons.<id>.speaker: true); người đó quay lại sau khi có người khác nói
    (tiếng gốc khác xen giữa) hoặc cách lần nói trước trên `gap` giây. roles=False (E001-E002): người đọc lời phim vô danh không
    hiện. roles=True (từ E003, Sếp chốt 2026-12-06): người vô danh hiện vai trò + nguồn + năm theo cùng luật lần đầu/quay lại."""
    show, last_end, prev = set(), {}, None
    for k, o in sorted(otons.items(), key=lambda kv: kv[1]['start']):
        sk = who_key(o.get('who'), roles)
        if sk:
            first = sk not in last_end
            back = not first and (prev != sk or o['start'] - last_end[sk] > gap)
            if first or back or k in key_ids:
                show.add(k)
            last_end[sk] = o['start'] + float(o['dur'])
        prev = sk if sk else f'_anon{k}'
    return show


def mmss(x):
    x = int(x)
    return f'{x // 3600}:{x % 3600 // 60:02d}:{x % 60:02d}' if x >= 3600 else f'{x // 60}:{x % 60:02d}'


def _depth(il: dict) -> bool:
    """Minh họa có chiều sâu (luật sa bàn trước 2:00): máy quay nghiêng, hoặc >= 2 lớp PNG khác độ sâu (parallax)."""
    cam = il.get('camera') or {}
    tilt = max(abs((cam.get('from') or {}).get('tilt', 0) or 0), abs((cam.get('to') or {}).get('tilt', 0) or 0))
    depths = {ly.get('depth', 0) for ly in il.get('layers', []) + il.get('under', [])}
    return tilt >= 8 or len(depths) >= 2 or il.get('method') == 'd'


def unify_cfg(ep, plan: dict):
    """Lớp phủ đồng bộ (màu + hạt) cho sa bàn, đồ thị và thẻ chữ trên chúng (luật sa bàn mục 5, Sếp chốt 2026-12-06).
    Thứ tự: edl.json `unify` (theo tập) > status.yaml `unify` > config sabaan_assets.unify từ tập sabaan_assets.from (E005).
    false ở edl/status = tắt. Tập trước E005 (E003-E004, core cũ) mặc định tắt: hình cảnh đã đạt không đổi."""
    K = rz.CFG.get('sabaan_assets') or {}
    for src in (plan, rz.status(ep)):
        if 'unify' in (src or {}):
            v = src['unify']
            return ({**(K.get('unify') or {}), **v} if isinstance(v, dict) else None) if v else None
    if rz.ep_num(ep) >= int(K.get('from', 10 ** 6)) and K.get('unify'):
        return dict(K['unify'])
    return None


def chapter_bar(c, chs, bars, content_end):
    """Thanh dòng thời gian chạy của chương (Sếp chốt 2026-12-07, từ E006): {'bar': {left, right}, 'end'} khi edl.json chapter_bars có
    chương này; không có thì {} (episode.json của tập cũ giữ nguyên, băm cảnh không đổi). Thanh chạy từ sau tên chương tới hết chương."""
    b = bars.get(c['id'])
    if not isinstance(b, dict):
        return {}
    nxt = [x['start'] for x in chs if x['start'] > c['start'] + 0.01]
    return {'bar': {'left': str(b.get('left') or '').strip(), 'right': str(b.get('right') or '').strip()},
            'end': min(nxt) if nxt else content_end}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('episode')
    ap.add_argument('--accept-segments', action='store_true', help='đã soát lại mốc sau khi đoạn giọng đổi số')
    ap.add_argument('--raw-ids', action='store_true', help='dùng id như edl.json, không ghép id ổn định với lần dựng trước')
    ap.add_argument('--draft', action='store_true', help='edl đang chạy là nháp: không ghi lại edl, không đổi bản đồ id của edl chính')
    ap.add_argument('--plan', help='đọc kế hoạch cảnh nháp từ tệp này thay edl.json (ngụ ý --draft)')
    a = ap.parse_args()
    if a.plan:
        a.draft = True
    ep = rz.episode_dir(a.episode)
    rz.guard(ep)
    sc = rz.parse_script(rz.script_path(ep).read_text(encoding='utf-8'))
    oton = rz.load_yaml(ep / 'oton.yaml')
    foot = rz.load_yaml(ep / 'footage.yaml')
    imgs = rz.load_yaml(ep / 'images.yaml')
    plan_path = rz.Path(a.plan).resolve() if a.plan else ep / 'edl.json'
    plan = rz.load_json(plan_path)
    if not plan or not plan.get('scenes'):
        sys.exit('edl.json chưa có cảnh (Pha 1)')
    tl = place(ep, sc, oton)
    # mốc trỏ tới đoạn giọng đã đổi số thứ tự (chèn/xóa đoạn văn phía trước) thì báo, không để neo nhầm đoạn
    fp_old = rz.load_json(ep / 'build' / 'seg_fp.json', {})
    fp_new = {k: v['text'][:60] for k, v in tl['segs'].items()}
    used = {str(x).split(':')[0].rstrip('$') for x in __import__('re').findall(r'"(?:at|from|to)":\s*"(ch\d\d_\d+)', plan_path.read_text(encoding='utf-8'))}
    moved = sorted(k for k in used if k in fp_old and k in fp_new and fp_old[k] != fp_new[k])
    if moved and not a.accept_segments:
        sys.exit('đoạn giọng đã đổi nội dung hoặc số thứ tự, mốc trong edl.json có thể neo nhầm: ' + ', '.join(moved)
                 + '. Sửa mốc cho đúng đoạn mới rồi chạy lại với --accept-segments')
    bad_src = [f"{k}: src {o.get('src')}" for k, o in tl['otons'].items() if o.get('src') not in foot]
    if bad_src:
        sys.exit('tiếng gốc trỏ tới nguồn không có trong footage.yaml: ' + ', '.join(bad_src))
    A = Anchors(tl)
    sources_start = grid(tl['speech_end'] + 1.0)
    # từ E003 không màn hình nguồn trên hình (luật cứng 14, Sếp chốt 2026-12-06): nguồn chỉ ở mô tả video
    src_dur = 0.0 if rz.pace(ep) else T['sources_dur']
    end_start = grid(sources_start + src_dur)
    # endscreen_dur chỉ đổi trong bản thử dưới 60 giây; tập thật dùng config (15-20 giây), plan_lint báo nếu dưới 15
    duration = grid(end_start + plan.get('endscreen_dur', T['endscreen_dur']))

    # ---- cảnh ----
    scenes, cuts, errors = [], [], []
    raw = plan['scenes']
    starts = [0.0 if i == 0 else A(s['at'], s['id']) for i, s in enumerate(raw)]
    mmode = rz.motion_auto_mode(ep)  # hướng Ken Burns theo nội dung cảnh, không theo thứ tự (sổ lỗi 85)
    if mmode == 'off' and any(s.get('motion') == 'auto' for s in raw):
        sys.exit('LỖI kế hoạch cảnh: motion "auto" chỉ dùng từ tập có config motion_auto.from (E005 trở đi) hoặc status.yaml motion_auto: optin')
    auto_motion = motion_auto.resolve(raw, auto_default=mmode == 'default') if mmode != 'off' else {}
    C6, IC = rz.cards6(ep), rz.CFG.get('infocards') or {}
    C59 = rz.cards59(ep)  # v5.9 (Sếp duyệt 2026-12-09, từ E008): thẻ 3-6 s tự co, thẻ Cấp 1, chú thích kỹ thuật; tập cũ không thêm khóa nào
    for i, (s, st) in enumerate(zip(raw, starts)):
        en = starts[i + 1] if i + 1 < len(raw) else duration
        if en - st < 0.5:
            errors.append(f"{s['id']}: dài {en - st:.2f} s (mốc không tăng dần hoặc quá ngắn)")
        kind = s['kind']
        out = {'id': s['id'], 'ch': s.get('ch') or '', 'start': round(st, 3), 'end': round(en, 3), 'kind': kind}
        if 'unify' in s:  # lớp phủ đồng bộ theo cảnh (luật sa bàn): {tint, tintOpacity, blend, grain} ghi đè của tập, false = tắt
            out['unify'] = s['unify']
        for k in ('motion', 'caption', 'fadeIn', 'anchor'):  # anchor {x,y} 0..1: vị trí khung ảnh tĩnh (giữ mặt người, plan_lint)
            if k in s:
                out[k] = s[k]
        if s['id'] in auto_motion:
            out['motion'] = auto_motion[s['id']]
        if C6 and isinstance(s.get('infocard'), dict):  # thẻ thông tin (Sếp chốt 2026-12-07, từ E006; card-rules mục 7)
            ic = s['infocard']
            out['infocard'] = {'type': ic.get('type'), 'text': str(ic.get('text') or '').strip(),
                               'start': grid(st + float(ic.get('at', 0.0))), 'dur': float(ic.get('dur', IC.get('dur', 3.5)))}
            if C59:  # v5.9: bỏ trống dur thì tự tính theo độ dài chữ (3-6 s); luôn co vào cuối cảnh (plan_lint chặn khi dưới 3 s)
                d0 = float(ic['dur']) if 'dur' in ic else rz.v59_dur(out['infocard']['text'])
                out['infocard']['dur'] = round(max(0.0, min(d0, en - out['infocard']['start'])), 3)
        if C59 and isinstance(s.get('hero'), dict):  # thẻ Cấp 1 (hook ≤ 7,0 s, mốc trọng đại; card-rules 8.2)
            h = s['hero']
            hs = grid(st + float(h.get('at', 0.0)))
            hd = float(h['dur']) if 'dur' in h else rz.v59_dur(f"{h.get('kicker', '')}{h.get('head', '')}", 'hero')
            out['hero'] = {'start': hs, 'dur': round(max(0.0, min(hd, en - hs)), 3), 'kicker': str(h.get('kicker') or '').strip(),
                           'head': str(h.get('head') or '').strip(), **({'sub': str(h['sub']).strip()} if h.get('sub') else {}),
                           **({'at': h['pos']} if h.get('pos') in ('bl', 'tl') else {}), **({'tone': h['tone']} if h.get('tone') else {})}
        if C59 and kind != 'illus':  # chú thích kỹ thuật / khung 4 góc trên sa bàn, ảnh, clip (tọa độ px khung 1920x1080)
            for k59 in ('callouts', 'brackets'):
                if s.get(k59):
                    out[k59] = [v59_marks(x, A, s['id']) for x in s[k59]]
        if kind == 'clip' and s.get('push'):  # máy đẩy chậm trên clip (mặc định đứng yên; rà "khuôn mẫu" 2026-12-06 M4)
            out['push'] = True
        # hình hiện đại hoặc mô phỏng: không lọc màu, viền tối, hạt phim (M5). Năm từ footage/images, cờ simulation khai tay.
        _ref = s.get('src') or s.get('img')
        _y = (foot.get(_ref) or imgs.get(_ref) or {}).get('year')
        try:
            _modern = int(str(_y)[:4]) >= int((rz.CFG.get('doc_look') or {}).get('modern_from', 1990))
        except ValueError:
            _modern = False
        if kind in ('clip', 'still') and (_modern or s.get('simulation') or (foot.get(_ref) or {}).get('simulation')):
            out['modern'] = True
        label = s.get('label')
        if label == 'symbolbild' and not rz.symbolbild_legacy(ep):
            label = None  # từ E002 không nhãn Symbolbild trên hình; dùng stand_in (nội bộ)
        if kind == 'clip':
            f = foot.get(s['src'])
            if not f:
                errors.append(f"{s['id']}: nguồn {s['src']} không có trong footage.yaml")
                continue
            bad = rz.speed_problem(s.get('speed'))
            if bad:
                errors.append(f"{s['id']}: {bad} (prep_assets cắt dur × speed giây nguồn; rz.SPEED_RANGE)")
                continue
            out['src'] = f"clips/{s['id']}.mp4"
            cuts.append({'id': s['id'], 'src': s['src'], 'file': f['file'], 'in': float(s['in']), 'dur': round(en - st, 3),
                         'crop_at': f.get('crop_at'), 'speed': s.get('speed', 1.0)})
        elif kind in ('still', 'doc', 'ai'):
            ref = s.get('src') or s.get('img')
            if ref in imgs:
                out['src'] = f"img/{ref}.png"
                if imgs[ref].get('kind') == 'photoreal' and rz.ai_label_legacy(ep):
                    label = 'ki'  # chỉ E001; từ E002 không nhãn báo AI trên hình (hiến pháp 4.8 Điều 3 mục 9)
                elif label == 'ki' and not rz.ai_label_legacy(ep):
                    label = None
            elif ref in foot:
                out['src'] = f"img/{ref}{rz.Path(foot[ref]['file']).suffix.lower()}"
            else:
                errors.append(f"{s['id']}: ảnh {ref} không có trong footage.yaml/images.yaml")
                continue
            if 'focus' in s:
                fo = s['focus']
                out['focus'] = {**fo, 'at': A(fo['at'], s['id'])}
        elif kind == 'sabaan':
            sb = s.get('sabaan') or {}
            items = []
            for it in sb.get('items', []):
                x = {**it, 'src': f"img/{it['img']}.png", 'at': A(it['at'], s['id'])}
                x.pop('img', None)
                if 'moveTo' in it:
                    x['moveTo'] = {**it['moveTo'], 'at': A(it['moveTo']['at'], s['id'])}
                items.append(x)
            marks = [{**m, 'at': A(m['at'], s['id'])} for m in sb.get('marks', [])]
            out['sabaan'] = {'items': items, 'marks': marks}
            if s.get('depth'):
                out['depth'] = True
        elif kind == 'illus':  # minh họa (craft-playbook.md B.4): mốc 'at' của phần tử neo theo lời như sa bàn
            il = s.get('illus') or {}
            items = [{**it, 'at': A(it['at'], s['id'])} if 'at' in it else dict(it) for it in il.get('items', [])]
            layers = [{**{k: v for k, v in ly.items() if k not in ('img', 'role')}, 'src': f"img/{ly['img']}.png"} for ly in il.get('layers', [])]
            out['illus'] = {'method': il.get('method', 'a'), 'items': items, 'camera': il.get('camera') or {},
                            # thứ tự lớp (luật sa bàn, MrBeast giao 2026-12-06): role "bg" = nền dưới SVG (nhãn, mũi tên, quỹ đạo nằm
                            # trên), role "subject" hoặc không khai = trên SVG như cũ. Chỉ thêm khóa 'under' khi có lớp nền (băm cũ giữ).
                            'layers': [ly for ly, r in zip(layers, il.get('layers', [])) if r.get('role', 'subject') != 'bg']}
            under = [ly for ly, r in zip(layers, il.get('layers', [])) if r.get('role') == 'bg']
            if under:
                out['illus']['under'] = under
            if C59:  # v5.9: chú thích kỹ thuật + khung 4 góc (chỉ thêm khóa khi có; tập cũ giữ băm)
                for k59 in ('callouts', 'brackets'):
                    if il.get(k59):
                        out['illus'][k59] = [v59_marks(x, A, s['id']) for x in il[k59]]
            bad = sorted({str(r.get('role')) for r in il.get('layers', []) if r.get('role') not in (None, 'bg', 'subject')})
            if bad:
                errors.append(f"{s['id']}: illus.layers role {', '.join(bad)} không hợp lệ (bg | subject)")
        if label:
            out['label'] = label
        # ngữ cảnh cho người soi hình: lời đang đọc và năm của sự kiện
        line = words_in(tl, st, en)
        ot = [f"[TIẾNG GỐC {k}: {o['sub']} ({o.get('who', '')})]" for k, o in tl['otons'].items() if st - 0.5 <= o['start'] < en]
        out['_line'] = (' '.join(ot) + ' ' + line).strip()[:400]
        out['_year'] = s.get('year', plan.get('year'))
        out['_stand_in'] = s.get('stand_in')
        out['_src'] = s.get('src') or s.get('img')
        scenes.append(out)
    if errors:
        sys.exit('LỖI kế hoạch cảnh:\n- ' + '\n- '.join(errors))

    # gán chương cho cảnh theo thời gian nếu người lập kế hoạch bỏ trống
    chs = tl['chapters']
    for s in scenes:
        if not s['ch']:
            s['ch'] = [c for c in chs if c['start'] <= s['start'] + 0.01][-1]['id'] if any(c['start'] <= s['start'] + 0.01 for c in chs) else chs[0]['id']

    # id cảnh ổn định (sổ lỗi 74): cảnh không đổi giữ id của lần dựng trước, nên giữ duyệt ảnh ghép và lượt trượt
    ren, kept, fresh = scene_ids.stabilize(ep, plan, scenes, cuts, keep_raw=a.raw_ids)
    if ren and not a.draft:
        rz.save_json(ep / 'edl.json', plan)
        print(f'id ổn định: {len(ren)} cảnh đổi id trong edl.json theo lần dựng trước: '
              + ', '.join(f'{k}→{v}' for k, v in list(ren.items())[:40]) + (' …' if len(ren) > 40 else ''))
    if kept:
        print(f'id ổn định: giữ {kept} cảnh của lần dựng trước, {fresh} cảnh mới hoặc không ghép được')
    if a.draft:
        print('NHÁP: build/ là của edl nháp (chỉ để đo); bản đồ id của edl chính không đổi, edl không ghi lại')
    else:
        scene_ids.save_seen(ep, scenes, cuts)

    cards = [{**{k: v for k, v in c.items() if k != 'at'}, 'at': A(c['at'], 'card')} for c in plan.get('cards', [])]
    quotes = [{**{k: v for k, v in q.items() if k != 'at'}, 'start': A(q['at'], 'quote')} for q in plan.get('quotes', [])]
    key_ids = {k for k, v in (plan.get('otons') or {}).items() if (v or {}).get('speaker')}
    bars = (plan.get('chapter_bars') or {}) if C6 else {}
    L3 = rz.labels3(ep)  # từ E003: chú thích hình khó hiểu, vai trò người nói vô danh, dòng tên to rõ (Sếp chốt 2026-12-06)
    shown = who_plan(tl['otons'], key_ids, float((rz.CFG.get('doc_look') or {}).get('who_return_gap', 60)), roles=L3)
    ep_otons = [{'start': o['start'], 'dur': o['dur'], 'sub': o['sub'], 'who': o.get('who', ''), 'showWho': k in shown}
                for k, o in tl['otons'].items()]

    lines = sorted({f"{f.get('credit') or f.get('archive')}" for f in foot.values() if f.get('credit') or f.get('archive')})
    # Không có chữ báo giọng tổng hợp/AI trên hình (hiến pháp Điều 3 mục 9): từ E002 chỉ ghi trong mô tả video
    src_lines = ['QUELLEN'] + [f'Bild- und Tonmaterial: {x}' for x in lines] + \
        ['Musik: YouTube Audio Library', 'Vollständige Quellen in der Videobeschreibung']
    episode = {
        'episode': rz.code_of(ep), 'skin': rz.status(ep).get('skin') or rz.default_skin(), 'fps': rz.CFG['render']['fps'], 'width': rz.CFG['render']['width'],
        'height': rz.CFG['render']['height'], 'duration': duration, 'legacyAiLabel': rz.ai_label_legacy(ep),
        'legacySymbolbild': rz.symbolbild_legacy(ep),
        **({'labels3': True, 'captionShow': float(rz.CFG['captions'].get('show', 3.5)),
            'captionFade': float(rz.CFG['captions'].get('fade', 0.5))} if L3 else {}),
        **({'cards6': True, 'cardFade': float(IC.get('fade', 0.4))} if C6 else {}),
        **({'cards59': True} if C59 else {}),
        'scenes': [{k: v for k, v in s.items() if not k.startswith('_')} for s in scenes],
        'chapters': [{'id': c['id'], 'num': c['num'], 'title': c['title'], 'start': c['start'], 'titleDur': T['chapter_title_dur'],
                      **chapter_bar(c, chs, bars, sources_start)}
                     for c in chs if c['num'] > 0],
        'otons': ep_otons, 'cards': cards, 'quotes': quotes,
        'sources': None if rz.pace(ep) else {'start': sources_start, 'dur': T['sources_dur'], 'lines': src_lines},
        'endscreen': {'start': end_start}, 'grain': plan.get('grain', 0.06),
    }
    uni = unify_cfg(ep, plan)
    if uni:
        episode['unify'] = uni  # chỉ thêm khóa khi bật: tập khóa core cũ / tắt giữ nguyên episode.json và băm cảnh

    # ---- âm thanh ----
    music = []
    for m in plan.get('music', []):
        music.append({'file': m['file'], 'from': A(m['from'], 'music'), 'to': A(m.get('to', 'end'), 'music') if m.get('to') != 'video_end' else duration,
                      'gain_db': m.get('gain_db', rz.CFG['audio']['music_under_voice_db']), 'offset': m.get('offset', 0.0),
                      'mute': [[A(x[0], 'music.mute'), A(x[1], 'music.mute')] for x in m.get('mute', [])],
                      'fade_in': m.get('fade_in', 1.5), 'fade_out': m.get('fade_out', 2.0)})
    audio_plan = {
        'duration': duration,
        'voice': [{'file': s['file'], 'start': s['start'], 'dur': s['dur']} for s in tl['segs'].values()],
        'oton': [{'id': k, 'file': foot[o['src']]['file'], 'in': float(o['in']), 'dur': o['dur'], 'start': o['start'],
                  'mute_music': o.get('mute_music', True), 'gain_db': o.get('gain_db', 0)} for k, o in tl['otons'].items()],
        'music': music,
        'sfx': [{'name': x.get('name'), 'file': x.get('file'), 'start': A(x['at'], 'sfx') + x.get('offset', 0),
                 **({'vol': x['vol']} if 'vol' in x else ({} if 'db' in x else {'vol': 0.5})),
                 **({'db': x['db']} if 'db' in x else {})}
                for x in plan.get('sfx', [])],
        'bed': [{'name': b.get('name'), 'file': b.get('file'), 'from': A(b['from'], 'bed'), 'to': A(b['to'], 'bed'),
                 'db': b.get('db', rz.CFG['audio']['bed_db'])} for b in plan.get('bed', [])],
        'speech': speech_intervals(tl),
    }

    b = ep / 'build'
    rz.save_json(b / 'seg_fp.json', fp_new)
    rz.save_json(b / 'timeline.json', {**tl, 'sources_start': sources_start, 'endscreen_start': end_start, 'duration': duration,
                                       'scenes_ctx': [{'id': s['id'], 'ch': s['ch'], 'start': s['start'], 'end': s['end'], 'kind': s['kind'],
                                                       'label': s.get('label'), 'caption': s.get('caption'), 'line': s['_line'],
                                                       **({'infocard': s['infocard']} if s.get('infocard') else {}),
                                                       'stand_in': s.get('_stand_in'), 'illus_method': (s.get('illus') or {}).get('method'),
                                                       'depth': s.get('depth') or bool(s.get('illus') and _depth(s['illus'])),
                                                       'year': s['_year'], 'src': s['_src']} for s in scenes]})
    episode['logo'] = logo.plan(ep, episode)  # logo góc phải trên (Sếp chốt 2026-12-06), None ở E001 hoặc khi cờ tắt
    rz.save_json(b / 'episode.json', episode)
    rz.save_json(b / 'audio_plan.json', audio_plan)
    rz.save_json(b / 'cuts.json', cuts)
    # build/ này dựng từ bản edl nào (sổ lỗi 79): contact_sheet/gpt_review sheet từ chối build nháp hoặc edl.json đã đổi sau đó
    rz.save_json(b / 'plan_src.json', {'edl_sha': rz.file_sha(plan_path), 'draft': bool(a.draft),
                                       'plan': plan_path.name, 'ts': rz.now()})
    (ep / 'goi-dang').mkdir(exist_ok=True)
    rz.srt_path(ep).write_text(make_srt(tl), encoding='utf-8')
    chap_txt = '\n'.join(f"{mmss(0 if i == 0 else c['start'])} {c['title'] or 'Prolog'}" for i, c in enumerate(chs))
    (ep / 'goi-dang' / 'chapters.txt').write_text(chap_txt + '\n', encoding='utf-8')
    rz.set_status(ep, duration_s=duration, scenes=len(scenes))
    print(f'{len(scenes)} cảnh, {len(tl["segs"])} đoạn giọng, {len(tl["otons"])} tiếng gốc, dài {mmss(duration)} '
          f'(lời hết ở {mmss(tl["speech_end"])})\n{chap_txt}')


if __name__ == '__main__':
    main()
