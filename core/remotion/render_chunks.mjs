// Render nhiều đoạn (thường mỗi cảnh hoặc mỗi nhóm cảnh một đoạn) trong MỘT lần bundle + một trình duyệt.
// Gọi từ core/scripts/render.py, không gọi tay:  node render_chunks.mjs <jobs.json>
// jobs.json: {
//   comp: "Episode",
//   chunks: [{id, from, to, out}],        // from/to: khung hình, gồm cả hai đầu; out: đường dẫn .mp4
//   publicDir: "<tập>/build/public",       // có fonts/ (nối tắt tới core/remotion/public/fonts), clips/, img/
//   propsFile: "<tập>/build/episode.json",
//   opts: {scale?, crf? | videoBitrate?/maxRate?/bufSize?, preset?, gop?, concurrency?, jpegQuality?},
//   stills?: [{frame, out}]                // (luồng v3) chụp khung đơn .jpg cho ảnh ghép cảnh minh họa; có stills thì bỏ qua chunks
// }
// Ra: h264 không tiếng, yuv420p, bt709. Âm thanh trộn riêng (mix_audio.py) rồi ghép sau.
import {bundle} from '@remotion/bundler';
import {renderMedia, renderStill, selectComposition} from '@remotion/renderer';
import {mkdirSync, readFileSync, renameSync, rmSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const job = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const o = job.opts ?? {};
const t0 = Date.now();
const inputProps = job.propsFile ? JSON.parse(readFileSync(job.propsFile, 'utf8')) : {};
const serveUrl = await bundle({
  entryPoint: path.join(here, 'src/index.ts'),
  ...(job.publicDir ? {publicDir: path.resolve(job.publicDir), symlinkPublicDir: true} : {}),
});
const composition = await selectComposition({serveUrl, id: job.comp ?? 'Episode', inputProps});
console.log(`bundle ${((Date.now() - t0) / 1000).toFixed(1)}s, ${composition.durationInFrames} frames @ ${composition.fps} fps`);

const video = {
  codec: 'h264',
  muted: true,
  scale: o.scale ?? 1,
  colorSpace: 'bt709',
  pixelFormat: 'yuv420p',
  imageFormat: 'jpeg',
  jpegQuality: o.jpegQuality ?? 90,
  x264Preset: o.preset ?? 'medium',
  concurrency: o.concurrency ?? null,
  ...(o.crf != null
    ? {crf: o.crf}
    : o.videoBitrate
      ? {videoBitrate: o.videoBitrate, encodingMaxRate: o.maxRate, encodingBufferSize: o.bufSize}
      : {crf: 18}),
  // GOP đóng (mặc định nửa giây theo chuẩn YouTube), 2 B-frame: thêm cờ vào lệnh ffmpeg của Remotion.
  // Mỗi đoạn bắt đầu bằng khung khóa nên ghép bằng ffmpeg concat -c copy được.
  ...(o.gop !== 0
    ? (() => {
        const gop = o.gop ?? Math.round(composition.fps / 2);
        return {
          gopSize: gop,
          ffmpegOverride: ({args}) => [
            ...args.slice(0, -1),
            '-bf', '2', '-flags', '+cgop', '-sc_threshold', '0', '-keyint_min', String(gop),
            args[args.length - 1],
          ],
        };
      })()
    : {}),
};

let frames = 0;
let busy = 0;
if (job.stills?.length) {
  for (const st of job.stills) {
    mkdirSync(path.dirname(st.out), {recursive: true});
    await renderStill({serveUrl, composition, output: st.out, frame: st.frame, inputProps, imageFormat: 'jpeg', jpegQuality: 85, scale: o.scale ?? 0.5});
  }
  console.log(`stills ${job.stills.length}`);
  process.exit(0);
}
for (const c of (job.chunks ?? [])) {
  const t = Date.now();
  mkdirSync(path.dirname(path.resolve(c.out)), {recursive: true});
  // ghi ra file tạm rồi đổi tên: bị ngắt (thiếu RAM) thì không để lại đoạn dở mang tên thật
  const part = c.out.replace(/\.mp4$/, '.part.mp4');
  rmSync(part, {force: true});
  await renderMedia({serveUrl, composition, outputLocation: part, frameRange: [c.from, c.to], overwrite: true, inputProps, ...video});
  renameSync(part, c.out);
  const s = (Date.now() - t) / 1000;
  frames += c.to - c.from + 1;
  busy += s;
  console.log(`chunk ${c.id} [${c.from}-${c.to}] ${s.toFixed(1)}s`);
}
const vid = frames / composition.fps;
console.log(`done ${frames} frames (${vid.toFixed(1)}s video) in ${busy.toFixed(1)}s render = ${(busy / Math.max(vid, 1e-9)).toFixed(2)} s/s`);
