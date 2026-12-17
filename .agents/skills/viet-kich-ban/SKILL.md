---
name: viet-kich-ban
description: Bước 3 của Raumzeugen - số liệu thô, brief, facts.md, kịch bản tiếng Đức theo chương và bản lược tiếng Việt, qua máy kiểm A.9 và cổng Neon High. Dùng sau khi có phiếu lời hứa (dong-goi giai đoạn 1). Opus viết; Gemini chỉ chấm.
---

# Viết kịch bản

## Phân vai & tốc độ cố định v5.3 (từ E010+; Sếp duyệt 2026-12-11; E006–E009 theo v5.1; E004–E005 cách cũ)
Căn cứ: `docs/pipeline.md` mục 12, 18 & 19; `core/config.yaml` (`roles_v5`, `v53`, `v54`); máy: `roles.py`, `runner.py`, `core/runner_perms.yaml`. Toàn bộ 11 vai sáng tạo cốt lõi cố định **Opus 5.5 Medium** (≤ 35 lượt/phiên, không còn Opus `high`). Người chạy máy chỉ làm việc cơ học, lệnh lấy từ `runner.py cmd <bước> --ep <mã>`; hỏng 2 lần cùng việc thì `--skip 1`, ghi `log.md`. Mọi việc đổi chữ kịch bản, ngoại lệ về Opus Medium. Phiên Opus nhận đúng một gói `pack.py <mã> --session <phiên>` (≤ 60k token), không tự mở `edl.json` cả tập, `gates.jsonl`, `log.md`, phiếu nguyên file.
- 3a số liệu thô: Carbon Medium (`gemini_run.py --role research`).
- 3b brief + facts: Opus Medium (gói `pack.py <mã> --session brief`: raw tóm tắt, `qa/facts_nghi.md`). Kiểm: Neon Medium `fact-check` **và** GPT `facts_xcheck.py <mã>` (một lượt mỗi bản `facts.md`; tự gộp thành `qa/facts_nghi.md`). Người chạy máy bước này là Sonnet đơn bước (Neon Medium và GPT đều chấm).
- 3c kịch bản: **Opus Medium viết toàn bộ** (gói `--session viet-kich-ban`: lời hứa, brief, facts, sổ tay đạo diễn H, sổ tay A, tư liệu tóm tắt). Sửa theo `--session sua-kich-ban` (dòng lỗi Neon High + A.9), ≤ 2 vòng. Chấm: máy A.9, Neon High `qc-script` (từ E010 bảng 6 mục, mục 6 dưới).
- 3c+ `script.vi.md`: Neon Medium `gemini_run.py --role script-vi <mã>` tóm theo khung cố định (máy kiểm khung rồi mới ghi; lệch khung thì giữ ở `qa/`), không chặn. Opus không viết bản lược nữa.
- 3d bảng phủ + hình mở + ý đồ hình: Opus Medium (gói `--session bang-phu`); ghi ý đồ 10-15 dòng mỗi chương ở `y_do.md` (mục `## chNN`), phiên kế hoạch cảnh (**Opus 5.5 Medium** từ E010+, mỗi phiên ≤ 35 lượt / 1–2 chương) đọc mục này. `coverage.py` báo nguồn tập trung.

Luật: hiến pháp; sổ tay A (A.1-A.13); `promise.md`; `docs/review-brief.md` mục "Kịch bản".

1. **Số liệu thô (Carbon Med)**: `gemini_run.py --role research <mã>`, rồi chép phần trả lời vào `raw.md`.
2. **Brief (Opus)** `brief.md`:
   - Thang câu hỏi, kiểu cấu trúc (A.6), nhóm độ dài (ghi vào `status.yaml` ô `length_group`).
   - Điều mới so với video tiếng Đức cùng đề, góc DACH.
3. **Dữ kiện (Opus)** `facts.md`: mỗi dòng có mã (F01 …), dữ kiện, nguồn kèm link. Mọi con số, ngày, lời trích trong kịch bản phải có dòng ở đây. **Bản nguồn** (sổ lỗi 88): bài viết/hồi ký/bài hội thảo/sách có nhiều bản thì dùng bản mới nhất của chính tác giả hoặc bản chính thức, ghi rõ bản (link + năm); hai bản lệch nhau thì ghi cả hai trong dòng facts và theo bản mới nhất. Dòng chỉ một nguồn được máy liệt kê ở `qa/facts_nghi.md` và đưa vào brief người chấm kịch bản; tìm nguồn thứ hai khi được, và không viết câu mạnh hơn nguồn (E005: „allerersten Mondfähre“ suy từ „LM-1“).
   - Kiểm: `gemini_run.py --role fact-check <mã>` (Neon Med). Opus xử lý mọi dòng NGHI và SAI. Luồng v4: chạy song song với `qc-promise` (hai lượt không phụ thuộc nhau).
