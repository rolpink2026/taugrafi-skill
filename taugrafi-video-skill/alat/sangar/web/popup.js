// Popup & efek foto (opsional): adegan.popup = [{jenis, pemicu, durasi, ...}]. Semua murni fungsi waktu.
//  belah     foto selayar penuh diiris miring lalu terbelah dua, peta terlihat di baliknya
//  layar     foto selayar penuh membesar dari pin (iris bundar), Ken Burns, lalu mengecil masuk pin lagi
//  gelembung foto bundar menempel di atas pin (peta ikhtisar)
//  duel      dua kartu foto bertabrakan, ledakan "VS", kartu yang disebut membesar
//  lotre     mesin slot: durian berwajah senang/sedih, berhenti satu per satu
//  kipas     kartu varietas seperti kipas; yang disebut maju ke depan
//  cek       daftar tips yang tercentang satu per satu
//  kilat     papan daftar cepat: baris tempat menancap satu per satu (nama, bintang, jam), dikelompokkan warna
//  bukti     kartu sumber data sebelum ajakan follow: angka naik, sumber, centang; lalu naik memberi tempat kartu follow
//  stiker    ledakan komik berisi teks pendek
//  hujan     durian berjatuhan dan memantul
//  susun     kartu foto/video bertumpuk: foto selayar mengecil jadi kartu, kartu berikutnya menghantam masuk (video = lembar bingkai dari lembar.py --video)
//  poster    judul pembuka raksasa huruf kartun 3D (komik.js), lalu mengecil dan peta mengambil alih
import { FotoHidup } from './fotohidup.js';
import { muatKomik, stikerKomik, poster } from './komik.js';
import { papan } from './papan.js';
import { argo } from './argo.js';
import { liputan } from './liputan.js';
import { E, clamp, prog, spring, warna, hash, lerp } from './util.js';

const W = 1080, H = 1920;
// ikon Google Maps (Wikimedia Commons: Google Maps icon (2020).svg), kotak 92,3 x 132,3; merek milik Google, hanya untuk menyebut sumber data
const GMAPS = [['#1a73e8', 'M60.2 2.2C55.8.8 51 0 46.1 0 32 0 19.3 6.4 10.8 16.5l21.8 18.3L60.2 2.2z'], ['#ea4335', 'M10.8 16.5C4.1 24.5 0 34.9 0 46.1c0 8.7 1.7 15.7 4.6 22l28-33.3-21.8-18.3z'], ['#4285f4', 'M46.2 28.5c9.8 0 17.7 7.9 17.7 17.7 0 4.3-1.6 8.3-4.2 11.4 0 0 13.9-16.6 27.5-32.7-5.6-10.8-15.3-19-27-22.7L32.6 34.8c3.3-3.8 8.1-6.3 13.6-6.3'], ['#fbbc04', 'M46.2 63.8c-9.8 0-17.7-7.9-17.7-17.7 0-4.3 1.5-8.3 4.1-11.3l-28 33.3c4.8 10.6 12.8 19.2 21 29.9l34.1-40.5c-3.3 3.9-8.1 6.3-13.5 6.3'], ['#34a853', 'M59.1 109.2c15.4-24.1 33.3-35 33.3-63 0-7.7-1.9-14.9-5.2-21.3L25.6 98c2.6 3.4 5.3 7.3 7.9 11.3 9.4 14.5 6.8 23.1 12.8 23.1s3.4-8.7 12.8-23.2']];
function rr(g, x, y, w, h, r) {
  r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}
const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; };
// gambar menutupi kotak (cover) dengan titik fokus 0..1 dan zoom
function penuh(g, img, x, y, w, h, zoom = 1, fk = [0.5, 0.5]) {
  const ar = img.width / img.height, car = w / h; let sw = img.width, sh = img.height;
  if (ar > car) sw = img.height * car; else sh = img.width / car;
  sw /= zoom; sh /= zoom;
  const sx = clamp(img.width * fk[0] - sw / 2, 0, img.width - sw), sy = clamp(img.height * fk[1] - sh / 2, 0, img.height - sh);
  g.drawImage(img, sx, sy, sw, sh, x, y, w, h);
}
function ledak(g, r, n, dalam, col, garis = '#ffffff', lw = 8, seed = 1) {   // bintang ledakan komik
  g.beginPath();
  for (let i = 0; i < n * 2; i++) { const rad = i % 2 ? r * dalam : r * (0.88 + 0.2 * hash(i * 3.1 + seed)), a = i / (n * 2) * Math.PI * 2 - Math.PI / 2; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * rad, Math.sin(a) * rad); }
  g.closePath(); g.fillStyle = col; g.fill(); g.lineJoin = 'round'; g.lineWidth = lw; g.strokeStyle = garis; g.stroke();
}
function pas(g, teks, maks, fs, font = '"TG Tebal"', min = 20) {   // perkecil huruf sampai muat
  g.font = `${fs}px ${font}`; while (g.measureText(teks).width > maks && fs > min) { fs -= 2; g.font = `${fs}px ${font}`; } return fs;
}

let _durian = {};
export function durian(wajah = '') {   // sprite durian (gambar vektor), wajah: '', 'senang', 'sedih'
  if (_durian[wajah]) return _durian[wajah];
  const S = 260, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); g.translate(S / 2, S / 2 + 10);
  g.strokeStyle = '#6b4a24'; g.lineWidth = 16; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, -86); g.quadraticCurveTo(6, -108, 20, -120); g.stroke();
  const gr = g.createRadialGradient(-28, -34, 8, 0, 0, 112); gr.addColorStop(0, '#d8d765'); gr.addColorStop(0.5, '#93a12f'); gr.addColorStop(1, '#4d5a16');
  g.beginPath(); for (let i = 0; i < 68; i++) { const a = i / 68 * Math.PI * 2, rx = 88, ry = 100, k = i % 2 ? 0.93 : 1.13; g[i ? 'lineTo' : 'moveTo'](Math.cos(a) * rx * k, Math.sin(a) * ry * k); }
  g.closePath(); g.fillStyle = gr; g.fill(); g.lineWidth = 4; g.strokeStyle = '#3a4410'; g.lineJoin = 'round'; g.stroke();
  for (let r = -4; r <= 4; r++) for (let k = -4; k <= 4; k++) {      // duri
    const x = k * 21 + (r % 2 ? 10 : 0), y = r * 21; if ((x / 82) ** 2 + (y / 94) ** 2 > 1) continue;
    g.beginPath(); g.moveTo(x - 9, y + 7); g.lineTo(x, y - 12); g.lineTo(x + 9, y + 7); g.closePath();
    g.fillStyle = 'rgba(238,236,150,0.42)'; g.fill(); g.beginPath(); g.moveTo(x, y - 12); g.lineTo(x + 9, y + 7); g.lineTo(x, y + 7); g.closePath(); g.fillStyle = 'rgba(40,50,10,0.35)'; g.fill();
  }
  if (wajah) {
    g.fillStyle = '#fff'; for (const s of [-1, 1]) { g.beginPath(); g.ellipse(s * 28, -12, 19, 23, 0, 0, 7); g.fill(); }
    g.fillStyle = '#1b1b1b'; for (const s of [-1, 1]) { g.beginPath(); g.arc(s * 28 + 2, wajah === 'sedih' ? -4 : -14, 10, 0, 7); g.fill(); }
    g.lineWidth = 8; g.strokeStyle = '#1b1b1b'; g.lineCap = 'round'; g.beginPath();
    if (wajah === 'senang') { g.arc(0, 18, 30, 0.15 * Math.PI, 0.85 * Math.PI); g.stroke(); } else { g.arc(0, 62, 28, 1.2 * Math.PI, 1.8 * Math.PI); g.stroke();
      g.fillStyle = '#5cc8ff'; g.beginPath(); g.ellipse(-46, 20, 7, 12, 0.2, 0, 7); g.fill(); }
  }
  return (_durian[wajah] = c);
}

