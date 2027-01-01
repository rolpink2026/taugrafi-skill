#!/usr/bin/env node
// Perender video 3D "sangar" (three.js di Chromium headless). Bawaan: prosesor (SwiftShader). Kartu grafis: tambahkan --gpu atau SANGAR_GPU=1.
//   node render3d.mjs --cek-gpu                              -> kartu grafis di komputer ini terpakai atau tidak, dan berapa kali lebih cepat
//
//   node render3d.mjs <folder_proyek> --still 1,5.4,31.6      -> pratinjau3d/t_01.0.jpg ...
//   node render3d.mjs <folder_proyek> --render video3d.mp4 [--workers 2] [--dari 0] [--sampai 54.2] [--audio audio3d.wav]
//
// Folder proyek berisi proyek3d.json + aset (hasil siapkan3d.py). Setiap worker = 1 Chromium terpisah yang merender
// potongan frame; potongan disambung lalu digabung dengan audio (bila ada).
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn, spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const HERE = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = require('playwright');

const argv = process.argv.slice(2);
const PROJ = path.resolve(argv[0] || '.');
const opt = k => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : undefined; };
const has = k => argv.includes('--' + k);
if (!has('cek-gpu') && !opt('ilustrasi') && !fs.existsSync(path.join(PROJ, 'proyek3d.json'))) { console.error('proyek3d.json tidak ada di ' + PROJ + ' (jalankan siapkan3d.py dulu)'); process.exit(1); }

let THREE_DIR = path.join(HERE, 'node_modules', 'three');
if (!fs.existsSync(THREE_DIR)) { try { THREE_DIR = path.dirname(require.resolve('three/package.json')); } catch { console.error('three belum terpasang: cd ' + HERE + ' && npm install'); process.exit(1); } }