4. **Kịch bản (Opus)** `script.de.md`, theo khung A.11:
   - Phần ghi chú trên dòng `---`.
   - Mỗi câu một dòng, `[KAPITEL: Tên]`, `[O-TON o01]`, `[PAUSE 1.2s]`, `[RẼ]`.
   - Đoạn văn cách nhau một dòng trống, mỗi đoạn 3-8 câu. Mỗi đoạn là một lượt TTS, nên sửa một câu chỉ tạo lại giọng của đoạn đó.
   - **Không** có câu nào báo AI (giọng tổng hợp, ảnh AI) trong lời đọc (Sếp chốt 2026-12-05, từ E002). Minh bạch AI chỉ ở mô tả video và ô nhãn YouTube khi đăng.
   - `script_check.py` từ E002 **cấm** mọi câu báo AI trong lời đọc (không cần ngoại lệ).
   - Độ dài: khoảng 130 chữ/phút (`docs/voice-konrad.md`). Số chữ theo bảng sổ tay A.4: tập 22-26 phút cần khoảng 2.550-3.100 chữ.
   - Kèm `script.vi.md`: bản lược tiếng Việt cho Sếp và MrBeast đọc, không chặn tiến độ.
4b. **Bộ luật CTA 3 Nhịp Chuẩn Mới (`CTA Standard v6.0`, Sếp duyệt 2026-12-16) & 100% Native Spoken Documentary** (sổ tay A.12; áp từ `cta_v6.from`: DE E013+, EN E001+; tập E008–E012 đang chạy giữ v5.8 cũ theo luật cứng 17):
   - **100% Native Spoken Documentary** (áp cho TOÀN BỘ kịch bản & cả 3 nhịp CTA; đọc cấu hình theo kênh tại `studio-profile.yaml native_voice`): DE chuẩn văn nói phim tài liệu DACH cao cấp (*ARTE / Terra X / Simplicissimus*), sắc gọn, gần gũi mà nghiêm túc, **cấm tuyệt đối `Amtsdeutsch`** (kiểu *"Wer ..., kann ... abonnieren"*), cấm dấu vết dịch Anh/Việt, cấm bị động rườm rà, dùng ngôi `du` tự nhiên; EN giữ chuẩn **100% Native American English** (14đ Native + 6đ TTS).
   - **30 giây đầu**: so với E001 làm chuẩn khi đã có số giữ chân (Analytics) của E001; ghi so sánh vào `brief.md`.
   - **Nhịp 1 — Cuối Hook (~0:35–0:60, dài 1–2 câu ≤ 10 s):** Kêu gọi **đăng ký kênh** tự nhiên, dẫn chuyện liền mạch từ đỉnh căng thẳng mở màn kéo thẳng vào Chương 1. **Duy nhất 1 lần nhắc đăng ký trong toàn video**; **cấm đặt ở 0–30 s đầu**; cấm xin sub thô; cấm nhắc sub lần 2 ở giữa/cuối video.
   - **Nhịp 2 — Nút thắt suy ngẫm (~70–85% video):** Đúng 1 câu hỏi suy ngẫm trực diện lồng tự nhiên ngay tại nút thắt quyết định nhân văn/kỹ thuật của câu chuyện (**KHÔNG nhắc từ "comment/bình luận"** ở nhịp này để không cắt mạch).
   - **Nhịp 3 — Chữ ký nhớ kênh + Like & Comment (10–15 s cuối):** 1–2 câu kết mang dấu ấn thương hiệu giúp người xem **nhớ đến tên kênh** (lấy mẫu theo kênh tại `studio-profile.yaml cta_brand`) + mời bấm **Thích & Bình luận** nối lại câu hỏi Nhịp 2 (kèm Pinned Comment trong `goi-dang/sau-dang.md`, skill `qc-tap`). **Bỏ hẳn yêu cầu lời đọc cầu nối End Screen 8–10 s cũ** (thẻ End Screen tự hiện trên nền nhạc nhẹ cuối phim); **cấm tuyệt đối câu chào tạm biệt sáo rỗng** (*"Danke fürs Zuschauen"*, *"Bis zum nächsten Mal"*, *"Thanks for watching"*, *"See you next time"*…).
   - `script_check.py` (từ `cta_v6.from`): **LỖI chặn** khi nhắc đăng ký trong 0–30 s đầu, nhắc đăng ký > 1 lần, xin sub thô, dùng giọng hành chính `Amtsdeutsch` ở CTA, hoặc 10–15 s cuối có câu chào tạm biệt sáo rỗng; cảnh báo khi thiếu Nhịp 1/Nhịp 2/Nhịp 3 hoặc Nhịp 2 nhắc từ "comment/bình luận".
   - Lượt nghe mù "độ thật" giọng AI ở skill `giong` (sổ tay A.12 mục 2).
