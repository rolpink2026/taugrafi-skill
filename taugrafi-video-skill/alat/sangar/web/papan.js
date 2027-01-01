// Papan nama jalan menancap di jalannya (opsional, popup jenis "papan"): plat biru P + plat hijau nama jalan, berdiri di titik lon/lat pada peta.
// "isi": [{"teks": "KRANGGAN", "lon", "lat", "pemicu", "tinggi": 120, "dx": 0}], "durasi" dari pemicu popup, "fs": 34
import { clamp, spring } from './util.js';
const kotak = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
export function papan(g, t, F, p) {
  const akhir = p.t + (p.durasi ?? 4), fs = p.fs ?? 34;
  const L = (p.isi || []).filter(q => q.p3 && t >= q.t && t < akhir + 0.3).map(q => ({ q, s: F.proj(q.p3) })).filter(o => o.s.on).sort((a, b) => a.s.y - b.s.y);      // yang jauh digambar dulu
  for (const { q, s } of L) {
    const lt = t - q.t, k = Math.min(1.14, spring(lt, 2.4, 0.5)) * (1 - clamp((t - akhir) / 0.25)); if (k <= 0.02) continue;
    const T = (q.tinggi ?? 120) * Math.min(1, k); g.save(); g.translate(s.x, s.y);
    const d = g.createRadialGradient(0, 0, 0, 0, 0, 34); d.addColorStop(0, 'rgba(255,255,255,0.95)'); d.addColorStop(0.3, 'rgba(255,236,140,0.6)'); d.addColorStop(1, 'rgba(255,236,140,0)'); g.save(); g.scale(1, 0.55); g.fillStyle = d; g.beginPath(); g.arc(0, 0, 34, 0, 7); g.fill(); g.restore();
    g.strokeStyle = 'rgba(8,12,18,0.55)'; g.lineWidth = 11; g.lineCap = 'round'; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -T); g.stroke(); g.strokeStyle = '#eef2f5'; g.lineWidth = 6; g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -T); g.stroke();
    g.translate(q.dx ?? 0, -T); g.scale(k, k); g.rotate(0.10 * Math.exp(-lt * 5) * Math.sin(lt * 17));
    g.font = `${fs}px "TG Tebal"`; const w = g.measureText(q.teks).width, h = fs * 1.72, b = h, W = b + w + fs * 1.15, x = -W / 2;
    g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 16; g.shadowOffsetY = 7; kotak(g, x, -h, W, h, 11); g.fillStyle = '#ffffff'; g.fill(); g.shadowColor = 'transparent';
    kotak(g, x + 5, -h + 5, W - 10, h - 10, 7); g.fillStyle = '#0b7a3c'; g.fill(); kotak(g, x + 5, -h + 5, b - 7, h - 10, 7); g.fillStyle = '#1560c9'; g.fill();
    g.fillStyle = '#ffffff'; g.textBaseline = 'middle'; g.textAlign = 'center'; g.fillText('P', x + 5 + (b - 7) / 2, -h / 2 + fs * 0.06); g.textAlign = 'left'; g.fillText(q.teks, x + b + fs * 0.35, -h / 2 + fs * 0.06); g.restore();
  }
}
