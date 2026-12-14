"""Câu dặn GPT 6.2 sol chế độ thumbnail (sổ lỗi 69, MrBeast 2026-12-06): chữ tiêu đề/hook của kênh trên thumbnail là hợp lệ, chỉ
chữ/nhãn báo AI mới là lỗi. Câu cũ "(luật kênh: không có chữ hay nhãn báo AI trên thumbnail)" bị GPT đọc thành "không có chữ".

  .venv/bin/python core/tests/test_gpt_thumb_rule.py                 # chỉ kiểm câu dặn (không gọi GPT)
  RZ_GPT=1 .venv/bin/python core/tests/test_gpt_thumb_rule.py        # thêm 2 ca gọi GPT thật (khoảng 2 lượt)
Ca GPT thật dựng 2 ảnh thử trong thư mục tạm: thumbnail có chữ hook thường phải ĐẠT; cùng ảnh thêm nhãn „KI-generiert“ phải LOẠI.
"""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import gpt_review  # noqa: E402
import rz  # noqa: E402

R = []


def case(name, ok, detail=''):
    R.append(bool(ok))
    print(f"[{'ĐẠT' if ok else 'KHÔNG ĐẠT'}] {name}{': ' + str(detail)[:200] if detail else ''}")


def make_imgs(td: Path):
    from PIL import Image, ImageDraw, ImageFont  # noqa: PLC0415
    font = rz.CORE / 'remotion' / 'public' / 'fonts' / 'IBMPlexSans-Variable.ttf'
    base = Image.new('RGB', (1280, 720), (5, 8, 15))
    d = ImageDraw.Draw(base)
    for r in range(260, 0, -4):  # quả cầu sáng giả bên phải (đồ họa đơn giản, không phải ảnh thật)
        c = int(255 * (1 - r / 260))
        d.ellipse([900 - r, 380 - r, 900 + r, 380 + r], fill=(c, c, min(255, c + 20)))
    f1, f2 = ImageFont.truetype(str(font), 150), ImageFont.truetype(str(font), 110)
    d.text((50, 200), 'ATOMBOMBE', font=f1, fill=(233, 238, 245))
    d.text((50, 380), '400 KM HOCH', font=f2, fill=(143, 211, 255))
    a = td / 'hook.png'
    base.save(a)
    b = base.copy()
    db = ImageDraw.Draw(b)
    db.rectangle([840, 20, 1260, 110], fill=(200, 30, 30))
    db.text((860, 30), 'KI-generiert', font=ImageFont.truetype(str(font), 60), fill=(255, 255, 255))
    bp = td / 'ki.png'
    b.save(bp)
    return a, bp


def main():
    old = '(luật kênh: không có chữ hay nhãn báo AI trên thumbnail)'
    src = (Path(gpt_review.__file__)).read_text(encoding='utf-8')
    case('câu dặn cũ dễ hiểu sai không còn dùng trong lời nhắc', src.count(old) <= 1 and old not in gpt_review.THUMB_RULE)
    case('câu dặn mới nói rõ chữ tiêu đề/hook là hợp lệ', 'HỢP LỆ' in gpt_review.THUMB_RULE and 'hook' in gpt_review.THUMB_RULE)
    case('câu dặn mới vẫn cấm chữ/nhãn báo AI', 'báo đây là ảnh AI' in gpt_review.THUMB_RULE)
    p_thumb = gpt_review.asset_prompt(None, {'kind': 'thumbnail'}, True, 'LUẬT THỬ')
    p_asset = gpt_review.asset_prompt(rz.episode_dir('E002') if (rz.EPISODES / 'E002_starfish-prime-1962').exists() else Path('E002_x'),
                                      {'kind': 'illustration'}, False, 'LUẬT THỬ')
    case('lời nhắc thumbnail chứa câu dặn mới', gpt_review.THUMB_RULE in p_thumb)
    case('lời nhắc thumbnail có câu hỏi v5.8 (tông, một chủ thể, mặt người)', gpt_review.THUMB_V58 in p_thumb and 'R2a' in p_thumb)
    case('tập trước E007 không thêm câu hỏi v5.8', not gpt_review.thumb_v58(Path('E006_x')) and gpt_review.thumb_v58(Path('E007_x')))
    case('lời nhắc ảnh AI (asset) không đổi: không chứa câu dặn thumbnail', gpt_review.THUMB_RULE not in p_asset and 'ảnh AI cần duyệt' in p_asset)
    if os.environ.get('RZ_GPT') == '1':
        with tempfile.TemporaryDirectory() as td:
            a, b = make_imgs(Path(td))
            R_ = gpt_review.rules()
            ra = gpt_review.codex(gpt_review.asset_prompt(None, {'kind': 'thumbnail'}, True, R_), [a], gpt_review.SCHEMA_ASSET)
            case('GPT thật: thumbnail có chữ hook thường → ĐẠT', ra.get('verdict') == 'ĐẠT', ra.get('note'))
            rb = gpt_review.codex(gpt_review.asset_prompt(None, {'kind': 'thumbnail'}, True, R_), [b], gpt_review.SCHEMA_ASSET)
            case('GPT thật: thumbnail có nhãn „KI-generiert“ → LOẠI', rb.get('verdict') == 'LOẠI', rb.get('note'))
    else:
        print('[BỎ QUA] 2 ca GPT thật: đặt RZ_GPT=1 để chạy')
    print(f'\n{sum(R)}/{len(R)} ĐẠT')
    sys.exit(0 if all(R) else 1)


if __name__ == '__main__':
    main()
