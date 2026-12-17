"""Hook Standard v1.7 (core v1.7.0): kiểm máy H1/H2/H3/H6 chỉ cảnh báo, cờ rollback, mốc áp DE E013 / EN E003.

Chạy: .venv/bin/python core/tests/test_hook_v17.py (hoặc pytest).
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scripts'))
sys.path.insert(0, str(HERE))
import hook_v17 as h  # noqa: E402

try:
    import yaml
except ModuleNotFoundError:  # pragma: no cover
    yaml = None

DE_GOOD = """# ghi chú
---
Rund 200 Meter vor der ISS kommt Boeings Starliner nicht mehr weiter.
Kommandant Butch Wilmore übernimmt die Handsteuerung, neben ihm sitzt Suni Williams.
Am Servicemodul schaltet die Bordsoftware ein Steuertriebwerk nach dem anderen ab.

Geplant sind rund acht Tage an der Station.
Zurück kommen die beiden erst nach 286 Tagen – und nicht mit Boeing.
Warum holt die NASA ihre eigenen Leute nicht mit dieser Kapsel zurück?

Damals sprach die NASA öffentlich von abgeschalteten Triebwerken.
Dass die Kapsel zeitweise nicht mehr voll steuerbar war, steht erst knapp zwei Jahre später in einem offiziellen Bericht.

Abonnier diesen Kanal – dann gehen wir den Bericht gemeinsam durch, vom Haltepunkt bis zur Entscheidung in Houston.

[KAPITEL: Haltepunkt]
Der Rest der Geschichte.
"""
NAMES_DE = ['Butch Wilmore', 'Suni Williams']

EN_GOOD = """Douglas Broome runs the Hubble program.
Today he has to tell reporters what went wrong with a 1.5 billion dollar telescope.

[O-TON o01]

Hubble's main mirror is the wrong shape.
Its edge is too flat by 0.002 millimeters, about one-fiftieth the width of a human hair.
Every star in its pictures now sits inside a fuzzy halo.
How does a flaw that small slip past the factory's main test and force a rescue in orbit?

Back on Earth, Kodak's backup mirror has exactly the right shape.
It will never fly.

Subscribe, and we'll trace that flaw from a polishing plant in Connecticut to five spacewalks in a row.

