# Kho tư liệu hợp pháp và cách lấy
Cập nhật: 2026-12-04. Kênh có kiếm tiền, nên mọi nguồn được xét theo câu hỏi: **dùng thương mại được không?**
- Bản đầy đủ có link chính sách, mức xác minh và 17 mục chưa xác minh: `research/edit-study-vikonus-2026-12-04/nguon-tu-lieu-hop-phap.md`.
- Thứ tự ưu tiên: video > ảnh > đồ họa > ảnh AI (9router). Từ E002 ảnh AI không có nhãn báo AI trên hình (hiến pháp 4.8 Điều 3 mục 3); luôn ghi trong mô tả.
- Đây là ghi chép nghiên cứu, không phải tư vấn pháp lý.

## Tầng A: phạm vi công cộng, dùng thoải mái (vẫn ghi nguồn)
| Nguồn | Mạnh về | Cách lấy | Cạm bẫy |
|---|---|---|---|
| **NASA Image and Video Library** (images.nasa.gov) | Mọi đề NASA | API `https://images-api.nasa.gov/search?q=<từ>&media_type=video`, file ở `/asset/<nasa_id>` (`~orig` hoặc `~large.mp4`) | API không có trường giấy phép, phải đọc mô tả để loại tư liệu bên thứ ba (ví dụ camera SpaceX). Logo NASA không phải phạm vi công cộng. Video dựng sẵn có thể chứa nhạc có bản quyền |
| **NARA** (Cục Lưu trữ Mỹ, catalog.archives.gov), RG 255 | **Kho dày nhất** cho Mercury, Gemini, Apollo, Shuttle đời đầu | Catalog, kênh YouTube US National Archives (yt-dlp `--write-info-json`). Danh mục: archives.gov/research/motion-pictures/space-exploration | NARA không bảo đảm tình trạng bản quyền. Đọc "Use Restriction". Bỏ hồ sơ hiến tặng không rõ quyền |
| Các loạt NARA chính | 255-WS: phim 16mm quay trên tàu, từ Mercury đến đầu Shuttle. 255-PV: Apollo 7-13. 255-S: kho khoảng 10.000 cuộn, tới STS-8. 255-AVT, 255-PAO: âm thanh | | Bản gốc phim quay trên tàu nằm ở JSC |
| **Âm thanh Apollo** trên archive.org (`apolloaudiocollection`) | Tiếng không-đất, phòng điều khiển | `archive.org/metadata/<id>`, kiểm trường `licenseurl` (Public Domain Mark) | Bản phục dựng 30 kênh của UT Dallas chưa rõ giấy phép |
| **Apollo Flight Journal / Apollo Lunar Surface Journal** | Phim 16mm, TV theo từng phút | Trang từng chuyến ở nasa.gov/history | Một số clip lấy từ DVD Spacecraft Films: **không dùng**. Phần chữ bình luận có bản quyền |
| **NASA SVS** (svs.gsfc.nasa.gov) | Mô phỏng quỹ đạo, Mặt Trăng, Trái Đất | Trang từng mục | **Nhạc trong video SVS là nhạc thư viện: bỏ tiếng.** Mục "unless otherwise noted" thì theo giấy phép riêng |
| **DVIDS** (Space Force, Air Force) | Phóng tên lửa ở Cape Canaveral, Vandenberg | dvidshub.net | Ghi câu miễn trừ "does not imply DoW endorsement" trong mô tả. Chỉ lấy file ghi "U.S. Space Force video by…", không lấy cảnh do SpaceX hay ULA quay |
| **Universal Newsreel** (archive.org `universal_newsreels`) | Bản tin 1957-1967 | `archive.org/download/<id>/<id>.mp4` | Tắt tiếng gốc (nhạc có thể của bên thứ ba) |
| **"Soviets in Space" I-IV (1968)**, NARA qua PublicResourceOrg | Chương trình Liên Xô | yt-dlp từ kênh PublicResourceOrg | Cảnh gốc Liên Xô bên trong chưa xác minh. Cẩn thận lệch thời đại |
| **Project Apollo Archive** (Flickr) | Ảnh Hasselblad Apollo độ phân giải cao | Tải bản Original | Public Domain Mark trên Flickr, nhưng có nguồn ghi khác (chưa xác minh hết). Ghi "NASA / Project Apollo Archive" |
| **NOAA**, **USGS**, Flickr `nasacommons` | Vệ tinh, bản đồ, ảnh lịch sử | | Kiểm chú thích từng file |
| **YouTube Audio Library** (loại "Attribution not required") | Nhạc nền, hiệu ứng | YouTube Studio > Audio Library | Nguồn nhạc duy nhất YouTube cam kết không bị Content ID. Chỉ dùng trên YouTube |
| **Freesound CC0** | Tiếng nền, hiệu ứng | Lọc theo giấy phép | |