// ---------------------------------------------------------------- server statis
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.bin': 'application/octet-stream', '.ttf': 'font/ttf', '.otf': 'font/otf' };
const ROOTS = [['/web/', path.join(HERE, 'web')], ['/three/', THREE_DIR], ['/proj/', PROJ], ['/fonts_pilihan/', path.join(HERE, 'fonts_pilihan')]];
const server = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  for (const [pre, dir] of ROOTS) {
    if (!u.startsWith(pre)) continue;
    const f = path.normalize(path.join(dir, u.slice(pre.length)));
    if (!f.startsWith(dir) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) break;
    res.writeHead(200, { 'Content-Type': MIME[path.extname(f).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    fs.createReadStream(f).pipe(res); return;
  }
  res.writeHead(404); res.end('404 ' + u);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const URL0 = `http://127.0.0.1:${server.address().port}/web/index.html?proj=/proj/`;

const ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--enable-webgl', '--disable-gpu-sandbox'];
// Mode kartu grafis: --gpu atau SANGAR_GPU=1 (bawaan: prosesor, hasilnya sama di semua komputer). Beberapa cara dicoba berurutan sampai ketemu yang benar-benar memakai kartu grafis.
const PAKAI_GPU = has('gpu') || has('cek-gpu') || process.env.SANGAR_GPU === '1', UMUM = ['--ignore-gpu-blocklist', '--enable-webgl', '--enable-gpu', '--disable-gpu-sandbox', '--disable-software-rasterizer'];
const ANGLE = process.env.SANGAR_ANGLE ? [process.env.SANGAR_ANGLE] : { win32: ['d3d11', 'gl', 'vulkan'], darwin: ['metal'] }[process.platform] || ['vulkan', 'gl-egl', 'gl'];
const LUNAK = /swiftshader|llvmpipe|softpipe|basic render|software/i;
async function namaGL(b) { const p = await b.newPage(); try { return await p.evaluate(() => { const g = document.createElement('canvas').getContext('webgl2'); if (!g) return null; const e = g.getExtension('WEBGL_debug_renderer_info'); return String(g.getParameter(e ? e.UNMASKED_RENDERER_WEBGL : g.RENDERER)); }); } catch { return null; } finally { await p.close(); } }
let PILIHAN = null;
async function cariGPU() {
  for (const channel of [undefined, 'chromium', 'chrome', 'msedge']) for (const a of ANGLE) {
    let b; try { b = await chromium.launch({ channel, args: [`--use-angle=${a}`, ...UMUM], timeout: 20000 }); const n = await namaGL(b); await b.close(); if (n && !LUNAK.test(n)) return { channel, args: [`--use-angle=${a}`, ...UMUM], nama: n }; } catch { try { await b?.close(); } catch {} }
  }
  return null;
}
async function luncur() {
  if (PAKAI_GPU && PILIHAN === null) PILIHAN = cariGPU().then(k => { console.log(k ? `kartu grafis dipakai: ${k.nama}` : 'kartu grafis tidak ketemu, memakai prosesor (lebih lambat, hasilnya sama)'); return k; });
  const k = await PILIHAN; return k ? chromium.launch({ channel: k.channel, args: k.args }) : chromium.launch({ args: ARGS });
}
async function ujiCepat(b) {      // berapa milidetik satu gambar 1080x1920 dengan shader berat (gambaran beban peta)
  const p = await b.newPage(); const ms = await p.evaluate(() => {
    const c = document.createElement('canvas'); c.width = 1080; c.height = 1920; const g = c.getContext('webgl2'); if (!g) return null; const sh = (t, s) => { const o = g.createShader(t); g.shaderSource(o, s); g.compileShader(o); return o; }, P = g.createProgram();
    g.attachShader(P, sh(g.VERTEX_SHADER, '#version 300 es\nvoid main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}'));
    g.attachShader(P, sh(g.FRAGMENT_SHADER, '#version 300 es\nprecision highp float;uniform float t;out vec4 o;float h(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}void main(){float v=0.;for(int i=0;i<48;i++)v+=n(gl_FragCoord.xy*.01*float(i+1)+t);o=vec4(fract(v));}'));
    g.linkProgram(P); g.useProgram(P); const u = g.getUniformLocation(P, 't'), px = new Uint8Array(4), satu = i => { g.uniform1f(u, i); g.drawArrays(g.TRIANGLES, 0, 3); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, px); };
    satu(0); const a = performance.now(); let k = 0; while (k < 3 || performance.now() - a < 1500) satu(++k); return (performance.now() - a) / k; }); await p.close(); return ms;
}
if (has('cek-gpu')) {
  const k = await cariGPU(), lama = await chromium.launch({ args: ARGS }), c = await ujiCepat(lama); await lama.close(); console.log(`prosesor (cara sekarang): ${c.toFixed(1)} ms per gambar uji`);
  if (!k) console.log('kartu grafis: tidak ketemu, atau drivernya belum terpasang');
  else { const b = await chromium.launch({ channel: k.channel, args: k.args }), m = await ujiCepat(b); await b.close(); console.log(`kartu grafis: ${k.nama}\ncara: ${k.channel || 'chromium bawaan'} ${k.args[0]}\n${m.toFixed(1)} ms per gambar uji = ${(c / m).toFixed(1)}x lebih cepat dari prosesor\nPakai dengan menambahkan --gpu, atau setel SANGAR_GPU=1`); }
  server.close(); process.exit(0);
}
async function buka(tag) {
  const browser = await luncur();
  const page = await browser.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 1 });
  page.on('console', m => { const s = m.text(); if (s.startsWith('[sangar]')) console.log(`${tag} ${s}`); else if (/Shader Error/.test(s)) console.log(`${tag} ERROR shader: ${s.replace(/\s+/g, ' ').slice(0, 700)}`); });
  page.on('pageerror', e => console.log(`${tag} ERROR ${e.message}`));
  await page.goto(URL0);
  await page.waitForFunction(() => window.SIAP === true || window.GAGAL, null, { timeout: 300000, polling: 250 });
  const gagal = await page.evaluate(() => window.GAGAL || null);
  if (gagal) throw new Error(gagal);
  return { browser, page };
}
const frameJPG = async (page, t, q = 0.92) => Buffer.from((await page.evaluate(([t, q, p]) => (p ? window.renderPolos : window.renderAt)(t, q), [t, q, has('polos')])).split(',')[1], 'base64');      // --polos: tanpa teks & panel (bahan sampul)