5. **Máy kiểm & Tự sửa 1 lượt Storytelling v1.5 (áp từ `storytelling_v15.from`: DE E013+, EN E002+; sổ tay A.13 / pipeline §6.3):**
   - Chạy lần 1: `.venv/bin/python core/scripts/script_check.py <mã>`. Nếu `errs > 0` → sửa lỗi chặn theo luồng v1.4.0 (từ E003 máy chặn thiếu `[O-TON]` trong 6 phút đầu, kịch bản giống tập khác > 6% / ≥ 3 câu dài trùng, lỗi CTA v6.0).
   - **Tự sửa 1 lượt (`self_fix`, CÙNG phiên Opus ≤ 35 lượt):** đọc mục `### Tự sửa 1 lượt (self_fix)` trong `qa/script_check.md`. Chỉ sửa đúng các câu được liệt kê (ngân sách ≤ 6 lượt; không viết lại đoạn khác; danh sách rỗng thì bỏ qua). **Cấm mở lượt tự sửa thứ 2.** (Với cảnh báo `L0` vượt trần > 5 mốc ngày lịch: chỉ giữ nếu là mốc bản lề đặc biệt quan trọng cần biết chính xác — ngoại lệ L0; ngược lại đổi sang khoảng cách tương đối + thẻ Cấp 2.)
   - **Chạy lại `script_check.py <mã>` LẦN CUỐI, BẮT BUỘC** (`< 1 s`, không gọi model) để cập nhật `qa/script_check.md` và chốt `in_sha` mới ở `gate_log 'script-machine'` với `0 errs`. Nếu lượt tự sửa sinh `errs` mới thì hoàn nguyên đúng các câu đó theo `git diff` rồi chạy lại `script_check.py` (không viết câu mới). Cảnh báo còn lại chuyển thẳng cho Neon High.
   - **Vòng sửa sau phiếu Neon (`sua-kich-ban`):** cũng kết thúc bằng **1 lần chạy `script_check.py <mã>` bắt buộc** để chốt `in_sha` mới; **không** thêm lượt tự sửa máy. Trước khi gọi `qc-script`, máy kiểm khớp `in_sha` mới nhất của `script-machine`.