- **Mô hình 3D chính thức của NASA** (NASA 3D Resources, `science.nasa.gov/3d-resources`; kho GitHub `nasa/NASA-3D-Resources`): miễn phí, dùng theo hướng dẫn hình ảnh NASA (không dùng logo NASA, không ngụ ý NASA bảo trợ). Dùng để chụp ra PNG nền trong cho sa bàn khi không có ảnh thật cắt được (luật dựng sa bàn, sổ tay B.5 mục 2b). Khai ở `footage.yaml` với `nasa3d: true`, `url`, `license`, góc chụp. Kiểm từng mô hình xem có ghi chú bên thứ ba không.
- **Ảnh thật cắt nền cho sa bàn** (sổ tay B.5): khai ở `footage.yaml` với `cutout: true`, `from` (mã ảnh gốc), `url`, `license`. Ảnh CC đã cắt/chỉnh ghi công trong mô tả kèm "bearbeitet".

## Tầng B: dùng được, phải ghi tên hoặc kiểm từng file
| Nguồn | Điều kiện |
|---|---|
| **NASA/JPL-Caltech** (Photojournal) | Ghi "Courtesy NASA/JPL-Caltech". Đọc chú thích để loại ảnh của bên thứ ba (MSSS, ESA, các trường đại học) |
| **ESA**, chỉ mục ghi rõ **CC BY-SA 3.0 IGO** | Ghi tên đầy đủ, nêu thay đổi, tên đầy đủ giấy phép (mô tả không có link, sổ tay C.1 mục 11). Dùng clip ngắn, ít sửa (chưa rõ điều kiện ShareAlike áp dụng thế nào với video dài) |
| **ESO** | CC BY 4.0, ghi "ESO". Nhạc trong video không thuộc giấy phép: bỏ tiếng |
| Flickr `gsfc`, `nasawebbtelescope` | CC BY 4.0 |
| **Wikimedia Commons** | Kiểm từng file qua API `prop=imageinfo&iiprop=extmetadata`. Thẻ phạm vi công cộng do người dùng gắn, có thể sai |
| **Bundesarchiv** qua Commons | CC BY-SA 3.0 DE. Ghi đúng mẫu "Bundesarchiv, Bild xxx, Foto: Tên / CC BY-SA 3.0 DE". Hợp cho V2, Peenemünde, Sigmund Jähn |
| **Deutsches Museum Digital**, **Europeana** | Kiểm từng bản ghi. Loại có ND (cấm sửa) thì bỏ |
| **Freesound CC BY**, nhạc YouTube Audio Library có yêu cầu ghi tên | Ghi tên trong mô tả |
| **CriticalPast** (trả phí) | Chỉ mua khi NARA không có cùng cảnh. Giữ hóa đơn |

