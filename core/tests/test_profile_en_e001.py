"""Kiểm định Profile Contract EN & tập E001 (Final v7.0 Phụ lục B & C).

Chứng minh tập E001 của kênh tiếng Anh (Spaceflight Archive) bật ĐỦ 100% cổng luật hiện hành:
  v5.4 + E008 + cards59 + no-SVG + logo + meta + rotation + bare_codes + allowed_by + voice EN +
  ban_dich EN + sau_dang EN + pack 2.1/2.3/3.8 + render skin logo + quota guard + asset sidecar +
  adaptation DE -> EN (handoff_pack_export, import_pack, edl_auto_remap 4 khóa & Post-Trim Gate).

Chạy độc lập ở cả repo EN lẫn repo DE (tự dựng profile EN trong thư mục tạm khi đang chạy ở repo DE).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SCRIPTS = (HERE.parents[1] / 'core' / 'scripts') if HERE.parent.name == 'core' else (HERE.parent / 'scripts')
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / 'adaptation'))

SCR = Path(tempfile.mkdtemp(prefix='rz-en-e001-')).resolve()
OK: list[str] = []
BAD: list[str] = []


def check(name: str, cond: bool, detail='') -> None:
    (OK if cond else BAD).append(name)
    print(('ĐẠT ' if cond else 'TRƯỢT ') + name + (f'  [{detail}]' if detail and not cond else ''))


def _make_clean_png(path: Path, size: int = 256) -> Path:
    S = 4
    im = Image.new('RGBA', (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size * S / 2
    r = int(size * 0.35 * S)
    d.ellipse([c - r, c - r, c + r, c + r], fill=(80, 120, 170, 255))
    im.resize((size, size), Image.LANCZOS).save(path)
    return path


def _setup_en_profile(root: Path) -> Path:
    """Tạo bộ hồ sơ EN hoàn chỉnh trong `root` để test độc lập 100%."""
    (root / 'profile' / 'validators').mkdir(parents=True, exist_ok=True)
    (root / 'profile' / 'docs').mkdir(parents=True, exist_ok=True)
    (root / 'profile' / 'brand' / 'logo-sa').mkdir(parents=True, exist_ok=True)
    _make_clean_png(root / 'profile' / 'brand' / 'logo-sa' / 'sa-bug-256.png', 256)

    (root / 'profile' / 'config.yaml').write_text("""
voice:
  provider: elevenlabs
  voice_id: nPczCjzI2devNBz1zQrb
  model: eleven_multilingual_v2
  stability: 0.45
  similarity: 0.8
  style: 0.15
  speed: 1.0
  words_per_min: 155
  whisper_lang: en
  audition_from: 1
v3:
  from: 1
v4:
  from: 1
pace:
  from: 1
labels:
  from: 1
doc_look:
  from: 1
captions:
  from: 1
infocards:
  from: 1
sabaan_assets:
  from: 1
  no_svg_from: 1
thumb_choice:
  from: 1
thumb_e008:
  from: 1
thumb_layers:
  from: 1
  plan_lang: en
pack_v58:
  thumb_from: 1
  title_from: 1
  script_from: 1
  kho_from: 1
  pinned_heading: "## Pinned Comment"
  playlists: ["Apollo & Moon Missions", "Near-Disasters in Orbit", "Cold War Space Race"]
brand:
  logo: true
  logo_from: 1
  skin_default: spaceflight_archive
legacy:
  ai_label_last_legacy: 0
meta:
  desc_rules_from: 1
  desc_heading: Description
  chapter_file_suffix: chapters.txt
packaging:
  code_text_from: 1
  rotation_from: 1
ban_dich:
  lang_tag: EN
  desc_heading: Description
roles_v5:
  from: 1
v52:
  from: 1
v53:
  from: 1
v54:
  from: 1
  quota:
    de_reserve_usd: 140.0
    en_buffer_adapt_usd: 35.0
    en_buffer_standalone_usd: 60.0
    en_cap_usd: 1000.0
  preflight:
    tts_min_credits: 55000
    vidiq_min_credits: 130
    vidiq_de_reserve: 120
v59:
  from: 1
frame_check:
  from: 1
  blank_from: 1
script:
  v5_from: 1
script_rubric:
  from: 1
pass:
  scope_from: E001
length_groups: ["12-18", "15-20", "22-26"]
""", encoding='utf-8')

    (root / 'profile' / 'validators' / 'script_rules.yaml').write_text("""
rival:
  - "and that is how the story could have ended"
cliche:
  - "you won't believe what happened next"
  - "the answer will shock you"
us_units: ""
formal_address: ""
subscribe: "\\\\b(subscribe|hit the bell|smash like|like button)\\\\b"
greeting: "^(hey guys|hello everyone|welcome back|what's up)"
disclose_voice: "(synthetic voice|AI-generated voice|AI voice|computer-generated voice)"
disclose_ai: "(AI-generated image|AI illustration|created with AI|artificial intelligence image)"
farewell: "(goodbye|see you next time|thanks for watching|bye everyone)"
turn: "\\\\b(but|however|yet|instead|suddenly)\\\\b"
direct_address: ""
subscribe_max_words: 20
min_minutes: 12
max_minutes: 30
""", encoding='utf-8')

    (root / 'profile' / 'validators' / 'meta_rules.yaml').write_text("""
banned:
  - "NASA CONFIRMS"
  - "SHOCKING"
  - "\\\\bINSANE\\\\b"
