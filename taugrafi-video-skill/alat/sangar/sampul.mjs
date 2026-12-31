#!/usr/bin/env node
// Sampul (thumbnail) 1080x1920 gaya huruf kartun 3D: node sampul.mjs sampul.json keluar.png
// JSON: { sinar_warna:[tengah,luar,tepi,garis], lencana, lencana_y, baris:[{teks,warna,fs,y,rot,x}], gambar:[{gambar,x,y,lebar,rot}],
//         bulat:[{gambar,x,y,r,warna,bintang,nama,fokus:[x,y]}], stiker:[{teks,warna,fs,x,y,rot}], kaki }   -- semua letak dalam piksel, (0,0) = kiri atas
// Bagian penting taruh di y 250–1670: kisi profil TikTok memotong sampul jadi 3:4 di tengah.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { createRequire } from 'node:module';
const S = path.dirname(fileURLToPath(import.meta.url)), [, , masuk, keluar] = process.argv; if (!keluar) { console.log('node sampul.mjs sampul.json keluar.png'); process.exit(1); }
const { chromium } = createRequire(import.meta.url)('playwright'), P = path.dirname(path.resolve(masuk)), spek = JSON.parse(fs.readFileSync(masuk));
const M = { '.js': 'text/javascript', '.ttf': 'font/ttf', '.png': 'image/png', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url); if (u === '/') { r.writeHead(200, { 'Content-Type': 'text/html' }); return r.end('<canvas id=c width=1080 height=1920></canvas>'); }
  const f = u.startsWith('/proj/') ? path.join(P, u.slice(6)) : path.join(S, u); if (!fs.existsSync(f)) { console.log('tidak ada', f); r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': M[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}).listen(0, async () => {
  const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => console.log(m.text())); await p.goto(`http://127.0.0.1:${srv.address().port}/`);
  const d = await p.evaluate(async s => {
    const K = await import('/web/komik.js'); await K.muatKomik(); const c = document.getElementById('c'), g = c.getContext('2d'), I = {}; g.imageSmoothingQuality = 'high';
    for (const q of [...(s.gambar || []), ...(s.bulat || [])]) I[q.gambar] ||= await createImageBitmap(await (await fetch('/proj/' + q.gambar)).blob());
    K.poster(g, 5, { kecil: 99, durasi: 99, sinar_alfa: 1, sinar_warna: s.sinar_warna, sinar: s.sinar, y: s.pusat_sinar ?? 1080, baris: [], t: 0 }, I);
    const gambar = q => { const i = I[q.gambar], w = q.lebar, h = w * i.height / i.width; g.save(); g.translate(q.x, q.y); g.rotate(q.rot || 0); g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 40; g.shadowOffsetY = 18; g.drawImage(i, -w / 2, -h / 2, w, h); g.restore(); };
    const huruf = (q, x, y) => { const z = K.sprite(q.teks, q.fs, q.warna), k = Math.min(1, (q.lebar || 1000) / (z.lebar + q.fs * 0.36)); g.save();      // selalu muat di layar
      g.translate(x, y); g.rotate(q.rot ?? -0.035); g.drawImage(z.c || z.kanvas || z, -(z.w ?? z.width) / 2 * k, -(z.h ?? z.height) / 2 * k, (z.w ?? z.width) * k, (z.h ?? z.height) * k); g.restore(); };
    for (const q of (s.gambar || []).filter(q => q.belakang)) gambar(q);
    for (const q of s.bulat || []) {
      const i = I[q.gambar], r = q.r, f = q.fokus || [.5, .5], m = Math.min(i.width, i.height) / (q.zoom || 1), sx = Math.max(0, Math.min(i.width - m, i.width * f[0] - m / 2)), sy = Math.max(0, Math.min(i.height - m, i.height * f[1] - m / 2));
      g.save(); g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 34; g.shadowOffsetY = 14; g.fillStyle = '#fff'; g.beginPath(); g.arc(q.x, q.y, r + 13, 0, 7); g.fill(); g.restore();
      g.save(); g.beginPath(); g.arc(q.x, q.y, r, 0, 7); g.clip(); g.drawImage(i, sx, sy, m, m, q.x - r, q.y - r, 2 * r, 2 * r); g.restore(); g.lineWidth = 9; g.strokeStyle = q.warna || '#ffb400'; g.beginPath(); g.arc(q.x, q.y, r + 5, 0, 7); g.stroke();
      if (q.bintang) { g.save(); g.translate(q.x, q.y + r - 4); g.font = '54px "TG Komik"'; const t = '★ ' + q.bintang, w = g.measureText(t).width + 48; g.shadowColor = 'rgba(0,0,0,0.4)'; g.shadowBlur = 14; g.shadowOffsetY = 6; g.fillStyle = '#fffbe9'; g.beginPath(); g.roundRect(-w / 2, -36, w, 74, 37); g.fill(); g.shadowColor = 'transparent'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#c43a12'; g.fillText(t, 0, 4); g.restore(); }
    }
    for (const q of (s.gambar || []).filter(q => !q.belakang)) gambar(q);
    for (const q of s.baris || []) huruf(q, q.x ?? 540, q.y);
    if (s.lencana) { g.save(); g.translate(540, s.lencana_y ?? 200); g.rotate(-0.04); g.font = '62px "TG Komik"'; const w = g.measureText(s.lencana).width + 92; g.shadowColor = 'rgba(0,0,0,0.4)'; g.shadowBlur = 22; g.shadowOffsetY = 9; g.fillStyle = '#fff3a8'; g.beginPath(); g.roundRect(-w / 2, -50, w, 100, 50); g.fill(); g.shadowColor = 'transparent'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#6d1410'; g.fillText(s.lencana, 0, 4); g.restore(); }
    for (const q of s.stiker || []) huruf(q, q.x, q.y);
    return c.toDataURL('image/png');
  }, spek);
  fs.writeFileSync(keluar, Buffer.from(d.split(',')[1], 'base64')); console.log(keluar); await b.close(); srv.close();
});
