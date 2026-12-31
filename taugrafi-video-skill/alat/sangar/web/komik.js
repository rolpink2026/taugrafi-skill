// Huruf kartun 3D (Lilita One): isi bergradasi, sisi gelap menebal ke bawah, garis luar putih. Dipakai stiker & judul bila gaya.huruf = "komik", dan popup "poster".
import { E, clamp, spring, hash } from './util.js';
export const KOMIK = {      // isi (atas, tengah, bawah), sisi, sisi bawah
  krem: [['#ffffff', '#fff6dc', '#ffe3a3'], '#c4161f', '#7a0a12'], oranye: [['#ffec6b', '#ffbc33', '#ff8512'], '#7a0d10', '#470508'], biru: [['#ffffff', '#c4ecff', '#54bcf8'], '#0c3391', '#061d5c'],
  hijau: [['#f7ffb8', '#b2ec45', '#4db91f'], '#0f5520', '#073213'], merah: [['#ffe1d6', '#ff7a5f', '#e8232b'], '#650811', '#3a0309'], ungu: [['#fdeaff', '#dca4ff', '#9a4df0'], '#3f1080', '#24074f'],
  tosca: [['#f0fffb', '#8af5e0', '#19c9b2'], '#07514b', '#032f2c'], pink: [['#fff0f8', '#ffa6d3', '#f2489b'], '#7c0c47', '#4a0529'],
};
KOMIK.kuning = KOMIK.emas = KOMIK.oranye; KOMIK.putih = KOMIK.krem;
export const FONT = '"TG Komik"';
export async function muatKomik() { if (muatKomik.ok) return; const f = new FontFace('TG Komik', 'url(/fonts_pilihan/LilitaOne.ttf)'); await f.load(); document.fonts.add(f); muatKomik.ok = true; }
const tebal = fs => Math.max(4, fs * 0.11);
// satu huruf, satu lapis: 0 = garis luar putih, 1 = sisi gelap, 2 = isi. g sudah digeser ke tengah huruf
export function huruf(g, ch, fs, K, lapis) {
  const d = tebal(fs), w = g.measureText(ch).width; g.lineJoin = 'round';
  if (lapis === 0) { g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = fs * 0.12; g.shadowOffsetY = fs * 0.07; g.strokeStyle = '#ffffff'; g.lineWidth = fs * 0.36; g.strokeText(ch, -w / 2, d); g.shadowColor = 'transparent'; g.strokeText(ch, -w / 2, 0); }
  else if (lapis === 1) { g.lineWidth = fs * 0.22; g.strokeStyle = K[2]; for (let y = d; y > 0; y -= 2) g.strokeText(ch, -w / 2, y); g.strokeStyle = K[1]; g.strokeText(ch, -w / 2, 0); }
  else {
    const r = g.createLinearGradient(0, -fs * 0.38, 0, fs * 0.36); r.addColorStop(0, K[0][0]); r.addColorStop(0.45, K[0][1]); r.addColorStop(1, K[0][2]); g.fillStyle = r; g.fillText(ch, -w / 2, 0);
  }
}
const simpan = new Map();
export function sprite(teks, fs, nama) {      // satu baris jadi gambar siap tempel
  const k = `${teks}|${fs}|${nama}`; if (simpan.has(k)) return simpan.get(k);
  const K = KOMIK[nama] || KOMIK.oranye, m = document.createElement('canvas').getContext('2d'); m.font = `${fs}px ${FONT}`;
  const H = [...teks], sp = fs * 0.045, W = H.map(c => m.measureText(c).width + sp), lebar = W.reduce((a, b) => a + b, 0), pad = fs * 0.42;
  const c = document.createElement('canvas'); c.width = Math.ceil(lebar + pad * 2); c.height = Math.ceil(fs * 1.75); const g = c.getContext('2d'); g.font = m.font; g.textBaseline = 'middle';
  for (let l = 0; l < 3; l++) { let x = pad; H.forEach((ch, i) => { g.save(); g.translate(x + W[i] / 2, c.height / 2 + (hash(i * 3.7 + fs) - 0.5) * fs * 0.035); g.rotate((hash(i * 5.3 + 1) - 0.5) * 0.055); if (ch !== ' ') huruf(g, ch, fs, K, l); g.restore(); x += W[i]; }); }
  const s = { c, w: c.width, h: c.height, lebar, fs }; simpan.set(k, s); return s;
}
function sinarPop(g, r0, r1, u, warna = '#ffffff') {      // garis aksi pendek saat muncul
  if (u <= 0 || u >= 1) return; g.save(); g.strokeStyle = warna; g.lineCap = 'round'; g.globalAlpha = 1 - u; g.lineWidth = 11 * (1 - u) + 2;
  for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283 + 0.2, q = 0.82 + 0.3 * hash(i * 2.3), x = Math.cos(a), y = Math.sin(a) * 0.62, e = E.outCubic(u); g.beginPath(); g.moveTo(x * (r0 + (r1 - r0) * e) * q, y * (r0 + (r1 - r0) * e) * q); g.lineTo(x * (r0 + (r1 - r0) * (e + 0.16)) * q, y * (r0 + (r1 - r0) * (e + 0.16)) * q); g.stroke(); } g.restore();
}
function panah(g, x0, y0, x1, y1, u, K) {      // panah lengkung tebal menunjuk ke titik
  if (u <= 0) return; const mx = (x0 + x1) / 2 + (y1 - y0) * 0.22, my = (y0 + y1) / 2 - (x1 - x0) * 0.22, n = 22, P = []; for (let i = 0; i <= n * u; i++) { const t = i / n, a = 1 - t; P.push([a * a * x0 + 2 * a * t * mx + t * t * x1, a * a * y0 + 2 * a * t * my + t * t * y1]); }
  if (P.length < 3) return; const [ex, ey] = P[P.length - 1], [px, py] = P[P.length - 3], an = Math.atan2(ey - py, ex - px);
  g.save(); g.lineCap = g.lineJoin = 'round';
  for (const [lw, col, dy] of [[40, '#ffffff', 3], [28, K[1], 4], [15, K[0][1], 0]]) { g.lineWidth = lw; g.strokeStyle = col; g.beginPath(); P.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo'](x, y + dy)); g.stroke();
    g.beginPath(); for (const s of [-1, 1]) { g.moveTo(ex, ey + dy); g.lineTo(ex - Math.cos(an + s * 0.62) * 48, ey + dy - Math.sin(an + s * 0.62) * 48); } g.stroke(); }
  g.restore();
}
// stiker: teks boleh beberapa baris dipisah "|", warna juga ("biru|oranye")
// stiker "masuk": "jleb" (opsional): jatuh menghantam dari atas (atau "dari": "kanan"/"kiri"), penyet, debu dan gelombang; "jatuh" = lama jatuhnya (0,22 dtk), mendarat di p.t + jatuh
const lamaJatuh = p => p.jatuh ?? 0.22;
function stikerJleb(g, t, p) {
  const d = p.durasi ?? 1.6, lt = t - p.t, J = lamaJatuh(p); if (lt < 0 || lt > d + 0.22) return; const out = E.inCubic(clamp((lt - d) / 0.22)), v = lt - J;
  const S = sprite(p.teks, +(p.fs ?? 140), p.warna || 'merah'), x = p.x ?? 540, y = p.y ?? 960, rot = p.rot ?? -0.05, w = S.lebar, h = S.fs * 0.8, dx = p.dari === 'kanan' ? 900 : p.dari === 'kiri' ? -900 : 60, dy = p.dari === 'kanan' || p.dari === 'kiri' ? -90 : -1250;
  const tempel = (X, Y, r, sx, sy, a) => { g.save(); g.globalAlpha *= a; g.translate(X, Y); g.rotate(r); g.scale(sx, sy); g.drawImage(S.c, -S.w / 2, -S.h / 2); g.restore(); };
  if (v < 0) { for (let i = 5; i >= 0; i--) { const u = clamp(lt / J - i * 0.075), e = u ** 2.1; if (i && u <= 0) continue; const k = 1 + 0.75 * (1 - e); tempel(x + dx * (1 - e), y + dy * (1 - e), rot - 0.22 * (1 - e), k, k * 1.08, i ? 0.26 - i * 0.035 : 1); } return; }
  g.save(); g.translate(x, y);
  const kl = Math.exp(-v * 9); if (kl > 0.02) { const c = g.createRadialGradient(0, 0, 10, 0, 0, w * 1.15); c.addColorStop(0, `rgba(255,248,214,${0.95 * kl})`); c.addColorStop(1, 'rgba(255,236,170,0)'); g.fillStyle = c; g.fillRect(-w * 1.2, -w * 1.2, w * 2.4, w * 2.4); }
  for (const [mulai, lama, jauh, tb] of [[0, 0.42, 1.25, 17], [0.07, 0.5, 1.6, 9]]) { const u = (v - mulai) / lama; if (u > 0 && u < 1) { const e = E.outCubic(u); g.strokeStyle = `rgba(255,255,255,${0.9 * (1 - u)})`; g.lineWidth = tb * (1 - u) + 1; g.beginPath(); g.ellipse(0, h * 0.5, w * (0.35 + jauh * e), w * (0.35 + jauh * e) * 0.3, 0, 0, 7); g.stroke(); } }
  if (v < 0.75) for (let i = 0; i < 26; i++) { const s = i % 2 ? 1 : -1, q = hash(i * 3.1 + 2), e = E.outCubic(clamp(v / 0.75)), X = s * (w * 0.36 + (90 + 210 * q) * e), Y = h * 0.68 - (s > 0 ? 18 + 95 * hash(i * 5.7) : 14 * hash(i * 5.7)) * e, r = (s > 0 ? 13 + 30 * hash(i * 1.9) : 9 + 13 * hash(i * 1.9)) * (0.5 + e); g.fillStyle = `rgba(255,246,226,${(s > 0 ? 0.62 : 0.4) * (1 - v / 0.75)})`; g.beginPath(); g.arc(X, Y, r, 0, 7); g.fill(); }
  sinarPop(g, w * 0.5, w * 0.95, v / 0.4); g.restore();
  const q = Math.exp(-v * 9) * Math.cos(v * 31), nd = v > 0.42 ? 0.07 * Math.exp(-(v - 0.42) * 6) * Math.sin(Math.min(1, (v - 0.42) / 0.22) * 3.1416) : 0, k = (1 + nd) * (1 - out); if (k <= 0.01) return;
  tempel(x, y + 0.27 * q * h * 0.5, rot + 0.03 * Math.exp(-v * 7) * Math.sin(v * 38) + 0.012 * Math.sin(t * 4.5), k * (1 + 0.2 * q), k * (1 - 0.27 * q), 1);
}
export function stikerKomik(g, t, p, q) {
  if (p.masuk === 'jleb') return stikerJleb(g, t, p);
  const d = p.durasi ?? 1.6, lt = t - p.t; if (lt < 0 || lt > d + 0.22) return; const out = E.inCubic(clamp((lt - d) / 0.22)), s = Math.min(1.25, spring(lt, 3.0, 0.38)) * (1 - out); if (s <= 0.01) return;
  const B = p.teks.split('|'), C = (p.warna || 'oranye').split('|'), F = String(p.fs ?? 84).split('|').map(Number), L = B.map((b, i) => sprite(b, F[Math.min(i, F.length - 1)], C[Math.min(i, C.length - 1)]));
  const x0 = (q ? q.x : 0) + (p.x ?? (q ? 0 : 760)), y = (q ? q.y : 0) + (p.y ?? (q ? -170 : 640)), tinggi = L.reduce((a, l) => a + l.fs * 0.98, 0), maks = Math.max(...L.map(l => l.w)), k = Math.min(1, (p.lebar || 1000) / maks);
  const st = maks * k * 0.58 - 14, x = st > 526 ? 540 : clamp(x0, st + 14, 1066 - st);      // tidak pernah keluar layar
  if (p.panah && q) panah(g, x + (p.panah[0] ?? 0), y + (p.panah[1] ?? 0), q.x + (p.panah[2] ?? 0), q.y + (p.panah[3] ?? 0), clamp((lt - 0.18) / 0.32) * (1 - out), KOMIK[C[C.length - 1]] || KOMIK.oranye);
  const gs = p.geser, gv = gs ? lt - gs.t : -1;      // geser (opsional): {t, dx, dy, skala} tersingkir ke samping saat teks lain menghantam di sebelahnya
  if (gv > 0) { const e = Math.min(1.14, spring(gv, 3.2, 0.5)), z = 1 + ((gs.skala ?? 1) - 1) * e; g.save(); g.translate(x + (gs.dx || 0) * e, y + (gs.dy || 0) * e + 16 * Math.exp(-gv * 9) * Math.sin(gv * 42)); g.scale(z, z); g.translate(-x, -y); }
  g.save(); g.translate(x, y); sinarPop(g, maks * k * 0.42, maks * k * 0.80, lt / 0.45); g.rotate((p.rot ?? -0.06) + 0.018 * Math.sin(t * 4.5)); g.scale(s * k, s * k * (1 + 0.10 * Math.exp(-lt * 9) * Math.sin(lt * 30)));
  let yy = -tinggi / 2; for (const l of L) { g.drawImage(l.c, -l.w / 2, yy + l.fs * 0.49 - l.h / 2); yy += l.fs * 0.98; } g.restore();
  if (gv > 0) g.restore();
}
// poster pembuka: lencana + 2-3 baris raksasa + gambar bergaris putih; sesudah p.kecil detik mengecil ke atas dan peta mengambil alih
// papan yang barisnya masuk satu per satu dan memanjang ke bawah (opsional). q = {batas: [y0, y1, ..., yn] pecahan tinggi gambar: tepi atas baris 1 s/d tepi bawah baris n, t: [detik tiap baris sejak popup muncul]}
function papanBaris(g, I, w, h, q, lt) {
  const b = q.batas, n = b.length - 1, H = I.height, W0 = I.width; let y = -h / 2; const iris = (a, z, yy) => g.drawImage(I, 0, a * H, W0, (z - a) * H, -w / 2, yy, w, (z - a) * h + 0.6);
  iris(0, b[0], y); y += b[0] * h;
  for (let i = 0; i < n; i++) { const v = lt - q.t[i]; if (v <= 0) continue; const e = 1 - (1 - Math.min(1, v / 0.26)) ** 3, th = (b[i + 1] - b[i]) * h; g.save(); g.beginPath(); g.rect(-w / 2 - 2, y - 0.5, w + 4, th * e + 1); g.clip(); g.fillStyle = '#fffdf7'; g.fillRect(-w / 2 + 6, y, w - 12, th); g.translate((1 - e) * w * 0.3, 0); g.globalAlpha *= e; iris(b[i], b[i + 1], y); g.restore();
    const kl = Math.exp(-v * 5.5) * 0.6; if (kl > 0.02) { g.save(); g.globalAlpha *= kl; g.fillStyle = '#ffd83d'; g.fillRect(-w / 2 + 6, y, w - 12, th * e); g.restore(); } y += th * e; }
  iris(b[n], 1, y);
}
export function poster(g, t, p, IMG) {
  const W = 1080, H = 1920, d = p.durasi ?? 6, lt = t - p.t; if (lt < 0 || lt > d + 0.3) return;
  const tk = p.kecil ?? 1.6, u = E.inOutCubic(clamp((lt - tk) / 0.6)), out = E.inCubic(clamp((lt - d) / 0.3)), a = 1 - out, k = (1 + (p.skala_kecil ?? 0.5) * u - u) * (1 - 0.3 * out), cx = W / 2, cy = (p.y ?? 800) + ((p.y_kecil ?? 330) - (p.y ?? 800)) * u;
  if (p.sinar !== false && u < 1) {      // sinar memancar di belakang judul, hilang saat peta mengambil alih
    g.save(); g.globalAlpha = (p.sinar_alfa ?? 0.86) * (1 - u); g.translate(cx, cy); const v = g.createRadialGradient(0, 0, 60, 0, 0, 1350); const S3 = p.sinar_warna || ['#2fa79a', '#0e6a72', '#04303f', 'rgba(2,34,46,0.62)']; v.addColorStop(0, S3[0]); v.addColorStop(0.45, S3[1]); v.addColorStop(1, S3[2]); g.fillStyle = v; g.fillRect(-W, -H, 2 * W, 2 * H);
    if (p.sinar === 'kalem') { const m = g.createRadialGradient(0, 120, 80, 0, 120, 1500); S3.forEach((w, i) => m.addColorStop(i / (S3.length - 1), w)); g.fillStyle = m; g.fillRect(-W, -H, 2 * W, 2 * H); g.restore(); } else {      // latar gradasi diam, tanpa garis sinar dan titik
    g.fillStyle = S3[3]; const n = 18; for (let i = 0; i < n; i++) { const b = i / n * 6.283 + t * 0.10; g.beginPath(); g.moveTo(0, 0); g.lineTo(Math.cos(b) * 2300, Math.sin(b) * 2300); g.lineTo(Math.cos(b + 3.1416 / n) * 2300, Math.sin(b + 3.1416 / n) * 2300); g.fill(); }
    g.fillStyle = 'rgba(190,255,240,0.13)'; for (let r = 0; r < 34; r++) for (let c = 0; c < 20; c++) { const x = (c + (r % 2) / 2) * 58 - 560, y = r * 58 - 880, q = Math.hypot(x, y); if (q > 520) { g.beginPath(); g.arc(x, y, Math.min(15, (q - 520) * 0.018), 0, 7); g.fill(); } }
    g.restore(); }
  }
  const B = p.baris.map(b => ({ ...b, s: sprite(b.teks, b.fs, b.warna) })), tinggi = B.reduce((x, b) => x + b.fs * 0.96, 0) + (p.lencana ? 110 : 0);
  g.save(); g.globalAlpha = a; g.translate(cx, cy); g.scale(k, k);
  for (const im of p.gambar_isi || []) { const I = IMG[im.gambar]; if (!I) continue; const s = Math.min(1.12, spring(Math.max(0, lt - (im.tunda ?? 0.1)), 2.4, 0.42)) * (1 - u * (im.hilang ?? 1)), w = im.lebar, h = w * I.height / I.width; if (s <= 0.01) continue; let gx = 0, gr = 0; for (const q of im.ketuk || []) { const v = lt - q; if (v > 0 && v < 0.6) { const e = Math.exp(-v * 8); gx -= 34 * e * Math.cos(v * 36); gr -= 0.055 * e * Math.sin(v * 36 + 0.6); } }      // ketuk: tersentak tiap diketuk
    g.save(); g.translate(im.x + gx, im.y + 10 * Math.sin(t * 2.2 + im.x)); g.rotate((im.rot ?? 0) + 0.03 * Math.sin(t * 1.7 + im.x) + gr); g.scale(s, s); if (im.baris_muncul) papanBaris(g, I, w, h, im.baris_muncul, lt); else g.drawImage(I, -w / 2, -h / 2, w, h); g.restore(); }
  if (p.uap) for (let i = 0; i < 6; i++) {      // uap: garis putih meliuk naik lalu memudar
    const f = (t * 0.42 + i * 0.167) % 1, x = p.uap[0] + (i - 2.5) * (p.uap[2] || 95) + 14 * Math.sin(i * 2.1), y0 = p.uap[1] - f * 230, al = Math.sin(f * 3.1416) * 0.62 * clamp((lt - 0.4) / 0.4); if (al < 0.02) continue;
    g.save(); g.globalAlpha = al * a; g.strokeStyle = '#ffffff'; g.lineCap = 'round'; g.lineWidth = 17 - 6 * f; g.beginPath(); for (let q = 0; q <= 12; q++) { const v = q / 12; g[q ? 'lineTo' : 'moveTo'](x + 24 * Math.sin(v * 6.0 + t * 2.4 + i), y0 - v * 150); } g.stroke(); g.restore();
  }
  let y = -tinggi / 2 + (p.teks_y || 0);
  if (p.lencana) { const s = Math.min(1.15, spring(Math.max(0, lt - (p.lencana_tunda ?? 0.05)), 2.8, 0.4)); g.save(); g.translate(p.lencana_x ?? 0, y + 40); g.rotate(-0.045); g.scale(s, s); g.font = `58px ${FONT}`; const w = g.measureText(p.lencana).width + 90; g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 16; g.shadowOffsetY = 8; g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(-w / 2 - 7, -54, w + 14, 108, 54); g.fill(); g.shadowColor = 'transparent'; g.fillStyle = '#fff27a'; g.beginPath(); g.roundRect(-w / 2, -47, w, 94, 47); g.fill(); g.fillStyle = '#6d0b10'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.lencana, 0, 4); g.restore(); y += 110; }
  B.forEach((b, i) => { const l0 = Math.max(0, lt - (b.tunda ?? 0.12 + i * 0.13)), s = Math.min(1.2, spring(l0, 2.6, 0.4)); if (s > 0.01) { g.save(); g.translate(b.x ?? 0, y + b.fs * 0.48); g.rotate((b.rot ?? -0.035) + 0.008 * Math.sin(t * 2.6 + i)); const m = Math.min(1, 1040 / b.s.w); g.scale(s * m, s * m); g.drawImage(b.s.c, -b.s.w / 2, -b.s.h / 2); g.restore(); } y += b.fs * 0.96; });
  g.restore();
}