title_extra_banned:
  - "\\\\bBREAKING\\\\b"
rivals: ["Primal Space", "Astrum", "Real Engineering"]
channel_names: ["Spaceflight Archive"]
abbr: ["NASA", "ISS", "ESA", "USA", "USSR", "JPL", "KSC", "CO2", "STS", "SCE", "AUX", "CAPCOM", "EVA", "AI"]
desc_heading: Description
required_sections: ["Chapters", "Sources", "Visual and Audio Material", "Transparency"]
transparency_section: Transparency
voice_synth_re: "synthetic|AI-generated voice|AI voice"
ai_token_re: "\\\\b(AI|artificial intelligence)\\\\b"
ai_img_words_re: "image|illustration|graphic|model|scene|animation|generated|created|visual"
voice_words_re: "voice|narrat|speech|audio"
neg_words_re: "\\\\b(no|without|not)\\\\b[^.]*\\\\bAI\\\\b"
cc_modified_words: ["modified", "edited", "cropped"]
stem_suffix_re: "(ing|ed|es|s)$"
long_suffix: "– Original Audio"
warn_straight_quotes: false
greeting_re: "\\\\s*(hello|hey guys|welcome)"
question_words_re: "\\\\b(how|why|what|who|when)\\\\b"
""", encoding='utf-8')

    (root / 'profile' / 'docs' / 'title-thumbnail-rules.md').write_text("""# Title & Thumbnail Rules (EN)

### 2.1 Hard Title Rules
45-70 chars, no clickbait, bare technical codes must include an explanatory word (e.g. "Alarm 1202").

### 2.3 Title + Thumbnail Hook Pairing
Title and 2-line thumbnail hook text must complement each other without repeating words.

### 3.8 E008 Standard Layout
Large real cutout subject on right bleeding top-to-bottom, graphic + white arrow top-left, 2-line ALL CAPS white/yellow hook bottom-left.
""", encoding='utf-8')

    prof = root / 'studio-profile.yaml'
    prof.write_text(f"""
channel_id: spaceflight_archive
language: en
whisper_lang: en
priority: secondary
default_channel: spaceflight_archive
default_skin: spaceflight_archive
script_file: script.en.md
srt_file: en.srt
config: profile/config.yaml
brand_dir: profile/brand
length_groups: ["12-18", "15-20", "22-26"]
validators:
  script_rules: profile/validators/script_rules.yaml
  meta_rules: profile/validators/meta_rules.yaml
docs:
  docs/title-thumbnail-rules.md: profile/docs/title-thumbnail-rules.md