// ---------------------------------------------------------------- mode
const D = fs.existsSync(path.join(PROJ, 'proyek3d.json')) ? JSON.parse(fs.readFileSync(path.join(PROJ, 'proyek3d.json'), 'utf8')) : {};
const FPS = D.FPS || 30;

if (opt('ilustrasi')) {   // kartu ilustrasi 3D dari spek JSON: [{keluar, objek, kamera, label, ...}]
  const specs = JSON.parse(fs.readFileSync(path.resolve(PROJ, opt('ilustrasi')), 'utf8'));
  const browser = await luncur();
  const page = await browser.newPage({ viewport: { width: 400, height: 300 } });
  page.on('console', m => { const s = m.text(); if (s.startsWith('[ilustrasi]')) console.log(s); });
  page.on('pageerror', e => console.log('ERROR ' + e.message));
  await page.goto(URL0.replace('index.html', 'ilustrasi.html'));
  await page.waitForFunction(() => window.SIAP_ILUS === true || window.GAGAL, null, { timeout: 120000 });
  for (const sp of specs) {
    const a = Date.now(), url = await page.evaluate(s => window.renderIlustrasi(s), sp);
    const f = path.resolve(PROJ, sp.keluar); fs.mkdirSync(path.dirname(f), { recursive: true });
    fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64')); console.log(`${sp.keluar}  ${Date.now() - a} ms`);
  }
  await browser.close(); server.close(); process.exit(0);
}

if (opt('potret')) {   // potret 3D dari spek [{keluar, t, penanda|lon/lat, jarak_km, miring, arah, fov}]
  const specs = JSON.parse(fs.readFileSync(path.resolve(PROJ, opt('potret')), 'utf8'));
  const { browser, page } = await buka('[w0]');
  for (const sp of specs) {
    const url = await page.evaluate(s => window.renderPotret(s), sp), f = path.resolve(PROJ, sp.keluar);
    fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64')); console.log('potret', sp.keluar);
  }
  await browser.close(); server.close(); process.exit(0);
}

if (opt('posisi')) {   // posisi pin di layar: --posisi "NAMA PIN" --detik 29.2 -> "posisi x y"
  const { browser, page } = await buka('[w0]');
  const q = await page.evaluate(([n, t]) => window.posisiPin(n, t), [opt('posisi'), parseFloat(opt('detik') || '0')]);
  console.log(q && q.on ? `posisi ${q.x.toFixed(1)} ${q.y.toFixed(1)}` : 'pin tidak terlihat');
  await browser.close(); server.close(); process.exit(0);
}

if (opt('ubin')) {   // gaya Bumi 3D: daftar ubin citra yang akan dilihat kamera (tiap n frame) -> ubin_perlu.json
  const { browser, page } = await buka('[w0]'), n = parseInt(opt('ubin')) || 6, T = []; for (let f = 0; f < Math.round(D.T * FPS); f += n) T.push(f / FPS);
  const S = new Set(); for (let i = 0; i < T.length; i += 60) for (const k of await page.evaluate(t => window.ubinPerlu(t), T.slice(i, i + 60))) S.add(k);
  fs.writeFileSync(path.join(PROJ, 'ubin_perlu.json'), JSON.stringify([...S])); console.log('ubin perlu:', S.size);
  await browser.close(); server.close(); process.exit(0);
}

