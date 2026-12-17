"""TP/TN cho Storytelling v1.5 (item 87). Chạy: .venv/bin/python core/tests/test_storytelling_v15.py (hoặc pytest)."""
import inspect
import sys
import tempfile
from pathlib import Path

import yaml

try:
    import pytest
    _parametrize = pytest.mark.parametrize
except ModuleNotFoundError:
    pytest = None

    def _parametrize(argnames, argvalues):
        def deco(fn):
            fn._param_cases = (argnames, list(argvalues))
            return fn
        return deco

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import storytelling_v15 as st  # noqa: E402

FIX = Path(__file__).parent / 'fixtures'
R = {lg: yaml.safe_load((FIX / f'script_rules_{lg}.yaml').read_text(encoding='utf-8'))['storytelling_v15']
     for lg in ('de', 'en')}
C = {lg: st.compile_rules(R[lg]) for lg in R}


def go(src, lg='de', **kw):
    return st.analyze(src, R[lg], {}, **kw)


def has(res, code, needle=''):
    return any(c == code and needle in (t or '') for c, t in res['hits'])


def bud(res, code, needle=''):
    return any(c == code and needle in t for c, t in res['budget'])


def zone(res, text):
    return {t: z for t, z, _ in res['sents']}[text]


def test_rules_compile_and_yaml_booleans():
    for lg in R:
        assert C[lg]['codes'] and C[lg]['protect']
    assert all(isinstance(w, str) for w in R['en']['split_openers'])   # 'No', 'On' không thành bool


# ---------- LN-03.1 split_sents ----------
@_parametrize('lg,text,n', [
    ('de', 'Im 20. Jahrhundert fliegt zum 1. Mal eine Rakete 2,5 Mio. Kilometer weit.', 1),
    ('de', 'Die Crew, u. a. Kommandant Lovell, wartet auf Daten. Dann kommt das Signal.', 2),
    ('de', 'Das Paket wiegt inkl. Hülle 40 kg. Dann startet es.', 2),
    ('de', 'Es sind 12. Die Crew wartet.', 2),
    ('de', 'Am 5. September 1977 startet die Sonde.', 1),
    ('en', 'At 8:59 a.m. Columbia passes over the U.S. while Lt. Col. John F. Kennedy watches.', 1),
    ('en', 'The capsule lands near the U.S. The crew is safe.', 2),
    ('en', 'Charles Conrad Jr. flies the lunar module, and Alan B. Shepard waits.', 1),
    ('en', 'The test runs at 11 p.m. on a Friday.', 1),
])
def test_split(lg, text, n):
    assert len(st.split_sents(text, C[lg])) == n


# ---------- LN-03.4 QUOTE, comment, O-TON, cta2 ----------
def test_quote_keeps_end_punct_de_and_swiss():
    assert st.split_sents('Swigert sagt: „Okay, Houston, wir hatten hier ein Problem.“ Das Kontrollzentrum reagiert sofort.',
                          C['de']) == ['Swigert sagt: ZITAT.', 'Das Kontrollzentrum reagiert sofort.']
    assert len(st.split_sents('Der Ingenieur sagt: «Das hält nicht.» Niemand widerspricht.', C['de'])) == 2


def test_quote_question_is_not_narrator_question():
    assert not has(go('Lovell fragt: „Wo ist der Sauerstoff?“ Weil niemand antwortet, wartet er.'), 'AI-07')


def test_inline_comment_removed_not_line():
    r = go('Die Kapsel dreht sich langsam. <!-- 3D: F12, F14 --> Lovell greift zum Steuer.\n')
    assert 'Lovell greift zum Steuer.' in [t for t, _, _ in r['sents']] and not has(r, 'L2')


