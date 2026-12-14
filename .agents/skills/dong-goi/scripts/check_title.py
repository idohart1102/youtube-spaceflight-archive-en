#!/usr/bin/env python3
"""Kiểm máy một tiêu đề Raumzeugen theo docs/title-thumbnail-rules.md (v4.3; v5.8 thêm cảnh báo R1, R2a, R5, R8).

Chỉ kiểm phần đo được. Phần cần đầu óc (đúng dữ kiện, giọng tự nhiên,
lời hứa trả được) vẫn do người viết và QC kiểm.

Dùng:
  python3 check_title.py "Tiêu đề" --anchor "Apollo 12" [--thumb "36,5 SEKUNDEN"] [--register research/so-dong-goi.md] [--khuon K4]
Thoát mã 1 nếu có lỗi LỖI.
"""
import argparse, re, sys
from pathlib import Path

FORBIDDEN = [
    "nasa bestätigt", "sensation", "eilmeldung", "irre", "schockiert", "endlich",
    "verrät", "die antwort schockierte", "leichen", "horror",
    "ergab keinen sinn", "hier ist der haken", "hier ist der grund",
    "die gespenstischen letzten bilder", "echte aufnahmen", "gebaut für",
    "geplant für", "die dunkle seite",
]
NASA_SCHICKTE = re.compile(r"die nasa schickte .+ ins all", re.I)
NEWS_WORDS = ["jetzt", "neu"]
ALLOWED_CAPS = {"NASA", "ISS", "ESA", "DLR", "DDR", "N1", "UdSSR", "USA", "KGB", "CO2", "STS", "SCE", "AUX", "MIR", "JPL", "LRO", "MMX"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
STOP = {"der", "die", "das", "und", "ein", "eine", "im", "in", "am", "an", "von", "vom", "zu", "zum", "mit", "auf", "aus", "den", "dem", "des", "es", "ist", "war", "wie", "was", "warum", "für"}


def pack_cfg():
    """Khối pack_v58 của core/config.yaml (luật v5.8); thiếu file/yaml thì dùng mặc định trong mã."""
    d = {"thumb_words_soft": 4, "thumb_numbers_max": 1,
         "thumb_tone_warn": ["tot", "tote", "toten", "tod", "todes", "tödlich", "leiche", "leichen", "verbrannt", "horror", "schock"],
         "title_label_warn": ["katastrophe", "desaster", "tragödie", "unglück", "tödlich", "tödliche", "tödlichen", "drama"]}
    try:
        import yaml  # noqa: PLC0415
        cfg = yaml.safe_load((Path(__file__).resolve().parents[4] / "core" / "config.yaml").read_text(encoding="utf-8"))
        d.update(cfg.get("pack_v58") or {})
    except Exception:  # noqa: BLE001
        pass
    return d


def words(t):
    return {w.lower() for w in re.findall(r"[A-Za-zÄÖÜäöüß0-9]+", t)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("title")
    ap.add_argument("--anchor", required=True, help="tên riêng hoặc danh xưng neo, phải nằm trong tiêu đề")
    ap.add_argument("--thumb", default="", help="chữ trên thumbnail: tối đa 6 từ, không lặp chữ tiêu đề trừ từ khóa chủ đề (luật v5.2)")
    ap.add_argument("--e008", action="store_true",
                    help="tập từ E009 (chuẩn bố cục E008, mục 3.8): chữ không bắt buộc có từ khóa chủ đề; chỉ lỗi khi lặp nguyên cụm ≥ 3 từ của tiêu đề")
    ap.add_argument("--topic", default="", help="từ khóa chủ đề của thumbnail, cách nhau bằng dấu phẩy; được trùng tiêu đề (luật v5.2 mục 2.3, 3.1 điểm 0)")
    ap.add_argument("--register", default="", help="sổ đóng gói để kiểm xoay vòng")
    ap.add_argument("--skin", default="raumzeugen", help="bộ áo = kênh; xoay vòng chỉ so các tập cùng bộ áo")
    ap.add_argument("--khuon", default="", help="khuôn tiêu đề K1-K9 định dùng")
    ap.add_argument("--suffix", action="store_true", help="có hậu tố '– Originalaufnahmen'")
    a = ap.parse_args()
    t = a.title
    errs, warns = [], []
    n = len(t)
    maxlen = 75 if a.suffix else 70
    if not 45 <= n <= maxlen:
        errs.append(f"Độ dài {n} ký tự, phải trong 45-{maxlen}.")
    pos = t.find(a.anchor)
    if pos < 0:
        errs.append(f"Không thấy tên neo '{a.anchor}' trong tiêu đề.")
    elif "|" in t:
        before = t.split("|")[0].strip()
        if len(before) > 38:
            errs.append(f"Phần trước '|' dài {len(before)} ký tự, tối đa 38.")
        if pos > 41:
            errs.append(f"Tên neo bắt đầu ở ký tự {pos + 1}, phải trước ký tự 42.")
    elif pos > 39:
        errs.append(f"Tên neo bắt đầu ở ký tự {pos + 1}, phải nằm trong 40 ký tự đầu.")
    low = t.lower()
    for f in FORBIDDEN:
        if f in low:
            errs.append(f"Có từ cấm: '{f}'.")
    if NASA_SCHICKTE.search(t):
        errs.append("Dùng công thức 'Die NASA schickte … ins All' (cấm).")
    for w in NEWS_WORDS:
        if re.search(rf"\b{w}\b", low):
            warns.append(f"Có từ thời sự '{w}': chỉ dùng khi video là tin, không phải lịch sử.")
    if low.count("wirklich"):
        warns.append("Có 'wirklich': cả kênh tối đa 1 lần mỗi 5 tập, kiểm sổ.")
    for w in re.findall(r"\b[A-ZÄÖÜ]{3,}\b", t):
        if w not in ALLOWED_CAPS:
            errs.append(f"Từ in hoa cả chữ '{w}' (chỉ viết tắt mới in hoa).")
    if EMOJI.search(t):
        errs.append("Có emoji.")
    if re.search(r"\s-\s", t):
        errs.append("Dùng ' - ' thay vì gạch ngang ' – '.")
    if re.search(r'"[^"]+"', t):
        errs.append('Dùng ngoặc kép "…", phải là „…“.')
    if "„" in t and "“" not in t:
        errs.append("Ngoặc kép Đức chưa đóng („…“).")
    for ae in ["ae", "oe", "ue"]:
        for w in re.findall(rf"\b\w*{ae}\w*\b", low):
            if w not in {"neue", "neuen", "treue", "ruecken"} and len(w) > 3:
                warns.append(f"Kiểm umlaut: '{w}' có thể phải viết ä/ö/ü.")
    try:  # luật "mã kỹ thuật kèm chữ giải thích" (Sếp chốt 2026-12-07): dùng chung hàm của core (meta_check, thumb-offer)
        sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "core" / "scripts"))
        import sigs  # noqa: PLC0415
        for c in sigs.bare_codes(t):
            errs.append(f"Mã/số kỹ thuật '{c}' đứng một mình trong tiêu đề: kèm chữ giải thích (vd „Alarm 1202“; mục 2.1 điểm 6b).")
        for c in sigs.bare_codes(a.thumb):
            errs.append(f"Mã/số kỹ thuật '{c}' đứng một mình trên thumbnail: kèm chữ giải thích (vd „ALARM 1202“; mục 3.1 điểm 3b).")
    except ImportError as e:
        warns.append(f"Không nạp được core/scripts/sigs.py ({e}): chưa kiểm mã kỹ thuật đứng một mình.")
    P = pack_cfg()
    low_words = re.findall(r"[a-zäöüß]+", low)
    for lab in P.get("title_label_warn", []):
        if lab in low_words:
            warns.append(f"R8: nhãn thảm họa '{lab}' trong tiêu đề: thay bằng chi tiết xung đột cụ thể (vd „in 1,5 Litern Wasser“), luật v5.8 mục 2.1 điểm 14.")
    if a.thumb:
        n_thumb = len(a.thumb.split())
        if n_thumb > 6:
            errs.append(f"Chữ thumbnail có {n_thumb} từ, tối đa 6 (luật v5.2 mục 3.1 điểm 3).")
        elif n_thumb > int(P.get("thumb_words_soft", 4)):
            warns.append(f"R1: chữ thumbnail có {n_thumb} từ; khuyên 2-4 từ (trần 6 giữ), luật v5.8 mục 3.7.")
        tw = re.findall(r"[a-zäöüß]+", a.thumb.lower())
        tone = sorted({w for w in tw if w in P.get("thumb_tone_warn", []) or w.startswith(("tödlich", "schock"))})
        if re.search(r"\b(?:fuel\s+cells?|cells?|batter(?:y|ies)|engines?|power|radios?|sensors?|systems?|thrusters?|signals?)\b", a.thumb, re.I):
            tone = [w for w in tone if w != "dead"]
        if tone:
            warns.append(f"R2a: tông sốc/chết chóc trên thumbnail {tone}: ưu tiên điều lạ có thật (R2b), GPT soi tông, luật v5.8 mục 3.7.")
        m_sp = re.search(
            r"\b(?:the\s+answer|answer\s*:|solved|the\s+solution|solution\s*:|one\s+tiny\s+switch|"
            r"die\s+antwort|antwort\s*:|lösung|die\s+lösung|gelöst|"
            r"la\s+respuesta|respuesta\s*:|resuelto|la\s+solución)\b|答え|解答|正解は",
            a.thumb,
            re.I,
        )
        if m_sp:
            errs.append(f"v2.0 Zero Spoiler: chữ thumbnail tiết lộ đáp án ('{m_sp.group(0)}'); bắt buộc mở Curiosity Gap (câu hỏi / nghịch lý chưa giải đáp).")
        nums = re.findall(r"\d+(?:[.,]\d+)?", a.thumb)
        if len(nums) > int(P.get("thumb_numbers_max", 1)):
            warns.append(f"R5: thumbnail có {len(nums)} con số {nums}; tối đa 1, và chỉ khi con số là điều lạ (luật v5.8 mục 3.7).")
        topic = {w for k in a.topic.split(",") for w in words(k)}
        if a.e008:  # mục 3.8: phép thử 1 giây xét cả ảnh + đồ họa + chữ; cộng hưởng tiêu đề, không lặp nguyên văn dài
            seq = lambda s: " " + " ".join(re.findall(r"[a-zäöüß0-9]+", s.lower())) + " "  # noqa: E731
            hook = seq(a.thumb).split()
            copied = [" ".join(hook[i:i + 3]) for i in range(len(hook) - 2) if " " + " ".join(hook[i:i + 3]) + " " in seq(t)]
            if copied:
                errs.append(f"Chữ thumbnail lặp nguyên văn cụm của tiêu đề: '{copied[0]}' (mục 3.8).")
            if topic and not (words(a.thumb) & topic):
                warns.append("Chữ thumbnail không có từ khóa chủ đề: ảnh + đồ họa phải cho biết chủ đề trong 1 giây (mục 3.8).")
        elif not topic:
            warns.append("Chưa khai --topic: phép thử 1 giây cần chữ thumbnail có từ khóa chủ đề (luật v5.2 mục 3.1 điểm 0).")
        elif not (words(a.thumb) & topic):
            errs.append(f"Chữ thumbnail không có từ khóa chủ đề nào trong {sorted(topic)} (luật v5.2 mục 3.1 điểm 0).")
        shared = set() if a.e008 else (words(t) & words(a.thumb)) - STOP - topic
        if shared:
            errs.append(f"Chữ thumbnail lặp chữ tiêu đề ngoài từ khóa chủ đề: {sorted(shared)}.")
    if a.register and a.khuon:
        reg = Path(a.register)
        if reg.exists():
            rows = [l for l in reg.read_text().splitlines() if l.startswith("| ") and not l.startswith("| Mã")]
            rows = [r for r in rows if not set(r.replace("|", "").strip()) <= {"-"}]
            # Cột: | Mã tập | Bộ áo | Khuôn | Bố cục | Có dấu | | Tiêu đề | ...  (xoay vòng theo kênh = bộ áo)
            rows = [r for r in rows if r.split("|")[2].strip() == a.skin]
            last2 = [r.split("|")[3].strip() for r in rows[-2:]] if rows else []
            if a.khuon in last2:
                errs.append(f"Khuôn {a.khuon} đã dùng trong 2 tập gần nhất của bộ áo {a.skin} ({last2}).")
            if "|" in t and rows and rows[-1].split("|")[5].strip().lower() == "có":
                errs.append("Tập trước cùng bộ áo cũng dùng tiêu đề có dấu '|'.")
    print(f"Tiêu đề ({n} ký tự): {t}")
    for e in errs:
        print("  LỖI:", e)
    for w in warns:
        print("  LƯU Ý:", w)
    if not errs:
        print("  ĐẠT phần kiểm máy. Còn phải kiểm dữ kiện, lời hứa và giọng tiếng Đức.")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
