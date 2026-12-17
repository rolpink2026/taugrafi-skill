// Alat bantu: easing, pegas, noise, acak berbiji. Semua murni fungsi waktu (deterministik).
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a, b, k) => a + (b - a) * k;
export const smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
export const E = {
  lin: k => k,
  inOutSine: k => -(Math.cos(Math.PI * k) - 1) / 2,
  inOutCubic: k => k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
  inOutQuint: k => k < 0.5 ? 16 * k ** 5 : 1 - Math.pow(-2 * k + 2, 5) / 2,
  outCubic: k => 1 - Math.pow(1 - k, 3),
  outQuart: k => 1 - Math.pow(1 - k, 4),
  outExpo: k => k >= 1 ? 1 : 1 - Math.pow(2, -10 * k),
  inOutExpo: k => k <= 0 ? 0 : k >= 1 ? 1 : k < 0.5 ? Math.pow(2, 20 * k - 10) / 2 : (2 - Math.pow(2, -20 * k + 10)) / 2,
  inCubic: k => k * k * k,
  outBack: (k, s = 1.70158) => 1 + (s + 1) * Math.pow(k - 1, 3) + s * Math.pow(k - 1, 2),
  outElastic: k => k <= 0 ? 0 : k >= 1 ? 1 : Math.pow(2, -10 * k) * Math.sin((k * 10 - 0.75) * (2 * Math.PI) / 3) + 1,
  outBounce: k => {
    const n = 7.5625, d = 2.75;
    if (k < 1 / d) return n * k * k;
    if (k < 2 / d) return n * (k -= 1.5 / d) * k + 0.75;
    if (k < 2.5 / d) return n * (k -= 2.25 / d) * k + 0.9375;
    return n * (k -= 2.625 / d) * k + 0.984375;
  },
};
// progres 0..1 dari t antara a..a+d dengan easing
export const prog = (t, a, d, ease = E.lin) => ease(clamp((t - a) / d));
// pegas teredam: 0 -> 1 dengan overshoot (frekuensi f Hz, redaman z)
export function spring(t, f = 2.2, z = 0.42) {
  if (t <= 0) return 0;
  const w = 2 * Math.PI * f, wd = w * Math.sqrt(1 - z * z);
  return 1 - Math.exp(-z * w * t) * (Math.cos(wd * t) + (z * w / wd) * Math.sin(wd * t));
}
// denyut tunggal yang meluruh (untuk hentakan kamera / kilau)
export const pulse = (t, d = 0.6) => t < 0 || t > d ? 0 : Math.sin(Math.PI * t / d) * Math.exp(-2.5 * t / d);
export function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
export function rng(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return ((s >>> 0) % 1e9) / 1e9; }; }
export function vnoise(x) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i), hash(i + 1), u) * 2 - 1; }
export const fbm1 = x => vnoise(x) * 0.6 + vnoise(x * 2.1 + 7.3) * 0.3 + vnoise(x * 4.3 + 1.7) * 0.1;
export function deg(d) { return d * Math.PI / 180; }
export const WARNA = {
  oranye: '#f26b1d', hijau: '#16a34a', biru: '#1e6fe8', merah: '#e11d48', kuning: '#f5b400',
  ungu: '#8b3fd9', tosca: '#0fb5ae', pink: '#ec4899', emas: '#f7b733', putih: '#ffffff',
};
export const warna = w => WARNA[w] || w || '#f26b1d';
export function hexRGB(h) { const n = parseInt(h.replace('#', ''), 16); return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; }