def test_a11_header_before_hr_ignored_and_lines_preserved():
    src = (
        '# E013 Skript\n'
        '- Thang câu hỏi: 1. Tại sao 1970, 1971, 1972? 2. Có cứu được không?\n'
        '- Ghi chú: 10, 20, 30, 40, 50.\n'
        '\n---\n\n'
        'Lovell prüft den Druck im Tank.\n'
    )
    r = go(src)
    assert len(r['sents']) == 1 and r['sents'][0][0] == 'Lovell prüft den Druck im Tank.'
    assert not r['hits']


def test_cta2_inline_comment_and_answered_next():
    r = go('Was hättest du an seiner Stelle entschieden? <!-- cta2 -->\nDie Antwort kennt nur Lovell.\n')
    assert r['sents'][0][2] == ['cta2']
    assert has(r, 'L4', 'Die Antwort') and not has(r, 'AI-07')


def test_cta2_auto_from_sent_times():
    q = 'Hättest du den Abbruch befohlen?'
    r = go(f'Lovell wartet.\n\n{q}\n\nHouston schweigt.\n',
           sent_times=[(0, 'Lovell wartet.'), (800, q), (900, 'Houston schweigt.')], total_sec=1000)
    assert 'cta2' in r['sents'][1][2]


@_parametrize('src,expect', [
    ('Warum fällt der Druck?\nWeil ein Tank explodiert ist.\n', True),
    ('Warum fällt der Druck?\n[O-TON: Lovell, 1970]\nWeil ein Tank explodiert ist.\n', False),
])
def test_ai07_blocked_by_oton(src, expect):
    assert has(go(src), 'AI-07') is expect


def test_brand_tail_exempt_across_pause():
    src = ('[KAPITEL: Ende]\nLovell landet sicher im Pazifik, und die Bergung dauert keine Stunde.\n\n'
           'Wir waren nicht dabei. Aber die Protokolle waren es.\n\n[PAUSE 1.0s]\n\n'
           'Genau die holen wir hier auf dem Kanal wieder ans Licht. Lass gern ein Like da.\n')
    r = go(src, wpm=150)
    assert 'brand' in {t: g for t, _, g in r['sents']}['Wir waren nicht dabei.']
    assert not r['hits'] and not r['budget']


def test_brand_tail_exempt_en_generic_channel():
    src = ('[KAPITEL: Close]\nThe crew splashes down safely in the Pacific.\n\n'
           "Every mission leaves a paper trail. On this channel, we read it so the people in it aren't forgotten.\n\n"
           '[PAUSE 1.0s]\n\nHit like and drop a comment below.\n')
    r = go(src, 'en', wpm=155)
    assert 'brand' in {t: g for t, _, g in r['sents']}['Every mission leaves a paper trail.']
    assert not r['hits'] and not r['budget']


# ---------- LN-05 vùng thời gian thực ----------
def test_act3_comment_spacing_and_auto_realtime():
    r = go('[KAPITEL: Start]\nLovell prüft die Liste.\n[KAPITEL: Abstieg]\n<!-- act 3 -->\nDer Funk bricht ab.\n')
    assert zone(r, 'Der Funk bricht ab.') == 'realtime'
    r = go('[KAPITEL: Start]\nLovell prüft die Liste.\n[KAPITEL: Druck]\n'
           'Um 21:07 Uhr fällt der Druck. Lovell meldet es. Um 21:08 Uhr reagiert Houston.\n')
    assert zone(r, 'Lovell meldet es.') == 'realtime'


# ---------- LN-03.5 & B6 timeline ----------
def test_clock_date_year_regexes():
    de, en = C['de'], C['en']
    assert de['clock_re'].search('Um 14 Uhr 30 zündet das Triebwerk.')
    assert not de['clock_re'].search('Das Modell im Maßstab 1:10 steht im Museum.')
    assert en['clock_re'].search('At 8:59 and 32 seconds, the signal returns.').group(0).endswith('32 seconds')
    assert st.count_numbers('At T-minus 10 seconds, the count holds.', en) == 0
    assert en['date_calendar_re'].search('Apollo 10 launches in May 1969.')
    assert not de['year_re'].search('Der Hitzeschild hält 1800 Grad aus.')