## Tầng C: không dùng
- **DLR**: CC BY-NC-ND 3.0 DE, tức cấm thương mại, cấm sửa. Ngoại lệ là ảnh ESA phát hành theo CC BY-SA IGO có ghi DLR trong credit (thuộc tầng B).
- **ESA, mục không ghi CC**: điều khoản chuẩn cấm dùng thương mại kiểu "entertainment".
- **Flickr của các trung tâm NASA**: `nasahqphoto`, `nasa2explore`, `nasakennedy`, `nasamarshall`, `nasa_jsc_photo` gắn NC hoặc ND. Muốn dùng thì lấy cùng ảnh trên images.nasa.gov.
- **SpaceX** (Flickr CC BY-NC 2.0 từ cuối 2019), Blue Origin, Rocket Lab.
- **JAXA, CSA, CNES**: phải xin phép khi dùng thương mại. **Roscosmos**: không có điều khoản. Phim Liên Xô chưa rõ giấy phép.
- **Bản phục chế thương mại**: Spacecraft Films, phim "Apollo 11" (2019), "For All Mankind" (1989). Bản quét thuộc người làm phim, rất dễ dính Content ID.
- **Bundesarchiv Filmothek** (tính phí), British Pathé, Getty, AP, Reuters, C-SPAN "Reel America", bản tin CBS hay NBC.
- **Kênh re-upload** như Periscope Film hay "Free Documentary": chỉ dùng làm manh mối tìm tên phim, rồi lấy bản ở NARA.
- Tranh nghệ sĩ (ví dụ tranh của Leonov), mọi đoạn có watermark, logo cơ quan dùng làm đồ họa, Freesound CC BY-NC.

## Quy trình mỗi file
1. **Lấy ở nơi phát hành đầu tiên**: images.nasa.gov, NARA, JPL, esa.int. Không lấy bản re-upload.
2. **Đọc dòng giấy phép của chính file đó**, không suy ra từ tên tổ chức. Có chữ "Credit: SpaceX", "courtesy of"… thì xử lý như tư liệu bên thứ ba.
3. **Tắt tiếng gốc** của mọi video dựng sẵn. Chỉ giữ tiếng thật của sự kiện (không-đất, phòng điều khiển) lấy từ bản NASA.
4. **Soi hình**: không có watermark, logo kênh khác, khung "restored by".
5. **Lưu bằng chứng ngay khi tải**: URL trang, URL file, ngày tải, dòng giấy phép nguyên văn, `--write-info-json` hoặc ảnh chụp trang. Dùng khi kháng nghị Content ID.
6. Ghi vào bảng nguồn của tập theo mẫu ở file đầy đủ (mục 2.2). Câu credit tiếng Đức theo mục 2.3.

## Content ID và nội dung dùng lại
- **Content ID bắt nhầm tư liệu NASA đã xảy ra nhiều lần**, ví dụ Curiosity năm 2012 và các bản phát sóng phóng tàu năm 2020. Vì vậy phải đăng ở chế độ riêng tư trước để kiểm, giữ bằng chứng nguồn và kháng nghị khi bị bắt nhầm. Nếu bên khiếu nại bác kháng nghị rồi gửi yêu cầu gỡ, kênh nhận gậy bản quyền.
- **Chính sách reused content (nội dung dùng lại) vẫn áp dụng cả khi tư liệu hợp pháp.** Để được kiếm tiền, video phải có lời kể, cốt truyện, đồ họa riêng và cách dựng có biến đổi.

## Kinh nghiệm thực tế
- Tập Laika: dùng "Soviets in Space" (CC0 theo archive.org), Universal Newsreel `1957-10-07_New_Moon`, ảnh Commons (tem Laika, Sputnik 2) và video Trái Đất 4K jsc2021m000138 (chọn đoạn không lộ thiết bị ISS).
- archive.org rất chậm (khoảng 100 KB/s). Bản YouTube của PublicResourceOrg tải nhanh hơn.
- Apollo 13 (kiểm 2026-12-04): images.nasa.gov có 18 video, gồm phóng, họp báo hủy đổ bộ, hạ cánh xuống biển năm 1970. Trên archive.org có băng âm thanh do JSC đăng và bản `Apollo13AudioMix` (Public Domain Mark). Bản C-SPAN phát lại phim "Houston, We've Got a Problem" thì không dùng; lấy bản gốc từ NARA.

## Quy trình chọn cảnh
Theo tầng thực thi (`docs/pipeline.md` mục 7):
- Kiểm kê và tải: skill `tu-lieu` (`footage.py add`, `preview`, `probe`).
- Chọn đoạn cho từng câu trong `edl.json`, cắt, dò viền đen, lọc khung đen và đứng hình: skill `dung-tap` (`timeline.py`, `prep_assets.py`).
- Soát quanh mốc cắt: ảnh ghép, GPT 6.2 sol soi. Duyệt bản cuối: Neon High, 3 đoạn 480p.
