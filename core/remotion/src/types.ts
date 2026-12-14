// Hợp đồng dữ liệu giữa máy (core/scripts/timeline.py) và bộ mẫu dựng.
// File đầu vào: <tập>/build/episode.json (inputProps của composition "Episode").
// Mọi đường dẫn tương đối với publicDir = <tập>/build/public. Mọi mốc thời gian tính bằng giây, tuyệt đối trong tập.
// Video không có tiếng: âm thanh trộn liền cả tập bằng core/scripts/mix_audio.py rồi ghép sau (bộ máy bản 4, mục 4).

export type LabelKind = 'ki' | 'symbolbild' | null;

export type Card = {
  // Thẻ trên hình theo docs/card-rules.md (máy kiểm ngân sách ở plan_lint.py)
  text: string; // dòng chính, IBM Plex Sans Medium
  sub?: string; // dòng phụ, IBM Plex Sans Regular
  kind?: 'fact' | 'quote' | 'place' | 'number';
  at: number; // giây tuyệt đối
  dur: number;
  pos?: 'bl' | 'center' | 'left'; // mặc định 'bl'; kind 'number' mặc định 'center'
  tone?: 'info' | 'danger'; // (tùy chọn, thêm 2026-12-04) màu viền: xanh băng = thông tin (mặc định), đỏ = nguy hiểm/sai/cái chết (card-rules mục 4)
};

export type SabaanItem = {
  src: string; // ảnh vật thể nền trong suốt (img/...png)
  x: number; // tâm, 0..1 theo bề ngang khung
  y: number; // tâm, 0..1 theo bề dọc
  w: number; // bề rộng, 0..1
  at: number; // giây tuyệt đối vật hiện ra
  label?: string; // tên vật, IBM Plex Mono, chữ in
  moveTo?: {x: number; y: number; at: number; dur: number};
};

export type SabaanMark = {
  type: 'cross' | 'ring' | 'arrow' | 'dashed-rect';
  x: number;
  y: number;
  w?: number;
  h?: number;
  to?: {x: number; y: number}; // cho arrow
  at: number;
  color?: 'ice' | 'red';
};

// Minh họa (craft-playbook.md B.4). Phần tử SVG trên khung 1920x1080; lớp PNG nền trong suốt (img/...png).
export type IllusEl = {
  tag: 'path' | 'line' | 'circle' | 'rect' | 'text';
  at?: number; // giây tuyệt đối phần tử hiện ra
  dur?: number; // giây mờ vào / vẽ dần (mặc định 0,8)
  d?: string; // path
  x?: number; y?: number; x1?: number; y1?: number; x2?: number; y2?: number; r?: number; w?: number; h?: number;
  text?: string; size?: number; font?: 'mono' | 'sans'; anchor?: 'start' | 'middle' | 'end';
  color?: string; fill?: string; width?: number; dashed?: boolean; grow?: boolean;
};
export type IllusLayer = {src: string; x: number; y: number; w: number; h?: number; depth?: number; pan?: number};
export type Unify = {tint?: string; tintOpacity?: number; blend?: string; grain?: number}; // [optin] lớp phủ đồng bộ sa bàn (components/Unify.tsx)
export type Callout59 = {ax: number; ay: number; ex: number; ey: number; lx: number; text: string; sub?: string; at?: number; until?: number; noAnchor?: boolean; tone?: 'info' | 'danger'}; // [optin] v5.9 (từ E008): chú thích kỹ thuật neo + đường gập 45° + hộp nhãn (components/Callout.tsx)
export type Bracket59 = {x: number; y: number; w: number; h: number; at?: number; cross?: boolean; tone?: 'info' | 'danger'}; // [optin] v5.9: khung 4 góc ôm chi tiết, thay vòng tròn nét đứt
export type Hero59 = {start: number; dur: number; kicker: string; head: string; sub?: string; at?: 'bl' | 'tl'; tone?: 'info' | 'danger'}; // [optin] v5.9: thẻ Cấp 1 (hook ≤ 7,0 s, mốc trọng đại)
export type Illus = {
  method: 'a' | 'b' | 'c' | 'd';
  items?: IllusEl[];
  layers?: IllusLayer[];
  callouts?: Callout59[]; // [optin] v5.9 (Episode.cards59): thay chữ đặt tay tag "text" (plan_lint chặn từ E008)
  brackets?: Bracket59[]; // [optin] v5.9: thay vòng tròn nét đứt
  under?: IllusLayer[]; // [optin] lớp PNG nền, vẽ DƯỚI SVG (edl.json layers[].role: "bg"); layers vẽ trên SVG như cũ (role "subject")
  camera?: {from?: {x?: number; y?: number; s?: number; tilt?: number}; to?: {x?: number; y?: number; s?: number; tilt?: number}};
};