# ---------- B1, B2 con số ----------
@_parametrize('lg,text,n', [
    ('en', 'The shield reaches 2,900 degrees Fahrenheit — roughly 1,600 Celsius.', 1),
    ('en', 'AS-204, F-1, J-2, RS-25, X-15, B-52, fuel cell 2, Pad 39A and the V-2 all appear.', 0),
    ('de', 'Apollo 13, Sojus T-15, LC-39A, Ariane 5, die A-4 und die Stufe 2 tauchen auf.', 0),
    ('de', 'Der Hitzeschild hält 1800 Grad aus, die Antenne braucht 2000 Watt.', 2),
    ('de', 'Gib mir 3 Minuten.', 1),
    ('de', 'Im 20. Jahrhundert fliegt zum 1. Mal eine Rakete.', 0),
])
def test_count_numbers(lg, text, n):
    assert st.count_numbers(text, C[lg]) == n


# ---------- LN-04.2 & A2/A3 AI-01 ----------
@_parametrize('lg,src', [
    ('de', 'Apollo 12 hatte kein Glück. Apollo 12 war vorbereitet.'),
    ('de', 'Nicht der Computer. Sondern der Mensch.'),
    ('de', 'Kein Fehler. Nur Pech.'),
    ('de', 'Es geht hier nicht um Geld, sondern um Zeit.'),
    ('de', 'Die Ingenieure raten nicht. Sie rechnen.'),
    ('en', 'Not a software bug. A hardware failure.'),
    ('en', "Apollo 12 wasn't lucky. Apollo 12 was prepared."),
    ('en', "Engineers weren't guessing. They were calculating."),
    ('en', 'The program was less about science and more about prestige.'),
    ('en', 'The seal failed not because of the cold, but because of the design.'),
])
def test_ai01_tp(lg, src):
    assert bud(go(src, lg), 'AI-01')


@_parametrize('lg,src', [
    ('de', 'Das war damals nicht der Plan. Die NASA wollte schon im Mai starten.'),
    ('de', 'Die NASA entscheidet sich nicht für den Abbruch der Mission, sondern für einen zweiten Versuch am nächsten Morgen.'),
    ('en', 'It was not a thunderstorm. The radar shows light rain.'),
    ('en', 'Engineers had not only to rebuild the hatch but also to rewrite every procedure.'),
])
def test_ai01_tn(lg, src):
    assert not bud(go(src, lg), 'AI-01')


# ---------- LN-03.2 ngân sách L3 ----------
def test_l3_budget_dedup_and_first_is_info():
    r = go('[KAPITEL: A]\nManchmal ist das All nicht leer, sondern tödlich.\n')
    assert bud(r, 'AI-01') and bud(r, 'AI-04') and not has(r, 'L3') and not r['self_fix']
    r = go('[KAPITEL: A]\nApollo 12 hatte kein Glück. Apollo 12 war vorbereitet.\n\n'
           'Manchmal ist das All nicht leer, sondern tödlich.\n')
    assert sum(c == 'L3' for c, _ in r['hits']) == 1 and has(r, 'L3', 'Manchmal')


# ---------- LN-04.5 AI-02 ----------
def test_ai02_same_start_and_kein_once():
    r = go('Kein Funk. Kein Licht. Keine Wärme.\n\nDie Crew wartet in der Kälte auf ein Zeichen aus Houston.\n\n'
           'Kein Ton. Kein Signal. Keine Antwort.\n')
    assert bud(r, 'AI-02') and has(r, 'L3', 'Keine Antwort')
    assert not bud(go('Er wartet. Er rechnet. Er wartet wieder.'), 'AI-02')
    assert bud(go('Houston calls. Houston waits. Houston calls again.', 'en'), 'AI-02')


