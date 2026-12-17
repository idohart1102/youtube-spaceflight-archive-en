"""Bộ luật CTA 3 Nhịp Chuẩn Mới (CTA Standard v6.0, cập nhật v1.6.1 2026-12-17) & 100% Native Spoken Documentary.

Kiểm:
- Mốc áp `cta_v6.from` (DE E013+, E012 giữ v5.8 cũ; EN E001+).
- `rz.cta_brand()`, `rz.forbidden_channel_names()` và `rz.native_voice()` mặc định DE và ghi đè theo `studio-profile.yaml` EN.
- `script_check.py` chạy end-to-end cho DE (E013) và EN (E001):
  1. Kịch bản đủ 3 nhịp CTA chuẩn v6.0 nói chung chung là kênh (`hier auf dem Kanal` / `this channel`) + Like & Comment,
     không nhắc tên kênh chính xác (kể cả có tên kênh trong comment/metadata ngoài lời đọc) → ĐẠT, 0 lỗi, 0 cảnh báo CTA.
  2. Kịch bản chứa tên kênh chính xác (`Raumzeugen`, `Raumfahrt Archiv` ở DE; `Spaceflight Archive` ở EN) → LỖI chặn cứng.
  3. Nhắc đăng ký trong 0-30 s đầu → LỖI chặn.
  4. Nhắc đăng ký lần 2 ở giữa/cuối → LỖI chặn.
  5. Xin đăng ký thô (hit the bell / vergiss nicht zu abonnieren) → LỖI chặn.
  6. Giọng hành chính Amtsdeutsch ở CTA ("Wer ..., kann ... abonnieren") → LỖI chặn.
  7. Câu chào tạm biệt sáo rỗng ở cuối (DE & EN) → LỖI chặn.
  8. Nhịp 2 nhắc "Kommentare" / "comment" → cảnh báo.
  9. Like & Comment ở Nhịp 3 không bị nhận nhầm là nhắc đăng ký lần 2.

Chạy:
  .venv/bin/python core/tests/test_cta_v6.py
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CORE = HERE.parent
SCRIPTS = CORE / 'scripts'
sys.path.insert(0, str(SCRIPTS))
import rz  # noqa: E402
import script_check  # noqa: E402

OK: list[str] = []


def ok(msg: str) -> None:
    OK.append(msg)
    print('ĐẠT', len(OK), msg)


def _filler_de(n_sentences: int, tag: str) -> str:
    # ~10 words/sentence, unique per sentence so no similarity false positives
    return '\n'.join(
        f'Im Kontrollraum beobachten Ingenieure die Telemetrie von Schritt {tag}{i} ganz genau.'
        for i in range(n_sentences)
    )


def _filler_en(n_sentences: int, tag: str) -> str:
    return '\n'.join(
        f'Flight controllers watch the telemetry console for step {tag}{i} in silence.'
        for i in range(n_sentences)
    )


def _run_check(root: Path, ep_code: str, script_name: str, text: str, env_extra: dict | None = None) -> tuple[int, str]:
    subroot = root / f'case_{ep_code}'
    ep = subroot / 'episodes' / f'{ep_code}_test-cta'
    (ep / 'qa').mkdir(parents=True, exist_ok=True)
    rz.save_yaml(ep / 'status.yaml', {'code': ep_code, 'length_group': '15-20'})
    (ep / 'oton.yaml').write_text('o01:\n  dur: 10.0\n  source: NASA\n', encoding='utf-8')
    (ep / script_name).write_text(text, encoding='utf-8')
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'RZ_ROOT': str(subroot)}
    if env_extra:
        env.update(env_extra)
    code = (
        f"import sys; sys.path.insert(0, {str(SCRIPTS)!r}); "
        f"import rz, script_check; from pathlib import Path; "
        f"rz.ROOT = Path({str(subroot)!r}); rz.EPISODES = rz.ROOT / 'episodes'; rz.reload_config(); "
        f"sys.argv = ['script_check.py', {ep_code!r}]; script_check.main()"
    )
    p = subprocess.run([sys.executable, '-c', code], capture_output=True, text=True, env=env)
    return p.returncode, (p.stdout or '') + (p.stderr or '')


def build_de_script(
    *,
    early_sub: bool = False,
    dup_sub: bool = False,
    amtsdeutsch: bool = False,
    farewell: bool = False,
    nhip2_comment: bool = False,
    mention_channel: str = '',
) -> str:
    # 130 WPM -> ~2.17 words/sec. ~10 words/sentence -> ~4.6s/sentence.
    # 9 sentences before Nhịp 1 -> ~41s (safely > 30s and inside 35-60s).
    hook_early = (
        'Abonniere jetzt sofort den Kanal für mehr Raumfahrt.'
        if early_sub
        else 'In dreihundert Kilometern Höhe fällt plötzlich das Hauptsystem aus.'
    )
    nhip1 = (
        'Wer solche Raumfahrtprotokolle nicht verpassen will, kann diesen Kanal abonnieren.'
        if amtsdeutsch
        else 'Wenn du echte Raumfahrtprotokolle liebst, abonniere diesen Kanal, und wir springen direkt zurück zum Start.'
    )
    body_mid = _filler_de(90, 'M')
    if dup_sub:
        body_mid += '\nVergiss außerdem nicht, unseren Kanal zu abonnieren.'
    if mention_channel:
        body_mid += f'\nMehr dazu erfährst du heute bei {mention_channel} im Archiv.'
    nhip2_line = (
        'Hättest du den Schalter umgelegt — schreib es jetzt in die Kommentare?'
        if nhip2_comment
        else 'Hättest du in diesen drei Sekunden den Schalter umgelegt oder die Mission abgebrochen?'
    )
    nhip3_line = (
        'Danke fürs Zuschauen und bis zum nächsten Mal hier auf dem Kanal.'
        if farewell
        else 'Wir waren nicht dabei. Aber die Protokolle waren es — und genau die holen wir hier auf dem Kanal wieder ans Licht. Lass gern ein Like da und schreib deinen Kommentar zu dieser Entscheidung.'
    )
    return (
        'Kiểu cấu trúc: K2\nKênh: Raumzeugen\n---\n'
        '<!-- ghi chú nội bộ Raumzeugen / Raumfahrt Archiv không đọc thành lời -->\n'
        f'{hook_early}\n'
        + _filler_de(8, 'H') + '\n\n'
        f'{nhip1}\n\n'
        '[KAPITEL: Der Ausfall]\n'
        '[O-TON o01]\n'
        + _filler_de(45, 'A') + '\n\n'
        '[KAPITEL: Die Spur]\n'
        + body_mid + '\n\n'
        '[KAPITEL: Die Entscheidung]\n'
        + _filler_de(40, 'B') + '\n'
        f'{nhip2_line}\n\n'
        + _filler_de(25, 'C') + '\n\n'
        f'{nhip3_line}\n'
    )


def build_en_script(*, farewell: bool = False, raw_beg: bool = False, mention_channel: str = '') -> str:
    # 155 WPM -> ~2.58 words/sec. ~11 words/sentence -> ~4.25s/sentence.
    # 10 sentences before Nhịp 1 -> ~42s (safely > 30s).
    nhip1 = (
        'Smash that subscribe button and hit the bell right now!'
        if raw_beg
        else 'Subscribe to this channel to stay inside the real mission audio as we rewind to liftoff.'
    )
    body_mid = _filler_en(100, 'M')
    if mention_channel:
        body_mid += f'\nToday on {mention_channel}, we open the mission log.'
    nhip3 = (
        'Thanks for watching and see you next time on this channel.'
        if farewell
        else "Every mission leaves a paper trail. On this channel, we read it so the people in it aren't forgotten. Hit like and drop a comment below: SCE to AUX, or abort?"
    )
    return (
        'Blueprint: EN-D2\nChannel: Spaceflight Archive\n---\n'
        '<!-- internal note Spaceflight Archive not spoken -->\n'
        + _filler_en(10, 'H') + '\n\n'
        f'{nhip1}\n\n'
        '[KAPITEL: The Strike]\n'
        '[O-TON o01]\n'
        + _filler_en(60, 'A') + '\n\n'
        '[KAPITEL: The Telemetry]\n'
        + body_mid + '\n\n'
        '[KAPITEL: The Call]\n'
        + _filler_en(45, 'B') + '\n'
        'Would you have trusted a three-second switch call or pulled the abort handle?\n\n'
        + _filler_en(25, 'C') + '\n\n'
        f'{nhip3}\n'
    )


def main() -> int:
    # 1. Mốc áp mặc định DE: E012 -> False (giữ v5.8), E013 -> True (áp CTA v6.0)
    assert not script_check.cta_v6(Path('E012_x')) and script_check.cta_v6(Path('E013_x'))
    assert script_check.v58(Path('E012_x'))
    ok('mốc áp DE: E012 giữ v5.8, E013 bật CTA Standard v6.0')

    # 2. cta_brand, forbidden_channel_names & native_voice mặc định DE (v1.6.1: signature không chứa tên kênh)
    cb = rz.cta_brand()
    nv = rz.native_voice()
    fn = rz.forbidden_channel_names()
    assert 'Protokolle' in cb.get('signature', '') and 'Raumzeugen' not in cb.get('signature', ''), cb
    assert 'Raumzeugen' in fn and 'Raumfahrt Archiv' in fn, fn
    assert 'Native Spoken Documentary' in nv.get('standard', ''), nv
    ok('rz.cta_brand() (không tên kênh), rz.forbidden_channel_names() & rz.native_voice() mặc định DE đúng luật v1.6.1')

    with tempfile.TemporaryDirectory(prefix='rz-cta-v6-') as d:
        root = Path(d)
        # 3. DE E013 chuẩn 3 nhịp CTA v6.0 nói chung chung là kênh (comment/metadata có tên kênh không bị chặn) -> ĐẠT
        rc, out = _run_check(root, 'E013', 'script.de.md', build_de_script(), {'RZ_PROFILE': '/dev/null'})
        assert rc == 0 and 'CTA v6.0 (3 nhịp)' in out, out
        assert 'chưa có Nhịp 1' not in out and 'chưa thấy câu hỏi' not in out and 'chưa thấy lời mời Like' not in out, out
        assert 'nhắc kênh chung=có' in out, out
        ok('DE E013 đủ 3 nhịp CTA v6.0 nói chung chung là kênh (không nhắc tên kênh, bỏ qua comment/metadata): ĐẠT 0 lỗi 0 cảnh báo CTA')

        # 3b. DE E013 nhắc tên kênh chính xác "Raumzeugen" trong lời đọc -> LỖI chặn cứng
        rc, out = _run_check(root, 'E019', 'script.de.md', build_de_script(mention_channel='Raumzeugen'), {'RZ_PROFILE': '/dev/null'})
        assert rc == 1 and 'cấm nhắc tên kênh "Raumzeugen"' in out, out
        ok('DE nhắc tên kênh "Raumzeugen" trong lời đọc bị chặn cứng (errs)')

        # 3c. DE E013 nhắc alias "Raumfahrt Archiv" trong lời đọc -> LỖI chặn cứng
        rc, out = _run_check(root, 'E020', 'script.de.md', build_de_script(mention_channel='Raumfahrt Archiv'), {'RZ_PROFILE': '/dev/null'})
        assert rc == 1 and 'cấm nhắc tên kênh "Raumfahrt Archiv"' in out, out
        ok('DE nhắc alias "Raumfahrt Archiv" trong lời đọc bị chặn cứng (errs)')

        # 4. DE E013 nhắc đăng ký trong 0-30s đầu -> LỖI chặn
        rc, out = _run_check(root, 'E014', 'script.de.md', build_de_script(early_sub=True), {'RZ_PROFILE': '/dev/null'})
        assert rc == 1 and '0-30 giây đầu' in out, out
        ok('DE nhắc đăng ký trong 0-30 s đầu bị chặn')

        # 5. DE E013 nhắc đăng ký lần 2 -> LỖI chặn
        rc, out = _run_check(root, 'E015', 'script.de.md', build_de_script(dup_sub=True), {'RZ_PROFILE': '/dev/null'})
        assert rc == 1 and 'lần nhắc đăng ký' in out, out
        ok('DE nhắc đăng ký lần 2 bị chặn')

        # 6. DE E013 Amtsdeutsch ở CTA -> LỖI chặn
        rc, out = _run_check(root, 'E016', 'script.de.md', build_de_script(amtsdeutsch=True), {'RZ_PROFILE': '/dev/null'})
        assert rc == 1 and 'Amtsdeutsch' in out, out
        ok('DE giọng hành chính Amtsdeutsch ("Wer ..., kann ... abonnieren") bị chặn')

        # 7. DE E013 chào tạm biệt sáo rỗng ở cuối -> LỖI chặn
        rc, out = _run_check(root, 'E017', 'script.de.md', build_de_script(farewell=True), {'RZ_PROFILE': '/dev/null'})
        assert rc == 1 and 'chào tạm biệt' in out, out
        ok('DE câu chào tạm biệt sáo rỗng ở cuối bị chặn')

        # 8. DE E013 Nhịp 2 nhắc từ "Kommentare" -> cảnh báo
        rc, out = _run_check(root, 'E018', 'script.de.md', build_de_script(nhip2_comment=True), {'RZ_PROFILE': '/dev/null'})
        assert rc == 0 and 'Nhịp 2 (~70-85%) nhắc từ' in out, out
        ok('DE Nhịp 2 nhắc "Kommentare" sinh cảnh báo đúng luật')

        # 9. EN profile (cta_v6.from: 1, Spaceflight Archive forbidden_channel_names + EN script_rules)
        en_root = root / 'en_repo'
        (en_root / 'profile' / 'validators').mkdir(parents=True, exist_ok=True)
        (en_root / 'profile' / 'config.yaml').write_text(
            'voice:\n  words_per_min: 155\n'
            'legacy:\n  ai_label_last_legacy: 0\n'
            'cta_v6:\n  from: 1\n'
            'pack_v58:\n  script_from: 1\n'
            'script:\n  v5_from: 1\n'
            'length_groups: ["12-18", "15-20", "22-26"]\n',
            encoding='utf-8',
        )
        (en_root / 'profile' / 'validators' / 'script_rules.yaml').write_text(
            'rival: []\ncliche: []\nus_units: ""\nformal_address: ""\n'
            'subscribe: "\\\\b(subscribe|hit the bell|notification bell)\\\\b"\n'
            'subscribe_only: "\\\\b(subscribe|hit the bell|notification bell)\\\\b"\n'
            'like_comment: "\\\\b(like|comment|below|tell us|drop your)\\\\b"\n'
            'comment_word: "\\\\b(comment|comments|drop a comment|tell us below)\\\\b"\n'
            'raw_sub_beg: "\\\\b(smash\\\\s+(that\\\\s+)?(like|subscribe)|hit\\\\s+the\\\\s+bell|notification\\\\s+bell)\\\\b"\n'
            'greeting: "^(hey guys|hello everyone|welcome back)"\n'
            'farewell: "(goodbye|see you next time|thanks for watching|bye everyone)"\n'
            'direct_address: ""\n'
            'cta_v6_nhip1_max_words: 28\n'
            'min_minutes: 12\nmax_minutes: 30\n',
            encoding='utf-8',
        )
        prof_en = en_root / 'studio-profile.yaml'
        prof_en.write_text(
            'channel_id: spaceflight_archive\nchannel_name: Spaceflight Archive\nlanguage: en\n'
            'forbidden_channel_names: ["Spaceflight Archive"]\n'
            f'script_file: script.en.md\nconfig: {en_root / "profile" / "config.yaml"}\n'
            'length_groups: ["12-18", "15-20", "22-26"]\n'
            'cta_brand:\n  channel_name: Spaceflight Archive\n'
            '  signature: "Every mission leaves a paper trail. On this channel, we read it so the people in it aren\'t forgotten."\n'
            'native_voice:\n  standard: "100% Native American English (14 Native + 6 TTS)"\n'
            f'validators:\n  script_rules: {en_root / "profile" / "validators" / "script_rules.yaml"}\n',
            encoding='utf-8',
        )
        rc, out = _run_check(en_root, 'E001', 'script.en.md', build_en_script(), {'RZ_PROFILE': str(prof_en)})
        assert rc == 0 and 'CTA v6.0 (3 nhịp)' in out, out
        assert 'chưa có Nhịp 1' not in out and 'chưa thấy lời mời Like' not in out and 'nhắc kênh chung=có' in out, out
        ok('EN E001 đủ 3 nhịp CTA v6.0 nói chung chung "this channel" (không nhắc tên kênh): ĐẠT 0 lỗi')

        rc, out = _run_check(en_root, 'E004', 'script.en.md', build_en_script(mention_channel='Spaceflight Archive'), {'RZ_PROFILE': str(prof_en)})
        assert rc == 1 and 'cấm nhắc tên kênh "Spaceflight Archive"' in out, out
        ok('EN nhắc tên kênh "Spaceflight Archive" trong lời đọc bị chặn cứng (errs)')

        rc, out = _run_check(en_root, 'E002', 'script.en.md', build_en_script(farewell=True), {'RZ_PROFILE': str(prof_en)})
        assert rc == 1 and 'chào tạm biệt' in out, out
        ok('EN câu chào "Thanks for watching / see you next time" bị chặn')

        rc, out = _run_check(en_root, 'E003', 'script.en.md', build_en_script(raw_beg=True), {'RZ_PROFILE': str(prof_en)})
        assert rc == 1 and 'xin đăng ký/like thô' in out, out
        ok('EN xin sub thô ("Smash that subscribe button / hit the bell") bị chặn')

    print(f'\nTỔNG: {len(OK)} mục ĐẠT')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
