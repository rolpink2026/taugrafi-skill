// Liputan (opsional, popup jenis "liputan"): potongan video asli memenuhi bagian atas layar, di bawahnya satu panel tenang berisi nama, rute, harga, dan total.
// {"jenis": "liputan", "pemicu": 0.1, "durasi": 4.2, "tinggi": 1250, "isi": [{"video": {...}, "pemicu": 0.1}, ...], "kredit": "VIDEO: @akun",
//  "panel": {"nomor": 1, "nama": "KA Bengawan", "rute": "Lempuyangan ke Pasar Senen", "harga": "Rp74.000", "harga_pemicu": 3.6, "total": [0, 74000], "warna": "oranye"}}
// Potongan berganti dengan potong langsung (seperti liputan), bukan kartu yang menghantam layar. Tanpa "panel" = video selayar dengan gradasi bawah untuk subtitle.
import { clamp, E, warna } from './util.js';
const W = 1080, H = 1920, rupiah = v => 'Rp' + String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
export function liputan(g, t, p, img) {
  const d = p.durasi ?? 4, lt = t - p.t, akhir = p.t + d; if (lt < 0 || lt > d) return;
  const a = p.langsung ? 1 : E.outCubic(clamp(lt / 0.22)), b = p.langsung_habis ? 0 : E.inCubic(clamp((t - akhir + 0.22) / 0.22)), al = a * (1 - b), T = p.tinggi ?? 1250, I = p.isi || []; let n = 0; for (let i = 0; i < I.length; i++) if (t >= I[i].t) n = i;
  const q = I[n], v = q?.video, im = v ? img[v.lembar] : q?.gambar && img[q.gambar]; g.save(); g.globalAlpha = al; g.fillStyle = '#071226'; g.fillRect(0, 0, W, H);
  if (im) {
    const u = t - q.t, kl = v ? v.kolom : 1, w = im.width / kl, h = im.height / (v ? v.baris : 1), i = v ? Math.min(v.n - 1, Math.floor(Math.max(0, u) * v.fps)) : 0, z = 1.0 + 0.035 * Math.exp(-u * 7) + (v ? 0.012 : 0.05) * u, sk = Math.max(W / w, T / h) * z, dw = w * sk, dh = h * sk, x = (W - dw) * (q.fokus_x ?? 0.5), y = (T - dh) * (q.fokus ?? 0.5);      // foto ("gambar") ikut mendekat pelan
    g.save(); g.beginPath(); g.rect(0, 0, W, T); g.clip(); g.imageSmoothingQuality = 'high'; g.drawImage(im, (i % kl) * w, Math.floor(i / kl) * h, w, h, x, y, dw, dh);
    const s = g.createLinearGradient(0, 0, 0, 560); s.addColorStop(0, 'rgba(4,10,22,0.50)'); s.addColorStop(1, 'rgba(4,10,22,0)'); g.fillStyle = s; g.fillRect(0, 0, W, 560);
    const s2 = g.createLinearGradient(0, T - 190, 0, T); s2.addColorStop(0, 'rgba(7,18,38,0)'); s2.addColorStop(1, 'rgba(7,18,38,1)'); g.fillStyle = s2; g.fillRect(0, T - 190, W, 191); g.restore();
  }
  const kr = q?.kredit || p.kredit; if (kr) { g.font = '21px "TG Semi"'; g.textAlign = 'right'; g.textBaseline = 'middle'; g.fillStyle = 'rgba(255,255,255,0.78)'; g.shadowColor = 'rgba(0,0,0,0.8)'; g.shadowBlur = 8; g.fillText(kr, W - 44, T - 118); g.shadowColor = 'transparent'; }
  const P = p.panel; if (P) {
    const c = warna(P.warna || 'emas'), m = E.outCubic(clamp((lt - 0.05) / 0.35)), y = T - 26 + (1 - m) * 40; g.globalAlpha = al * m; g.textBaseline = 'middle'; let x = 60;
    if (P.nomor != null) { g.beginPath(); g.arc(x + 42, y, 42, 0, 7); g.fillStyle = c; g.fill(); g.fillStyle = '#fff'; g.font = '46px "TG Tebal"'; g.textAlign = 'center'; g.fillText(P.nomor, x + 42, y + 3); x += 108; }
    g.textAlign = 'left'; g.fillStyle = '#ffffff'; g.font = '50px "TG Tebal"'; g.fillText(P.nama, x, y - 17); g.fillStyle = '#b9c8de'; g.font = '30px "TG Semi"'; g.fillText(P.rute || '', x, y + 30);
    const hp = P.harga_t ?? p.t + 0.4, uh = t - hp; if (P.harga && uh > 0) {      // harga muncul saat diucapkan, totalnya ikut bertambah
      const k = E.outBack(clamp(uh / 0.35)), yy = T + 128, tot = P.total || [0, 0], tb = P.tambahan, ut = tb ? t - tb.t : -1, isi = ut > 0 && tb.total ? tb.total[0] + (tb.total[1] - tb.total[0]) * E.outCubic(clamp(ut / 0.7)) : tot[0] + (tot[1] - tot[0]) * E.outCubic(clamp(uh / 0.7)); g.globalAlpha = al * clamp(uh / 0.12);
      g.save(); g.translate(60, yy); g.scale(k, k); g.fillStyle = '#ffd84a'; g.font = '92px "TG Tebal"'; g.fillText(P.harga, 0, 0); g.restore();
      g.textAlign = 'right'; g.fillStyle = '#8fa3c0'; g.font = '25px "TG Tebal"'; g.fillText('TOTAL SEMENTARA', W - 60, yy - 27); g.fillStyle = '#ffffff'; g.font = '50px "TG Tebal"'; g.fillText(rupiah(isi), W - 60, yy + 20);
      if (ut > 0) { g.globalAlpha = al * clamp(ut / 0.2); g.textAlign = 'left'; g.fillStyle = '#ffffff'; g.font = '29px "TG Semi"'; g.fillText(tb.teks, 62, yy + 70 + 8 * (1 - E.outCubic(clamp(ut / 0.3)))); }      // biaya tambahan di bawah harga, totalnya ikut naik
    }
  }
  g.restore();
}