# ---------- LN-03.3 & LN-04.5 AI-03 ----------
def test_ai03_lemma_groups_and_literal_terms():
    assert sum(c == 'AI-03' for c, _ in go('Es wird still in der Kapsel. Die Stille dauert lange. '
                                           'Lovell hört die stillen Pumpen.')['hits']) == 2
    assert not has(go('Apollo crews navigate by the stars over the lunar landscape. '
                      'The radio silence lasts four minutes.', 'en'), 'AI-03')
    assert has(go('Der Fehler entpuppt sich als verhängnisvoll.'), 'AI-03')


# ---------- LN-04.3 AI-04 ----------
@_parametrize('src,expect', [
    ('Der Weltraum verzeiht keine Fehler.', True),
    ('Die Technik an Bord ist 47 Jahre alt.', False),
    ('Das Risiko bleibt für den Rückflug zu hoch.', False),
])
def test_ai04_de(src, expect):
    assert bud(go(src), 'AI-04') is expect


def test_ai05_and_ai15():
    assert has(go('Klingt nach Routine. Ist es aber nicht.'), 'AI-05')
    assert has(go('Das Problem dabei: Der Tank ist leer.'), 'AI-15')
    assert has(go('There was just one problem: the valve.', 'en'), 'AI-15')


# ---------- B3 AI-09 ----------
def test_ai09_en_anchor_and_repeat():
    assert not has(go('Conrad could not remember where the switch was.', 'en'), 'AI-09')
    r = go('Remember where the switch was. The crew climbs in.\n\nRemember where the switch was.\n', 'en')
    assert sum(c == 'AI-09' for c, _ in r['hits']) == 1 and any('[AI-09]' in x for x in r['info'])
    assert has(go('Fast forward to 1986.', 'en'), 'AI-09')


# ---------- LN-04.4 & B6 AI-10 ----------
def test_ai10_no_bare_digit_escape_and_physical_leicht():
    assert has(go('In 1969, it was a terrifying, nerve-wracking moment for Apollo 12.', 'en'), 'AI-10')
    assert not has(go('It was a tense hour. If the seal failed, the crew had no second hatch.', 'en'), 'AI-10')
    assert not has(go('Die Luke lässt sich nicht leicht öffnen.'), 'AI-10')
    assert has(go('Die Entscheidung fällt ihm alles andere als leicht.'), 'AI-10')


# ---------- LN-04.1 & A1 AI-12 ----------
@_parametrize('lg,src,expect', [
    ('en', 'Mission Control loses communication with the station during ignition.', False),
    ('de', 'Die Raumstation verliert ihre Position, und die Steuerung der Heizung fällt aus.', False),
    ('de', 'Die Überprüfung der Bewertung führt zur Neuausrichtung der Planung.', True),
    ('en', 'The implementation of the modification required the coordination of management.', True),
    ('en', 'The valve fails, sealing their fate.', True),
])
def test_ai12(lg, src, expect):
    assert has(go(src, lg), 'AI-12') is expect


# ---------- B5 L5 ----------
def test_l5_skips_cold_open_and_last_and_noch():
    base = ('Die Kapsel steht bereit.\n[KAPITEL: A]\nLovell prüft die Ventile. Doch bald wird alles anders.\n'
            '[KAPITEL: B]\nHouston rechnet neu. {end}\n[KAPITEL: C]\nDoch bald wird alles anders.\n')
    assert has(go(base.format(end='Aber das Schlimmste kommt erst.')), 'AI-08', 'Schlimmste')
    assert not has(go(base.format(end='Noch heute liegt das Wrack im Pazifik.')), 'AI-08')


# ---------- LN-02 & LN-05 L6 ----------
def test_l6_names_role_fallback():
    filler = ' '.join(['Das Team prüft die Daten erneut und schreibt einen Bericht für die Leitung.'] * 7)
    src = f'Die Kapsel steht bereit.\n[KAPITEL: Prüfung]\n{filler}\n'
    assert has(go(src, names=['Lovell']), 'L6') and not has(go(src, names=['Lovell']), 'AI-10')
    assert not has(go(src.replace('Das Team prüft', 'Lovell prüft', 1), names=['Lovell']), 'L6')
    r = go(src)
    assert not has(r, 'L6') and any(x.startswith('L6:') for x in r['info'])
    assert not has(go(src.replace('Das Team prüft', 'Flugdirektor Kranz prüft', 1)), 'L6')