""", encoding='utf-8')
    return prof


def main() -> int:
    try:
        prof = _setup_en_profile(SCR)
        os.environ['RZ_PROFILE'] = str(prof)
        os.environ['RZ_CORE_ANY'] = '1'
        os.environ['RZ_ASSET_LIB'] = str(SCR / 'shared_assets')
        os.environ['RZ_ASSET_LIB_LOCK'] = str(SCR / 'asset_lib.lock')

        import ban_dich
        import check_cutout
        import doctor
        import deliver
        import logo
        import meta_check
        import pack
        import plan_lint
        import render
        import runner
        import rz
        import script_check
        import sigs
        import thumb_layers
        import voice
        import handoff_pack_export
        import import_pack
        import edl_auto_remap

        # Trỏ ROOT/EPISODES sang SCR cho test cô lập
        rz.ROOT = SCR
        rz.EPISODES = SCR / 'episodes'
        rz.reload_config()

        ep = SCR / 'episodes' / 'E001_apollo12-lightning'
        for d in ('goi-dang/thumb', 'qa', 'voice', 'media/raw', 'media/img', 'media/oton', 'build/public/img'):
            (ep / d).mkdir(parents=True, exist_ok=True)
        rz.save_yaml(ep / 'status.yaml', {'code': 'E001', 'skin': 'spaceflight_archive', 'length_group': '12-18', 'can_sep': False})
        (ep / 'log.md').write_text('# E001\n', encoding='utf-8')

        # (1) script_path, srt_path, norm_word, B1 spoken() strips [BEAT_XX]
        check('1a script_path -> script.en.md', rz.script_path(ep).name == 'script.en.md', rz.script_path(ep))
        check('1b srt_path -> goi-dang/en.srt', rz.srt_path(ep).name == 'en.srt', rz.srt_path(ep))
        check("1c norm_word preserves EN apostrophes (don't, Apollo's)",
              rz.norm_word("Don't") == "don't" and rz.norm_word("Apollo's!") == "apollo's",
              (rz.norm_word("Don't"), rz.norm_word("Apollo's!")))
        check('1d B1 rz.spoken strips [BEAT_XX] so Brian never reads it aloud',
              rz.spoken('[BEAT_01] Apollo 12 launched.') == 'Apollo 12 launched.'
              and rz.spoken('[BEAT_14] [RẼ] Three seconds later.') == 'Three seconds later.',
              rz.spoken('[BEAT_01] Apollo 12 launched.'))

        # (2) Tất cả cổng luật bật ngay từ E001
        check('2a v3/v4/v52/v53/v54 active on E001',
              all([rz.v3(ep), rz.v4(ep), rz.v52(ep), rz.v53(ep), rz.v54(ep)]))
        check('2b ai_label_legacy False on E001 (ai_label_last_legacy=0)', not rz.ai_label_legacy(ep))
        check('2c logo.on(E001) True (logo_from=1)', logo.on(ep))
        check('2d cards59(E001) True (v59.from=1)', rz.cards59(ep))
        check('2e thumb_layers / v58_on / e008_on True on E001',
              sigs.thumb_layers_on(ep) and thumb_layers.v58_on(ep) and thumb_layers.e008_on(ep))
        check('2f rotation_on(E001) & code_text_from==1 & desc_rules_from==1',
              sigs.rotation_on(ep) and sigs.code_text_from() == 1 and meta_check.desc_rules_from() == 1)
        check('2g voice.audition_required(E001) True', voice.audition_required(ep))
        check('2h no-SVG active on E001 (blocks illus.method=a)',
              plan_lint._no_svg_from() == 1)
        e_svg, w_svg = [], []
        plan_lint.sabaan_asset_checks(ep, [{'id': 's1', 'kind': 'illus', 'start': 30.0, 'end': 40.0,
                                            'illus': {'method': 'a', 'layers': []}}], {'s1': {'depth': True}}, e_svg, w_svg)
        check('2i sabaan_asset_checks rejects SVG on E001', bool(e_svg), (e_svg, w_svg))

        # (3) script_check EN rules (allows miles/feet/Fahrenheit, length_group 12-18)
        srules = script_check.load_rules()
        check('3a EN script_rules allows US units (us_units empty)', not srules.get('us_units'))
        check('3b EN length_groups includes 12-18', '12-18' in rz.length_groups(), rz.length_groups())
        # bare_codes on title
        check('3c bare_codes catches standalone 1202 and passes Alarm 1202',
              sigs.bare_codes('Apollo 11: 1202 on the Moon') == ['1202']
              and sigs.bare_codes('Apollo 11: Alarm 1202 on the Moon') == [])

        # (4) meta_check EN rules (AI not KI)
        mrules = meta_check.load_rules()
        check('4a meta_rules EN ai_image_claim detects AI visual without KI',
              meta_check.ai_image_claim('Some 3D scenes were created with AI models for clarity.', mrules)
              and not meta_check.ai_image_claim('The narration uses an AI voice.', mrules))

        # (5) deliver.sau_dang_problems EN (## Pinned Comment + EN playlists)
        (ep / 'goi-dang' / 'sau-dang.md').write_text(
            '## Pinned Comment\nWould you have flipped SCE to AUX in 3 seconds?\n\n'
            '## Bình luận ghim (dịch Việt)\nBạn có dám gạt công tắc SCE sang AUX trong 3 giây không?\n\n'
            '## End screen\nApollo 13 oxygen tank\n\n'
            '## Playlist\nNear-Disasters in Orbit\n',
            encoding='utf-8',
        )
        sd_probs = deliver.sau_dang_problems(ep)
        check('5 deliver.sau_dang_problems EN passes on E001', not sd_probs, sd_probs)

        # (6) ban_dich EN (- EN: tag + ## Description + hero/callouts)
        (ep / 'goi-dang' / 'metadata.md').write_text(
            '## Title\n| 1 | Apollo 12 Struck by Lightning: The 3-Second Switch Fix |\n\n'
            '## Description\n```text\nWhy did Apollo 12 lose every telemetry signal 36 seconds after launch?\n```\n\n'
            '## Tags\n```text\napollo 12, nasa\n```\n\n'
            '## Keywords\n```text\napollo 12\n```\n',
            encoding='utf-8',
        )
        (ep / 'script.en.md').write_text('---\n[KAPITEL: Lightning Strike]\nApollo 12 climbed through storm clouds.\n', encoding='utf-8')
        (ep / 'oton.yaml').write_text('', encoding='utf-8')
        (ep / 'goi-dang' / 'chapters.txt').write_text('0:00 Lightning Strike\n', encoding='utf-8')
        rz.save_json(ep / 'edl.json', {
            'scenes': [{
                'id': 's001', 'kind': 'clip',
                'hero': {'kicker': 'NOV 14, 1969', 'head': 'SCE TO AUX'},
                'callouts': [{'text': 'FUEL CELL BUS', 'sub': 'OFFLINE'}],
            }]
        })
        bd_md = ban_dich.render(ep)
        check('6 ban_dich EN uses - EN:, reads ## Description, extracts hero & callouts',
              '- EN: Apollo 12 climbed through storm clouds.' in bd_md
              and '- EN: NOV 14, 1969 · SCE TO AUX' in bd_md
              and '- EN: FUEL CELL BUS · OFFLINE' in bd_md,
              bd_md[:400])

        # (7) allowed_by('thumbnail-vidiq') accepts Neon Medium / agy mcp in _record_valid()
        check('7a allowed_by thumbnail-vidiq includes Neon Medium & agy mcp',
              'gemini-4-neon-medium' in rz.allowed_by('thumbnail-vidiq')
              and 'agy mcp' in rz.allowed_by('thumbnail-vidiq'))
        rec_p = ep / 'qa' / 'vidiq.json'
        rec_p.write_text('{"score": 88}\n', encoding='utf-8')
        g_rec = {'gate': 'thumbnail-vidiq', 'verdict': 'ĐẠT', 'by': 'gemini-4-neon-medium',
                 'out': 'qa/vidiq.json', 'out_sha': rz.file_sha(rec_p)}
        check('7b _record_valid accepts Neon Medium for thumbnail-vidiq', rz._record_valid(ep, g_rec) == '',
              rz._record_valid(ep, g_rec))

        # (8) default_channel & length_groups
        check('8 default_channel == spaceflight_archive', rz.default_channel() == 'spaceflight_archive')

        # (9) voice whisper_lang & pure-Python EN num_word + multi-word EN number phrases (Minor 6)
        check('9a whisper_lang == en', rz.whisper_lang() == 'en')
        check('9b pure-Python EN num_word',
              voice.num_word('twenty-one') == '21' and voice.num_word('first') == '1'
              and voice.num_word('twelve') == '12' and voice.num_word('thousand') == '1000')
        check('9c Minor 6 multi-word EN number phrases (1969, 2026, 2024, 120)',
              [x[0] for x in voice.words_of('In nineteen sixty-nine')] == ['in', '1969']
              and [x[0] for x in voice.words_of('By twenty twenty-six')] == ['by', '2026']
              and [x[0] for x in voice.words_of('In two thousand twenty-four')] == ['in', '2024']
              and [x[0] for x in voice.words_of('Over one hundred twenty miles')] == ['over', '120', 'miles'],
              ([x[0] for x in voice.words_of('In nineteen sixty-nine')],
               [x[0] for x in voice.words_of('In two thousand twenty-four')],
               [x[0] for x in voice.words_of('Over one hundred twenty miles')]))

        # (10) pack.title_thumb_rules_core 2.1/2.3/3.8 + runner.claude_cmd MCP empty + exit 75
        ttr = pack.title_thumb_rules_core()
        check('10a pack.title_thumb_rules_core reads 2.1, 2.3, 3.8 from EN profile',
              '### 2.1 ' in ttr and '### 2.3 ' in ttr and '### 3.8 ' in ttr, ttr[:200])
        ccmd = runner.claude_cmd('test prompt')
        check('10b runner.claude_cmd enforces --max-turns 35 & empty MCP & exit 75',
              '--max-turns' in ccmd and '35' in ccmd and '--strict-mcp-config' in ccmd
              and runner.EMPTY_MCP in ccmd and runner.WEEKLY_LIMIT_EXIT == 75, ccmd)

        # (11) render skin logo hash & skins.extra.ts [optin:file]
        sk_extra = (rz.CORE / 'remotion' / 'src' / 'skins.extra.ts').read_text(encoding='utf-8')
        check('11a skins.extra.ts starts with // [optin:file] & registers spaceflight_archive',
              sk_extra.splitlines()[0].strip() == '// [optin:file]' and 'spaceflight_archive' in sk_extra)
        h_sa = render.code_sha(neutral=False, skin='spaceflight_archive')
        h_rz = render.code_sha(neutral=False, skin='raumzeugen')
        check('11b render.code_sha hashes only active skin logo (differs between skins)', h_sa != h_rz, (h_sa, h_rz))

        # (12) EN quota guard formula + asset sidecar + DE->EN adaptation end-to-end
        eq_ok = doctor.en_quota_guard({'total_usd': 780.0}, mode='standalone')
        eq_block = doctor.en_quota_guard({'total_usd': 810.0}, mode='standalone')
        eq_adapt = doctor.en_quota_guard({'total_usd': 820.0}, mode='adapt')
        check('12a EN quota guard formula ($780+140+60<=1000 ok; $810+140+60>1000 exit 75; $820+140+35<=1000 ok)',
              eq_ok['ok'] and not eq_block['ok'] and eq_block['exit_code'] == 75 and eq_adapt['ok'],
              (eq_ok, eq_block, eq_adapt))

        clean_png = _make_clean_png(SCR / 'saturn_v.png')
        dst_asset = check_cutout.lib_add(clean_png, 'saturn-v-3d', 'Saturn V 3D', 'b', 'NASA 3D', 'PD (NASA)', episode='E001')
        check('12b check_cutout.lib_add writes per-asset <id>.meta.yaml sidecar',
              dst_asset.exists() and dst_asset.with_suffix('.meta.yaml').exists())

        # End-to-end DE -> EN adaptation test (handoff_pack_export read-only -> import_pack -> edl_auto_remap)
        de_ep = SCR / 'de_repo' / 'episodes' / 'E011_apollo12'
        for d in ('qa', 'media/raw', 'media/oton', 'media/img'):
            (de_ep / d).mkdir(parents=True, exist_ok=True)
        (de_ep / 'qa' / 'signoff.json').write_text('{"ok": true}\n', encoding='utf-8')
        (de_ep / 'media' / 'raw' / 'F01.mp4').write_bytes(b'fake-mp4')
        (de_ep / 'media' / 'oton' / 'o01.wav').write_bytes(b'fake-wav')
        shutil.copy2(clean_png, de_ep / 'media' / 'img' / 'saturn.png')
        (de_ep / 'script.de.md').write_text(
            '---\n[KAPITEL: Blitzschlag]\nApollo 12 startet im Gewitter.\n\n[O-TON o01]\n\n'
            'Die Anzeige im Cockpit fällt aus.\n\nDrei Sekunden später rettet ein Schalter die Mission.\n',
            encoding='utf-8',
        )
        rz.save_yaml(de_ep / 'footage.yaml', {
            'F01': {'file': 'media/raw/F01.mp4', 'kind': 'video', 'duration': 60.0, 'license': 'PD (NASA)', 'tags': ['launch']},
            'O01': {'file': 'media/oton/o01.wav', 'kind': 'audio', 'duration': 6.0, 'license': 'PD (NASA)'},
        })
        rz.save_yaml(de_ep / 'oton.yaml', {
            'o01': {'src': 'O01', 'in': 0.0, 'dur': 5.0, 'sub': 'Versucht SCE auf AUX.',
                    'transcript_orig': 'Try SCE to AUX.', 'who': 'John Aaron, EECOM (NASA)'},
        })
        rz.save_yaml(de_ep / 'images.yaml', {'saturn': {'origin': 'nasa3d', 'license': 'PD (NASA)', 'source': 'NASA 3D'}})
        rz.save_json(de_ep / 'edl.json', {
            'scenes': [
                {'id': 's001', 'at': 'ch01_1', 'kind': 'clip', 'src': 'F01', 'in': 0.0},
                {'id': 's002', 'at': 'o01', 'kind': 'clip', 'src': 'F01', 'in': 10.0, 'speed': 1.2,
                 'hero': {'kicker': 'NOV 14, 1969', 'head': 'SCE TO AUX'}},
                {'id': 's003', 'at': 'ch01_2', 'kind': 'illus',
                 'illus': {'method': 'c', 'layers': [{'img': 'saturn', 'role': 'subject'}]}},
                {'id': 's004', 'at': 'ch01_3', 'kind': 'clip', 'src': 'F01', 'in': 20.0},
            ]
        })
        pack_out = SCR / 'handoff_E011'
        man = handoff_pack_export.export_handoff_pack(de_ep, pack_out)
        check('12c handoff_pack_export exports media/oton, media_used, saban_assets & MD5',
              man['counts']['oton_files'] == 1 and man['counts']['media_used'] == 2 and man['counts']['saban_assets'] == 1,
              man['counts'])

        ep_ad = SCR / 'episodes' / 'E002_apollo12-en'
        for d in ('qa', 'voice', 'media/raw', 'media/img', 'media/oton', 'goi-dang'):
            (ep_ad / d).mkdir(parents=True, exist_ok=True)
        rz.save_yaml(ep_ad / 'status.yaml', {'code': 'E002', 'skin': 'spaceflight_archive', 'can_sep': False})
        (ep_ad / 'log.md').write_text('# E002\n', encoding='utf-8')
        imp = import_pack.import_handoff_pack(pack_out, ep_ad, strict_transcript=True)
        check('12d import_pack attaches BEAT_XX & classifies en_archival with transcript_orig',
              imp['beats_count'] == 4 and imp['oton_langs'].get('o01') == 'en_archival'
              and (rz.load_yaml(ep_ad / 'oton.yaml')['o01']['sub'] == 'Try SCE to AUX.'), imp)

        (ep_ad / 'script.en.md').write_text(
            '---\n[KAPITEL: Lightning Strike]\n[BEAT_01] Apollo 12 launched straight into thunderclouds above Kennedy Space Center.\n\n'
            '[O-TON o01]\n\n'
            '[BEAT_03] Inside the capsule every warning light lit up as fuel cells tripped offline.\n\n'
            '[BEAT_04] One obscure switch brought the Saturn V telemetry back online within seconds and saved the entire lunar mission from aborting.\n',
            encoding='utf-8',
        )
        # Cung cấp words.json để kiểm định chính xác mốc 4 khóa + Post-Trim Gate
        rz.save_json(ep_ad / 'voice' / 'ch01_1.words.json', {'words': [{'w': 'Apollo', 's': 0.0, 'e': 5.2}]})
        rz.save_json(ep_ad / 'voice' / 'ch01_2.words.json', {'words': [{'w': 'Inside', 's': 0.0, 'e': 6.5}]})
        rz.save_json(ep_ad / 'voice' / 'ch01_3.words.json', {'words': [{'w': 'One', 's': 0.0, 'e': 28.0}]})
        # Chỉnh start s001=0..5.65 (lead_in 0.8 + 5.2 -> 6.0; đặt lead_in 0.4 để s001 kết thúc ở 5.6, hero ở 6.0 <= 7.0)
        rz.CFG['timeline']['lead_in'] = 0.0
        rz.CFG['timeline']['seg_gap'] = 0.3
        rem = edl_auto_remap.remap_episode(ep_ad)
        check('12e edl_auto_remap enforces 4 locks (O-Ton 1.00x) & passes Post-Trim Gate',
              rem['ok'] and any('1.00x' in n for n in rem['lock_notes']), rem)

        # Smoke plan_lint trên fixture EDL EN thật (E001)
        ep_sm = SCR / 'episodes' / 'E001_en-smoke'
        for d in ('build/public/img', 'qa'):
            (ep_sm / d).mkdir(parents=True, exist_ok=True)
        (ep_sm / 'status.yaml').write_text('code: E001\nstep: 4b-ke-hoach\nskin: spaceflight_archive\ncan_sep: false\ncards59: true\n', encoding='utf-8')
        (ep_sm / 'log.md').write_text('# E001 EN smoke\n', encoding='utf-8')
        (ep_sm / 'facts.md').write_text('| F01 | November 14, 1969 · Kennedy Space Center · 36.5 seconds | NASA |\n', encoding='utf-8')
        (ep_sm / 'footage.yaml').write_text(
            'F01:\n  file: media/raw/F01.mp4\n  title: Apollo 12 Launch\n  year: 1969\n  kind: video\n  license: PD (NASA)\n  tags: [launch]\n',
            encoding='utf-8',
        )
        (ep_sm / 'images.yaml').write_text('', encoding='utf-8')
        (ep_sm / 'oton.yaml').write_text('', encoding='utf-8')
        rz.save_json(ep_sm / 'edl.json', {
            'year': 1969,
            'sfx': [{'name': 'subhit', 'at': 5.6, 'vol': 0.08}],
            'scenes': [
                {'id': 's001', 'at': 0.0, 'kind': 'clip', 'src': 'F01', 'in': 0.0},
                {'id': 's002', 'at': 5.6, 'kind': 'clip', 'src': 'F01', 'in': 10.0,
                 'hero': {'at': 0.4, 'dur': 4.0, 'kicker': 'November 14, 1969 · KSC', 'head': '36.5 Seconds', 'pos': 'bl'},
                 'infocard': {'type': 'time', 'text': 'November 14, 1969', 'at': 0.4, 'dur': 3.5}},
                {'id': 's003', 'at': 12.0, 'kind': 'clip', 'src': 'F01', 'in': 20.0},
            ],
        })
        rz.save_json(ep_sm / 'build' / 'timeline.json', {
            'sources_start': 20.0, 'endscreen_start': 20.0, 'duration': 38.0,
            'chapters': [{'id': 'ch00', 'start': 0.0, 'title': '', 'titleDur': 0.0}],
            'segs': {'ch00_1': {'start': 0.0, 'end': 20.0, 'words': [{'w': 'Launch', 's': 0.5, 'e': 1.0}]}},
            'scenes_ctx': [{'id': 's001', 'src': 'F01', 'year': 1969}, {'id': 's002', 'src': 'F01', 'year': 1969}, {'id': 's003', 'src': 'F01', 'year': 1969}],
        })
        rz.save_json(ep_sm / 'build' / 'episode.json', {
            'cards59': True, 'duration': 38.0, 'endscreen': {'start': 20.0}, 'chapters': [], 'cards': [], 'otons': [], 'quotes': [],
            'scenes': [
                {'id': 's001', 'ch': 'ch00', 'start': 0.0, 'end': 5.6, 'kind': 'clip', 'src': 'clips/s001.mp4'},
                {'id': 's002', 'ch': 'ch00', 'start': 5.6, 'end': 12.0, 'kind': 'clip', 'src': 'clips/s002.mp4',
                 'hero': {'start': 6.0, 'dur': 4.0, 'kicker': 'November 14, 1969 · KSC', 'head': '36.5 Seconds', 'at': 'bl'},
                 'infocard': {'type': 'time', 'text': 'November 14, 1969', 'start': 6.0, 'dur': 3.5}},
                {'id': 's003', 'ch': 'ch00', 'start': 12.0, 'end': 20.0, 'kind': 'clip', 'src': 'clips/s003.mp4'},
            ],
        })
        rz.save_json(ep_sm / 'build' / 'cuts.json', [
            {'id': 's001', 'src': 'F01', 'in': 0.0, 'dur': 5.6},
            {'id': 's002', 'src': 'F01', 'in': 10.0, 'dur': 6.4},
            {'id': 's003', 'src': 'F01', 'in': 20.0, 'dur': 8.0},
        ])
        rz.save_json(ep_sm / 'build' / 'audio_plan.json', {
            'duration': 38.0, 'voice': [], 'oton': [], 'music': [], 'bed': [], 'speech': [[0.0, 20.0]],
            'sfx': [{'name': 'subhit', 'start': 5.6, 'vol': 0.08}],
        })
        rz.save_json(ep_sm / 'qa' / 'shots.json', {
            'F01_001': {'src': 'F01', 'start': 0.0, 'end': 9.0, 'vat': 'Launch'},
            'F01_002': {'src': 'F01', 'start': 9.5, 'end': 19.0, 'vat': 'Ascent'},
            'F01_003': {'src': 'F01', 'start': 19.5, 'end': 30.0, 'vat': 'Orbit'},
        })
        env_sm = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'RZ_CORE_ANY': '1', 'RZ_PROFILE': str(prof)}
        r_sm = subprocess.run([sys.executable, str(SCRIPTS / 'plan_lint.py'), str(ep_sm), '--auto-fix', '--dry-run'],
                              capture_output=True, text=True, timeout=60, env=env_sm)
        check('12f smoke_plan_lint on real EN EDL fixture exits 0 with 0 Traceback',
              r_sm.returncode == 0 and 'Traceback' not in (r_sm.stdout + r_sm.stderr),
              (r_sm.returncode, (r_sm.stdout + r_sm.stderr)[-300:]))

        # (13) B3: Priority Yield (primary_channel_busy) + symlink resolved holder
        de_wt_main = SCR / 'de_yield_main'
        de_wt_sub = SCR / 'de_yield_wt'
        (de_wt_main / 'episodes' / 'E001_done').mkdir(parents=True, exist_ok=True)
        rz.save_yaml(de_wt_main / 'episodes' / 'E001_done' / 'status.yaml', {'step': 'trong-kho', 'can_sep': False})
        (de_wt_sub / 'episodes' / 'E011_active').mkdir(parents=True, exist_ok=True)
        st_act = de_wt_sub / 'episodes' / 'E011_active' / 'status.yaml'
        rz.save_yaml(st_act, {'step': '4e-chuong', 'can_sep': False})
        # Giả lập lượt render dài 45 phút (> 15 phút cũ)
        old_t = os.path.getmtime(st_act) - 45 * 60
        os.utime(st_act, (old_t, old_t))
        b_holder = rz.primary_channel_busy(holder={'pid': os.getpid(), 'root': str(de_wt_main), 'what': 'render', 'ep': 'E011'},
                                           de_roots=[de_wt_main], check_procs=False)
        b_wt = rz.primary_channel_busy(holder={}, de_roots=[de_wt_main, de_wt_sub], check_procs=False)
        b_idle = rz.primary_channel_busy(holder={}, de_roots=[de_wt_main], check_procs=False)
        rz.save_yaml(st_act, {'step': '4e-chuong', 'can_sep': True})
        b_paused = rz.primary_channel_busy(holder={}, de_roots=[de_wt_sub], check_procs=False)
        check('13a B3 primary_channel_busy detects DE lock holder, DE worktree render >15m, and yields cleanly when idle/can_sep',
              bool(b_holder) and bool(b_wt) and b_idle == '' and b_paused == '',
              (b_holder, b_wt, b_idle, b_paused))

        # (14) B4: Runtime enforcement of Claude (exit 75), TTS 55000 floor, and vidIQ 120/130 MCP lock
        rc_q = runner.run_claude('test', ep=ep, session='viet-kich-ban', mode='standalone',
                                 quota_fn=lambda: {'total_usd': 820.0},
                                 runner_fn=lambda argv: (_ for _ in ()).throw(AssertionError('should not execute claude')))
        check('14a B4 runner.run_claude returns 75 & writes HANDOFF checkpoint when EN quota exceeded',
              rc_q == 75 and (ep / 'HANDOFF.md').exists() and 'EN rolling 7-day quota cap' in (ep / 'HANDOFF.md').read_text(encoding='utf-8'),
              rc_q)
        tts_low, _ = voice.check_tts_budget(2000, probe_fn=lambda m: {'credits': 56000.0, 'ok': True, 'detail': 'ok'})
        tts_none, _ = voice.check_tts_budget(100, probe_fn=lambda m: {'credits': None, 'ok': False, 'detail': 'err'})
        tts_ok, _ = voice.check_tts_budget(2000, probe_fn=lambda m: {'credits': 60000.0, 'ok': True, 'detail': 'ok'})
        check('14b B4 voice.check_tts_budget blocks <55000 after 1.15x chars & blocks unknown balance',
              (not tts_low) and (not tts_none) and tts_ok, (tts_low, tts_none, tts_ok))
        vq_low, _ = doctor.vidiq_en_allowed(10, probe_fn=lambda m: {'credits': 125.0})
        vq_none, _ = doctor.vidiq_en_allowed(10, probe_fn=lambda m: {'credits': None})
        vq_ok, _ = doctor.vidiq_en_allowed(10, probe_fn=lambda m: {'credits': 150.0})
        check('14c B4 doctor.vidiq_en_allowed enforces 130 floor / 120 DE reserve & blocks unknown balance',
              (not vq_low) and (not vq_none) and vq_ok, (vq_low, vq_none, vq_ok))

        # (15) B5: lib_prune_cache NEVER deletes legacy DE PNGs (no .meta.yaml) or unuploaded EN PNGs
        prune_d = SCR / 'prune_b5'
        prune_d.mkdir(parents=True, exist_ok=True)
        de_png = _make_clean_png(prune_d / 'de_legacy.png')
        en_local = _make_clean_png(prune_d / 'en_local_only.png')
        (prune_d / 'en_local_only.meta.yaml').write_text('id: en_local_only\n', encoding='utf-8')
        en_remote = _make_clean_png(prune_d / 'en_backed_up.png')
        (prune_d / 'en_backed_up.meta.yaml').write_text('id: en_backed_up\n', encoding='utf-8')
        rem_none = check_cutout.lib_prune_cache(max_gb=0.0, d=prune_d, remote_files=None, verify_remote=True)
        rem_ok = check_cutout.lib_prune_cache(max_gb=0.0, d=prune_d, remote_files={'en_backed_up.png'})
        check('15 B5 lib_prune_cache deletes ONLY remote-confirmed sidecar PNG; protects DE legacy & unuploaded EN',
              rem_none == [] and rem_ok == ['en_backed_up.png'] and de_png.exists() and en_local.exists() and not en_remote.exists(),
              (rem_none, rem_ok))

        # (16) B2 + B1 End-to-End thật: import_pack -> edl_auto_remap -> timeline.py trên dữ liệu E003 thật
        de_e003_real = Path('/Users/admin/IDOHART UNIVERSE/projects/youtube/8. niche Raumfahrt/episodes/E003_hubble-spiegel')
        if de_e003_real.is_dir() and (de_e003_real / 'edl.json').exists():
            e003_pack = SCR / 'pack_e003_real'
            handoff_pack_export.export_handoff_pack(de_e003_real, e003_pack, allow_unsigned=True)
            ep_e003 = SCR / 'episodes' / 'E003_hubble-en-e2e'
            for d in ('voice', 'media/raw', 'media/img', 'media/oton', 'qa', 'goi-dang'):
                (ep_e003 / d).mkdir(parents=True, exist_ok=True)
            # Tạo ep_e003 KHÔNG có facts.md sẵn để kiểm chứng import_pack.py không lỗi FileNotFoundError
            rz.save_yaml(ep_e003 / 'status.yaml', {'code': 'E003', 'skin': 'spaceflight_archive', 'can_sep': False})
            (ep_e003 / 'log.md').write_text('# E003 e2e\n', encoding='utf-8')
            imp3 = import_pack.import_handoff_pack(e003_pack, ep_e003, strict_transcript=False)
            b3 = rz.load_yaml(ep_e003 / 'adaptation' / 'beats.yaml')['beats']
            de_e003_edl = rz.load_json(ep_e003 / 'adaptation' / 'source_edl.json')
            mapped_n = sum(len(b['de_scenes']) for b in b3)
            check('16a B2 import_pack captures 100% of real E003 scenes (incl. ch00_1-0.80 & o01$)',
                  mapped_n == len(de_e003_edl['scenes']), (mapped_n, len(de_e003_edl['scenes'])))
            # Tạo kịch bản EN giữ đủ [BEAT_XX] + [O-TON] + file giọng giả hợp lệ rồi chạy timeline.py thật
            s_lines = ['---']
            cur_c = None
            for b in b3:
                if b['chapter'] != cur_c:
                    cur_c = b['chapter']
                    if cur_c != 'ch00':
                        s_lines.append(f'\n[KAPITEL: Chapter {cur_c}]')
                if b['type'] == 'seg':
                    s_lines.append(f"\n[{b['beat_id']}] Hubble Space Telescope engineering sequence with archival telemetry from NASA.")
                elif b['type'] == 'oton':
                    s_lines.append(f"\n[O-TON {b['oton_id']}]")
            (ep_e003 / 'script.en.md').write_text('\n'.join(s_lines) + '\n', encoding='utf-8')
            ot3 = rz.load_yaml(ep_e003 / 'oton.yaml') or {}
            for oid, o in ot3.items():
                if not o.get('sub'):
                    o['sub'] = 'NASA mission audio transcript.'
            rz.save_yaml(ep_e003 / 'oton.yaml', ot3)
            base_mp3 = SCR / 'base8.mp3'
            rz.ff('-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono', '-t', '8.0', '-c:a', 'libmp3lame', '-b:a', '64k', base_mp3)
            sc3 = rz.parse_script((ep_e003 / 'script.en.md').read_text(encoding='utf-8'))
            for ch in sc3['chapters']:
                for it in ch['items']:
                    if it['type'] == 'seg':
                        shutil.copy2(base_mp3, ep_e003 / 'voice' / f"{it['id']}.mp3")
                        ws = rz.seg_text(it).split()
                        stp = 7.5 / max(1, len(ws))
                        rz.save_json(ep_e003 / 'voice' / f"{it['id']}.words.json", {
                            'text': rz.seg_text(it),
                            'words': [{'w': w, 's': round(i * stp, 3), 'e': round((i + 1) * stp, 3), 'p': 0.99} for i, w in enumerate(ws)],
                        })
            edl_auto_remap.remap_episode(ep_e003)
            r_tl = subprocess.run([sys.executable, str(SCRIPTS / 'timeline.py'), str(ep_e003)],
                                  capture_output=True, text=True, timeout=60, env=env_sm)
            srt3 = (ep_e003 / 'goi-dang' / 'en.srt').read_text(encoding='utf-8') if (ep_e003 / 'goi-dang' / 'en.srt').exists() else ''
            check('16b B2+B1 real E003 import_pack -> edl_auto_remap -> timeline.py exits 0 & non-empty en.srt with 0 [BEAT_]',
                  r_tl.returncode == 0 and (ep_e003 / 'build' / 'episode.json').exists() and srt3.strip() != '' and '[BEAT_' not in srt3,
                  (r_tl.returncode, len(srt3), (r_tl.stdout + r_tl.stderr)[-300:]))
            rep3 = (ep_e003 / 'qa' / 'edl_remap_report.md').read_text(encoding='utf-8')
            ep_emp = SCR / 'episodes' / 'E001_empty_beat'
            (ep_emp / 'qa').mkdir(parents=True, exist_ok=True)
            rz.save_yaml(ep_emp / 'status.yaml', {'code': 'E001', 'skin': 'spaceflight_archive'})
            rz.save_yaml(ep_emp / 'oton.yaml', {})
            (ep_emp / 'log.md').write_text('# empty beat test\n', encoding='utf-8')
            (ep_emp / 'script.en.md').write_text('---\n\n[BEAT_01]\n\n[BEAT_02] Real spoken line.\n', encoding='utf-8')
            r_emp = subprocess.run([sys.executable, str(SCRIPTS / 'script_check.py'), str(ep_emp)],
                                   capture_output=True, text=True, timeout=30, env=env_sm)
            emp_md = (ep_emp / 'qa' / 'script_check.md').read_text(encoding='utf-8') if (ep_emp / 'qa' / 'script_check.md').exists() else ''
            check('16c polish: facts.md missing safe, dropped beats logged in report, script_check blocks empty [BEAT_XX] seg',
                  (ep_e003 / 'facts.md').exists() and '## Beat bị rơi' in rep3 and r_emp.returncode != 0 and 'rỗng sau khi gỡ [BEAT_XX]' in emp_md,
                  (r_emp.returncode, emp_md[:200]))
        else:
            print('[BỎ QUA] 16 E003 thật không có trên máy này')

        print(f'\n{len(OK)}/{len(OK) + len(BAD)} ĐẠT' + (f'; trượt: {", ".join(BAD)}' if BAD else ''))
        return 1 if BAD else 0
    finally:
        shutil.rmtree(SCR, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
