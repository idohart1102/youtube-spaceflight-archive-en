"""Mốc thời gian từng từ tiếng Đức bằng mlx-whisper (chạy tại máy, tắt nối ngữ cảnh). voice.py gọi, không gọi tay.

Chạy bằng Python của venv căn chữ (config.yaml paths.whisper_python), có mlx_whisper và model trong cache HF:
  <whisper_python> -I core/scripts/whisper_words.py <model> <out_dir> <audio1> [<audio2> ...]
Tiếng mặc định 'de'; tiếng gốc tiếng Anh: RZ_WHISPER_LANG=en (checks.oton_heard).
Ghi <out_dir>/<tên audio>.words.json = {text, words: [{w, s, e, p}]}.
"""
import json
import os
import sys
from pathlib import Path

os.environ.setdefault('HF_HUB_OFFLINE', '1')
import mlx_whisper  # noqa: E402

model, out_dir, files = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
for f in files:
    r = mlx_whisper.transcribe(f, path_or_hf_repo=model, language=os.environ.get('RZ_WHISPER_LANG', 'de'), word_timestamps=True,
                               condition_on_previous_text=False)
    words = [w for s in r['segments'] for w in s.get('words', [])]
    out = out_dir / (Path(f).stem + '.words.json')
    out.write_text(json.dumps({'text': r['text'].strip(),
                               'words': [{'w': w['word'].strip(), 's': round(w['start'], 3), 'e': round(w['end'], 3),
                                          'p': round(w.get('probability', 0), 3)} for w in words]},
                              ensure_ascii=False), encoding='utf-8')
    print(out.name, len(words))