# ---------- B4 L7 ----------
def test_l7_dach_core():
    src = ('[KAPITEL: A]\nLovell wartet auf das Signal aus Houston.\n'
           '[KAPITEL: B]\n<!-- echtzeit -->\nUm 21:07 Uhr zündet das Triebwerk. Lovell zählt.\n'
           '[KAPITEL: C]\nDarmstadt empfängt das Signal nicht.\n')
    assert has(go(src), 'L7', 'Darmstadt')
    assert not has(go(src, status={'dach_core': True}), 'L7')
    assert has(go('Übrigens hat das mit der Landung nichts zu tun.', status={'dach_core': True}), 'L7')


# ---------- C3 trần, ưu tiên, self_fix ----------
def test_warn_cap_priority_and_self_fix():
    src = '\n\n'.join(['Es sind 11, 12 und 13 Tonnen.'] * 70) + '\n\nEs ist kalt. Es ist dunkel.\n'
    r = go(src, minutes=25)
    assert len(r['warns']) == 60 and all('[L2]' in w for w in r['warns'])
    assert 'cắt 11' in r['md'] and all('[L2]' in x for x in r['self_fix'])
    r = go('In 1969, it was a terrifying, nerve-wracking moment for Apollo 12.', 'en')
    assert r['warns'] and not r['self_fix']           # AI-10 không tự sửa


# ---------- C4 schema from ----------
def test_in_scope_flat_and_dict():
    assert st.in_scope(Path('E013_x'), {'from': 'E013'}, 'de')
    assert not st.in_scope(Path('E012_x'), {'from': 'E013'}, 'de')
    assert not st.in_scope(Path('E001_x'), {'from': {'de': 'E013', 'en': 'E002'}}, 'en')
    assert not st.in_scope(Path('E020_x'), {'from': 'E013', 'enabled': False}, 'de')


# ---------- L0 trần ngày + ngoại lệ mốc bản lề đặc biệt quan trọng ----------
def test_year_chain_and_date_cap():
    assert has(go('Die Pläne entstehen 1969. Erst 1970 fliegt das Modul. 1972 endet das Programm.\n'), 'L0', '1972')
    six = '\n\n'.join(f'Die Sonde sendet am {d}. März 1970 einen Wert.' for d in range(1, 7))
    r = go(six)
    assert sum(c == 'L0' for c, _ in r['hits']) == 1
    assert any('vượt trần mặc định' in w and 'ngoại lệ L0' in w and 'thẻ Cấp 2' in w for w in r['warns'])
    # Tập ngắn DE (<= 20 phút): trần mặc định 4, mốc thứ 5 cảnh báo kèm ngoại lệ L0
    five = '\n\n'.join(f'Die Sonde sendet am {d}. März 1970 einen Wert.' for d in range(1, 6))
    r_short = go(five, minutes=18)
    assert sum(c == 'L0' for c, _ in r_short['hits']) == 1
    assert any('(cả tập ≤ 4)' in w and 'ngoại lệ L0' in w for w in r_short['warns'])


# ================= Vòng 2 → Vòng 3 (qc_r2.md) =================

# ---------- LN-2.1 split DE ----------
@_parametrize('text,n', [
    ('Im 20. Jahrhundert fliegt zum 1. Mal eine Rakete 2,5 Mio. Kilometer weit.', 1),
    ('Das zeigen u. a. Messdaten inkl. Telemetrie.', 1),
    ('Es sind 12. Die Crew wartet.', 2),
    ('Am 5. September 1977 startet Voyager 1.', 1),
    ('Die Sonde fliegt 2,5 Mrd. Kilometer weit. Dann bricht der Kontakt ab.', 2),
])
def test_split_de_r3(text, n):
    assert len(st.split_sents(text, C['de'])) == n