if (opt('still')) {
  const { browser, page } = await buka('[w0]');
  const info = await page.evaluate(() => ({ INFO: window.INFO, SFX: window.SFX }));
  fs.writeFileSync(path.join(PROJ, 'sfx3d.json'), JSON.stringify(info.SFX, null, 0));
  const out = path.join(PROJ, opt('keluar') || 'pratinjau3d'); fs.mkdirSync(out, { recursive: true });
  for (const s of opt('still').split(',')) {
    const t = parseFloat(s), a = Date.now();
    const buf = await frameJPG(page, t, 0.9);
    const f = path.join(out, `t_${t.toFixed(2).padStart(6, '0')}.jpg`); fs.writeFileSync(f, buf);
    console.log(`t=${t.toFixed(2)}  ${Date.now() - a} ms  -> ${f}`);
  }
  await browser.close(); server.close(); process.exit(0);
}

if (opt('render')) {
  const outFile = path.resolve(PROJ, opt('render'));
  const N = Math.round(D.T * FPS);
  const f0 = Math.max(0, Math.round(parseFloat(opt('dari') || '0') * FPS)), f1 = Math.min(N, opt('sampai') ? Math.round(parseFloat(opt('sampai')) * FPS) : N);
  const nw = parseInt(opt('workers') || String(Math.max(1, Math.min(3, Math.floor(os.cpus().length / 2)))));
  const segDir = path.join(PROJ, 'seg3d'); fs.mkdirSync(segDir, { recursive: true });
  const crf = opt('crf') || '19';
  const per = Math.ceil((f1 - f0) / nw), t0 = Date.now();
  console.log(`render ${f1 - f0} frame (${(f0 / FPS).toFixed(2)}-${(f1 / FPS).toFixed(2)} dtk) dengan ${nw} worker`);
  let done = 0;
  const kerja = async w => {
    const a = f0 + w * per, b = Math.min(f1, a + per); if (a >= b) return null;
    const seg = path.join(segDir, `seg_${String(w).padStart(2, '0')}.mp4`);
    const { browser, page } = await buka(`[w${w}]`);
    if (w === 0) fs.writeFileSync(path.join(PROJ, 'sfx3d.json'), JSON.stringify(await page.evaluate(() => window.SFX)));
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'mjpeg', '-framerate', String(FPS), '-i', '-',
      '-c:v', 'libx264', '-preset', 'medium', '-crf', crf, '-pix_fmt', 'yuv420p', '-r', String(FPS), seg], { stdio: ['pipe', 'inherit', 'inherit'] });
    const tulis = buf => new Promise(r => ff.stdin.write(buf) ? r() : ff.stdin.once('drain', r));
    for (let f = a; f < b; f++) {
      await tulis(await frameJPG(page, f / FPS, 0.95));
      done++;
      if (done % 30 === 0) { const el = (Date.now() - t0) / 1000; console.log(`  ${done}/${f1 - f0} frame  ${(el / done * nw).toFixed(2)} dtk/frame/worker  sisa ~${Math.round(el / done * (f1 - f0 - done))} dtk`); }
    }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); await browser.close();
    return seg;
  };
  const segs = (await Promise.all(Array.from({ length: nw }, (_, w) => kerja(w)))).filter(Boolean);
  const list = path.join(segDir, 'daftar.txt'); fs.writeFileSync(list, segs.map(s => `file '${s}'`).join('\n'));
  const tmp = outFile.replace(/\.mp4$/, '') + '_tanpa_audio.mp4';
  spawnSync('ffmpeg', ['-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', tmp], { stdio: 'inherit' });
  const aud = opt('audio') ? path.resolve(PROJ, opt('audio')) : path.join(PROJ, 'audio3d.wav');
  if (fs.existsSync(aud) && f0 === 0 && !has('bisu')) {
    spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', tmp, '-i', aud, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', outFile], { stdio: 'inherit' });
    fs.unlinkSync(tmp);
  } else fs.renameSync(tmp, outFile);
  console.log(`selesai: ${outFile}  (${Math.round((Date.now() - t0) / 1000)} dtk)`);
  server.close(); process.exit(0);
}

console.log('pakai: node render3d.mjs <folder_proyek> --still 1,5.4  |  --render video3d.mp4 [--workers 2]');
server.close();
