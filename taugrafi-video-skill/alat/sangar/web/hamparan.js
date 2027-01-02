// Lapisan 2D di atas render 3D: awan pembuka, judul kinetik, pil, subtitle karaoke, label (wilayah, pin, sungai,
// gunung, kota), HUD peta (koordinat, kompas), transisi kilat, ajakan follow + kursor, kredit.
import { E, clamp, prog, spring, warna, hash, pulse, lerp } from './util.js';
import { Popup } from './popup.js';
import { KOMIK, huruf, FONT } from './komik.js';

const W = 1080, H = 1920;
const EMAS = ['#fff1a8', '#ffd23f', '#f2a100'];
// preset judul A–J (lihat panduan.html): [file font (null = Poppins ExtraBold proyek), isi gradasi atas→bawah, outline]
export const PRESET_JUDUL = {
  A: [null, ['#ffe44d', '#ffb21f', '#ff6a1a'], '#ffffff'],            // Poppins · kuning-oranye · putih (bawaan)
  B: ['Fredoka.ttf', ['#ffffff', '#ffffff', '#ffffff'], '#ff3d9a'],   // Fredoka · putih · pink
  C: ['Fredoka.ttf', ['#ffd1ea', '#ff9fd0', '#ff5fae'], '#ffffff'],   // Fredoka · pink pastel · putih
  D: ['Baloo2.ttf', ['#fff07a', '#ffd84a', '#ffc21f'], '#4b1d8f'],    // Baloo 2 · kuning · ungu tua
  E: ['Baloo2.ttf', ['#ffffff', '#eef8ff', '#dff1ff'], '#1e6fe8'],    // Baloo 2 · putih · biru
  F: ['LilitaOne.ttf', ['#c4fbff', '#7fe7ff', '#3fd0ff'], '#0b1f4d'], // Lilita One · cyan · navy
  G: ['Nunito.ttf', ['#ffffff', '#fff8f0', '#fff3e6'], '#ff7a1a'],    // Nunito Black · putih · oranye
  H: ['Chewy.ttf', ['#ffe14d', '#ffd02a', '#ffb000'], '#e11d48'],     // Chewy · kuning · merah
  I: ['PaytoneOne.ttf', ['#ffffff', '#f4fffd', '#e8fffb'], '#0fb5ae'],// Paytone One · putih · tosca
  J: ['Fredoka.ttf', ['#ffe44d', '#ffb21f', '#ff6a1a'], '#ffffff'],   // Fredoka · kuning-oranye · putih (manis + terbaca)
};

function rrect(g, x, y, w, h, r) {
  r = Math.min(r, w / 2, h / 2); g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}
function gelap(hex, k = 0.55) { const n = parseInt(hex.slice(1), 16); return `rgb(${(n >> 16 & 255) * k | 0},${(n >> 8 & 255) * k | 0},${(n & 255) * k | 0})`; }
function rgba(hex, a) { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16 & 255},${n >> 8 & 255},${n & 255},${a})`; }
const fmtRibu = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
function dms(v, pos, neg) { const a = Math.abs(v), d = Math.floor(a), m = Math.floor((a - d) * 60), s = Math.round(((a - d) * 60 - m) * 60); return `${d}°${String(m).padStart(2, '0')}'${String(Math.min(59, s)).padStart(2, '0')}" ${v < 0 ? neg : pos}`; }
function dalam(pt, ring) {   // titik dalam poligon (km)
  let c = false; for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, zi] = ring[i], [xj, zj] = ring[j];
    if ((zi > pt[1]) !== (zj > pt[1]) && pt[0] < (xj - xi) * (pt[1] - zi) / (zj - zi) + xi) c = !c;
  } return c;
}