# ---------- LN-2.4 run() + cast phân biệt hoa thường ----------
def test_run_no_false_cast_de_en(tmp_path):
    de, en = tmp_path / 'de', tmp_path / 'en'
    de.mkdir()
    en.mkdir()
    (de / 'facts.md').write_text(
        '# Fakten\n## Wichtige Daten\nWichtige Daten: Start am 11. April 1970.\n- Erste Stufe: S-IC\n'
        'Hoher Druck im Tank 2.\nNeue Messwerte kommen aus Houston.\nLange Pause im Funkverkehr.\n'
        '- Jim Lovell, Kommandant\nFlugdirektor Kranz leitet das Team.\n', encoding='utf-8')
    body = ' '.join(['Wichtige Daten fehlen, die Erste Stufe brennt, der Druck steigt, '
                     'Neue Messwerte zeigen eine Lange Pause.'] * 6)
    src = f'Die Kapsel steht bereit.\n[KAPITEL: Daten]\n{body}\n[KAPITEL: Ende]\nLovell landet sicher.\n'
    assert st.extract_names(de, R['de'], src) == ['Lovell']
    r = st.run(de, src, R['de'], {})
    assert r['names'] == ['Lovell'] and has(r, 'L6')

    (en / 'facts.md').write_text(
        '## Main Engine\nHeat Shield tiles crack.\n- Fuel Cell 2 fails.\nLaunch Pad 39A is wet.\n'
        'Commander Lovell reports the bang.\n- Fred Haise (LMP)\n', encoding='utf-8')
    body = ' '.join(['The Main Engine runs hot while the Heat Shield and the Fuel Cell wait on the Launch Pad.'] * 5)
    src = f'The pad waits.\n[CHAPTER: Engine]\n{body}\n[CHAPTER: End]\nLovell lands safely.\n'
    r = st.run(en, src, R['en'], {})
    assert r['names'] == ['Lovell'] and has(r, 'L6')


# ---------- LN-2.3 L0 kỹ thuật (4): date_open ----------
def test_l0_date_open():
    r = go('Am 11. April 1970 startet Apollo 13.\n\nAm 13. April 1970 explodiert ein Tank.\n')
    assert [t for c, t in r['hits'] if c == 'L0'] == ['Am 13. April 1970 explodiert ein Tank.']
    assert not has(go('Der Tank explodiert am 13. April 1970.\n\nAm 11. April 1970 startet Apollo 13.\n'), 'L0')
    r = go('On April 11, 1970, Apollo 13 lifts off.\n\nOn April 13 a tank explodes.\n', 'en')
    assert [t for c, t in r['hits'] if c == 'L0'] == ['On April 13 a tank explodes.']
    src = ('[KAPITEL: Start]\nLovell prüft die Liste.\n[KAPITEL: Abstieg]\n<!-- echtzeit -->\n'
           'Am 20. Juli 1969 setzt die Fähre auf. Am 20. Juli 1969 meldet Houston den Kontakt.\n')
    assert not has(go(src), 'L0')                     # vùng thời gian thực được miễn
    assert 'Câu mở bằng ngày lịch' in go('Am 11. April 1970 startet Apollo 13.\n')['md']


# ---------- M1 không có Cold Open rời ----------
def test_no_cold_open_runs_ch1():
    filler = ' '.join(['Das Team prüft die Daten erneut und schreibt einen Bericht für die Leitung.'] * 7)
    src = f'[KAPITEL: Prüfung]\n{filler}\n[KAPITEL: Ende]\nLovell landet sicher.\n'
    assert has(go(src, names=['Lovell']), 'L6')
    src = ('[KAPITEL: A]\nLovell prüft die Ventile. Doch bald wird alles anders.\n'
           '[KAPITEL: B]\nHouston rechnet neu. Aber das Schlimmste kommt erst.\n'
           '[KAPITEL: C]\nLovell landet sicher.\n')
    assert has(go(src), 'AI-08', 'Schlimmste')