5b. **Bảng phủ tư liệu theo câu** (bước B4, bắt buộc từ E003 trước cổng kịch bản; luồng v3, `coverage.py`):
   - Trước đó: `facts.md` có khối `## Thực thể` (tên như trong kịch bản Đức | loại); `hook.yaml` 8-12 ứng viên hình mở → `gpt_review.py hook <mã>` (chạy nền khi viết tiếp).
   - `coverage.py <mã> --init` tạo `coverage.md`; Opus điền mỗi đoạn: mốc tư liệu (`F05 7:15-7:45; I02`), loại `đúng` / `đứng thay` / `minh họa` / `thiếu`. Máy kiểm theo câu: câu nêu nơi/người/sự việc cụ thể có tên riêng thì không dùng hình đứng thay (dùng `minh họa` hoặc viết lại câu); sàn tư liệu dự kiến 75% cả tập và 6 phút đầu; sa bàn/minh họa có chiều sâu trước 2:00; đoạn đầu gán hình mở trong hạng đầu của `qa/hook_rank.json`.
   - Đoạn `thiếu`: rút hoặc viết lại đoạn lời ngay (chương 8 E001 mất 4 giờ vì thiếu hình Hamilton). Đoạn `đứng thay`: lời không gán ngày cho hình.
   - `coverage.py <mã> --review`: GPT 6.2 sol xem 3 khung mỗi mốc kèm lời (cổng `coverage`, **trần cứng v1.2.0 ≤ 3 vòng**; vượt chỉ `--by sep`). Luồng v4: lượt sau **chỉ soi dòng mới hoặc đã đổi**, dòng không đổi giữ kết luận cũ kể cả SAI; `--full` soi lại cả bảng. Dòng SAI thì đổi mốc hoặc sửa lời.
   - **Tiền kiểm sàn tư liệu thật trước EDL (v1.2.0)**: cả `coverage.py` và `coverage.py --review` tự tính tỷ lệ tư liệu thật khả dụng (toàn tập, 6 phút đầu, từng đoạn 6 phút, từng chương; lưu `qa/coverage_floor.json`). Nếu thiếu sàn (mặc định 75%/75%/70%) thì máy dừng sạch ngay ở `coverage` (`can_sep=true`), in rõ mức sàn khả thi và danh sách chương thiếu tư liệu để xin Sếp duyệt ngoại lệ 1 lần duy nhất (`status.py floor ... --reason "Sếp quyết ..."`) trước khi mở EDL (`pack.py --session ke-hoach-chuong` chặn nếu chưa xử lý).
   - **Lối thoát** (luồng v4, V10): câu khẳng định cụ thể không có tư liệu hợp pháp thì đổi dòng đó sang `minh họa` (4 cách, `illus_reason`) hoặc viết lại câu. Ngoại lệ Opus (`status.py override --gate coverage`) chỉ khi cả hai không được, ghi rõ vì sao.
5c. **Tự kiểm 6 tiêu chí kênh mẫu** (luồng v4, V11; `docs/review-brief.md` mục "Kịch bản"): trước khi gửi cổng kịch bản, Opus tự soát kịch bản theo 6 tiêu chí và sửa. Tập trên `core_ver` cũ (E004, E005) làm bước này dù cổng chưa chấm tiêu chí.
6. **Cổng kịch bản (Neon High, tối đa 3 vòng)**: `gemini_run.py --role qc-script <mã>`.
   - **Từ E010** (Sếp duyệt 2026-12-11; cập nhật `CTA Standard v6.0` & `100% Native Spoken Documentary` 2026-12-16; `docs/qc-checklist.md` mục "Kịch bản"): chấm 100 điểm gồm Hook 30 giây 15, Giữ chân 15 (re-hook mỗi 2-3 phút, không "thung lũng chán" ở phút 5-15), Cốt truyện 15, Dữ kiện + lời hứa 25 (con số/móc tiêu đề trong 60 s đầu, trả trước mốc 75%), **100% Native Spoken Documentary 20** (DE chuẩn ARTE/Terra X/Simplicissimus cấm `Amtsdeutsch`; EN 14đ Native + 6đ TTS), Điều mới 10. Viết và tự soát theo 6 mục này trước khi gửi cổng.
   - Vi phạm là LỖI NẶNG: câu khai báo AI trong lời đọc; đạo đức (người chết, phê phán Quốc xã); thiếu hoặc vi phạm **3 nhịp CTA chuẩn v6.0** (Nhịp 1 đăng ký duy nhất cuối Hook ~0:35–0:60 cấm 0–30 s đầu & cấm lần 2; Nhịp 2 câu hỏi suy ngẫm trực diện ~70–85% không nhắc "comment/bình luận"; Nhịp 3 10–15 s cuối chữ ký nhớ tên kênh + Like & Comment, bỏ cầu nối End Screen cũ, cấm câu chào tạm biệt sáo rỗng; tập E010–E012 giữ v5.8 cũ).
   - Phiếu có **Bản đồ rủi ro tụt retention theo phút** (gói `--session sua-kich-ban` kèm sẵn): Opus gọt các đoạn rủi ro cao cùng lượt sửa lỗi.
   - Opus sửa gộp mọi lỗi trong một lượt rồi chạy lại.
   - Quá 3 vòng thì máy đặt `can_sep`, dừng và báo MrBeast.
7. Tên, số, viết tắt dễ đọc sai: thêm vào `core/lexicon.yaml` **trước** bước giọng.