export class Popup {
  constructor(D, base) { this.D = D; this.base = base; this.img = {}; this.dalam = {}; this.L = []; }
  async load() {
    this.komik = this.D.gaya?.huruf === 'komik' || this.D.adegan.some(a => (a.popup || []).some(p => p.jenis === 'poster' || p.poster)); if (this.komik) await muatKomik();
    const muat = async f => { if (!f || this.img[f]) return; try { this.img[f] = await createImageBitmap(await (await fetch(this.base + f)).blob()); } catch (e) { console.log('[sangar] foto popup gagal ' + f); }
      if (this.D.gaya?.foto_hidup) { const r = await fetch(this.base + f.replace(/\.\w+$/, '.dalam.png')); if (r.ok) { this.dalam[f] = await createImageBitmap(await r.blob()); this.hidup ||= new FotoHidup(); } } };
    for (const a of this.D.adegan) for (const p of a.popup || []) {
      this.L.push({ ...p, a }); await muat(p.gambar); await muat(p.kiri?.gambar); await muat(p.kanan?.gambar); for (const q of p.isi || []) { await muat(q.gambar); if (q.video && !this.D.gaya?.video_hemat) await muat(q.video.lembar); } for (const q of [...(p.gambar_isi || []), ...(p.poster?.gambar_isi || [])]) await muat(q.gambar);
    }
    this.awal = this.L.some(p => (p.jenis === 'belah' || p.jenis === 'poster') && p.t < 0.6);   // video dibuka foto: jangan mulai dari hitam
  }
  bernama(nama, t) { return this.L.some(p => p.jenis === 'gelembung' && p.nama && p.penanda === nama && t >= p.t && t < p.t + (p.durasi ?? (p.a.t1 - p.t))); }   // nama sudah tertulis di bawah fotonya
  pin(F, nama) { const P = nama && F.pins.find(q => q.nama === nama); if (!P || !P.head) return null; const q = F.proj(P.head); return q.on ? q : null; }
  papan(g, t, F) { for (const p of this.L) if (p.jenis === 'papan') papan(g, t, F, p); }      // papan nama jalan di peta (opsional), digambar sebelum label pin supaya tiangnya di belakang label
  bawah(g, t, F) {
    let gl = 0; for (const p of this.L) { const k = { duel: 0.5, lotre: 0.45, kipas: 0.45, cek: 0.35, kilat: 0.25, bukti: 0.35 }[p.jenis]; if (!k) continue; const lt = t - p.t, d = p.durasi ?? 5; gl = Math.max(gl, (p.gelap ?? k) * clamp(lt / 0.3) * (1 - clamp((lt - d) / 0.42))); }
    if (gl > 0) { g.save(); g.globalAlpha = gl; g.fillStyle = '#05070d'; g.fillRect(0, 0, W, H); g.restore(); }   // peta digelapkan, judul & pil tetap terang
    for (const p of this.L) { if (p.jenis === 'gelembung') this.gelembung(g, t, F, p); } for (const p of this.L) { if (p.jenis === 'layar') this.layar(g, t, F, p); } for (const p of this.L) if (p.jenis === 'susun') this.susun(g, t, F, p); for (const p of this.L) if (p.jenis === 'belah') { this.belah(g, t, p, F); if (p.cincin) this.cincin(g, t, p, F); }
    for (const p of this.L) if (p.jenis === 'hujan' && p.belakang) this.hujan(g, t, p);   // belakang: durian jatuh di balik judul, pil, dan kartu
  }
  async siapVideo(t) {      // opsional (gaya.video_hemat): lembar video dimuat hanya saat kartunya tampil, lalu dilepas. Untuk video dengan banyak potongan, supaya hemat memori
    if (!this.D.gaya?.video_hemat) return; const perlu = new Set(); for (const p of this.L) if (p.jenis === 'susun' || p.jenis === 'liputan') p.isi.forEach((q, i) => { const habis = p.jenis === 'liputan' && p.isi[i + 1] ? p.isi[i + 1].t : p.t + (p.durasi ?? 4); if (q.video && t >= q.t - 0.05 && t <= habis + 0.05) perlu.add(q.video.lembar); });
    for (const f of this.lembarV || []) if (!perlu.has(f)) { this.img[f]?.close?.(); delete this.img[f]; } this.lembarV = perlu; for (const f of perlu) if (!this.img[f]) this.img[f] = await createImageBitmap(await (await fetch(this.base + f)).blob());
  }
  sumber(g, t, p) {      // kredit foto untuk popup kilat & cek (opsional: p.kredit), tempatnya sama dengan kredit foto selayar
    const d = p.durasi ?? 5, lt = t - p.t, al = clamp((lt - 0.5) / 0.3) * clamp((d - lt) / 0.25); if (al <= 0) return; g.save(); g.globalAlpha = al * 0.9; g.font = '20px "TG Semi"'; const w = g.measureText(p.kredit).width + 30, x = p.kredit_y ? (W - w) / 2 : W - w - 36, y = p.kredit_y ?? 300; rr(g, x, y, w, 36, 18); g.fillStyle = 'rgba(8,12,20,0.62)'; g.fill(); g.fillStyle = '#f2f5f8'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.kredit, x + w / 2, y + 19); g.restore();
  }
  atas(g, t, F) { for (const p of this.L) if (p.jenis === 'liputan') liputan(g, t, p, this.img); for (const p of this.L) if (p.jenis === 'argo') argo(g, t, p); for (const p of this.L) if (p.jenis === 'poster') poster(g, t, p, this.img); for (const p of this.L) if (p.kredit && (p.jenis === 'kilat' || p.jenis === 'cek')) this.sumber(g, t, p); for (const p of this.L) { const f = { duel: this.duel, lotre: this.lotre, kipas: this.kipas, cek: this.cek, kilat: this.kilat, bukti: this.bukti, ulasan: this.ulasan, hujan: p.belakang ? null : this.hujan }[p.jenis]; if (f) f.call(this, g, t, p, F); } for (const p of this.L) if (p.jenis === 'stiker') this.stiker(g, t, p, F); }

  // ------------------------------------------------------------ foto terbelah
  kanvasPoster(p, t) {      // belah + poster: gambar yang terbelah = poster hidup (komik.js), bukan foto
    const c = this.kp ||= Object.assign(document.createElement('canvas'), { width: W, height: H }), q = c.getContext('2d'); q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, W, H); poster(q, t, { kecil: 99, durasi: 99, sinar_alfa: 1, ...p.poster, t: p.t }, this.img); return c;
  }
  titikBuka(p, F) { return (p.dari && this.pin(F, p.dari)) || { x: W / 2, y: H / 2 }; }
  belah(g, t, p, F) {
    const ti = p.iris ?? 0.8, lt = t - p.t, img = p.poster && lt >= 0 && lt <= ti + 1.0 ? this.kanvasPoster(p, t) : this.img[p.gambar]; if (!img || lt < 0 || lt > ti + 1.0) return; const lb = p.buka ?? 0.45, buka = p.masuk === 'lingkaran' && lt < lb; if (buka) { const k = E.inOutCubic(lt / lb), q = p.dari ? this.titikBuka(p, F) : null; g.save(); g.beginPath(); if (q) g.arc(q.x, q.y, 2250 * k, 0, 7); else g.arc(W / 2, H / 2, 1120 * k, 0, 7); g.clip(); }
    const a = (p.sudut ?? -28) * Math.PI / 180, out = E.inCubic(clamp((lt - ti - 0.1) / 0.75)), cx = W / 2, cy = H * (p.tengah ?? 0.46);
    const nx = -Math.sin(a), ny = Math.cos(a), zoom = (p.poster ? 1.0 + 0.015 * lt : (p.zoom ?? 1.08) + 0.10 * lt) + 0.05 * Math.exp(-Math.max(0, lt - ti) * 9) * (lt > ti ? 1 : 0);
    const getar = lt > ti - 0.04 && lt < ti + 0.28 ? 14 * (1 - (lt - ti) / 0.28) * Math.sin(lt * 95) : 0;
    for (const s of [-1, 1]) {
      const off = s * (7 * clamp((lt - ti) / 0.08) + out * 1500);
      g.save(); g.translate(cx + nx * off + getar, cy + ny * off); g.rotate(a + s * out * 0.22); g.beginPath(); g.rect(-3000, s > 0 ? 0 : -3000, 6000, 3000); g.clip();
      g.rotate(-a); g.translate(-cx, -cy); penuh(g, img, 0, 0, W, H, zoom, p.fokus);
      const v = g.createLinearGradient(0, H * 0.62, 0, H); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.62)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
      const v2 = g.createLinearGradient(0, 0, 0, H * 0.32); v2.addColorStop(0, p.poster ? 'rgba(0,0,0,0)' : 'rgba(0,0,0,0.45)'); v2.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = v2; g.fillRect(0, 0, W, H);
      g.restore();
      if (lt > ti) {   // tepi irisan: daging kuning
        g.save(); g.translate(cx + nx * off + getar, cy + ny * off); g.rotate(a + s * out * 0.22); const e = g.createLinearGradient(0, 0, 0, s * 34); const ti1 = p.serpihan ? warna(p.serpihan[0]) : null; e.addColorStop(0, ti1 ? '#ffffff' : '#fff6c8'); e.addColorStop(0.35, ti1 || '#ffd23f'); e.addColorStop(1, ti1 ? rgba(ti1, 0) : 'rgba(240,160,20,0)');
        g.fillStyle = e; g.fillRect(-2000, s > 0 ? 0 : -34, 4000, 34); g.restore();
      }
    }
    const kl = (lt - ti + 0.10) / 0.16;   // kilat pisau
    if (kl > 0 && kl < 2.6) {
      const k0 = clamp(kl - 0.55), k1 = clamp(kl), al = clamp(2.6 - kl); g.save(); g.translate(cx, cy); g.rotate(a); g.globalAlpha = al; g.globalCompositeOperation = 'lighter';
      const x0 = -1300 + 2600 * k0, x1 = -1300 + 2600 * k1; g.shadowColor = '#fff3b0'; g.shadowBlur = 50; g.fillStyle = '#ffffff';
      g.beginPath(); g.moveTo(x0, 0); g.quadraticCurveTo((x0 + x1) / 2, -17, x1, 0); g.quadraticCurveTo((x0 + x1) / 2, 17, x0, 0); g.fill(); g.restore();
    }
    const u = lt - ti; if (u > 0) for (let i = 0; i < 46; i++) {   // serpihan
      const px = -560 + 1120 * hash(i * 2.7), sp = 500 + 900 * hash(i * 5.1), dir = i % 2 ? 1 : -1, x = cx + Math.cos(a) * px + nx * dir * sp * u + (hash(i) - 0.5) * 300 * u, y = cy + Math.sin(a) * px + ny * dir * sp * u + 1100 * u * u;
      g.save(); g.globalAlpha = clamp(1.25 - u * 1.5); g.translate(x, y); g.rotate(u * 9 * (hash(i * 7) - 0.5) + i); g.fillStyle = p.serpihan ? warna(p.serpihan[i % p.serpihan.length]) : i % 3 ? (i % 2 ? '#ffd23f' : '#fff1a8') : '#8a9a2c'; const z = 9 + 15 * hash(i * 9.3);
      g.beginPath(); g.moveTo(-z * 0.5, z * 0.5); g.lineTo(0, -z); g.lineTo(z * 0.5, z * 0.5); g.closePath(); g.fill(); g.restore();
    }
    if (buka) g.restore();
  }

  // cincin petir di tepi lingkaran pembuka (opsional: belah + "cincin": true, "dari": penanda, "buka": detik)
  cincin(g, t, p, F) {
    const lt = t - p.t, lb = p.buka ?? 0.45, pra = 0.5; if (lt < -pra || lt > lb + 0.25) return; const q = this.titikBuka(p, F), n = Math.floor(t * 24);
    g.save(); g.globalCompositeOperation = 'lighter'; g.lineJoin = 'round';
    const petir = (r, tebal, kasar, al, col, bibit) => { g.globalAlpha = al; g.strokeStyle = col; g.lineWidth = tebal; g.beginPath(); for (let i = 0; i <= 90; i++) { const j = i % 90, a = j / 90 * Math.PI * 2, x = r + (hash(j * 5.7 + n * 13.1 + bibit) - 0.5) * kasar; g[i ? 'lineTo' : 'moveTo'](q.x + Math.cos(a) * x, q.y + Math.sin(a) * x); } g.stroke(); };
    if (lt < 0) {      // mengumpulkan tenaga di pin: cincin menyusut, kilat menyambar dari atas
      const u = 1 + lt / pra, r = 330 * (1 - E.inCubic(u)) + 26; g.shadowColor = '#7fb0ff'; g.shadowBlur = 40; petir(r, 10 * u + 2, 30, 0.9 * u, '#cfe0ff', 1);
      const gr = g.createRadialGradient(q.x, q.y, 0, q.x, q.y, 260); gr.addColorStop(0, `rgba(220,232,255,${0.75 * u * u})`); gr.addColorStop(1, 'rgba(120,160,255,0)'); g.globalAlpha = 1; g.fillStyle = gr; g.fillRect(q.x - 260, q.y - 260, 520, 520);
      if (u > 0.45) { g.globalAlpha = 0.95; g.strokeStyle = '#ffffff'; g.lineWidth = 9; g.beginPath(); for (let i = 0; i <= 12; i++) g[i ? 'lineTo' : 'moveTo'](q.x + (i < 12 ? (hash(i * 3.3 + n) - 0.5) * 150 * (1 - i / 14) : 0), (q.y + 20) * i / 12 - 20); g.stroke(); g.lineWidth = 26; g.globalAlpha = 0.28; g.strokeStyle = '#8fb6ff'; g.stroke(); }
    } else {
      const r = 2250 * E.inOutCubic(clamp(lt / lb)), al = 1 - clamp((lt - lb) / 0.25); g.shadowColor = '#6fa4ff'; g.shadowBlur = 60; petir(r, 46, 60, 0.45 * al, '#5f8dff', 2); petir(r, 16, 44, 0.95 * al, '#ffffff', 3); petir(r + 46, 6, 70, 0.7 * al, '#ffe27a', 4);
      g.shadowBlur = 0; for (let i = 0; i < 40; i++) { const a = hash(i * 2.3) * Math.PI * 2, rr2 = r + 30 + 190 * hash(i * 6.1) * clamp(lt / lb), z = 5 + 9 * hash(i * 4.7); g.globalAlpha = al * 0.9; g.fillStyle = i % 3 ? '#ffffff' : '#ffe27a'; g.beginPath(); g.arc(q.x + Math.cos(a) * rr2, q.y + Math.sin(a) * rr2, z, 0, 7); g.fill(); }
      g.globalAlpha = 0.55 * Math.exp(-lt * 9); g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H);
    }
    g.restore();
  }

  // ------------------------------------------------------------ kartu foto/video bertumpuk
  sumberGambar(q, lt, d) {      // -> [gambar, sx, sy, sw, sh]: bingkai video, foto hidup, atau foto biasa
    if (q.video) { const v = q.video, im = this.img[v.lembar]; if (!im) return null; const w = im.width / v.kolom, h = im.height / v.baris; let i = Math.floor(Math.max(0, lt) * v.fps); const m = 2 * v.n - 2; if (v.tahan) i = Math.min(i, v.n - 1); else { i %= m; if (i >= v.n) i = m - i; } return [im, (i % v.kolom) * w, Math.floor(i / v.kolom) * h, w, h]; }
    const im = this.img[q.gambar]; if (!im) return null;
    if (q.gerak3d) {      // opsional: foto kartu bergerak pelan (zoom + geser), dan menonjol 3D kalau ada peta kedalamannya. {"zoom": [1.05, 1.25], "geser": [dx, dy] bagian foto, "kuat": 1.2}
      const m = q.gerak3d, k = clamp(lt / d), z = lerp((m.zoom || [1.05, 1.22])[0], (m.zoom || [1.05, 1.22])[1], k), fk = q.fokus || [0.5, 0.5], ge = m.geser || [0, 0], f = [fk[0] + ge[0] * (k - 0.5), fk[1] + ge[1] * (k - 0.5)], iw = (q.w ?? 520) - 32, ih = (q.h ?? 680) - 16 - (q.judul ? 84 : 16), uw = Math.round(iw * 1.2), uh = Math.round(ih * 1.2);
      if (this.dalam[q.gambar]) return [this.hidup.gambar(im, this.dalam[q.gambar], k, z, f, [Math.sign(ge[0]) || 1, ge[1] ? Math.sign(ge[1]) : 0.35], m.kuat ?? 1.2, 0, [uw, uh]), 0, 0, uw, uh];
      let cw = im.width, ch = im.height; const r = iw / ih; if (cw / ch > r) cw = ch * r; else ch = cw / r; cw /= z; ch /= z; return [im, clamp(im.width * f[0] - cw / 2, 0, im.width - cw), clamp(im.height * f[1] - ch / 2, 0, im.height - ch), cw, ch];
    }
    if (this.dalam[q.gambar]) return [this.hidup.gambar(im, this.dalam[q.gambar], clamp(lt / d), 1.04 + 0.1 * clamp(lt / d), q.fokus || [0.5, 0.5], q.gerak, q.kuat ?? 1, 0), 0, 0, W, H]; return [im, 0, 0, im.width, im.height];
  }
  susun(g, t, F, p) {
    const d = p.durasi ?? 4, akhir = p.t + d; if (t < p.t || t > akhir) return; const lout = 0.38, ko = E.inCubic(clamp((t - akhir + lout) / lout));
    p.isi.forEach((q, i) => {
      const lt = t - q.t; if (lt < 0) return; const S = this.sumberGambar(q, lt, akhir - q.t); if (!S) return; const penuhkah = q.masuk === 'penuh', kk = penuhkah ? E.inOutCubic(clamp((lt - (q.kecil ?? 1.6)) / 0.5)) : 1;
      const b = q.judul ? 84 : 16, w = lerp(W, q.w ?? 520, kk), h = lerp(H, q.h ?? 680, kk), tepi = 16 * kk, bw = lerp(0, b, kk); let x = lerp(W / 2, q.x ?? W / 2, kk), y = lerp(H / 2, q.y ?? 860, kk), rot = (q.rot ?? 0) * kk, sk = 1, al = 1;
      if (penuhkah && kk > 0.98) { const u = lt - (q.kecil ?? 1.6) - 0.5; sk = 1 + 0.05 * Math.exp(-u * 8) * Math.sin(u * 24); }
      if (!penuhkah) { const u = lt - 0.2; sk = u < 0 ? lerp(2.5, 1, E.inCubic(clamp(lt / 0.2))) : 1 + 0.075 * Math.exp(-u * 9) * Math.sin(u * 32); al = clamp(lt / 0.1); rot += u < 0 ? 0.22 * (1 - lt / 0.2) : 0; }
      for (const o of p.isi) if (o !== q && o.masuk !== 'penuh') { const u = t - o.t - 0.2; if (u > 0 && o.t > q.t) { const e = Math.exp(-u * 7); x += Math.sign(x - (o.x ?? W / 2) || -1) * 34 * e; rot += 0.03 * e * Math.sin(u * 26); } }      // kartu lama terdorong hantaman
      y += kk * 5 * Math.sin(t * 1.7 + i * 2); const s = Math.sign((q.x ?? W / 2) - W / 2) || (i % 2 ? 1 : -1); x += s * 1150 * ko; rot += s * 0.35 * ko;
      g.save();
      if (penuhkah && lt < 0.5) { const o = this.pin(F, p.penanda) || { x: W / 2, y: 860 }, k = E.inOutCubic(lt / 0.5); g.beginPath(); g.arc(lerp(o.x, W / 2, k), lerp(o.y, H / 2, k), 26 + 2224 * k, 0, 7); g.clip(); }
      g.translate(x, y); g.rotate(rot); g.scale(sk, sk); g.globalAlpha = al;
      if (kk > 0) { g.shadowColor = `rgba(0,0,0,${0.6 * kk})`; g.shadowBlur = 46; g.shadowOffsetY = 20; rr(g, -w / 2, -h / 2, w, h, 26 * kk); g.fillStyle = '#fffdf7'; g.fill(); g.shadowColor = 'transparent'; }
      const iw = w - 2 * tepi, ih = h - tepi - bw, ix = -w / 2 + tepi, iy = -h / 2 + tepi; g.save(); rr(g, ix, iy, iw, ih, 16 * kk + 0.01); g.clip();
      const [im, sx, sy, sw, sh] = S, fk = q.fokus || [0.5, 0.5], car = iw / ih, z = q.zoom ?? (q.video ? 1.02 : 1); let cw = sw, ch = sh; if (sw / sh > car) cw = sh * car; else ch = sw / car; cw /= z; ch /= z; const f2 = q.gerak3d ? [0.5, 0.5] : this.dalam[q.gambar] ? [0.5, fk[1]] : fk;
      g.imageSmoothingQuality = 'high'; g.drawImage(im, sx + clamp(sw * f2[0] - cw / 2, 0, sw - cw), sy + clamp(sh * f2[1] - ch / 2, 0, sh - ch), cw, ch, ix, iy, iw, ih);
      if (kk < 1) { const v = g.createLinearGradient(0, iy + ih * 0.55, 0, iy + ih); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, `rgba(0,0,0,${0.62 * (1 - kk)})`); g.fillStyle = v; g.fillRect(ix, iy, iw, ih); const v2 = g.createLinearGradient(0, iy, 0, iy + ih * 0.32); v2.addColorStop(0, `rgba(0,0,0,${0.48 * (1 - kk)})`); v2.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = v2; g.fillRect(ix, iy, iw, ih); }
      const kl = penuhkah ? 0 : Math.exp(-Math.max(0, lt - 0.2) * 10) * (lt > 0.18 ? 0.75 : 0); if (kl > 0.01) { g.fillStyle = `rgba(255,255,255,${kl})`; g.fillRect(ix, iy, iw, ih); } g.restore();
      if (q.judul && kk > 0.6) { g.globalAlpha = al * clamp((kk - 0.6) / 0.4); g.fillStyle = '#1d1a14'; g.textAlign = 'center'; g.textBaseline = 'middle'; pas(g, q.judul, w - 44, q.fs ?? 40); g.fillText(q.judul, 0, h / 2 - (q.kredit ? 52 : 42)); if (q.kredit) { g.fillStyle = '#7b7468'; pas(g, q.kredit, w - 50, 19, '"TG Semi"', 12); g.fillText(q.kredit, 0, h / 2 - 20); } }
      g.restore();
      const u = lt - 0.18; if (!penuhkah && u > 0 && u < 0.6) {      // hantaman: cincin dan debu
        const cx = q.x ?? W / 2, cy = q.y ?? 860, a2 = 1 - u / 0.6; g.save(); g.globalAlpha = a2; g.strokeStyle = '#ffffff'; g.lineWidth = 16 * a2 + 1; rr(g, cx - w / 2 - 170 * E.outCubic(u / 0.6), cy - h / 2 - 170 * E.outCubic(u / 0.6), w + 340 * E.outCubic(u / 0.6), h + 340 * E.outCubic(u / 0.6), 60); g.stroke();
        for (let j = 0; j < 26; j++) { const a = j / 26 * Math.PI * 2 + hash(j) * 0.3, r0 = 0.5 * Math.min(w, h) + 60 + 420 * hash(j * 3.7) * E.outCubic(u / 0.6); g.fillStyle = j % 2 ? '#fff6d8' : warna(q.warna || 'emas'); g.beginPath(); g.arc(cx + Math.cos(a) * r0 * w / h * 1.25, cy + Math.sin(a) * r0 * 1.1, 5 + 9 * hash(j * 9.1) * a2, 0, 7); g.fill(); } g.restore();
      }
    });
  }

  // ------------------------------------------------------------ foto selayar dari/ke pin
  layar(g, t, F, p) {
    const img = this.img[p.gambar], d = p.durasi ?? 2.6, lt = t - p.t; if (!img || lt < 0 || lt > d) return;
    const q = this.pin(F, p.penanda) || { x: p.x ?? W / 2, y: p.y ?? 860 }, din = 0.5, dout = 0.42;
    const kin = E.inOutCubic(clamp(lt / din)), kout = E.inOutCubic(clamp((lt - d + dout) / dout)), R = 2250, r = kout > 0 ? R * (1 - kout) : 26 + (R - 26) * kin;
    const gx = lerp(q.x, W / 2, kin * (1 - kout)), gy = lerp(q.y, H / 2, kin * (1 - kout)), zoom = (p.zoom ?? 1.04) + 0.12 * clamp(lt / d), fk = p.fokus || [0.5, 0.5], gs = p.geser || 0;
    g.save(); g.beginPath(); g.arc(gx, gy, Math.max(1, r), 0, 7); g.clip(); if (p.utuh) {
      const b = (this.kabur ||= {})[p.gambar] ||= (() => { const c = document.createElement('canvas'); c.width = 27; c.height = 48; penuh(c.getContext('2d'), img, 0, 0, 27, 48); return c; })();
      if (p.latar !== 'peta') { g.imageSmoothingQuality = 'high'; g.drawImage(b, -60, -60, W + 120, H + 120); g.fillStyle = 'rgba(6,10,16,0.38)'; g.fillRect(0, 0, W, H); }   // latar 'peta': peta tajam tetap terlihat di belakang foto
      const fw = 1010, fh = Math.min(860, fw * img.height / img.width), m = Math.min(1.06, spring(lt - 0.12, 2.0, 0.5)), py = p.y_foto ?? 860;
      g.save(); g.translate(W / 2, py); g.rotate((p.rot ?? -0.02) + 0.012 * Math.sin(lt * 1.3)); g.scale(m, m); g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 50; g.shadowOffsetY = 22; rr(g, -fw / 2, -fh / 2, fw, fh, 30); g.fillStyle = '#fff'; g.fill(); g.shadowColor = 'transparent';
      rr(g, -fw / 2 + 14, -fh / 2 + 14, fw - 28, fh - 28, 20); g.clip(); penuh(g, img, -fw / 2 + 14, -fh / 2 + 14, fw - 28, fh - 28, 1.02 + 0.09 * clamp(lt / d), fk); g.restore();
    } else if (this.dalam[p.gambar]) g.drawImage(this.hidup.gambar(img, this.dalam[p.gambar], clamp(lt / d), zoom, [fk[0] + gs * (lt / d - 0.5), fk[1]], p.gerak, p.kuat ?? 1, p.buram ?? 0), 0, 0);
    else penuh(g, img, 0, 0, W, H, zoom, [fk[0] + gs * (lt / d - 0.5), fk[1]]);
    const v = g.createLinearGradient(0, H * 0.55, 0, H); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(0,0,0,0.66)'); g.fillStyle = v; g.fillRect(0, 0, W, H);
    const v2 = g.createLinearGradient(0, 0, 0, H * 0.32); v2.addColorStop(0, 'rgba(0,0,0,0.5)'); v2.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = v2; g.fillRect(0, 0, W, H);
    const kc = prog(lt, 0.45, 0.8, E.inOutSine); if (kc > 0 && kc < 1) { const x = -300 + kc * (W + 600), gr = g.createLinearGradient(x - 160, 0, x + 160, 60); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,244,200,0.30)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, W, H); }
    g.restore();
    if (r < 1500 && p.latar !== 'peta') { g.save(); g.lineWidth = 14; g.strokeStyle = '#ffffff'; g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 24; g.beginPath(); g.arc(gx, gy, Math.max(1, r), 0, 7); g.stroke(); g.lineWidth = 6; g.strokeStyle = warna(p.warna || 'emas'); g.beginPath(); g.arc(gx, gy, Math.max(1, r + 10), 0, 7); g.stroke(); g.restore(); }
    if (p.kredit) { const al = clamp((lt - 0.5) / 0.3) * clamp((d - dout - lt) / 0.2); if (al > 0) { g.save(); g.globalAlpha = al * 0.9; g.font = '20px "TG Semi"'; const w = g.measureText(p.kredit).width + 30; rr(g, W - w - 36, 300, w, 36, 18); g.fillStyle = 'rgba(8,12,20,0.62)'; g.fill(); g.fillStyle = '#f2f5f8'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.kredit, W - w / 2 - 36, 319); g.restore(); } }
  }

  // ------------------------------------------------------------ foto bundar di atas pin
  gelembung(g, t, F, p) {
    const img = this.img[p.gambar], t1 = p.t + (p.durasi ?? (p.a.t1 - p.t)); if (!img || t < p.t || t > t1 + 0.3) return;
    const q = this.pin(F, p.penanda); if (!q) return; const lt = t - p.t, s = Math.min(1.25, spring(lt, 2.1, 0.42)) * (1 - E.inCubic(clamp((t - t1) / 0.3))); if (s <= 0.01) return;
    const r = (p.r ?? 92) * s, x = clamp(q.x + (p.dx ?? 0), r + 26, W - r - 26), y = clamp(q.y + (p.dy ?? -190), 330, p.y_maks ?? 1180) + 7 * Math.sin(t * 2.4 + q.x), col = warna(p.warna || 'emas');
    g.save(); g.strokeStyle = '#fff'; g.lineWidth = 7; g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 10; g.beginPath(); g.moveTo(x, y + r * 0.8); g.lineTo(q.x, q.y); g.stroke();
    g.shadowBlur = 28; g.shadowOffsetY = 10; g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, r + 9, 0, 7); g.fill(); g.shadowColor = 'transparent';
    g.lineWidth = 6; g.strokeStyle = col; g.beginPath(); g.arc(x, y, r + 5, 0, 7); g.stroke(); g.beginPath(); g.arc(x, y, r, 0, 7); g.clip(); penuh(g, img, x - r, y - r, 2 * r, 2 * r, 1.08 + 0.05 * Math.sin(t * 0.9), p.fokus); g.restore();
    const u = lt / 0.55; if (u < 1) { g.save(); g.globalAlpha = 1 - u; g.lineWidth = 8 * (1 - u) + 1; g.strokeStyle = col; g.beginPath(); g.arc(x, y, r + 20 + 80 * E.outCubic(u), 0, 7); g.stroke(); g.restore(); }
    if (p.nomor != null && s > 0.6) { g.save(); g.fillStyle = col; g.strokeStyle = '#fff'; g.lineWidth = 5; g.beginPath(); g.arc(x - r * 0.72, y - r * 0.72, 27, 0, 7); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.font = '32px "TG Tebal"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(p.nomor), x - r * 0.72, y - r * 0.72 + 2); g.restore(); }
    if (p.nama && s > 0.6) { g.save(); g.font = '23px "TG Tebal"'; const w = g.measureText(p.nama).width + 34, lx = clamp(x, w / 2 + 20, W - w / 2 - 20), ly = y + r + 12; g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 10; g.shadowOffsetY = 4; rr(g, lx - w / 2, ly, w, 42, 12); g.fillStyle = '#fff'; g.fill(); g.shadowColor = 'transparent'; rr(g, lx - w / 2, ly, 8, 42, 4); g.fillStyle = col; g.fill(); g.fillStyle = '#26221b'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.nama, lx + 4, ly + 22); g.restore(); }   // label nama di bawah foto (pin berdempetan)
  }

  // ------------------------------------------------------------ duel VS
  kartuFoto(g, img, w, h, o) {   // kartu foto tegak berpusat di (0,0)
    const col = warna(o.warna || 'oranye'), b = o.sub ? 128 : 84;
    g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 44; g.shadowOffsetY = 20; rr(g, -w / 2, -h / 2, w, h, 34); g.fillStyle = '#fffdf7'; g.fill(); g.shadowColor = 'transparent';
    g.save(); rr(g, -w / 2 + 14, -h / 2 + 14, w - 28, h - b - 22, 24); g.clip(); if (img) penuh(g, img, -w / 2 + 14, -h / 2 + 14, w - 28, h - b - 22, 1.05 + 0.05 * Math.sin((o.z || 0) * 0.9), o.fokus); g.restore();
    rr(g, -w / 2 + 14, h / 2 - b, w - 28, b - 14, 22); g.fillStyle = col; g.fill(); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
    pas(g, o.judul || '', w - 64, o.fs || 54); g.fillText(o.judul || '', 0, h / 2 - b + (o.sub ? 40 : 36)); if (o.sub) { pas(g, o.sub, w - 60, 29, '"TG Semi"', 16); g.globalAlpha *= 0.95; g.fillText(o.sub, 0, h / 2 - b + 86); }
  }
  duel(g, t, p) {
    const d = p.durasi ?? 5, lt = t - p.t; if (lt < 0 || lt > d + 0.45) return;
    const kin = E.inCubic(clamp(lt / 0.38)), kout = prog(t, p.t + d, 0.42, E.inCubic), y = p.y ?? 850, u = lt - 0.38, pantul = u > 0 ? 58 * Math.exp(-u * 8) * Math.sin(u * 26) : 0;
    const aktif = (q) => q.t == null ? 0 : clamp((t - q.t) / 0.25) * (1 - clamp((t - (q.t1 ?? 1e9)) / 0.25));
    const ak = aktif(p.kiri), an = aktif(p.kanan);
    const urut = ak > an ? [[1, p.kanan, an, ak], [-1, p.kiri, ak, an]] : [[-1, p.kiri, ak, an], [1, p.kanan, an, ak]];
    for (const [s, o, z, lain] of urut) {
      const w = 458, h = p.h ?? 690, x = W / 2 + s * (252 + Math.abs(pantul) + (1 - kin) * 900 + kout * 900), sk = 1 + 0.06 * E.outBack(z) - 0.06 * lain;
      g.save(); g.translate(x, y + 5 * Math.sin(t * 1.9 + s)); g.rotate(s * (0.045 + 0.35 * (1 - kin)) * (1 - 0.6 * z)); g.scale(sk, sk); g.globalAlpha = 1; this.kartuFoto(g, this.img[o.gambar], w, h, { ...o, z: t + s });
      if (lain > 0.01) { rr(g, -w / 2, -h / 2, w, h, 34); g.fillStyle = `rgba(6,9,16,${0.42 * lain})`; g.fill(); }
      if (z > 0.01) { g.lineWidth = 9; g.strokeStyle = rgba('#ffd23f', z); rr(g, -w / 2 - 6, -h / 2 - 6, w + 12, h + 12, 38); g.stroke(); }
      g.restore();
    }
    if (u > 0) {   // ledakan VS
      const s = Math.min(1.3, spring(u, 2.4, 0.4)) * (1 - kout), r = 112; g.save(); g.translate(W / 2, y - 40); g.rotate(-0.12 + 0.05 * Math.sin(t * 3)); g.scale(s, s); g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 26; ledak(g, r, 13, 0.72, '#e11d48', '#ffffff', 9, 3); g.shadowColor = 'transparent';
      g.fillStyle = '#ffe14d'; g.font = '96px "TG Tebal"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 14; g.strokeStyle = '#7a0a22'; g.lineJoin = 'round'; g.strokeText('VS', 0, 6); g.fillText('VS', 0, 6); g.restore();
      if (u < 0.55) { const k = u / 0.55; g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = 1 - k; g.lineWidth = 26 * (1 - k) + 2; g.strokeStyle = '#ffe9a0'; g.beginPath(); g.arc(W / 2, y - 40, 90 + 620 * E.outCubic(k), 0, 7); g.stroke();
        for (let i = 0; i < 24; i++) { const a = i / 24 * 6.283 + hash(i), r0 = 110 + 520 * E.outCubic(k) * (0.6 + 0.4 * hash(i * 3)); g.lineWidth = 7; g.beginPath(); g.moveTo(W / 2 + Math.cos(a) * r0, y - 40 + Math.sin(a) * r0); g.lineTo(W / 2 + Math.cos(a) * (r0 + 60), y - 40 + Math.sin(a) * (r0 + 60)); g.stroke(); } g.restore(); }
    }
    if (p.judul) { const s = Math.min(1.15, spring(lt - 0.62, 2.0, 0.5)) * (1 - kout); if (s > 0) { g.save(); g.translate(W / 2, y - (p.h ?? 690) / 2 - 78); g.scale(s, s); g.rotate(-0.025); g.font = '64px "TG Tebal"'; const w = g.measureText(p.judul).width + 84; g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 24; g.shadowOffsetY = 10; rr(g, -w / 2, -52, w, 104, 26); g.fillStyle = '#ffd23f'; g.fill(); g.shadowColor = 'transparent'; g.lineWidth = 7; g.strokeStyle = '#fff'; g.stroke(); g.fillStyle = '#231a02'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.judul, 0, 4); g.restore(); } }
  }

  // ------------------------------------------------------------ mesin slot
  lotre(g, t, p) {
    const d = p.durasi ?? 5, lt = t - p.t; if (lt < 0 || lt > d + 0.45) return;
    const s = Math.min(1.08, spring(lt, 1.9, 0.5)), kout = prog(t, p.t + d, 0.42, E.inCubic), hasil = p.hasil || ['MANIS', 'ANYEP', 'MANIS'], y = (p.y ?? 860) + (1 - Math.min(1, s)) * 900 + kout * 1100;
    const henti = i => (p.henti?.[i] ?? 1.1 + i * 0.5), rw = 244, rh = 300, w = 900, h = 640;
    let gt = 0; hasil.forEach((_, i) => { const u = lt - henti(i); if (u > 0 && u < 0.22) gt = 10 * (1 - u / 0.22) * Math.sin(u * 120); });
    g.save(); g.translate(W / 2 + gt, y); g.shadowColor = 'rgba(0,0,0,0.6)'; g.shadowBlur = 50; g.shadowOffsetY = 24;
    const bg = g.createLinearGradient(0, -h / 2, 0, h / 2); bg.addColorStop(0, '#f43f5e'); bg.addColorStop(1, '#9f1239'); rr(g, -w / 2, -h / 2, w, h, 56); g.fillStyle = bg; g.fill(); g.shadowColor = 'transparent'; g.lineWidth = 12; g.strokeStyle = '#ffd23f'; g.stroke();
    for (let i = 0; i < 30; i++) {   // lampu berkedip keliling
      const per = 2 * (w - 60) + 2 * (h - 60), u = i / 30 * per; let x, yy; if (u < w - 60) { x = -w / 2 + 30 + u; yy = -h / 2 + 26; } else if (u < w + h - 120) { x = w / 2 - 26; yy = -h / 2 + 30 + u - (w - 60); } else if (u < 2 * w + h - 180) { x = w / 2 - 30 - (u - (w + h - 120)); yy = h / 2 - 26; } else { x = -w / 2 + 26; yy = h / 2 - 30 - (u - (2 * w + h - 180)); }
      const on = (Math.floor(t * 7) + i) % 3 === 0; g.fillStyle = on ? '#fff6c0' : '#b45309'; if (on) { g.shadowColor = '#ffe27a'; g.shadowBlur = 18; } g.beginPath(); g.arc(x, yy, 9, 0, 7); g.fill(); g.shadowColor = 'transparent';
    }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; pas(g, p.judul || 'DURIAN LOTRE', w - 150, 78); g.lineWidth = 16; g.strokeStyle = '#5b0a20'; g.strokeText(p.judul || 'DURIAN LOTRE', 0, -h / 2 + 100); g.fillStyle = '#ffe14d'; g.fillText(p.judul || 'DURIAN LOTRE', 0, -h / 2 + 100);
    hasil.forEach((r, i) => {
      const x = (i - 1) * (rw + 22), ts = henti(i), k = clamp(lt / ts), pos = 14 * (1 - Math.pow(1 - k, 2.2)), u = lt - ts, sym = j => { const m = ((j % 3) + 3) % 3; return m === 14 % 3 ? r : (m === 0 ? 'MANIS' : 'ANYEP'); };
      g.save(); rr(g, x - rw / 2, -rh / 2 + 34, rw, rh, 26); g.fillStyle = '#fffaf0'; g.fill(); g.clip();
      for (let q = -1; q <= 1; q++) { const j = Math.round(pos) + q, yy = 34 + (pos - j) * rh * -1; const nm = j === 14 ? r : sym(j), mn = nm !== 'ANYEP', yk = 34 + (j - pos) * rh; if (Math.abs(yk - 34) > rh) continue;
        g.drawImage(durian(mn ? 'senang' : 'sedih'), x - 94, yk - 138, 188, 188); g.font = '46px "TG Tebal"'; g.fillStyle = mn ? '#15803d' : '#475569'; g.fillText(nm, x, yk + 88); }
      const sh = g.createLinearGradient(0, -rh / 2 + 34, 0, rh / 2 + 34); sh.addColorStop(0, 'rgba(0,0,0,0.42)'); sh.addColorStop(0.2, 'rgba(0,0,0,0)'); sh.addColorStop(0.8, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,0.42)'); g.fillStyle = sh; g.fillRect(x - rw / 2, -rh / 2 + 34, rw, rh);
      if (u > 0 && u < 0.35) { g.fillStyle = `rgba(255,255,255,${0.75 * (1 - u / 0.35)})`; g.fillRect(x - rw / 2, -rh / 2 + 34, rw, rh); } g.restore();
      g.lineWidth = 9; g.strokeStyle = u > 0 ? (r === 'ANYEP' ? '#94a3b8' : '#4ade80') : '#ffd23f'; rr(g, x - rw / 2, -rh / 2 + 34, rw, rh, 26); g.stroke();
    });
    if (p.sub) { g.fillStyle = '#fff'; pas(g, p.sub, w - 130, 40, '"TG Semi"'); g.fillText(p.sub, 0, h / 2 - 78); }
    const lv = clamp(lt / 0.3) - clamp((lt - 0.45) / 0.3), ly = -120 + 210 * lv; g.lineWidth = 20; g.lineCap = 'round'; g.strokeStyle = '#d4d4d8'; g.beginPath(); g.moveTo(w / 2 + 4, 60); g.lineTo(w / 2 + 44, ly); g.stroke(); g.fillStyle = '#ffd23f'; g.beginPath(); g.arc(w / 2 + 44, ly - 10, 32, 0, 7); g.fill();
    g.restore();
  }

  // ------------------------------------------------------------ kipas kartu varietas
  kipas(g, t, p) {
    const d = p.durasi ?? 8, lt = t - p.t, N = p.isi.length; if (lt < 0 || lt > d + 0.45) return;
    const kout = prog(t, p.t + d, 0.42, E.inCubic), y = p.y ?? 850; let ai = -1; p.isi.forEach((q, i) => { if (t >= q.t) ai = i; });
    const depan = p.isi.map((q, i) => { const nx = p.isi[i + 1] ? p.isi[i + 1].t : 1e9; return E.inOutCubic(clamp((t - q.t) / 0.42)) * (1 - E.inOutCubic(clamp((t - nx) / 0.42))); });
    const urut = p.isi.map((_, i) => i).sort((a, b) => depan[a] - depan[b]);
    for (const i of urut) {
      const q = p.isi[i], s = Math.min(1.08, spring(lt - i * 0.12, 1.8, 0.52)); if (s <= 0) continue; const m = i - (N - 1) / 2, z = depan[i];
      const x = lerp(W / 2 + m * (p.lebar ?? 300), W / 2, z), yy = lerp(y - 235 + Math.abs(m) * 46, y + 60, z) + (1 - Math.min(1, s)) * 1200 + kout * 1300, rot = lerp(m * 0.16, -0.02 + 0.012 * Math.sin(t * 1.6), z), sk = lerp(0.52, 1.0, z);
      g.save(); g.translate(x, yy); g.rotate(rot); g.scale(sk, sk); this.kartuFoto(g, this.img[q.gambar], 640, 760, { ...q, fs: 62, z: t + i });
      if (ai >= 0 && z < 0.5) { rr(g, -320, -380, 640, 760, 34); g.fillStyle = `rgba(6,9,16,${0.30 * (1 - z * 2)})`; g.fill(); }
      if (z > 0.6 && q.cap) { const u = t - q.t - 0.55; if (u > 0) { const c = 2.4 - 1.4 * E.outCubic(clamp(u / 0.18)); g.save(); g.translate(188, -330); g.rotate(0.2); g.scale(c, c); g.globalAlpha = clamp(u / 0.08); g.font = '46px "TG Tebal"'; const w = g.measureText(q.cap).width + 50; rr(g, -w / 2, -42, w, 84, 16); g.fillStyle = '#fffdf7'; g.fill(); g.lineWidth = 8; g.strokeStyle = '#e0283c'; g.stroke(); g.fillStyle = '#e0283c'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(q.cap, 0, 3); g.restore(); } }
      g.restore();
    }
    if (p.catatan) { const al = clamp((lt - 0.8) / 0.4) * (1 - kout); g.save(); g.globalAlpha = al; g.font = '22px "TG Semi"'; const w = g.measureText(p.catatan).width + 40, yy = y + 492; rr(g, W / 2 - w / 2, yy - 22, w, 44, 22); g.fillStyle = 'rgba(8,12,20,0.72)'; g.fill(); g.fillStyle = '#f2f5f8'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.catatan, W / 2, yy + 1); g.restore(); }
  }

  // ------------------------------------------------------------ daftar tips tercentang
  cek(g, t, p) {
    const d = p.durasi ?? 6, lt = t - p.t; if (lt < 0 || lt > d + 0.45) return; const n = p.isi.length, img = this.img[p.gambar], fh = img ? (p.tinggi_foto ?? 330) : 0, bh = 122, w = 880, h = 130 + fh + n * bh + 34;
    const s = Math.min(1.06, spring(lt, 1.7, 0.52)), kout = prog(t, p.t + d, 0.42, E.inCubic), y = (p.y ?? 830) + (1 - Math.min(1, s)) * 1200, col = warna(p.warna || 'hijau');
    g.save(); g.translate(W / 2 + kout * 1200, y); g.rotate((1 - Math.min(1, s)) * 0.14 - 0.012 + kout * 0.2); g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 46; g.shadowOffsetY = 20; rr(g, -w / 2, -h / 2, w, h, 40); g.fillStyle = '#fffdf7'; g.fill(); g.shadowColor = 'transparent';
    g.save(); rr(g, -w / 2, -h / 2, w, h, 40); g.clip(); if (img) penuh(g, img, -w / 2, -h / 2, w, fh, 1.04 + 0.08 * clamp(lt / d), p.fokus); g.fillStyle = col; g.fillRect(-w / 2, -h / 2 + fh, w, 112); g.restore();
    g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; pas(g, p.judul || '', w - 90, 58); g.fillText(p.judul || '', 0, -h / 2 + fh + 60);
    p.isi.forEach((q, i) => {
      const yy = -h / 2 + fh + 130 + i * bh + bh / 2, u = t - q.t, on = u > 0, x0 = -w / 2 + 60, c = warna(q.warna || p.warna || 'hijau');
      if (on) { g.save(); g.globalAlpha = 0.20; g.fillStyle = c; rr(g, x0 + 92, yy - 38, (w - 230) * E.outCubic(clamp(u / 0.4)) + 20, 76, 18); g.fill(); g.restore(); }
      const pk = on ? 1 + 0.35 * Math.exp(-u * 9) * Math.sin(u * 30) : 1; g.save(); g.translate(x0 + 34, yy); g.scale(pk, pk); rr(g, -34, -34, 68, 68, 18); g.fillStyle = on ? c : '#ece7da'; g.fill(); g.lineWidth = 5; g.strokeStyle = on ? c : '#cfc8b6'; g.stroke();
      if (on) { const k = clamp(u / 0.26), a = [-17, 1], b = [-4, 15], e = [19, -15]; g.lineWidth = 12; g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = '#fff'; g.beginPath(); g.moveTo(...a); if (k < 0.4) g.lineTo(lerp(a[0], b[0], k / 0.4), lerp(a[1], b[1], k / 0.4)); else { g.lineTo(...b); g.lineTo(lerp(b[0], e[0], (k - 0.4) / 0.6), lerp(b[1], e[1], (k - 0.4) / 0.6)); } g.stroke(); }
      g.restore(); g.textAlign = 'left'; g.fillStyle = on ? '#161616' : '#9b9484'; pas(g, q.teks, w - 230, 47); g.fillText(q.teks, x0 + 108, yy + 3);
    });
    g.restore();
  }

  // ------------------------------------------------------------ kartu bukti sumber data (serupa kartu follow di hamparan.js)
  bukti(g, t, p) {
    const d = p.durasi ?? 5, lt = t - p.t; if (lt < 0 || lt > d + 0.45) return; const w = 900, h = p.isi ? 400 : 300, col = warna(p.warna || 'hijau'), naik = p.naik == null ? 0 : prog(lt, p.naik, 0.5, E.inOutCubic);
    const s = Math.min(1.05, spring(lt, 1.6, 0.5)), kout = prog(t, p.t + d, 0.42, E.inCubic), y = lerp(p.y ?? 900, p.y_naik ?? 560, naik) + (1 - Math.min(1, s)) * 900 - kout * 1200;
    g.save(); g.translate(W / 2, y); g.scale(1 + 0.03 * Math.exp(-Math.max(0, lt - 1.35) * 7) * (lt > 1.35 ? 1 : 0), 1 + 0.03 * Math.exp(-Math.max(0, lt - 1.35) * 7) * (lt > 1.35 ? 1 : 0)); g.globalAlpha = clamp(lt / 0.15);
    g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 40; g.shadowOffsetY = 14; rr(g, -w / 2, -h / 2, w, h, 44); g.fillStyle = 'rgba(10,16,28,0.97)'; g.fill(); g.shadowColor = 'transparent'; g.lineWidth = 4; g.strokeStyle = col; g.stroke();
    g.save(); rr(g, -w / 2, -h / 2, w, h, 44); g.clip(); const kx = -w / 2 - 200 + (w + 400) * clamp((lt - 1.3) / 0.7), kg = g.createLinearGradient(kx - 120, 0, kx + 120, 50); kg.addColorStop(0, 'rgba(255,255,255,0)'); kg.addColorStop(0.5, 'rgba(255,255,255,0.20)'); kg.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = kg; g.fillRect(-w / 2, -h / 2, w, h); g.restore();   // kilau sesudah angka penuh
    const y0 = p.isi ? -h / 2 + 142 : 0, cx = -w / 2 + 130, dn = 1 + 0.10 * Math.exp(-Math.max(0, lt - 1.35) * 5) * Math.sin(Math.max(0, lt - 1.35) * 18);   // bulatan berisi pin peta
    g.save(); g.translate(cx, y0); g.scale(dn, dn);
    if (p.logo === 'gmaps') {      // ikon Google Maps di bulatan putih (penanda asal data)
      g.beginPath(); g.arc(0, 0, 84, 0, 7); g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 6; g.strokeStyle = col; g.stroke(); g.save(); g.scale(0.94, 0.94); g.translate(-46.15, -66.15); for (const [f, d] of GMAPS) { g.fillStyle = f; g.fill(new Path2D(d)); } g.restore();
    } else { g.beginPath(); g.arc(0, 0, 80, 0, 7); g.fillStyle = col; g.fill(); g.lineWidth = 6; g.strokeStyle = '#ffffff'; g.stroke(); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(0, -12, 34, Math.PI * 0.86, Math.PI * 2.14); g.lineTo(0, 50); g.closePath(); g.fill(); g.fillStyle = col; g.beginPath(); g.arc(0, -12, 14, 0, 7); g.fill(); }
    g.restore(); const x0 = cx + 112, lb = w / 2 - 36 - x0; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = '#c9d6e4'; pas(g, p.atas || '', lb, 34, '"TG Semi"'); g.fillText(p.atas || '', x0, y0 - 74);
    const n = Math.round((p.angka ?? 0) * E.outCubic(clamp((lt - 0.2) / 1.15))), ang = n.toLocaleString('id-ID').replace(/,/g, '.'); g.font = '92px "TG Tebal"'; const la = g.measureText((p.angka ?? 0).toLocaleString('id-ID').replace(/,/g, '.')).width; g.fillStyle = '#ffd23f'; g.fillText(ang, x0, y0 - 4);
    g.fillStyle = '#ffffff'; pas(g, p.judul || '', lb - la - 20, 52); g.fillText(p.judul || '', x0 + la + 20, y0 + 6); g.fillStyle = '#ffcf4a'; pas(g, p.bawah || '', lb, 32, '"TG Semi"'); g.fillText(p.bawah || '', x0, y0 + 70);
    const I = p.isi || [], ruang = w - 72 - (I.length - 1) * 16; let fc = 34, LT; do { g.font = `${fc}px "TG Tebal"`; LT = I.map(q => g.measureText(q.teks).width); } while (LT.reduce((a, b) => a + b + 92, 0) > ruang && --fc > 18);   // huruf sama besar, lebar kotak ikut tulisannya
    const sisa = (ruang - LT.reduce((a, b) => a + b + 92, 0)) / (I.length || 1); let xc = -w / 2 + 36; I.forEach((q, i) => {      // centang satu per satu
      const lc = LT[i] + 92 + sisa, xm = xc + lc / 2; xc += lc + 16; const u = t - q.t; if (u < 0) return; const k = Math.min(1.12, spring(u, 2.4, 0.45)); g.save(); g.translate(xm, h / 2 - 78); g.scale(k, k); rr(g, -lc / 2, -38, lc, 76, 38); g.fillStyle = 'rgba(255,255,255,0.10)'; g.fill(); g.lineWidth = 3; g.strokeStyle = col; g.stroke();
      g.font = `${fc}px "TG Tebal"`; const lt_ = LT[i], xa = -(lt_ + 50) / 2; g.fillStyle = '#ffffff'; g.fillText(q.teks, xa + 50, 3); g.beginPath(); g.arc(xa + 18, 0, 20, 0, 7); g.fillStyle = col; g.fill(); g.lineWidth = 6; g.lineCap = 'round'; g.lineJoin = 'round'; g.strokeStyle = '#fff'; g.beginPath(); g.moveTo(xa + 9, 1); g.lineTo(xa + 16, 8); g.lineTo(xa + 28, -7); g.stroke(); g.restore();
    }); g.restore();
  }

  // ------------------------------------------------------------ komentar pengunjung seperti di Google Maps, kalimat yang sedang diucapkan distabilo (gaya 14)
  ulasan(g, t, p) {
    const d = p.durasi ?? 4, lt = t - p.t; if (lt < 0 || lt > d + 0.35) return; const w = p.w ?? 960, pad = 36, fs = p.fs ?? 38, lh = Math.round(fs * 1.38);
    g.save(); g.font = `${fs}px "TG Semi", "Noto Color Emoji"`;
    if (!p._b) {      // susun baris sekali saja
      const K = []; let x = 0, y = 0, i = 0; const sp = g.measureText(' ').width;
      for (const k of p.teks.split(' ')) { const m = g.measureText(k).width; if (x > 0 && x + m > w - 2 * pad) { x = 0; y++; } K.push({ k, x, y, w: m, a: i, b: i + k.length }); x += m + sp; i += k.length + 1; }
      p._b = K; p._n = y + 1; p._s = (p.isi || []).map(q => { const a = p.teks.indexOf(q.teks); if (a < 0) console.log('[sangar] stabilo tidak ketemu: ' + q.teks); return { a, b: a + q.teks.length, t: q.t, d: q.lama ?? Math.min(1.4, 0.35 + q.teks.length * 0.022) }; });
    }
    const h = 132 + p._n * lh + 48, s = Math.min(1.05, spring(lt, 2.0, 0.5)), out = E.inCubic(clamp((lt - d) / 0.3)), y0 = (p.y ?? 1080), x0 = (p.x ?? W / 2) - w / 2;
    g.globalAlpha = clamp(lt / 0.12) * (1 - out); g.translate(x0 + 120, y0 - h / 2); g.scale(0.55 + 0.45 * s, 0.55 + 0.45 * s); g.translate(-120, (1 - Math.min(1, s)) * 60 + out * 60); g.rotate((p.rot ?? -0.008) * Math.min(1, s));
    g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 42; g.shadowOffsetY = 16; g.fillStyle = '#ffffff'; rr(g, 0, 0, w, h, 34); g.fill();
    if (p.ekor !== false) { g.beginPath(); if (p.ekor === 'bawah') { g.moveTo(92, h - 4); g.lineTo(112, h + 40); g.lineTo(156, h - 4); } else { g.moveTo(92, 4); g.lineTo(112, -40); g.lineTo(156, 4); } g.closePath(); g.shadowColor = 'transparent'; g.fill(); } g.shadowColor = 'transparent';
    const col = warna(p.warna || 'biru'); g.fillStyle = col; g.beginPath(); g.arc(pad + 38, 68, 38, 0, 7); g.fill(); g.save(); g.beginPath(); g.arc(pad + 38, 68, 38, 0, 7); g.clip(); g.fillStyle = '#ffffff'; g.beginPath(); g.arc(pad + 38, 58, 14, 0, 7); g.fill(); g.beginPath(); g.ellipse(pad + 38, 102, 27, 25, 0, 0, 7); g.fill(); g.restore();   // siluet; namanya dari data, tidak ada = "Pengunjung"
    g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = '#202124'; pas(g, p.nama || 'Pengunjung', w - 2 * pad - 170, 32, '"TG Tebal"', 22); g.fillText(p.nama || 'Pengunjung', pad + 94, 50);
    if (!p.komentar) for (let i = 0; i < 5; i++) { const cx = pad + 108 + i * 33, cy = 89, k = Math.min(1.2, spring(lt - 0.18 - i * 0.07, 2.6, 0.45)); g.save(); g.translate(cx, cy); if (k > 0) g.scale(k, k); g.beginPath(); for (let j = 0; j < 10; j++) { const a = -Math.PI / 2 + j * Math.PI / 5, r = j % 2 ? 6.6 : 15; g[j ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fillStyle = i < (p.bintang ?? 5) ? '#fbbc04' : '#dadce0'; g.fill(); g.restore(); }
    g.font = '26px "TG Semi"'; g.fillStyle = '#70757a'; g.fillText(p.waktu || '', pad + (p.komentar ? 94 : 284), 91);
    if (!p.komentar) { g.save(); g.translate(w - pad - 46, 24); g.scale(0.62, 0.62); for (const [f, q] of GMAPS) { g.fillStyle = f; g.fill(new Path2D(q)); } g.restore(); }
    const yt = 132 + lh / 2; for (const K of p._b) for (const q of p._s) {      // stabilo menyapu dari kiri ke kanan
      const a = Math.max(K.a, q.a), b = Math.min(K.b + 1, q.b); if (q.a < 0 || a >= b) continue; const u = clamp((t - q.t) / q.d) * (q.b - q.a) + q.a, e = Math.min(b, u); if (e <= a) continue;
      const px = i => i >= K.b ? K.w + (i > K.b ? g.measureText(' ').width : 0) : g.measureText(K.k.slice(0, i - K.a)).width; g.font = `${fs}px "TG Semi", "Noto Color Emoji"`; const xa = px(a), xb = px(Math.floor(e)); g.fillStyle = '#ffe066'; rr(g, pad + K.x + xa - 5, yt + K.y * lh - fs * 0.62, xb - xa + 10, fs * 1.22, 9); g.fill(); }
    g.font = `${fs}px "TG Semi", "Noto Color Emoji"`; g.fillStyle = '#202124'; for (const K of p._b) g.fillText(K.k, pad + K.x, yt + K.y * lh);
    g.font = '21px "TG Semi"'; g.fillStyle = '#9aa0a6'; g.fillText(p.sumber || 'Ulasan Google Maps', pad, h - 30); g.restore();
  }

  // ------------------------------------------------------------ papan daftar kilat
  kilat(g, t, p) {
    const d = p.durasi ?? 12, lt = t - p.t; if (lt < 0 || lt > d + 0.45) return; const n = p.isi.length, bh = p.tinggi_baris ?? 88, kh = 100, w = 984, h = kh + n * bh + 22;
    const s = Math.min(1.04, spring(lt, 1.8, 0.55)), kout = prog(t, p.t + d, 0.42, E.inCubic), y0 = (p.y ?? 940) - h / 2 + (1 - Math.min(1, s)) * 1300 + kout * 1400, x0 = (W - w) / 2, col = warna(p.warna || 'merah');
    g.save(); g.translate(0, y0); g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 46; g.shadowOffsetY = 20; rr(g, x0, 0, w, h, 36); g.fillStyle = 'rgba(12,16,26,0.90)'; g.fill(); g.shadowColor = 'transparent'; g.lineWidth = 4; g.strokeStyle = 'rgba(255,255,255,0.16)'; g.stroke();
    g.save(); rr(g, x0, 0, w, h, 36); g.clip(); g.fillStyle = col; g.fillRect(x0, 0, w, kh - 14); const kl = ((lt * 0.55) % 1.6) * w; const gr = g.createLinearGradient(x0 + kl - 140, 0, x0 + kl + 140, 40); gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.35)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(x0, 0, w, kh - 14); g.restore();
    const sd = p.isi.filter(q => t >= q.t).length; g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#fff'; pas(g, p.judul || 'DAFTAR KILAT', w - 220, 52); g.fillText(p.judul || 'DAFTAR KILAT', x0 + 34, kh / 2 - 4);
    g.textAlign = 'right'; g.font = '46px "TG Tebal"'; g.fillStyle = '#ffe14d'; g.fillText(`${sd}/${n}`, x0 + w - 34, kh / 2 - 4);
    p.isi.forEach((q, i) => {
      const u = t - q.t; if (u < 0) return; const k = E.outBack(clamp(u / 0.32), 1.2), yy = kh + i * bh, c = warna(q.warna || 'emas'), dx = (1 - k) * (i % 2 ? 1 : -1) * 1100, img = this.img[q.gambar], r = bh / 2 - 9;
      g.save(); g.translate(dx, yy); rr(g, x0 + 14, 4, w - 28, bh - 8, 20); g.fillStyle = '#fffdf7'; g.fill();
      if (u < 0.5) { g.fillStyle = rgba('#ffd23f', 0.75 * (1 - u / 0.5)); g.fill(); }
      rr(g, x0 + 14, 4, 12, bh - 8, 6); g.fillStyle = c; g.fill(); let x = x0 + 42;
      const cx = x + r; g.save(); g.beginPath(); g.arc(cx, bh / 2, r, 0, 7); g.closePath(); g.fillStyle = c; g.fill(); if (img) { g.clip(); penuh(g, img, cx - r, bh / 2 - r, 2 * r, 2 * r, 1.1, q.fokus); } else if (p.ikon === 'pin') { const z = r * 0.5, yy0 = bh / 2 - r * 0.16; g.fillStyle = '#fff'; g.beginPath(); g.arc(cx, yy0, z, Math.PI * 0.86, Math.PI * 2.14); g.lineTo(cx, bh / 2 + r * 0.66); g.closePath(); g.fill(); g.fillStyle = c; g.beginPath(); g.arc(cx, yy0, z * 0.42, 0, 7); g.fill(); } else { const z = r * 1.7; g.drawImage(durian(), cx - z / 2, bh / 2 - z / 2 - 2, z, z); } g.restore();
      g.lineWidth = 4; g.strokeStyle = c; g.beginPath(); g.arc(cx, bh / 2, r, 0, 7); g.stroke(); x += 2 * r + 20;
      const kanan = 312; g.textAlign = 'left'; g.fillStyle = '#161616'; pas(g, q.nama, x0 + w - 28 - kanan - x, 38); g.fillText(q.nama, x, bh / 2 - (q.lokasi ? 14 : -2)); if (q.lokasi) { g.fillStyle = '#6b6457'; g.font = '23px "TG Semi"'; g.fillText(q.lokasi, x, bh / 2 + 20); }
      const xr = x0 + w - 28 - kanan + 12, ub = clamp((u - 0.22) / 0.2);
      if (q.rating != null && ub > 0) { const m = 0.5 + 0.5 * E.outBack(ub); g.save(); g.translate(xr + 20, bh / 2 - (q.jam ? 15 : 0)); g.scale(m, m); g.beginPath(); for (let j = 0; j < 10; j++) { const a = -Math.PI / 2 + j * Math.PI / 5, rad = j % 2 ? 8.5 : 19; g[j ? 'lineTo' : 'moveTo'](Math.cos(a) * rad, Math.sin(a) * rad); } g.closePath(); g.fillStyle = '#f7b733'; g.fill(); g.restore();
        g.fillStyle = '#161616'; g.font = '34px "TG Tebal"'; const rt = q.rating.toFixed(1).replace('.', ','); g.fillText(rt, xr + 48, bh / 2 - (q.jam ? 14 : -2)); const rw = g.measureText(rt).width; if (q.ulasan != null) { g.fillStyle = '#6b6457'; g.font = '23px "TG Semi"'; g.fillText(`(${q.ulasan} ulasan)`, xr + 58 + rw, bh / 2 - (q.jam ? 13 : -2)); } }
      if (q.jam) { g.fillStyle = '#3f3a30'; g.font = '24px "TG Semi"'; g.fillText(q.jam, xr + 4, bh / 2 + 21); }
      if (q.kanan) { g.fillStyle = '#c0261c'; pas(g, q.kanan, kanan - 30, 33); g.fillText(q.kanan, xr + 4, bh / 2 - (q.kanan_kecil ? 14 : -2)); if (q.kanan_kecil) { g.fillStyle = '#4a443a'; pas(g, q.kanan_kecil, kanan - 24, 27, '"TG Semi"'); g.fillText(q.kanan_kecil, xr + 4, bh / 2 + 21); } }      // kanan (opsional): tulisan bebas pengganti bintang, mis. harga + tahunnya
      g.restore();
    });
    g.restore();
  }

  // ------------------------------------------------------------ stiker komik
  stiker(g, t, p, F) {
    if (this.D.gaya?.huruf === 'komik') return stikerKomik(g, t, p, this.pin(F, p.penanda));
    const d = p.durasi ?? 1.6, lt = t - p.t; if (lt < 0 || lt > d + 0.25) return; const s = Math.min(1.35, spring(lt, 3.0, 0.34)) * (1 - E.inCubic(clamp((lt - d) / 0.25))); if (s <= 0.01) return;
    const q = this.pin(F, p.penanda), x = (q ? q.x : 0) + (p.x ?? (q ? 0 : 760)), y = (q ? q.y : 0) + (p.y ?? (q ? -170 : 640));
    g.save(); g.translate(x, y); g.rotate((p.rot ?? -0.13) + 0.03 * Math.sin(t * 7)); g.scale(s, s); g.font = `${p.fs ?? 74}px "TG Tebal"`; const w = g.measureText(p.teks).width, r = Math.max(118, w * 0.66);
    g.save(); g.scale(1, 0.66); g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 26; g.shadowOffsetY = 12; ledak(g, r * 1.14, 15, 0.8, warna(p.warna || 'kuning'), '#ffffff', 12, p.t); g.restore();
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = 15; g.strokeStyle = p.garis || '#1b1b1b'; g.strokeText(p.teks, 0, 4); g.fillStyle = p.isi_warna || '#ffffff'; g.fillText(p.teks, 0, 4); g.restore();
  }

  // ------------------------------------------------------------ hujan durian
  hujan(g, t, p) {
    const d = p.durasi ?? 2.6, lt = t - p.t; if (lt < 0 || lt > d + 1.4) return; const n = p.n ?? 22, lantai = p.lantai ?? 1990, G = 3000;
    for (let i = 0; i < n; i++) {
      const u = lt - hash(i * 3.3 + 1) * d * 0.72; if (u < 0) continue; const z = 120 + 120 * hash(i * 7.9), y0 = -160, x = 60 + hash(i * 1.7 + 0.3) * (W - 120) + (hash(i * 4.4) - 0.5) * 220 * u, tj = Math.sqrt(2 * (lantai - z / 2 - y0) / G);
      let y; if (u < tj) y = y0 + 0.5 * G * u * u; else { const v = 900 + 350 * hash(i * 6.1), w = u - tj; y = lantai - z / 2 - v * w + 0.5 * G * w * w; if (w > 2 * v / G) continue; }
      g.save(); g.translate(x, y); g.rotate((hash(i * 9.1) - 0.5) * 9 * u + i); g.shadowColor = 'rgba(0,0,0,0.4)'; g.shadowBlur = 18; g.drawImage(durian(), -z / 2, -z / 2, z, z); g.restore();
    }
  }

  // daftar efek suara: [t, jenis, volume]
  suara() {
    const L = []; for (const p of this.L) {
      const a = (t, j, v = 1) => L.push([t, j, v]), d = p.durasi;
      if (p.jenis === 'belah') { if (p.cincin) { a(p.t - 0.45, 'whoosh', 0.8); a(p.t, 'hantam', 1); a(p.t + 0.06, 'sabet', 0.8); } a(p.t + (p.iris ?? 0.8) - 0.12, 'sabet', 1); a(p.t + (p.iris ?? 0.8) + 0.02, 'krek', 1); for (const q of p.poster?.gambar_isi || []) for (const v of q.ketuk || []) a(p.t + v, 'dug', 1); for (const b of p.poster?.baris || []) { a(p.t + (b.tunda ?? 0.12) + 0.05, 'pop', 1); a(p.t + (b.tunda ?? 0.12) + 0.08, 'dug', 0.6); } }
      else if (p.jenis === 'layar') { a(p.t, 'whoosh', 0.8); a(p.t + 0.35, 'jepret', 0.8); a(p.t + (d ?? 2.6) - 0.42, 'kibas', 0.7); }
      else if (p.jenis === 'susun') { for (const q of p.isi) if (q.masuk === 'penuh') { a(q.t, 'whoosh', 0.8); a(q.t + 0.35, 'jepret', 0.8); a(q.t + (q.kecil ?? 1.6), 'kibas', 0.8); a(q.t + (q.kecil ?? 1.6) + 0.45, 'pop', 0.7); } else { a(q.t, 'whoosh', 0.6); a(q.t + 0.18, 'hantam', 0.8); a(q.t + 0.24, 'jepret', 0.5); } a(p.t + (d ?? 4) - 0.38, 'kibas', 0.7); }
      else if (p.jenis === 'gelembung') { a(p.t, 'pop', 0.8); }
      else if (p.jenis === 'duel') { a(p.t, 'whoosh', 0.9); a(p.t + 0.36, 'hantam', 1); for (const q of [p.kiri, p.kanan]) if (q.t != null) a(q.t, 'pop', 0.8); a(p.t + (d ?? 5), 'kibas', 0.7); }
      else if (p.jenis === 'lotre') { a(p.t, 'klik', 1); a(p.t + 0.1, 'gulir', 0.8); (p.hasil || [1, 1, 1]).forEach((r, i) => { const h = p.t + (p.henti?.[i] ?? 1.1 + i * 0.5); a(h, 'dug', 0.8); a(h + 0.04, r === 'ANYEP' ? 'klik' : 'ding', 0.8); }); }
      else if (p.jenis === 'kipas') { p.isi.forEach((q, i) => { a(p.t + i * 0.12, 'kibas', 0.6); a(q.t, 'whoosh', 0.6); if (q.cap) a(q.t + 0.72, 'hantam', 0.7); }); }
      else if (p.jenis === 'liputan') { if (!p.langsung) a(p.t, 'kibas', 0.7); for (const q of (p.isi || []).slice(1)) a(q.t - 0.03, 'kibas', 0.35); for (const q of p.isi || []) if (q.bunyi) a(q.t + (q.bunyi_jeda ?? 0.05), q.bunyi, 1); if (p.panel?.harga) { a(p.panel.harga_t ?? p.t + 0.4, 'pop', 0.8); a((p.panel.harga_t ?? p.t + 0.4) + 0.06, 'ding', 0.9); } }
      else if (p.jenis === 'argo') { a(p.t, 'kibas', 0.8); for (const q of p.isi || []) { a(q.t, 'pop', 0.7); a(q.t + 0.08, 'ding', 0.9); } }
      else if (p.jenis === 'cek') { a(p.t, 'kibas', 0.8); for (const q of p.isi) { a(q.t, 'pop', 0.8); a(q.t + 0.1, 'ding', 0.7); } }
      else if (p.jenis === 'kilat') { a(p.t, 'whoosh', 0.8); for (const q of p.isi) { a(q.t, 'kibas', 0.6); a(q.t + 0.2, 'dug', 0.6); a(q.t + 0.3, 'ding', 0.4); } }
      else if (p.jenis === 'ulasan') { a(p.t, 'pop', 0.9); a(p.t + 0.12, 'ding', 0.7); for (const q of p.isi || []) a(q.t, 'kibas', 0.5); }
      else if (p.jenis === 'bukti') { a(p.t, 'whoosh', 0.8); a(p.t + 0.2, 'gulir', 0.5); a(p.t + 1.35, 'ding', 0.9); for (const q of p.isi || []) { a(q.t, 'pop', 0.8); a(q.t + 0.1, 'klik', 0.5); } if (p.naik != null) a(p.t + p.naik, 'kibas', 0.6); }
      else if (p.jenis === 'poster') { a(Math.max(0.02, p.t), 'hantam', 0.9); a(p.t + (p.kecil ?? 1.6), 'whoosh', 1); for (const q of p.gambar_isi || []) for (const v of q.baris_muncul?.t || []) a(p.t + v, 'pop', 0.4); }
      else if (p.jenis === 'stiker' && p.masuk === 'jleb') { const h = p.t + (p.jatuh ?? 0.22); a(h - 0.46, 'jatuh', 0.9); a(h - 0.02, 'hantam', 2); a(h, 'dentum', 1.1); }
      else if (p.jenis === 'stiker') { a(p.t, 'pop', 1); a(p.t + 0.03, 'dug', 0.5); }
      else if (p.jenis === 'hujan') { for (let i = 0; i < Math.min(9, p.n ?? 22); i++) a(p.t + 0.75 + hash(i * 3.3 + 1) * (d ?? 2.6) * 0.72, 'dug', 0.35); }
    } return L;
  }
}