# ---------- M3 cta2 có ngoặc kép ----------
@_parametrize('lg,pre,q,post', [
    ('de', 'Lovell wartet.', 'Hättest du „Abbruch“ gerufen?', 'Houston schweigt.'),
    ('en', 'Lovell waits.', 'Would you have called "abort" at that moment?', 'Houston stays silent.'),
])
def test_cta2_with_quotes(lg, pre, q, post):
    r = go(f'{pre}\n\n{q}\n\n{post}\n', lg, sent_times=[(0, pre), (800, q), (900, post)], total_sec=1000)
    assert 'cta2' in r['sents'][1][2]


# ---------- M2, M4, LN-2.4 biên regex ----------
def test_r2_regex_edges():
    # DE genau: chỉ định vật lý tự nhiên không bị bắt, không vào self_fix
    for s in ('Das ist genau das Ventil, das ausfällt.', 'Genau hier sitzt die Dichtung.',
              'Genau dieser Schalter rettet die Crew.'):
        r = go(s)
        assert not has(r, 'AI-03') and not r['self_fix']
    assert has(go('Genau hier liegt das Problem.'), 'AI-03')
    r = go('Genau in diesem Moment fällt der Druck. Genau in diesem Moment ruft Lovell. '
           'Genau in diesem Moment schweigt Houston.')
    assert sum(c == 'AI-03' for c, _ in r['hits']) == 1          # ngân sách genau_moment = 2
    # EN ^Not tự nhiên
    for s in ('Not far from Houston. The launch pad sits quiet.', 'Not everyone agreed. Some engineers walked out.'):
        assert not bud(go(s, 'en'), 'AI-01')
    assert bud(go('Not luck. Preparation.', 'en'), 'AI-01')
    # DE dữ kiện vật lý khô
    for s in ('Das Ventil öffnet nicht. Es klemmt.', 'Der Druck steigt nicht. Er fällt.'):
        assert not bud(go(s), 'AI-01')
    assert bud(go('Die Ingenieure raten nicht. Sie rechnen.'), 'AI-01')
    # EN -ing nghĩa đen vs sáo essay
    assert not has(go('The wing takes a hit, triggering a master alarm.', 'en'), 'AI-12')
    assert not has(go('The ship passes the moon, marking the halfway point.', 'en'), 'AI-12')
    assert has(go('The last shuttle lands, marking the end of an era.', 'en'), 'AI-12')
    # EN Keep in mind (lần 1 = info)
    r = go('Keep in mind that the valve is brand new.', 'en')
    assert any('[AI-09]' in x for x in r['info'])
    # EN 1st of February, 2003
    m = C['en']['date_calendar_re'].search('Columbia breaks apart on the 1st of February, 2003.')
    assert m and m.group(0) == '1st of February, 2003'
    # M2 ngưỡng câu cụt theo YAML
    assert '(≤ 12%)' in go('The crew waits for a signal from Houston.', 'en')['md']
    assert '(≤ 15%)' in go('Die Crew wartet auf ein Signal aus Houston.')['md']


def _run_standalone() -> int:
    if pytest is not None:
        return int(pytest.main([__file__, '-q']))
    total = 0
    for name, fn in list(globals().items()):
        if not (name.startswith('test_') and callable(fn)):
            continue
        pc = getattr(fn, '_param_cases', None)
        if pc is not None:
            _argnames, cases = pc
            for case in cases:
                args = case if isinstance(case, tuple) else (case,)
                fn(*args)
                total += 1
        else:
            sig = inspect.signature(fn)
            if 'tmp_path' in sig.parameters:
                with tempfile.TemporaryDirectory(prefix='rz-v15-') as td:
                    fn(Path(td))
            else:
                fn()
            total += 1
    print(f'TỔNG: {total} ca ĐẠT')
    return 0


if __name__ == '__main__':
    raise SystemExit(_run_standalone())