function star(g, cx, cy, r, fillCol, line, frac = 1) {   // bintang 5 sudut; frac = bagian terisi dari kiri (rating 4,7 -> bintang ke-5 terisi 70%)
  const P = new Path2D(); for (let i = 0; i < 10; i++) { const rr = i % 2 ? r * 0.46 : r, an = -Math.PI / 2 + i * Math.PI / 5; i ? P.lineTo(cx + Math.cos(an) * rr, cy + Math.sin(an) * rr) : P.moveTo(cx + Math.cos(an) * rr, cy + Math.sin(an) * rr); }
  P.closePath(); g.save(); if (frac < 1) { g.beginPath(); g.rect(cx - r, cy - r, 2 * r * frac, 2 * r); g.clip(); }
  g.fillStyle = fillCol; g.fill(P); if (line) { g.lineWidth = 2.5; g.strokeStyle = line; g.stroke(P); } g.restore();
}
function ikonInfo(g, jenis, x, y, col) {   // ikon chip kartu info: jam, parkir, cek, pohon, kalender, uang, pin, keranjang
  g.save(); g.strokeStyle = col; g.fillStyle = col; g.lineWidth = 3.5; g.lineCap = 'round'; g.lineJoin = 'round';
  if (jenis === 'jam') { g.beginPath(); g.arc(x, y, 14, 0, 7); g.stroke(); g.beginPath(); g.moveTo(x, y - 8); g.lineTo(x, y); g.lineTo(x + 7, y + 4); g.stroke(); }
  else if (jenis === 'parkir') { rrect(g, x - 14, y - 14, 28, 28, 6); g.fill(); g.fillStyle = '#fff'; g.font = '22px "TG Tebal"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('P', x, y + 1); }
  else if (jenis === 'cek') { g.beginPath(); g.arc(x, y, 14, 0, 7); g.fill(); g.strokeStyle = '#fff'; g.beginPath(); g.moveTo(x - 7, y); g.lineTo(x - 2, y + 6); g.lineTo(x + 8, y - 6); g.stroke(); }
  else if (jenis === 'pohon') { g.beginPath(); g.moveTo(x, y - 15); g.lineTo(x + 12, y + 6); g.lineTo(x - 12, y + 6); g.closePath(); g.fill(); g.fillRect(x - 3, y + 5, 6, 9); }
  else if (jenis === 'kalender') { rrect(g, x - 14, y - 12, 28, 26, 5); g.stroke(); g.fillRect(x - 14, y - 12, 28, 8); g.beginPath(); g.moveTo(x - 7, y - 17); g.lineTo(x - 7, y - 9); g.moveTo(x + 7, y - 17); g.lineTo(x + 7, y - 9); g.stroke(); }
  else if (jenis === 'telp') { rrect(g, x - 9, y - 16, 18, 32, 5); g.fill(); g.fillStyle = '#fff'; g.fillRect(x - 6, y - 11, 12, 19); g.beginPath(); g.arc(x, y + 12, 1.8, 0, 7); g.fill(); }
  else if (jenis === 'uang') { rrect(g, x - 16, y - 10, 32, 20, 4); g.stroke(); g.beginPath(); g.arc(x, y, 5, 0, 7); g.stroke(); }
  else if (jenis === 'keranjang') { g.beginPath(); g.moveTo(x - 15, y - 4); g.lineTo(x + 15, y - 4); g.lineTo(x + 10, y + 13); g.lineTo(x - 10, y + 13); g.closePath(); g.fill(); g.beginPath(); g.arc(x, y - 4, 9, Math.PI, 0); g.stroke(); }
  else { g.beginPath(); g.arc(x, y - 4, 10, Math.PI, 0); g.lineTo(x, y + 14); g.closePath(); g.fill(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y - 4, 4, 0, 7); g.fill(); }   // pin
  g.restore();
}

export class Hamparan {
  constructor(D, base, peta) { this.D = D; this.base = base; this.peta = peta; this.G = D.gaya || {}; }

  async load() {
    const F = [['TG Judul', 'PlayfairDisplay-ExtraBold.ttf'], ['TG Tebal', 'Poppins-ExtraBold.ttf'], ['TG Semi', 'Poppins-SemiBold.ttf']];
    for (const [n, f] of F) {
      try { const ff = new FontFace(n, `url(${this.base}fonts/${f})`); await ff.load(); document.fonts.add(ff); } catch (e) { console.log('font gagal: ' + f); }
    }
    // preset judul: muat font pilihan dari alat/sangar/fonts_pilihan (disajikan render3d.mjs di /fonts_pilihan/)
    const pj = PRESET_JUDUL[(this.G.judul_preset || 'A').toUpperCase()] || PRESET_JUDUL.A;
    this.judulFont = '"TG Tebal"';
    if (pj[0]) { try { const ff = new FontFace('TG JudulPilihan', `url(/fonts_pilihan/${pj[0]})`); await ff.load(); document.fonts.add(ff); this.judulFont = '"TG JudulPilihan"'; } catch (e) { console.log('[sangar] font judul gagal ' + pj[0]); } }
    if (!this.G.judul_warna) this.G.judul_warna = pj[1];
    if (!this.G.judul_garis) this.G.judul_garis = pj[2];
    this.cv = document.createElement('canvas'); this.cv.width = W; this.cv.height = H; this.g = this.cv.getContext('2d');
    this.oc = document.createElement('canvas'); this.oc.width = W; this.oc.height = 300; this.og = this.oc.getContext('2d');
    this.kw = (this.D.kata_kunci || []).map(s => s.toLowerCase()).sort((a, b) => b.length - a.length);
    this.prepSub(); this.prepPeta();
    if (this.G.logo_akun) this.logoAkun = await createImageBitmap(await (await fetch(typeof this.G.logo_akun === 'string' ? this.base + this.G.logo_akun : LOGO_AKUN)).blob());   // foto profil asli di kartu follow (opsional)
    this.popup = new Popup(this.D, this.base); await this.popup.load();   // popup & efek foto (opsional)
    this.foto = {};                     // polaroid lokasi: gambar dimuat sekali
    for (const a of this.D.adegan) for (const f of a.foto || []) if (!this.foto[f.gambar]) {
      try { this.foto[f.gambar] = await createImageBitmap(await (await fetch(this.base + f.gambar)).blob()); } catch (e) { console.log('[sangar] foto gagal ' + f.gambar); }
    }
    for (const a of this.D.adegan) for (const f of a.info || []) if (f.foto && !this.foto[f.foto]) {   // kartu info: foto (opsional)
      try { this.foto[f.foto] = await createImageBitmap(await (await fetch(this.base + f.foto)).blob()); } catch (e) { console.log('[sangar] foto info gagal ' + f.foto); }
    }
  }

  // ---------------------------------------------------------------- persiapan
  prepSub() {
    const g = this.g, size = this.G.subtitle_ukuran || 44; this.subSize = size;
    g.font = `${size}px "TG Tebal"`;
    this.chunks = [];
    for (const a of this.D.adegan) {
      const S = a.sub || [];
      S.forEach((ws, ci) => {
        const words = ws.map(([w, t0, t1]) => ({ w, t0, t1 }));
        // kata kunci -> kuning
        const low = words.map(o => o.w.toLowerCase()), joined = low.join(' ');
        const starts = []; let acc = 0; for (const w of low) { starts.push(acc); acc += w.length + 1; }
        for (const k of this.kw) {
          let i = joined.indexOf(k);
          while (i >= 0) { words.forEach((o, j) => { if (starts[j] < i + k.length && starts[j] + low[j].length > i) o.kunci = true; }); i = joined.indexOf(k, i + 1); }
        }
        const sp = g.measureText(' ').width;
        let x = 0; for (const o of words) { o.wd = g.measureText(o.w).width; o.x = x; x += o.wd + sp; }
        const tw = x - sp, sc = Math.min(1, (W - 110) / tw);
        const nx = S[ci + 1] ? S[ci + 1][0][1] : a.t1;
        this.chunks.push({ words, tw, sc, t0: words[0].t0 - 0.06, t1: Math.min(nx - 0.03, words[words.length - 1].t1 + 0.55, a.t1 - 0.05) });
      });
    }
  }
  prepPeta() {
    const P = this.peta, O = P.osm, D = this.D;
    const ring = (D.wilayah || []).map(([lo, la]) => P.xz(lo, la)); this.ringKm = ring;
    let cx = 0, cz = 0; ring.forEach(p => { cx += p[0]; cz += p[1]; }); if (ring.length) { cx /= ring.length; cz /= ring.length; }
    this.Ckm = [cx, cz];
    const R = ring.length ? Math.max(...ring.map(p => Math.hypot(p[0] - cx, p[1] - cz))) : 30;
    this.puncak = []; this.kota = [];
    if (!O) return;
    const pk = O.puncak.filter(p => p.ele >= (this.G.puncak_min || 1800)).map(p => ({ ...p, xz: P.xz(...p.lonlat) }))
      .filter(p => Math.hypot(p.xz[0] - cx, p.xz[1] - cz) < 2.6 * R).sort((a, b) => b.ele - a.ele);
    for (const p of pk) { if (this.puncak.length >= 4) break; if (this.puncak.every(q => Math.hypot(q.xz[0] - p.xz[0], q.xz[1] - p.xz[1]) > 6)) this.puncak.push(p); }
    const kt = O.tempat.map(p => ({ ...p, xz: P.xz(...p.lonlat) })).filter(p => ring.length > 2 && dalam(p.xz, ring));
    kt.sort((a, b) => (a.kelas === 'city' ? -1 : 0) - (b.kelas === 'city' ? -1 : 0));
    const pins = Object.values(D.peta.penanda || {}).map(p => P.xz(...p.lonlat)), pinNama = Object.keys(D.peta.penanda || {}).map(n => n.toLowerCase());
    for (const p of kt) {
      if (this.kota.length >= (this.G.kota_maks || 7)) break;
      if (pinNama.includes(p.nama.toLowerCase()) || pins.some(q => Math.hypot(q[0] - p.xz[0], q[1] - p.xz[1]) < 4)) continue;
      if (this.kota.every(q => Math.hypot(q.xz[0] - p.xz[0], q.xz[1] - p.xz[1]) > 7)) this.kota.push(p);
    }
    for (const p of [...this.puncak, ...this.kota]) p.v = P.v3(p.lonlat[0], p.lonlat[1], 0.05);
  }

  // ---------------------------------------------------------------- helper teks
  teks(s, x, y, o = {}) {
    const g = this.g;
    g.save(); g.font = o.font || '40px "TG Tebal"'; g.textAlign = o.align || 'center'; g.textBaseline = 'middle';
    if (o.ls) g.letterSpacing = o.ls + 'px';
    if (o.alpha !== undefined) g.globalAlpha = clamp(o.alpha);
    if (o.shadow !== false) { g.shadowColor = o.shadowColor || 'rgba(0,0,0,0.55)'; g.shadowBlur = o.shadowBlur ?? 10; g.shadowOffsetY = o.shadowY ?? 4; }
    if (o.lw) { g.lineJoin = 'round'; g.lineWidth = o.lw; g.strokeStyle = o.stroke || '#111'; g.strokeText(s, x, y); g.shadowColor = 'transparent'; }
    g.fillStyle = o.fill || '#fff'; g.fillText(s, x, y);
    g.restore();
  }

  // ---------------------------------------------------------------- per frame
  // src: kanvas WebGL; F: info dari main (proj, adegan aktif, pin, kartu, kamera, suasana)
  draw(t, src, F) {
    const g = this.g, D = this.D; this.kacaSumber = src;
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    const gc = F.guncang || 0;
    if (gc > 0.002) {
      const dx = 46 * gc * Math.sin(t * 61.3) * Math.cos(t * 17.1), dy = 38 * gc * Math.sin(t * 53.7 + 1.3), rot = 0.018 * gc * Math.sin(t * 41.9);
      g.fillStyle = '#000'; g.fillRect(0, 0, W, H);
      g.save(); g.translate(W / 2 + dx, H / 2 + dy); g.rotate(rot); g.scale(1.06, 1.06); g.drawImage(src, -W / 2, -H / 2, W, H); g.restore();
    } else g.drawImage(src, 0, 0, W, H);
    this.awanPembuka(t);
    if (F.superhero != null) this.garisKecepatan(t, F.superhero);
    this.hud(t, F);
    this.popup.papan(g, t, F);
    this.labelPeta(t, F);
    this.labelWilayah(t, F);
    this.popup.bawah(g, t, F);
    if (F.kartu) {
      g.save(); g.globalAlpha = 0.75 * F.kartu.alpha; rrect(g, F.kartu.x - 92, F.kartu.y - 17, 184, 34, 17); g.fillStyle = 'rgba(8,12,20,0.75)'; g.fill(); g.restore();
      const lab = (F.kartu.a && F.kartu.a.kartu_label) || 'ILUSTRASI AI';
      g.save(); g.font = '19px "TG Semi"'; g.letterSpacing = '3px'; const lw = g.measureText(lab).width + 44; g.restore();
      if (lw > 184) { g.save(); g.globalAlpha = 0.75 * F.kartu.alpha; rrect(g, F.kartu.x - lw / 2, F.kartu.y - 17, lw, 34, 17); g.fillStyle = 'rgba(8,12,20,0.75)'; g.fill(); g.restore(); }
      this.teks(lab, F.kartu.x, F.kartu.y + 1, { font: '19px "TG Semi"', ls: 3, alpha: F.kartu.alpha, fill: '#f2f5f8', shadow: false });
    }
    for (const a of D.adegan) if (t >= a.t0 - 0.05 && t < a.t1 + 0.05) {
      this.judul(t, a);
      for (const p of a.popup || []) if (p.jenis === 'judul' && t < p.t + p.durasi) this.judul(t, { ...a, judul: p.teks, judul_t: p.t, judul_y: p.y ?? 330, tutup: p.t + p.durasi });   // judul tambahan dalam satu adegan
      const ps = a.pils || (a.pil ? [a.pil] : []);
      ps.forEach((p, i) => this.pil(t, a, p, ps[i + 1] ? ps[i + 1].t : null));
    }
    this.polaroid(t);
    this.info(t);
    this.popup.atas(g, t, F);
    this.subtitle(t);
    this.transisi(t);
    this.kembangApi(t);
    this.cta(t, F);
    this.kredit(t, F);
    const fade = Math.min(this.popup.awal || this.G.langsung ? 1 : clamp(t / 0.3), clamp((D.T - t) / 0.45));
    if (fade < 1) { g.globalAlpha = 1 - fade; g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.globalAlpha = 1; }
    return this.cv;
  }

  garisKecepatan(t, tl) {   // terjun superhero: garis kecepatan memusat + kilat & gelombang kejut saat mendarat
    const g = this.g, cx = 540, cy = 960;
    if (t > 0.35 && t < tl) {
      const k = (t - 0.35) / (tl - 0.35), a = Math.pow(k, 1.6);
      g.save(); g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
      for (let i = 0; i < 90; i++) {
        const an = hash(i * 7.31) * Math.PI * 2, ph = (hash(i * 2.17) + t * (2.5 + 4 * k)) % 1;
        const r0 = 180 + ph * 1100, r1 = r0 + 90 + 420 * a;
        g.globalAlpha = a * 0.55 * (0.4 + 0.6 * hash(i * 3.3)) * Math.sin(ph * Math.PI);
        g.strokeStyle = i % 3 ? '#dff6ff' : '#ffe2a8'; g.lineWidth = 1.5 + 3 * hash(i * 5.1);
        g.beginPath(); g.moveTo(cx + Math.cos(an) * r0, cy + Math.sin(an) * r0); g.lineTo(cx + Math.cos(an) * r1, cy + Math.sin(an) * r1); g.stroke();
      }
      g.restore();
    }
    const lt = t - tl;
    if (lt >= 0 && lt < 1.2) {
      g.save();
      if (lt < 0.35) { g.globalAlpha = 0.75 * (1 - lt / 0.35); g.fillStyle = '#ffffff'; g.fillRect(0, 0, W, H); }
      for (const [dl, col] of [[0, '255,236,190'], [0.12, '120,230,255']]) {
        const u = lt - dl; if (u < 0 || u > 1) continue;
        const r = 60 + 900 * E.outCubic(u);
        g.globalAlpha = (1 - u) * 0.9; g.strokeStyle = `rgba(${col},1)`; g.lineWidth = 26 * (1 - u) + 2;
        g.beginPath(); g.ellipse(cx, cy + 120, r, r * 0.42, 0, 0, Math.PI * 2); g.stroke();
      }
      g.restore();
    }
  }

  awanPembuka(t) {
    const d = this.G.awan_pembuka ?? ((this.G.pembuka ?? 'superhero') === 'superhero' ? 0.55 : 1.35); if (t > d || d <= 0) return;
    const g = this.g, k = t / d;
    g.save();
    g.globalAlpha = 0.95 * (1 - E.outCubic(clamp(k / 0.55))); g.fillStyle = '#eef4fa'; g.fillRect(0, 0, W, H);
    for (let i = 0; i < 16; i++) {
      const ang = hash(i * 3.7) * Math.PI * 2, r0 = 120 + hash(i * 1.3) * 380, sp = 1 + E.inCubic(k) * (3 + hash(i * 7.1) * 3);
      const x = 540 + Math.cos(ang) * r0 * sp, y = 960 + Math.sin(ang) * r0 * sp * 1.4, rad = (260 + hash(i * 5.9) * 320) * (1 + k * 1.5);
      const gr = g.createRadialGradient(x, y, 0, x, y, rad);
      const a = (1 - E.outQuart(clamp((k - 0.15) / 0.85))) * 0.9;
      gr.addColorStop(0, `rgba(255,255,255,${a})`); gr.addColorStop(0.55, `rgba(236,243,250,${a * 0.55})`); gr.addColorStop(1, 'rgba(236,243,250,0)');
      g.globalAlpha = 1; g.fillStyle = gr; g.fillRect(x - rad, y - rad, rad * 2, rad * 2);
    }
    g.restore();
  }

  hud(t, F) {   // koordinat + ketinggian + kompas: saat menukik dan di adegan peta
    const a = F.adegan, A = F.hudA; if (A <= 0.01 || this.popup.L.some(p => p.jenis === 'poster' && t < p.t + (p.durasi ?? 6))) return;
    const g = this.g, c = F.cam;
    const [lon, lat] = this.peta.lonlat(c.target[0], c.target[1]);
    const alt = Math.max(0, c.alt);
    g.save(); g.globalAlpha = A;
    // panel kiri atas
    rrect(g, 54, 120, 400, 118, 22); g.fillStyle = 'rgba(6,14,26,0.55)'; g.fill();
    g.lineWidth = 2; g.strokeStyle = 'rgba(80,220,255,0.55)'; g.stroke();
    g.restore();
    this.teks(dms(lat, 'LU', 'LS') + '  ' + dms(lon, 'BT', 'BB'), 78, 160, { font: '23px "TG Semi"', align: 'left', fill: '#bff3ff', alpha: A, shadow: false });
    this.teks('KETINGGIAN ' + (alt >= 10 ? fmtRibu(Math.round(alt)) : alt.toFixed(1).replace('.', ',')) + ' km', 78, 202, { font: '23px "TG Tebal"', align: 'left', fill: '#7fe7ff', alpha: A, shadow: false, ls: 1 });
    // kompas
    const cx = 960, cy = 178, r = 52;
    g.save(); g.globalAlpha = A; g.translate(cx, cy);
    g.beginPath(); g.arc(0, 0, r, 0, Math.PI * 2); g.fillStyle = 'rgba(6,14,26,0.55)'; g.fill(); g.lineWidth = 2; g.strokeStyle = 'rgba(80,220,255,0.6)'; g.stroke();
    g.rotate(-c.bear * Math.PI / 180);
    g.beginPath(); g.moveTo(0, -r + 10); g.lineTo(11, 0); g.lineTo(-11, 0); g.closePath(); g.fillStyle = '#ff4d5e'; g.fill();
    g.beginPath(); g.moveTo(0, r - 10); g.lineTo(11, 0); g.lineTo(-11, 0); g.closePath(); g.fillStyle = '#e8f4ff'; g.fill();
    g.font = '20px "TG Tebal"'; g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.save(); g.translate(0, -r - 16); g.rotate(c.bear * Math.PI / 180); g.fillText('U', 0, 0); g.restore();
    g.restore();
  }

  labelPeta(t, F) {
    const g = this.g;
    // pin: label kotak putih di atas kepala pin
    const KR = F.kartu && F.kartu.alpha > 0.05 ? [130, 280, 950, 910] : null;   // label pin tidak boleh menimpa kartu
    // label besar untuk pin adegan aktif; label kecil tetap untuk pin lain yang sudah mendarat (tiap tempat selalu bernama)
    const zona = [[40, 100, 470, 252], [890, 110, 1050, 250]];   // panel koordinat & kompas
    if (F.adegan && F.adegan.judul && F.adegan.judul_t != null && F.t >= F.adegan.judul_t) zona.push([0, (F.adegan.judul_y || (F.adegan.kartu ? 1000 : (this.G.judul_y_peta ?? 400))) - 75, W, (F.adegan.judul_y || (F.adegan.kartu ? 1000 : (this.G.judul_y_peta ?? 400))) + 70]);
    zona.push([0, 1240, W, 1360], [0, (this.G.subtitle_y || 1500) - 70, W, (this.G.subtitle_y || 1500) + 70]);
    const kena = (r, L) => L.some(z => r[0] < z[2] && r[2] > z[0] && r[1] < z[3] && r[3] > z[1]);
    const dipakai = [], urut = F.pins.filter(P => P.head).sort((a, b) => (b.labelA || 0) - (a.labelA || 0));
    for (const P of urut) {
      const besar = P.labelA > 0.02, kecil = !besar && P.labelMini > 0 && this.G.label_tetap !== false && !this.D.peta.penanda?.[P.nama]?.tanpa_label && !(t < (this.D.peta.penanda?.[P.nama]?.tanpa_label_sampai ?? -1)) && !(this.D.peta.penanda?.[P.nama]?.tanpa_label_antara || []).some(([a, b]) => t >= a && t < b);
      if (!besar && !kecil) continue;
      const q = F.proj(P.head); if (!q.on) continue;
      if (KR && q.x > KR[0] && q.x < KR[2] && q.y - 44 > KR[1] && q.y - 100 < KR[3]) continue;
      const fs = besar ? 32 : 23, h = besar ? 58 : 42, ang = besar ? 44 : 34;
      g.save(); g.font = `${fs}px "TG Tebal"`; const tw = g.measureText(P.nama).width, w = tw + (besar ? 44 : 34); g.restore();
      const lx = clamp(q.x, w / 2 + 36, W - w / 2 - 36), ly = Math.max(q.y - ang, h + 40);
      const rect = [lx - w / 2, ly - h - 10, lx + w / 2, ly];
      if (q.x < -40 || q.x > W + 40 || q.y < 20 || q.y > 1880) continue;
      if (kecil && (this.popup.bernama(P.nama, t) || kena(rect, zona) || kena(rect, dipakai))) continue;
      dipakai.push([rect[0] - 8, rect[1] - 6, rect[2] + 8, rect[3] + 6]);
      const s = besar ? E.outBack(clamp(P.labelA)) : 1, a = (besar ? clamp(P.labelA * 2) : 0.88 * clamp(P.labelMini)) * F.petaA;
      g.save(); g.translate(lx, ly); g.scale(s, s); g.globalAlpha = a;
      g.font = `${fs}px "TG Tebal"`;
      g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = besar ? 16 : 10; g.shadowOffsetY = besar ? 6 : 4;
      rrect(g, -w / 2, -h - 10, w, h, besar ? 16 : 12); g.fillStyle = '#ffffff'; g.fill();
      const tx = clamp(q.x - lx, -w / 2 + 14, w / 2 - 14);  // ujung segitiga tetap menunjuk pin walau label digeser
      g.beginPath(); g.moveTo(tx - 12, -11); g.lineTo(tx + 12, -11); g.lineTo(tx, 4); g.closePath(); g.fill();
      g.shadowColor = 'transparent'; g.fillStyle = P.col; rrect(g, -w / 2, -h - 10, besar ? 10 : 8, h, 5); g.fill();
      g.fillStyle = this.G.label_gelap ? '#1c1c1e' : gelap(P.col, 0.8); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(P.nama, 5, -h / 2 - 10 + 2);
      g.restore();
    }
    // sungai: nama mengikuti arah aliran
    for (const s of F.sungai) {
      if (s.a <= 0.01) continue;
      const q0 = F.proj(s.p0), q1 = F.proj(s.p1); if (!q0.on || !q1.on) continue;
      let ang = Math.atan2(q1.y - q0.y, q1.x - q0.x); if (ang > Math.PI / 2) ang -= Math.PI; if (ang < -Math.PI / 2) ang += Math.PI;
      g.save(); g.translate((q0.x + q1.x) / 2, (q0.y + q1.y) / 2); g.rotate(ang); g.globalAlpha = s.a * F.petaA;
      g.font = 'italic 30px "TG Tebal"'; g.letterSpacing = '6px'; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.shadowColor = 'rgba(0,200,255,0.95)'; g.shadowBlur = 18; g.lineWidth = 6; g.strokeStyle = 'rgba(0,30,60,0.8)';
      g.strokeText(s.nama, 0, -30); g.fillStyle = '#d9fbff'; g.fillText(s.nama, 0, -30);
      g.restore();
    }
    // gunung & kota (mode neon): muncul saat gelombang radar lewat
    const nA = F.neonA * F.petaA; if (nA <= 0.01) return;
    for (const p of this.puncak) {
      const q = F.proj(p.v); if (!q.on) continue;
      const a = nA * F.radarLewat(p.xz) * clamp((q.y - 250) / 60);
      if (a <= 0.01) continue;
      g.save(); g.globalAlpha = a; g.translate(q.x, q.y);
      g.shadowColor = '#3fe0ff'; g.shadowBlur = 14;
      g.beginPath(); g.moveTo(0, -16); g.lineTo(13, 6); g.lineTo(-13, 6); g.closePath(); g.fillStyle = '#9ff3ff'; g.fill();
      g.font = '24px "TG Tebal"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#e8fdff'; g.letterSpacing = '2px';
      g.fillText(p.nama.toUpperCase(), 0, -42);
      g.font = '20px "TG Semi"'; g.fillStyle = '#7fe7ff'; g.fillText(fmtRibu(p.ele) + ' mdpl', 0, 30);
      g.restore();
    }
    for (const p of this.kota) {
      const q = F.proj(p.v); if (!q.on) continue;
      const a = nA * F.radarLewat(p.xz) * 0.95 * clamp((q.y - 250) / 60);
      if (a <= 0.01) continue;
      g.save(); g.globalAlpha = a; g.translate(q.x, q.y);
      g.shadowColor = '#ffcf5a'; g.shadowBlur = 16; g.beginPath(); g.arc(0, 0, 7, 0, Math.PI * 2); g.fillStyle = '#fff6d8'; g.fill();
      g.font = '22px "TG Semi"'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillStyle = '#fff3cf'; g.shadowBlur = 10; g.shadowColor = 'rgba(0,0,0,0.9)';
      g.fillText(p.nama, 16, 0);
      g.restore();
    }
  }

  labelWilayah(t, F) {   // nama wilayah: muncul di tengah wilayah, lalu terbang jadi chip lokasi di atas
    const D = this.D, a0 = D.adegan[0], lt0 = a0.label_wilayah_t; if (!D.label_wilayah || lt0 == null) return;
    if (t < lt0) return;
    const g = this.g, nama = D.label_wilayah, kT = F.kartuMasuk0 ?? (lt0 + 1.2);
    const q = F.proj(F.pusatWilayah);
    const fly = prog(t, kT - 0.15, 0.6, E.inOutCubic);
    const tx = 540, ty = 214;
    const x = lerp(q.x, tx, fly), y = lerp(q.y - 20, ty, fly), sc = lerp(1, 0.6, fly);
    const a = clamp((t - lt0) / 0.25) * F.chipA;
    if (a <= 0.01) return;
    const trk = lerp(26, 6, E.outCubic(clamp((t - lt0) / 0.9)));
    g.save(); g.translate(x, y); g.scale(sc, sc); g.globalAlpha = a;
    g.font = '50px "TG Tebal"'; g.letterSpacing = trk + 'px'; const tw = g.measureText(nama).width;
    if (fly > 0) {   // chip gelap + ikon pin
      g.save(); g.globalAlpha = a * fly; rrect(g, -tw / 2 - 90, -50, tw + 140, 100, 50); g.fillStyle = 'rgba(8,14,24,0.72)'; g.fill();
      g.lineWidth = 3; g.strokeStyle = 'rgba(255,207,74,0.9)'; g.stroke();
      g.translate(-tw / 2 - 42, 0); g.fillStyle = '#ffcf4a'; g.beginPath(); g.arc(0, -8, 17, Math.PI, 0); g.lineTo(0, 22); g.closePath(); g.fill();
      g.fillStyle = '#1b1406'; g.beginPath(); g.arc(0, -8, 6.5, 0, Math.PI * 2); g.fill(); g.restore();
    }
    g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round';
    g.shadowColor = 'rgba(255,170,40,0.9)'; g.shadowBlur = 24 * (1 - fly);
    g.lineWidth = 10; g.strokeStyle = 'rgba(20,12,0,0.85)'; g.strokeText(nama, fly * 25, 2);
    g.shadowBlur = 0; g.fillStyle = '#fff4c2'; g.fillText(nama, fly * 25, 2);
    const ul = E.outCubic(clamp((t - lt0 - 0.2) / 0.6)) * (1 - fly);
    if (ul > 0) { g.fillStyle = '#ffcf4a'; g.fillRect(-tw / 2 * ul, 40, tw * ul, 5); }
    g.restore();
  }

  akhir(a) {   // adegan terakhir berakhir saat ajakan follow masuk
    if (a.tutup) return a.tutup;
    const A = this.D.adegan; return a === A[A.length - 1] ? Math.min(a.t1, this.D.T - (this.G.cta_durasi || 3.0) + 0.25) : a.t1;
  }
  judulKomik(t, a, tj, out) {      // judul adegan huruf kartun 3D: tiap huruf memantul masuk, digambar tiga lapis supaya sisinya menyatu
    const g = this.g, K = KOMIK[a.judul_warna || this.G.judul_komik || 'oranye'] || KOMIK.oranye, y = a.judul_y || (this.G.judul_y_peta ?? 400); let fs = this.G.judul_ukuran_komik || 92; const H = [...a.judul];
    g.save(); g.textBaseline = 'middle'; g.textAlign = 'left'; let W0 = 0, w; do { g.font = `${fs}px ${FONT}`; w = H.map(c => g.measureText(c).width + fs * 0.045); W0 = w.reduce((p, q) => p + q, 0); if (W0 > 940) fs -= 2; } while (W0 > 940 && fs > 40);
    for (let l = 0; l < 3; l++) { let x = 540 - W0 / 2; H.forEach((ch, i) => { const lt = t - tj - i * 0.028, p = clamp(lt / 0.36), xc = x + w[i] / 2; x += w[i]; if (ch === ' ' || lt <= 0) return;
      const s = Math.max(0.01, E.outBack(p, 2.4)) * (1 - 0.5 * out), up = -(1 - E.outCubic(p)) * 60 - out * 70; g.save(); g.globalAlpha = clamp(lt / 0.08) * (1 - out); g.translate(xc, y + up + 3 * Math.sin((t - tj) * 1.8 + i * 0.35) + (hash(i * 3.7) - 0.5) * 4); g.rotate((hash(i * 5.3 + 1) - 0.5) * 0.06 + (1 - p) * (hash(i * 7) - 0.5)); g.scale(s, s); huruf(g, ch, fs, K, l); g.restore(); }); }
    g.restore();
  }
  judul(t, a) {
    const tj = a.judul_t; if (!a.judul || tj == null || t < tj) return;
    const out = prog(t, (a.judul_sampai != null ? a.t0 + a.judul_sampai : this.akhir(a)) - 0.3, 0.28, E.inCubic); if (out >= 1) return; if (this.G.huruf === 'komik') return this.judulKomik(t, a, tj, out);      // judul_sampai (detik adegan): judul & pil selesai saat kamera berangkat
    const og = this.og, oc = this.oc, size = this.G.judul_ukuran || 84, y = a.judul_y || (a.kartu ? 1000 : (this.G.judul_y_peta ?? 400));
    og.setTransform(1, 0, 0, 1, 0, 0); og.clearRect(0, 0, W, 300);
    const klasik = this.G.judul_gaya === 'klasik';      // bawaan: modern (Poppins ExtraBold, outline putih); 'klasik' = Playfair emas
    og.font = klasik ? `${size}px "TG Judul"` : `${Math.round(size * 0.9)}px ${this.judulFont}`; og.textBaseline = 'middle'; og.textAlign = 'left'; og.lineJoin = 'round';
    if (!klasik) og.letterSpacing = '1px';
    const s = a.judul, gap = klasik ? 0 : size * (this.G.judul_spasi ?? 0.2);   // outline tebal menelan spasi -> lebarkan celah antarkata
    const chars = [...s], nsp = i => chars.slice(0, i).filter(c => c === ' ').length;
    const xs = chars.map((_, i) => og.measureText(chars.slice(0, i).join('')).width + gap * nsp(i));
    const full = og.measureText(s).width + gap * nsp(chars.length), k = Math.min(1, (W - 90) / full);
    const gr = og.createLinearGradient(0, 150 - size * 0.5, 0, 150 + size * 0.5);
    const WJ = klasik ? EMAS : (this.G.judul_warna || ['#ffe44d', '#ffb21f', '#ff6a1a']);
    gr.addColorStop(0, WJ[0]); gr.addColorStop(0.5, WJ[1]); gr.addColorStop(1, WJ[2]);
    og.save(); og.translate(540, 150); og.scale(k, k); og.translate(-full / 2, 0);
    chars.forEach((ch, i) => {
      if (ch === ' ') return;
      const lt = t - tj - i * 0.03, p = clamp(lt / 0.34); if (lt <= 0) return;
      const sc = 1 + 1.5 * (1 - E.outBack(p, 2.2)), al = clamp(lt / 0.1) * (1 - clamp((out - i / chars.length * 0.4) / 0.6));
      const up = -(1 - E.outCubic(p)) * 70 - out * 90 * (0.5 + hash(i));
      og.save(); og.globalAlpha = al; og.translate(xs[i] + og.measureText(ch).width / 2, up);
      og.rotate((1 - E.outCubic(p)) * (hash(i * 7) - 0.5) * 0.8); og.scale(sc, sc);
      og.shadowColor = 'rgba(0,0,0,0.6)'; og.shadowBlur = 14; og.shadowOffsetY = 7;
      if (klasik) { og.lineWidth = 12; og.strokeStyle = '#1b1204'; og.strokeText(ch, -og.measureText(ch).width / 2, 0); }
      else {        // outline putih tebal + bayangan gelap lembut supaya tetap terbaca di peta terang
        og.lineWidth = 13; og.strokeStyle = 'rgba(10,14,26,0.55)'; og.strokeText(ch, -og.measureText(ch).width / 2, 3);
        og.shadowColor = 'transparent'; og.lineWidth = 10; og.strokeStyle = this.G.judul_garis || '#ffffff'; og.strokeText(ch, -og.measureText(ch).width / 2, 0);
      }
      og.shadowColor = 'transparent'; og.fillStyle = gr; og.fillText(ch, -og.measureText(ch).width / 2, 0);
      og.restore();
    });
    og.restore();
    // kilau menyapu huruf
    const sw = prog(t, tj + chars.length * 0.03 + 0.25, 0.55, E.inOutSine);
    if (sw > 0 && sw < 1) {
      og.save(); og.globalCompositeOperation = 'source-atop';
      const x = lerp(-200, W + 200, sw), lg = og.createLinearGradient(x - 120, 0, x + 120, 0);
      lg.addColorStop(0, 'rgba(255,255,255,0)'); lg.addColorStop(0.5, 'rgba(255,255,255,0.85)'); lg.addColorStop(1, 'rgba(255,255,255,0)');
      og.fillStyle = lg; og.fillRect(0, 0, W, 300); og.restore();
    }
    const fl = 3 * Math.sin((t - tj) * 1.6);
    this.g.drawImage(oc, 0, y - 150 + fl);
  }

  pil(t, a, p, tNext) {   // tNext: pil berikutnya di adegan yang sama -> pil ini keluar lebih dulu
    if (!p || p.t == null || t < p.t) return;
    const out = prog(t, tNext != null ? tNext - 0.2 : (p.sampai != null ? a.t0 + p.sampai : a.judul_sampai != null ? a.t0 + a.judul_sampai : this.akhir(a)) - 0.26, tNext != null ? 0.18 : 0.24, E.inCubic); if (out >= 1) return;
    const g = this.g, lt = t - p.t, col = warna(p.warna), y = p.y || (a.kartu ? 1150 : 1300);
    g.save(); g.font = '36px "TG Tebal"'; g.letterSpacing = '1px';
    const tw = g.measureText(p.teks).width, w = Math.min(W - 60, tw + 84), h = 80, k = Math.min(1, (W - 120) / tw);
    const sx = Math.max(0.02, spring(lt, 2.1, 0.4)), sy = clamp(lt / 0.07) * (1 + 0.18 * Math.exp(-lt * 7) * Math.sin(lt * 24));
    const sc = 1 - 0.25 * out;
    g.translate(540, y); g.scale(sc, sc); g.globalAlpha = 1 - out;
    // cincin denyut
    const rk = clamp(lt / 0.65);
    if (rk < 1) { g.save(); g.globalAlpha = (1 - rk) * 0.9; g.lineWidth = 5; g.strokeStyle = col; rrect(g, -w / 2 - 34 * rk, -h / 2 - 34 * rk, w + 68 * rk, h + 68 * rk, h); g.stroke(); g.restore(); }
    g.save(); g.scale(sx, sy);
    g.shadowColor = rgba(col, 0.8); g.shadowBlur = 34;
    const lg = g.createLinearGradient(0, -h / 2, 0, h / 2); lg.addColorStop(0, rgba(col, 1)); lg.addColorStop(1, gelap(col, 0.78));
    rrect(g, -w / 2, -h / 2, w, h, h / 2); g.fillStyle = lg; g.fill();
    g.shadowColor = 'transparent'; g.lineWidth = 4; g.strokeStyle = 'rgba(255,255,255,0.95)'; g.stroke();
    g.clip();
    const sw = prog(t, p.t + 0.32, 0.6, E.inOutSine);
    if (sw > 0 && sw < 1) { const x = lerp(-w, w, sw), sg = g.createLinearGradient(x - 90, 0, x + 90, 0); sg.addColorStop(0, 'rgba(255,255,255,0)'); sg.addColorStop(0.5, 'rgba(255,255,255,0.55)'); sg.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = sg; g.fillRect(-w / 2, -h / 2, w, h); }
    g.restore();
    const ta = clamp((sx - 0.55) / 0.35);
    if (ta > 0) { g.globalAlpha = ta * (1 - out); g.scale(k, k); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(0,0,0,0.35)'; g.fillText(p.teks, 0, 5); g.fillStyle = '#fff'; g.fillText(p.teks, 0, 2); }
    g.restore();
  }

  subtitle(t) {
    const g = this.g, size = this.subSize, y = this.G.subtitle_y || 1500;
    for (const c of this.chunks) {
      if (t < c.t0 || t > c.t1) continue;
      const ain = E.outCubic(clamp((t - c.t0) / 0.12)), aout = clamp((c.t1 - t) / 0.08), al = Math.min(ain, aout);
      g.save(); g.translate(540, y + (1 - ain) * 16); g.scale(c.sc * (0.94 + 0.06 * ain), c.sc * (0.94 + 0.06 * ain)); g.translate(-c.tw / 2, 0);
      g.globalAlpha = al; g.font = `${size}px "TG Tebal"`; g.textBaseline = 'middle'; g.lineJoin = 'round';
      if (this.G.subtitle_rapi) {      // huruf menghitam hanya di dalam kotak kuning, jadi tidak ada kata yang hilang sekejap
        let ai = -1; c.words.forEach((o, i) => { if (t >= o.t0 - 0.02) ai = i; });
        for (const o of c.words) { g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 8; g.shadowOffsetY = 3; g.lineWidth = 9; g.strokeStyle = '#0d0d0d'; g.strokeText(o.w, o.x, 0); g.shadowColor = 'transparent'; g.fillStyle = o.kunci ? '#ffd84a' : '#ffffff'; g.fillText(o.w, o.x, 0); }
        if (ai >= 0) { const o = c.words[ai], pv = c.words[Math.max(0, ai - 1)], k = ai === 0 ? 1 : E.outCubic(clamp((t - o.t0 + 0.02) / 0.09)), bx = lerp(pv.x, o.x, k), bw = lerp(pv.wd, o.wd, k), pop = ai === 0 ? Math.max(0.01, E.outBack(clamp((t - o.t0 + 0.02) / 0.16))) : 1;
          g.save(); g.save(); g.translate(bx + bw / 2, 2); g.scale(pop, pop); rrect(g, -bw / 2 - 9, -size * 0.62, bw + 18, size * 1.24, 13); g.fillStyle = '#ffd84a'; g.fill(); g.restore(); g.clip(); g.fillStyle = '#151515'; for (const q of new Set([pv, o])) g.fillText(q.w, q.x, 0); g.restore(); }
        g.restore(); continue;
      }
      // kata aktif + kotak kuning yang meluncur
      let ai = -1; c.words.forEach((o, i) => { if (t >= o.t0 - 0.02) ai = i; });
      if (ai >= 0) {
        const o = c.words[ai], pv = c.words[Math.max(0, ai - 1)], k = ai === 0 ? 1 : E.outCubic(clamp((t - o.t0 + 0.02) / 0.09));
        const bx = lerp(pv.x, o.x, k), bw = lerp(pv.wd, o.wd, k), pop = ai === 0 ? E.outBack(clamp((t - o.t0 + 0.02) / 0.16)) : 1;
        g.save(); g.translate(bx + bw / 2, 2); g.scale(pop, pop);
        g.shadowColor = 'rgba(0,0,0,0.4)'; g.shadowBlur = 10; g.shadowOffsetY = 4;
        rrect(g, -bw / 2 - 14, -size * 0.62, bw + 28, size * 1.24, 14); g.fillStyle = '#ffd84a'; g.fill(); g.restore();
      }
      c.words.forEach((o, i) => {
        const aktif = i === ai;
        g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = aktif ? 0 : 8; g.shadowOffsetY = aktif ? 0 : 3;
        if (!aktif) { g.lineWidth = 9; g.strokeStyle = '#0d0d0d'; g.strokeText(o.w, o.x, 0); g.shadowColor = 'transparent'; }
        g.fillStyle = aktif ? '#151515' : (o.kunci ? '#ffd84a' : '#ffffff');
        g.fillText(o.w, o.x, 0);
      });
      g.restore();
    }
  }

  polaroid(t) {   // foto lokasi: jatuh berputar masuk, selotip, judul tulisan tangan, kredit kecil; keluar melayang ke samping
    const g = this.g;
    for (const a of this.D.adegan) for (const [i, f] of (a.foto || []).entries()) {
      const img = this.foto[f.gambar], d = f.durasi ?? 3.2, lt = t - f.t; if (!img || lt < 0 || lt > d + 0.5) continue;
      const kin = spring(lt, 1.8, 0.48), kout = prog(t, f.t + d, 0.45, E.inCubic), sisi = f.sisi ?? (i % 2 ? 1 : -1);
      const w = f.lebar || 560, h = w * 0.78, x = (f.x ?? (540 + sisi * 120)) + kout * sisi * 900, y = (f.y ?? 620) + (1 - Math.min(1, kin)) * -260;
      const rot = (f.miring ?? sisi * -5) * Math.PI / 180 + (1 - Math.min(1, kin)) * sisi * 0.5 + kout * sisi * 0.6;
      g.save(); g.translate(x, y); g.rotate(rot); g.scale(0.85 + 0.15 * Math.min(1.1, kin), 0.85 + 0.15 * Math.min(1.1, kin)); g.globalAlpha = clamp(lt / 0.12) * (1 - kout);
      g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 30; g.shadowOffsetY = 14;
      g.fillStyle = '#fbf8f1'; g.fillRect(-w / 2 - 18, -h / 2 - 18, w + 36, h + 110); g.shadowColor = 'transparent';
      const ar = img.width / img.height, car = w / h; let sw = img.width, sh = img.height, sx = 0, sy = 0;
      if (ar > car) { sw = img.height * car; sx = (img.width - sw) / 2; } else { sh = img.width / car; sy = (img.height - sh) / 2; }
      const kb = 1 + 0.06 * clamp(lt / d);     // Ken Burns kecil
      g.save(); g.beginPath(); g.rect(-w / 2, -h / 2, w, h); g.clip();
      g.drawImage(img, sx, sy, sw, sh, -w / 2 * kb, -h / 2 * kb, w * kb, h * kb); g.restore();
      g.fillStyle = 'rgba(255,236,160,0.78)'; g.save(); g.translate(0, -h / 2 - 16); g.rotate(-0.06); g.fillRect(-70, -16, 140, 32); g.restore();   // selotip
      g.textAlign = 'center'; g.textBaseline = 'middle';
      g.font = '40px "TG Tebal"'; g.fillStyle = '#1d1d1d'; g.fillText(f.judul || '', 0, h / 2 + 44);
      if (f.kredit) { g.font = '17px "TG Semi"'; g.fillStyle = '#6b6b6b'; g.fillText(f.kredit, 0, h / 2 + 80); }
      g.restore();
    }
  }

  // kartu info lokasi (opsional, adegan.info = [{pemicu, nama, lokasi, nomor, warna, rating, ulasan, baris:[{ikon,teks}], cap, foto, kredit, durasi, y}])
  // masuk pegas dari bawah, kilau menyapu, nomor pin meletup, bintang jatuh berputar lalu MENANCAP satu per satu (percikan + riak),
  // angka rating & ulasan menghitung naik, chip info muncul bergantian, cap stempel menghantam (kartu bergetar); keluar meluncur ke samping
  info(tt) {
    const g = this.g;
    for (const a of this.D.adegan) for (const f of a.info || []) {
      const d = f.durasi ?? 4.6, lr = tt - f.t; if (lr < 0 || lr > d + 0.6) continue; const t = f.cepat ? f.t + lr * f.cepat : tt, lt = t - f.t;      // cepat: isi kartu muncul lebih cepat (kartu yang tampil singkat)
      const col = warna(f.warna || 'oranye'), img = f.foto ? this.foto[f.foto] : null;
      const kin = spring(lt, 1.6, 0.5), kout = prog(tt, f.t + d, 0.5, E.inCubic);
      const w = f.lebar || 960, pw = img ? 232 : 0, rows = Math.ceil((f.baris || []).length / 2), hasR = f.rating != null;
      const h = Math.max(img ? 272 : 0, 112 + (hasR ? 78 : 0) + rows * 62 + 20);
      const capT = f.t + 2.35, capHit = f.cap ? pulse(t - capT - 0.16, 0.35) : 0;
      const spg = f.masuk === 'samping' ? 1 - Math.min(1, kin) : 0, x0 = 540 - w / 2 + 8 * capHit * Math.sin(t * 90) - kout * 1150 + spg * 1150, y0 = (f.y ?? 1000) + (spg || f.masuk === 'samping' ? 0 : (1 - Math.min(1, kin)) * 560);      // masuk dari samping: tidak melintasi subtitle
      g.save(); g.globalAlpha = clamp(lt / 0.15) * (1 - kout);
      g.translate(540, y0 + h / 2); g.rotate((1 - Math.min(1, kin)) * 0.1 - kout * 0.12); g.translate(-540, -(y0 + h / 2));
      g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 40; g.shadowOffsetY = 18;
      rrect(g, x0, y0, w, h, 30); g.fillStyle = 'rgba(255,253,247,0.97)'; g.fill(); g.shadowColor = 'transparent';
      if (this.G.kaca) {      // kartu kaca buram: peta di belakangnya terlihat samar, tepi memantulkan cahaya
        const c = (this.kacaC ||= Object.assign(document.createElement('canvas'), { width: 90, height: 160 })), q = c.getContext('2d'); if (this.kacaT !== t) { q.filter = 'blur(2px) saturate(1.5)'; q.drawImage(this.kacaSumber || g.canvas, 0, 0, 90, 160); q.filter = 'none'; this.kacaT = t; }
        g.save(); rrect(g, x0, y0, w, h, 30); g.clip(); g.imageSmoothingQuality = 'high'; g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(c, 0, 0, 1080, 1920); g.restore(); const kg = g.createLinearGradient(x0, y0, x0 + w, y0 + h); kg.addColorStop(0, 'rgba(255,255,255,0.86)'); kg.addColorStop(0.5, 'rgba(255,255,255,0.74)'); kg.addColorStop(1, 'rgba(255,255,255,0.82)'); g.fillStyle = kg; g.fillRect(x0, y0, w, h); g.restore();
        rrect(g, x0 + 1.5, y0 + 1.5, w - 3, h - 3, 29); const kt = g.createLinearGradient(x0, y0, x0, y0 + h); kt.addColorStop(0, 'rgba(255,255,255,1)'); kt.addColorStop(1, 'rgba(255,255,255,0.35)'); g.lineWidth = 3; g.strokeStyle = kt; g.stroke();
      }
      g.save(); rrect(g, x0, y0, w, h, 30); g.clip();
      g.fillStyle = col; g.fillRect(x0, y0, 12, h);                                       // garis aksen kiri
      if (img) {
        const px = x0 + 26, py = y0 + 20, ph = h - 40, ar = img.width / img.height, car = pw / ph;
        let sw = img.width, sh = img.height, sx0 = 0, sy0 = 0;
        if (ar > car) { sw = img.height * car; sx0 = (img.width - sw) / 2; } else { sh = img.width / car; sy0 = (img.height - sh) / 2; }
        const kb = 1 + 0.08 * clamp(lt / d);
        g.save(); rrect(g, px, py, pw, ph, 20); g.clip();
        g.drawImage(img, sx0, sy0, sw, sh, px + pw / 2 - pw / 2 * kb, py + ph / 2 - ph / 2 * kb, pw * kb, ph * kb);
        if (f.kredit) { g.font = '15px "TG Semi"'; const kw = g.measureText(f.kredit).width + 18; rrect(g, px + pw / 2 - kw / 2, py + ph - 32, kw, 24, 12); g.fillStyle = 'rgba(8,12,20,0.72)'; g.fill();
          g.fillStyle = '#f2f5f8'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(f.kredit, px + pw / 2, py + ph - 19.5); }
        g.restore();
      }
      const sw2 = prog(t, f.t + 0.45, 0.7, E.inOutSine);                                // kilau menyapu
      if (sw2 > 0 && sw2 < 1) { const sx1 = x0 - 200 + sw2 * (w + 400), gr = g.createLinearGradient(sx1 - 120, 0, sx1 + 120, 0);
        gr.addColorStop(0, 'rgba(255,255,255,0)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(x0, y0, w, h); }
      g.restore();
      if (f.nomor != null) {                                                               // nomor pin meletup di pojok foto
        const k = spring(lt - 0.3, 2.2, 0.45), r = 34 * Math.max(0, Math.min(1.25, k)), bx = x0 + (img ? 34 : 50), by = y0 + (img ? 26 : 58);
        if (r > 0) { g.save(); g.shadowColor = 'rgba(0,0,0,0.35)'; g.shadowBlur = 12; g.fillStyle = col; g.beginPath(); g.arc(bx, by, r, 0, 7); g.fill();
          g.shadowColor = 'transparent'; g.lineWidth = 5; g.strokeStyle = '#fff'; g.stroke(); g.fillStyle = '#fff'; g.font = `${Math.round(r * 1.15)}px "TG Tebal"`;
          g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(String(f.nomor), bx, by + 2); g.restore(); }
      }
      const tx = x0 + (img ? pw + 54 : (f.nomor != null ? 104 : 44)), tw = x0 + w - 30 - tx;
      g.textAlign = 'left'; g.textBaseline = 'alphabetic';
      let fs = 44; g.font = `${fs}px "TG Tebal"`; while (g.measureText(f.nama || '').width > tw && fs > 28) { fs -= 2; g.font = `${fs}px "TG Tebal"`; }
      g.fillStyle = '#1b1b1b'; g.fillText(f.nama || '', tx, y0 + 64);
      if (f.lokasi) { g.font = '25px "TG Semi"'; g.fillStyle = '#6a6a6a'; g.fillText(f.lokasi, tx, y0 + 100); }
      let yy = y0 + 118;
      if (hasR) {                                                                          // rating: angka menghitung naik + bintang menancap
        const rv = Math.min(5, f.rating), cnt = rv * E.outCubic(prog(t, f.t + 0.5, 0.9));
        g.font = '58px "TG Tebal"'; g.fillStyle = '#1b1b1b'; g.fillText(cnt.toFixed(1).replace('.', ','), tx, yy + 56);
        const s0 = tx + 112, sz = 25;
        for (let i = 0; i < 5; i++) {
          const ti = f.t + 0.55 + i * 0.17, u = t - ti, cx = s0 + i * 58 + 25, cy = yy + 36, fill = clamp(rv - i);
          star(g, cx, cy, sz, '#d9d4c7', null, 1);
          if (u < 0 || fill <= 0) continue;
          const fall = clamp(u / 0.22), yS = cy - (1 - E.inCubic(fall)) * 260, rot = (1 - fall) * 5.5;
          const sq = u > 0.22 ? 1 + 0.45 * Math.exp(-(u - 0.22) * 10) * Math.sin((u - 0.22) * 34) : 1;
          g.save(); g.translate(cx, yS); g.rotate(rot); g.scale(1 / Math.sqrt(sq), sq); g.translate(-cx, -yS);
          star(g, cx, yS, sz * (1 + 0.3 * (1 - fall)), '#ffc21f', '#b77800', fill); g.restore();
          if (u > 0.22 && u < 0.8) {
            const v = (u - 0.22) / 0.58; g.save(); g.globalAlpha *= 1 - v; g.strokeStyle = '#ffb000'; g.lineWidth = 4;
            for (let p = 0; p < 8; p++) { const an = p / 8 * 6.283 + i; g.beginPath(); g.moveTo(cx + Math.cos(an) * (sz + 5 + v * 18), cy + Math.sin(an) * (sz + 5 + v * 18));
              g.lineTo(cx + Math.cos(an) * (sz + 14 + v * 40), cy + Math.sin(an) * (sz + 14 + v * 40)); g.stroke(); }
            g.lineWidth = 3; g.beginPath(); g.arc(cx, cy, sz + v * 30, 0, 7); g.stroke(); g.restore();
          }
        }
        if (f.ulasan != null) { const n = Math.round(f.ulasan * E.outCubic(prog(t, f.t + 0.7, 1.1)));
          g.font = '24px "TG Semi"'; g.fillStyle = '#6a6a6a'; g.fillText(`(${fmtRibu(n)})`, s0 + 296, yy + 46); }
        yy += 78;
      }
      (f.baris || []).forEach((b, j) => {                                                  // chip info muncul bergantian
        const k = spring(t - (f.t + 1.45 + j * 0.2), 2.4, 0.5); if (k <= 0) return;
        const cw = (tw - 14) / 2, cx = tx + (j % 2) * (cw + 14), cy = yy + Math.floor(j / 2) * 62;
        g.save(); g.translate(cx + cw / 2, cy + 25); g.scale(Math.min(1.15, k), Math.min(1.15, k)); g.translate(-(cx + cw / 2), -(cy + 25));
        rrect(g, cx, cy, cw, 50, 25); g.fillStyle = rgba(col, 0.14); g.fill(); g.lineWidth = 2.5; g.strokeStyle = rgba(col, 0.55); g.stroke();
        ikonInfo(g, b.ikon, cx + 30, cy + 25, col);
        g.font = '23px "TG Semi"'; g.fillStyle = '#262626'; g.textBaseline = 'middle';
        let tt = b.teks; while (g.measureText(tt).width > cw - 66 && tt.length > 4) tt = tt.slice(0, -2) + '…';
        g.fillText(tt, cx + 54, cy + 26); g.restore();
      });
      if (f.cap && t > capT) {                                                             // cap stempel menghantam
        const u = t - capT, k = clamp(u / 0.18), sc = 2.6 - 1.6 * E.outCubic(k), qx = x0 + w - 150, qy = y0 - 6 + (f.cap_y ?? 0);
        g.save(); g.translate(qx, qy); g.rotate(-0.18); g.scale(sc, sc); g.globalAlpha *= clamp(u / 0.08);
        g.font = '32px "TG Tebal"'; const cw = g.measureText(f.cap).width + 44;
        rrect(g, -cw / 2, -32, cw, 64, 12); g.fillStyle = 'rgba(255,253,247,0.92)'; g.fill();
        g.lineWidth = 6; g.strokeStyle = '#e0283c'; g.stroke(); g.lineWidth = 2.5; rrect(g, -cw / 2 + 9, -23, cw - 18, 46, 8); g.stroke();
        g.fillStyle = '#e0283c'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(f.cap, 0, 2); g.restore();
        if (u > 0.16 && u < 0.7) { const v = (u - 0.16) / 0.54; g.save(); g.globalAlpha *= (1 - v) * 0.8; g.fillStyle = '#e0283c';
          for (let p = 0; p < 12; p++) { const an = p / 12 * 6.283; g.beginPath(); g.arc(qx + Math.cos(an) * (80 + v * 90), qy + Math.sin(an) * (40 + v * 60), 4 * (1 - v) + 1, 0, 7); g.fill(); }
          g.restore(); }
      }
      g.restore();
    }
  }

  kembangApi(t) {   // ledakan cahaya (ornamen perayaan): adegan dengan kembang_api_t -> 7 ledakan bergiliran ±3,5 dtk
    const g = this.g, PAL = ['#ffd23f', '#ff4fa3', '#38e8ff', '#ffffff', '#7cff6b', '#ff8a3d'];
    for (const a of this.D.adegan) {
      const t0 = a.kembang_api_t; if (t0 == null || t < t0 || t > t0 + 6) continue;
      g.save(); g.globalCompositeOperation = 'lighter';
      for (let b = 0; b < 7; b++) {
        const tb = t0 + b * 0.5, lt = t - tb; if (lt < 0 || lt > 2.2) continue;
        const cx = 160 + hash(b * 3.1 + t0) * 760, cy = 260 + hash(b * 7.7 + t0) * 520, col = PAL[b % PAL.length];
        if (lt < 0.35) {        // roket naik
          const k = lt / 0.35, y = lerp(1500, cy, E.outCubic(k));
          g.globalAlpha = 0.9; g.fillStyle = '#fff6d0'; g.beginPath(); g.arc(cx, y, 5, 0, 7); g.fill();
          g.globalAlpha = 0.35; g.fillRect(cx - 1.5, y, 3, 120 * (1 - k)); continue;
        }
        const u = lt - 0.35, fade = Math.max(0, 1 - u / 1.85);
        if (u < 0.12) { const fl = g.createRadialGradient(cx, cy, 0, cx, cy, 260); fl.addColorStop(0, `rgba(255,255,255,${0.7 * (1 - u / 0.12)})`); fl.addColorStop(1, 'rgba(255,255,255,0)'); g.globalAlpha = 1; g.fillStyle = fl; g.fillRect(cx - 260, cy - 260, 520, 520); }
        g.shadowColor = col; g.shadowBlur = 18;
        for (let i = 0; i < 56; i++) {
          const an = i / 56 * Math.PI * 2 + hash(i + b * 13) * 0.15, sp = (560 + hash(i * 5.3 + b) * 260) * (b % 2 ? 1 : 0.85);
          const pos = uu => { const r = sp * (1 - Math.exp(-uu * 2.4)) / 2.4; return [cx + Math.cos(an) * r, cy + Math.sin(an) * r + 90 * uu * uu]; };
          const [x, y] = pos(u), [x0, y0] = pos(Math.max(0, u - 0.22));
          g.globalAlpha = fade * (0.7 + 0.3 * Math.sin(u * 28 + i)); g.strokeStyle = i % 4 ? col : '#ffffff'; g.lineWidth = 5;
          g.beginPath(); g.moveTo(x0, y0); g.lineTo(x, y); g.stroke();
          g.fillStyle = '#ffffff'; g.beginPath(); g.arc(x, y, 4.5, 0, 7); g.fill();
        }
      }
      g.restore();
    }
  }

  transisi(t) {   // kilat putih + bocoran cahaya oranye tiap ganti adegan
    const g = this.g, kt = this.D.gaya?.kilat_transisi ?? 1; if (!kt) return;
    for (const a of this.D.adegan) {
      if (a.i === 0) continue;
      const lt = t - a.t0 + 0.06; if (lt < 0 || lt > 0.8) continue;
      const fl = 0.42 * kt * Math.exp(-lt * 10) * clamp(lt / 0.03);
      if (fl > 0.01) { g.save(); g.globalAlpha = fl; g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); g.restore(); }
      const k = lt / 0.8, x = lerp(-300, W + 300, E.inOutSine(k)), y = lerp(H * 0.2, H * 0.75, k), r = 900;
      g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = 0.55 * kt * Math.sin(Math.PI * k);
      const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, 'rgba(255,170,60,0.9)'); gr.addColorStop(0.4, 'rgba(255,90,40,0.35)'); gr.addColorStop(1, 'rgba(255,60,20,0)');
      g.fillStyle = gr; g.fillRect(0, 0, W, H); g.restore();
    }
  }

  cta(t, F) {   // ajakan follow Lewat Sini Ajah: panel masuk, kursor mengetuk tombol, berubah "Mengikuti"
    const D = this.D, d = this.G.cta_durasi || 3.0, t0 = D.T - d; if (t < t0) return;
    const g = this.g, lt = t - t0, tap = 1.35;
    const kin = spring(lt, 1.6, 0.5), y = 1000 + (1 - clamp(kin)) * 420, al = clamp(lt / 0.15);
    g.save(); g.globalAlpha = al; g.translate(540, y);
    g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 40; g.shadowOffsetY = 14;
    rrect(g, -420, -170, 840, 340, 44); g.fillStyle = 'rgba(10,16,28,0.86)'; g.fill(); g.shadowColor = 'transparent';
    g.lineWidth = 3; const bg = g.createLinearGradient(-420, 0, 420, 0); bg.addColorStop(0, '#ff7a1a'); bg.addColorStop(1, '#ffcf4a'); g.strokeStyle = bg; g.stroke();
    // avatar
    if (this.logoAkun) {      // 3d.logo_akun: foto profil asli akun, bercincin seperti di Instagram
      g.save(); g.translate(-290, -48); const lg = g.createLinearGradient(-86, -86, 86, 86); lg.addColorStop(0, '#ff7a1a'); lg.addColorStop(1, '#ffcf4a'); g.beginPath(); g.arc(0, 0, 86, 0, Math.PI * 2); g.fillStyle = lg; g.fill(); g.beginPath(); g.arc(0, 0, 80, 0, Math.PI * 2); g.fillStyle = '#ffffff'; g.fill();
      g.beginPath(); g.arc(0, 0, 77, 0, Math.PI * 2); g.clip(); g.imageSmoothingQuality = 'high'; g.drawImage(this.logoAkun, -77, -77, 154, 154); g.restore();
    } else {
    g.save(); g.translate(-290, -48); g.beginPath(); g.arc(0, 0, 76, 0, Math.PI * 2); const ag = g.createLinearGradient(-76, -76, 76, 76); ag.addColorStop(0, '#ff7a1a'); ag.addColorStop(1, '#ffcf4a'); g.fillStyle = ag; g.fill();
    g.font = '50px "TG Tebal"'; g.fillStyle = '#1b1204'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('LSA', 0, 4); g.restore(); }
    g.textAlign = 'left'; g.textBaseline = 'middle';
    g.font = '30px "TG Semi"'; g.fillStyle = '#9fb3c8'; g.fillText('Jangan lupa follow', -184, -96);
    g.font = '50px "TG Tebal"'; g.fillStyle = '#ffffff'; g.fillText('Lewat Sini Ajah', -184, -44);
    g.font = '30px "TG Semi"'; g.fillStyle = '#ffcf4a'; g.fillText(D.akun || '@lewatsiniajah', -184, 6);
    // tombol
    const done = t >= t0 + tap, press = pulse(lt - tap, 0.25);
    g.save(); g.translate(0, 104); g.scale(1 - 0.08 * press, 1 - 0.08 * press);
    rrect(g, -380, -46, 760, 92, 46); g.fillStyle = done ? '#1f2937' : '#ff5a1f'; g.fill();
    if (done) { g.lineWidth = 3; g.strokeStyle = '#4ade80'; g.stroke(); }
    g.font = '40px "TG Tebal"'; g.textAlign = 'center'; g.fillStyle = '#fff'; g.fillText(done ? 'Mengikuti  ✓' : 'Follow', 0, 3);
    g.restore();
    // riak & percikan saat diketuk
    const rk = clamp((lt - tap) / 0.55);
    if (lt > tap && rk < 1) {
      g.save(); g.globalAlpha = 1 - rk; g.lineWidth = 6; g.strokeStyle = '#ffcf4a'; rrect(g, -380 - 40 * rk, 58 - 40 * rk, 760 + 80 * rk, 92 + 80 * rk, 46 + 40 * rk); g.stroke(); g.restore();
      for (let i = 0; i < 14; i++) {
        const an = i / 14 * Math.PI * 2 + hash(i) * 0.4, rr = 90 + 260 * E.outCubic(rk);
        g.save(); g.globalAlpha = 1 - rk; g.fillStyle = i % 2 ? '#ffcf4a' : '#ffffff';
        g.translate(Math.cos(an) * rr * 1.6, 104 + Math.sin(an) * rr * 0.7); g.rotate(an); g.fillRect(-9, -3, 18, 6); g.restore();
      }
    }
    // kursor tangan
    const ck = prog(lt, 0.45, 0.8, E.inOutCubic), cx = lerp(430, 150, ck), cy = lerp(520, 130, ck) + 12 * press;
    g.save(); g.translate(cx, cy); g.scale(1 - 0.12 * press, 1 - 0.12 * press); g.rotate(-0.35);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 64); g.lineTo(16, 50); g.lineTo(28, 76); g.lineTo(40, 70); g.lineTo(28, 45); g.lineTo(48, 45); g.closePath();
    g.fillStyle = '#ffffff'; g.fill(); g.lineWidth = 4; g.strokeStyle = '#111'; g.stroke(); g.restore();
    g.restore();
  }

  kredit(t, F) {
    const D = this.D, a = F.kreditA; if (!D.kredit || a <= 0.01) return;
    let s = D.kredit; if (F.neonA > 0.05 && !/OpenStreetMap/.test(s)) s += ' · Jalan © OpenStreetMap';
    if (F.neonA > 0.05) s += ' (OpenFreeMap)';
    this.teks(s, 540, 1880, { font: '19px "TG Semi"', fill: '#e6edf3', alpha: 0.8 * a, shadowBlur: 6 });
  }
}

// foto profil @lewatsiniajah (150x150, dari halaman Instagram publiknya, atas permintaan pemilik akun)
const LOGO_AKUN = 'data:image/jpeg;base64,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';
