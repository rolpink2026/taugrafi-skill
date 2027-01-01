// Argo ongkos berjalan (opsional, popup jenis "argo"): papan kecil di atas layar, totalnya bertambah tiap naik kendaraan.
// {"jenis": "argo", "pemicu": 0.3, "durasi": 60, "y": 232, "judul": "TOTAL ONGKOS", "isi": [{"pemicu": 2.1, "tambah": 74000, "teks": "KA BENGAWAN"}, ...]}
// Satu popup boleh melintasi banyak adegan; "pemicu" di isi dihitung dari adegan tempat popup ini ditulis.
import { clamp, spring, E } from './util.js';
const rupiah = v => 'Rp' + String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
const kotak = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
export function argo(g, t, p) {
  const lt = t - p.t, d = p.durasi ?? 10; if (lt < 0 || lt > d + 0.3) return;
  const k = Math.min(1.08, spring(lt, 2.2, 0.62)), al = clamp((d + 0.3 - lt) / 0.3), I = p.isi || [], fs = p.fs ?? 62; if (k <= 0.02) return;
  let n = -1; for (let i = 0; i < I.length; i++) if (t >= I[i].t) n = i;
  let total = 0; for (let i = 0; i <= n; i++) total += I[i].tambah * (i === n ? E.outCubic(clamp((t - I[i].t) / 0.7)) : 1);
  const u = n >= 0 ? t - I[n].t : 9, hentak = 1 + 0.10 * Math.exp(-u * 7) * Math.cos(u * 22) * (u < 1 ? 1 : 0), x = p.x ?? 540, w = p.w ?? 700, h = 118, y = p.y ?? 232;
  g.save(); g.globalAlpha = al; g.translate(x, y - (1 - Math.min(1, k)) * 220); g.scale(hentak, hentak);
  g.shadowColor = 'rgba(0,0,0,0.55)'; g.shadowBlur = 26; g.shadowOffsetY = 10; kotak(g, -w / 2, -h / 2, w, h, 30); const gr = g.createLinearGradient(0, -h / 2, 0, h / 2); gr.addColorStop(0, 'rgba(24,31,46,0.94)'); gr.addColorStop(1, 'rgba(10,14,24,0.94)'); g.fillStyle = gr; g.fill(); g.shadowColor = 'transparent';
  g.lineWidth = 3; g.strokeStyle = u < 0.9 ? `rgba(255,214,79,${1 - 0.6 * clamp(u / 0.9)})` : 'rgba(255,214,79,0.4)'; g.stroke();
  // koin
  const kx = -w / 2 + 62, r = 37, pu = u < 0.7 ? Math.cos(u / 0.7 * Math.PI * 2) : 1; g.save(); g.translate(kx, 0); g.scale(Math.max(0.12, Math.abs(pu)), 1); g.beginPath(); g.arc(0, 0, r, 0, 7); g.fillStyle = '#ffce3a'; g.fill(); g.lineWidth = 5; g.strokeStyle = '#b97a06'; g.stroke(); g.beginPath(); g.arc(0, 0, r - 9, 0, 7); g.lineWidth = 2.5; g.strokeStyle = 'rgba(185,122,6,0.7)'; g.stroke(); g.fillStyle = '#7a4d00'; g.font = '30px "TG Tebal"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('Rp', 0, 2); g.restore();
  g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#ffd64f'; g.font = '24px "TG Tebal"'; g.fillText(p.judul || 'TOTAL ONGKOS', -w / 2 + 116, -23); g.fillStyle = '#c9d4e4'; g.font = '23px "TG Semi"'; g.fillText(n >= 0 ? I[n].teks || '' : p.awal || '', -w / 2 + 116, 12);
  g.textAlign = 'right'; g.fillStyle = '#ffffff'; g.font = `${fs}px "TG Tebal"`; g.fillText(rupiah(total), w / 2 - 30, -6);
  // jejak perjalanan: satu titik tiap kendaraan
  const m = I.length, x0 = -w / 2 + 118, x1 = w / 2 - 32; if (m > 1) { const px = i => x0 + (x1 - x0) * i / (m - 1), f = n < 0 ? 0 : n - 1 + E.outCubic(clamp(u / 0.6)); g.lineWidth = 5; g.lineCap = 'round'; g.strokeStyle = 'rgba(255,255,255,0.18)'; g.beginPath(); g.moveTo(x0, 40); g.lineTo(x1, 40); g.stroke(); if (n > 0) { g.strokeStyle = '#ffd64f'; g.beginPath(); g.moveTo(x0, 40); g.lineTo(px(Math.max(0, f)), 40); g.stroke(); } for (let i = 0; i < m; i++) { g.beginPath(); g.arc(px(i), 40, i === n ? 8 : 5.5, 0, 7); g.fillStyle = i <= n ? '#ffd64f' : '#5b677a'; g.fill(); } }
  g.restore();
  if (n >= 0 && u < 1.25) { const a = clamp(u / 0.12) * clamp((1.25 - u) / 0.35), yy = y + 104 - 20 * E.outCubic(clamp(u / 0.5)); g.save(); g.globalAlpha = a; g.translate(x + w / 2 - 96, yy); g.scale(Math.min(1.12, spring(u, 3, 0.5)), Math.min(1.12, spring(u, 3, 0.5))); g.font = '34px "TG Tebal"'; const s = '+' + rupiah(I[n].tambah), lw = g.measureText(s).width + 36; kotak(g, -lw / 2, -27, lw, 54, 27); g.fillStyle = '#18a957'; g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 14; g.shadowOffsetY = 5; g.fill(); g.shadowColor = 'transparent'; g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, 2); g.restore(); }
}