export type Scene = {
  id: string; // s001...
  ch: string; // ch01...
  start: number;
  end: number;
  kind: 'clip' | 'still' | 'doc' | 'ai' | 'sabaan' | 'black' | 'illus'; // illus: minh họa (luồng v3, từ E003)
  src?: string; // clip: clips/<id>.mp4 (đã cắt sẵn, đúng độ dài, 1920x1080, 30 fps, không tiếng); still/doc/ai: img/...
  motion?: 'in' | 'out' | 'left' | 'right' | 'none'; // máy quay chậm trên ảnh tĩnh (mặc định 'in')
  anchor?: {x: number; y: number}; // ảnh tĩnh: phần ảnh giữ lại khi phủ kín khung (0..1, mặc định giữa); plan_lint gợi ý để không cắt mặt
  focus?: {at: number; x: number; y: number; scale: number}; // doc: đẩy vào một điểm lúc 'at'
  label?: LabelKind; // 'symbolbild' = "Symbolbild" góc dưới trái, CHỈ vẽ khi Episode.legacySymbolbild (E001); 'ki' = "KI-Illustration" góc trên phải, CHỈ vẽ khi Episode.legacyAiLabel (E001)
  caption?: string; // nhãn người/nơi/thời điểm nhỏ góc dưới trái. Từ E003 (Episode.labels3): chú thích hình khó hiểu một dòng, ví dụ "Radarstation Andover, Maine", hiện captionShow giây đầu cảnh
  sabaan?: {items: SabaanItem[]; marks?: SabaanMark[]};
  infocard?: InfoCard; // từ E006 (Episode.cards6; Sếp chốt 2026-12-07, card-rules mục 7): thẻ thông tin một dòng góc dưới trái
  illus?: Illus; // kind 'illus' (components/Illus.tsx)
  fadeIn?: number; // giây, mặc định 0 (cắt thẳng)
  push?: boolean; // clip: máy đẩy chậm 1,03 → 1,06 (mặc định đứng yên 1,03; chỉ cảnh ≥ 6 s, rà "khuôn mẫu" 2026-12-06 M4)
  hero?: Hero59; // [optin] v5.9 (Episode.cards59): thẻ Cấp 1 của cảnh
  callouts?: Callout59[]; // [optin] v5.9: chú thích kỹ thuật cho cảnh không phải illus (sa bàn, ảnh), vẽ trên cảnh
  brackets?: Bracket59[]; // [optin] v5.9: khung 4 góc cho cảnh không phải illus
  unify?: Unify | false; // [optin] ghi đè lớp phủ đồng bộ của tập cho cảnh này; false = tắt
  modern?: boolean; // nguồn từ năm doc_look.modern_from (1990) hoặc mô phỏng: không lọc màu, không viền tối, không hạt phim (M5)
};

export type InfoCard = {type: 'person' | 'time' | 'craft'; text: string; start: number; dur: number}; // nhân vật / mốc / tàu-thiết bị

// bar: thanh dòng thời gian chạy của chương (từ E006), từ sau tên chương tới end (đầu chương sau hoặc hết lời)
export type Chapter = {id: string; num: number; title: string; start: number; titleDur?: number; bar?: {left: string; right: string}; end?: number};

export type OTon = {start: number; dur: number; sub: string; who?: string; showWho?: boolean}; // phụ đề tiếng gốc; showWho: timeline.who_plan (Sếp chốt 2026-12-06)

export type Episode = {
  episode: string; // E001
  skin?: string; // bộ áo theo kênh (skins.ts), mặc định 'raumzeugen'
  fps: number; // 30
  width: number; // 1920
  height: number; // 1080
  duration: number; // giây
  legacySymbolbild?: boolean; // true chỉ ở E001; từ E002 không có nhãn Symbolbild hay nhãn ảnh minh họa trên hình
  legacyAiLabel?: boolean; // true chỉ ở E001 (luật cũ); từ E002 không nhãn báo AI trên hình (hiến pháp 4.8 Điều 3 mục 9)
  labels3?: boolean; // từ E003 (Sếp chốt 2026-12-06): chú thích một dòng không hộp, mờ vào/ra ở đầu cảnh; dòng tên người nói to, tương phản rõ
  captionShow?: number; // giây chú thích hiện ở đầu cảnh (config captions.show, 3,5)
  captionFade?: number; // giây mờ vào/ra (config captions.fade, 0,5)
  cards6?: boolean; // từ E006: vẽ thẻ thông tin (Scene.infocard) và thanh dòng thời gian chương (Chapter.bar)
  cards59?: boolean; // [optin] v5.9 (Sếp duyệt 2026-12-09, từ E008): thẻ Cấp 1/Cấp 2 mới, thanh chương đáy 40 px, chú thích kỹ thuật
  cardFade?: number; // giây mờ vào/ra của thẻ thông tin (config infocards.fade)
  scenes: Scene[];
  chapters: Chapter[];
  otons: OTon[];
  cards: Card[];
  quotes?: {start: number; dur: number; text: string; who: string}[]; // lời trích tài liệu, IBM Plex Serif Italic „…“
  sources?: {start: number; dur: number; lines: string[]}; // màn hình nguồn cuối tập
  endscreen: {start: number}; // 15-20 giây cuối: vùng trống, không chữ (hiến pháp Điều 7a)
  grain?: number; // độ hạt phim 0..0,12, mặc định 0,06
  unify?: Unify | null; // [optin] lớp phủ đồng bộ (màu + hạt) cho cảnh sa bàn/minh họa và thẻ chữ trên chúng (luật sa bàn, từ E005)
  logo?: {start: number; end: number; hide: [number, number][]; boost?: [number, number][]} | null; // [logo] lúc hiện/ẩn logo góc (core/scripts/logo.py); null = tắt (E001, cờ tắt)
};