[CHAPTER: Polishing]
More.
"""
SUB_EN = r'\b(subscribe|hit the bell|notification bell)\b'

FILLER_DE = ' '.join(['Die Station zieht weiter ihre Bahn über den Pazifik und das Licht wandert langsam über die Paneele.'] * 6)


def codes(res, kind='warns'):
    return [x.split('[', 1)[1].split(']', 1)[0] for x in res[kind]]


def test_de_sample_hook_passes_clean():
    r = h.check(DE_GOOD, 'de', {}, names=NAMES_DE)
    assert r['warns'] == [], r['warns']
    assert '## Hook v1.7' in r['md'] and 'chữ ~66 (câu hỏi)' in r['md']


def test_en_sample_hook_with_oton_passes_and_oton_not_counted():
    r = h.check(EN_GOOD, 'en', {}, names=['Douglas Broome'], oton_dur={'o01': 9.0}, subscribe_re=SUB_EN)
    assert r['warns'] == [], r['warns']
    ev = h.parse(EN_GOOD, {'o01': 9.0})
    assert any(e[0] == 'oton' and e[2] == 9.0 for e in ev)


def test_h1_date_and_history_openers_warn_de_en():
    for src, lg in (('Am 28. Januar 1986 ist es kalt in Florida. Warum?', 'de'),
                    ('Im Jahr 1962 zündet die USA eine Bombe im All. Warum?', 'de'),
                    ('Im Kalten Krieg zählt jede Rakete. Warum?', 'de'),
                    ('Seit Jahrhunderten träumt der Mensch vom Mond. Warum?', 'de'),
                    ('In 1990, NASA launched Hubble. Why?', 'en'),
                    ('It is April 1970. Why?', 'en'),
                    ('Since the dawn of time, humans have looked up. Why?', 'en')):
        assert 'H1' in codes(h.check(src, lg, {})), src


def test_h1_number_measure_not_a_date():
    r = h.check('2000 Meter über dem Pazifik reißt ein Kabel. Warum?', 'de', {})
    assert 'H1' not in codes(r), r['warns']
    r = h.check('Rund zweihundert Meter vor der Station hängt ein Raumschiff. Warum?', 'de', {})
    assert 'H1' not in codes(r, 'info'), r['info']          # số viết bằng chữ ghép (zweihundert) vẫn tính
    r = h.check('Ein Kabel reißt über dem Pazifik. Warum?', 'de', {})
    assert 'H1' in codes(r, 'info')          # thiếu con số chỉ là info


def test_h2_missing_and_late_question_warn():
    r = h.check('Die Kapsel dreht sich. Zwei Menschen an Bord warten. ' + FILLER_DE, 'de', {})
    assert any('chưa thấy khoảng trống' in w for w in r['warns'])
    r = h.check('Die Kapsel dreht sich. Zwei Menschen an Bord warten. ' + FILLER_DE + ' Warum dreht sie sich?', 'de', {})
    assert any('muộn hơn ≈ 76' in w for w in r['warns']), r['warns']


def test_h2_hanging_statement_marker_counts():
    src = ('Die Kapsel dreht sich. Zwei Menschen an Bord warten.\n'
           'Eine Schraube erklärt später alles. <!-- H2 -->\n\n' + FILLER_DE)
    r = h.check(src, 'de', {})
    assert not any('[H2]' in w for w in r['warns']), r['warns']
    assert 'câu treo' in r['md']


def test_h2_question_in_quote_ignored_and_must_precede_subscribe():
    src = ('Zwei Menschen an Bord hören „Hört ihr uns?“ im Funk.\n'
           'Abonnier diesen Kanal und bleib dran.\nWarum bricht der Funk ab?')
    r = h.check(src, 'de', {})
    assert any('trước Nhịp 1' in w for w in r['warns']), r['warns']


def test_h2_oton_open_tightens_limit():
    body = ' '.join(['Zwei Menschen an Bord warten auf ein Signal aus Houston.'] * 6) + ' Warum schweigt Houston?'
    src = '[O-TON o01]\n\n' + body
    n = h.nwords(body)
    assert 54 < n <= 76
    assert any('O-Ton ≥ 12 s' in w for w in h.check(src, 'de', {}, oton_dur={'o01': 14})['warns'])
    assert not any('[H2]' in w for w in h.check(src, 'de', {}, oton_dur={'o01': 8})['warns'])


def test_h3_people_and_named_person():
    src = 'Die Kapsel dreht sich über dem Pazifik. Warum dreht sie sich? ' + FILLER_DE
    r = h.check(src, 'de', {}, names=['Butch Wilmore'])
    assert codes(r).count('H3') == 2, r['warns']
    r = h.check(src, 'de', {})
    assert any('không lấy được tên' in x for x in r['info'])


def test_h6_long_hook_info():
    src = 'Zwei Menschen an Bord. Warum? ' + FILLER_DE + ' ' + FILLER_DE + ' Abonnier diesen Kanal.'
    r = h.check(src, 'de', {})
    assert 'H6' in codes(r, 'info')


def test_cfg_per_language_override_and_rules_override():
    src = 'Die Kapsel dreht sich. Zwei Menschen an Bord. ' + FILLER_DE + ' Warum?'
    r = h.check(src, 'de', {'h2_words': {'de': 500, 'en': 90}})
    assert not any('[H2]' in w for w in r['warns'])
    r = h.check('Kaboom startet heute. Zwei Menschen an Bord. Warum?', 'de', {},
                rules={'hook_v17': {'date_open_re': r'^kaboom'}})
    assert 'H1' in codes(r)


def test_in_scope_rollback_and_dates():
    cfg = {'enabled': True, 'from': {'de': 'E013', 'en': 'E003'}}
    assert h.in_scope('E013_x', cfg, 'de') and not h.in_scope('E012_x', cfg, 'de')
    assert h.in_scope('E003_x', cfg, 'en') and not h.in_scope('E002_x', cfg, 'en')
    assert not h.in_scope('E020_x', dict(cfg, enabled=False), 'de')


def test_defaults_yaml_block():
    if yaml is None:
        return
    d = yaml.safe_load((HERE.parent / 'config.defaults.yaml').read_text(encoding='utf-8'))['hook_v17']
    assert d['enabled'] is True and d['from'] == {'de': 'E013', 'en': 'E003'}
    assert d['h2_words'] == {'de': 76, 'en': 90} and d['h3_name_words'] == {'de': 195, 'en': 232}


def test_never_errors_and_script_check_wires_warns_only():
    sc = (HERE.parent / 'scripts' / 'script_check.py').read_text(encoding='utf-8')
    seg = sc.split('# Hook Standard v1.7', 1)[1].split('lens = ', 1)[0]
    assert 'warns += h17r' in seg and 'errs.append' not in seg and 'errs +=' not in seg
    r = h.check('', 'de', {})
    assert set(r) == {'warns', 'info', 'rows', 'md'} and not r['warns']



def test_script_check_end_to_end_de_scope():
    """script_check.py thật: E013 có mục Hook v1.7 + cảnh báo H2, rc 0 (không lỗi chặn mới); E012 không có mục."""
    import tempfile
    import test_cta_v6 as t6
    with tempfile.TemporaryDirectory(prefix='rz-hook17-') as td:
        root = Path(td)
        rc, out = t6._run_check(root, 'E013', 'script.de.md', t6.build_de_script(), {'RZ_PROFILE': '/dev/null'})
        assert rc == 0 and '## Hook v1.7' in out and 'Hook v1.7 [H2]' in out, out[-3000:]
        rc, out = t6._run_check(root, 'E012', 'script.de.md', t6.build_de_script(), {'RZ_PROFILE': '/dev/null'})
        assert '## Hook v1.7' not in out, out[-2000:]

if __name__ == '__main__':
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith('test_') and callable(fn):
            try:
                fn()
                print(f'ĐẠT  {name}')
            except AssertionError as e:  # noqa: PERF203
                fails += 1
                print(f'TRƯỢT {name}: {e}')
    print(f'{"TRƯỢT" if fails else "ĐẠT"}: {fails} ca trượt')
    sys.exit(1 if fails else 0)
