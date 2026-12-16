---
name: giong
description: Bước 4a của Raumzeugen - tạo giọng Konrad theo đoạn, mốc từng từ bằng Whisper, máy so với kịch bản, Neon High nghe duyệt; sửa bằng từ điển phát âm và chỉ tạo lại đoạn lỗi. Dùng sau khi cổng kịch bản ĐẠT.
---

# Giọng Konrad

## Phân vai v5 (từ E006; E004, E005 giữ cách cũ bên dưới)
Căn cứ: `research/model-roles-v5.md` 4.2-4.5, mục 11; `docs/pipeline.md` mục 12; máy: `roles.py`, `runner.py`, `core/runner_perms.yaml`. Người chạy máy chỉ làm việc cơ học (danh sách 4.4), lệnh lấy từ `runner.py cmd <bước> --ep <mã>`; hỏng 2 lần cùng việc thì `--skip 1` (người kế), ghi `log.md`. Mọi việc đổi chữ kịch bản, nguồn, nghĩa cảnh, ngoại lệ về Opus. Phiên Opus nhận đúng một gói `pack.py <mã> --session <phiên>` (≤ 60k token), không tự mở `edl.json` cả tập, `gates.jsonl`, `log.md`, phiếu nguyên file.
- Người chạy máy bước `giong`: Neon Medium → 9router `cx/gpt-6.2-sol` Medium → Sonnet 5.5 Medium (`runner.py cmd giong --ep <mã>`): `voice.py --audition`, TTS, Whisper, sửa `lexicon.yaml` **chỉ cách viết**. Chấm: Neon High (`qc-lexicon`, `qc-voice`).
- Opus chỉ vào khi phải đổi chữ trong `script.de.md` (4.4 mục 1). Số lượt giọng > 4 thì thử tên về Opus (mục 7).

Thông số: `core/config.yaml` mục voice, căn cứ ở `docs/voice-konrad.md`. Gọi qua `platform/tts`, không có API key trong dự án. Mỗi lần tạo tốn credit.

0. **Thử tên trước** (bộ máy bản 5, bắt buộc từ E003; E002 dùng được nếu còn tạo giọng mới):
   - Opus đọc kịch bản, ghi tên lạ (người, nơi, tàu, từ tiếng Anh, viết tắt) vào `qa/lexicon-test/terms.txt`, mỗi dòng một tên (rỗng nếu không có). Máy gợi ý thêm ở `qa/lexicon-test/goi-y.md`.
   - `voice.py <mã> --audition`: máy lấy tên trong terms.txt cộng khóa từ điển, viết tắt, chữ trộn số; bỏ tên đã có trong `core/lexicon-heard.yaml` đúng cách đọc hiện tại; TTS mỗi tên một câu của kịch bản, nối thành `qa/lexicon-test/v<N>/thu.mp3`; tự gọi Neon High nghe mù (`gemini_run.py --role qc-lexicon`, cổng `lexicon`). Tên ĐÚNG tự vào sổ đã nghe.
   - Tên SAI: sửa mục chung trong `core/lexicon.yaml` theo đề xuất trong `qa/qc-lexicon_v<N>.md` (tránh ei, th, aw, Sp-, Hj-), rồi `--audition` lại (chỉ thử tên còn thiếu). Lượt nghe tốn vài trăm ký tự.
   - Còn tên chưa đạt thì `voice.py` không tạo giọng cả tập (trừ `--skip-audition "lý do"`, ghi log.md).
1. `voice.py <mã>`:
   - Tạo các đoạn mới hoặc đã đổi chữ (có cache), căn chữ bằng Whisper, so với chữ gốc. Whisper tự xếp vào hàng đợi việc nặng toàn máy (luồng v4, `core_ver` mới); tập cũ bọc lệnh bằng `heavy.py run --what whisper --ep <mã> -- <lệnh>` khi MrBeast cho.
   - Kết quả ở `qa/voice_check.md`, có danh sách nghi.
   - Đoạn khớp dưới 85% thì máy tự tạo lại 1 lần.
   - Trạng thái "uncertain" của TTS: báo MrBeast, không tự gửi lại.
2. **Cổng giọng (Neon High; từ E008 tối đa 3 vòng có điều kiện theo F7 v5.2; E001-E007 tối đa 2 vòng)**: `gemini_run.py --role qc-voice <mã>`. Nghe toàn bộ, soi danh sách nghi, ghi lỗi theo đoạn. **F7 v5.2 (từ E008)**: `caps.voice` = 3, nhưng lượt 3 chỉ tự chạy khi số lỗi nặng lượt 2 giảm rõ so với lượt 1 (`rz.voice_round3_ok`); không giảm thì máy dừng `can_sep`. **Lượt nghe mù "độ thật"** (luật v5.8, sổ tay A.12 mục 2; tờ luật `docs/review-brief.md` mục Giọng): từ ghép/thuật ngữ nhấn đúng, không câu sáo dịch máy; đoạn nào nghe "máy" mà có băng radio gốc thì ưu tiên chèn băng gốc có phụ đề (`[O-TON]`, qua Opus sửa kịch bản) thay vì đọc lại. Máy tự lập `qa/lexicon_ok.md` (tên đã duyệt cách đọc) cho người chấm giọng, chương, bản cuối: không chê lại cách đọc đã duyệt.
   - Quá trần cứng 3 vòng (`lexicon`, `voice` đều khóa cứng ≤ 3 vòng theo v1.2.0): cấm tự động hoặc điều phối viên bơm `cap_bonus` vượt 3; báo Sếp để Sếp mở tường minh bằng `status.py resume <mã> --gate voice --by sep --reason "Sếp quyết <ngày>: ..."`.
   - Từ điển phát âm học được (`core/lexicon.yaml`, `core/lexicon-heard.yaml`) sẽ được `ledger_main.py <mã> --push` gộp theo khóa và đẩy về `main` sau giao kho (F7 v5.2) để tập sau mở từ `origin/main` nhận ngay.
3. **Sửa**:
   - Lỗi đọc tên hoặc viết tắt: sửa mục chung trong `core/lexicon.yaml`, thử lại bằng `voice.py <mã> --audition --terms "<tên>"`, rồi `voice.py <mã> --redo <mọi đoạn có tên đó>` một lượt (sổ lỗi 34).
   - Lỗi ngẫu nhiên (lặp, nuốt chữ): `--redo <đoạn>`.
   - Không tạo lại cả tập.
4. Ghi lỗi đọc mới vào `docs/error-log.md`.
5. **Dọn** (AGENTS.md luật cứng 13): khi cổng giọng ĐẠT, `prune.py <mã>` rồi `--apply` để xóa đoạn giọng thừa không còn trong kịch bản. Đoạn tạo lại ghi đè tại chỗ nên không để lại bản cũ. Từ 2026-12-05 máy tự chạy `prune.auto` ở cuối `footage.py add/probe`, `voice.py`, `prep_assets.py`, `render.py` (ghi log.md trước khi xóa); vẫn chạy tay khi cần.
