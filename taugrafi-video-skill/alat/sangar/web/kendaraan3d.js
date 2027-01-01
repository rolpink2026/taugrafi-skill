// Kendaraan 3D yang berjalan di ujung garis rute (opsional, gaya Bumi 3D): kereta bergerbong yang menikung mengikuti rel, kapal, feri, bus.
// Pakai: peta.kendaraan = [{"jenis": "kereta", "warna": "ka", "t0": 6.1, "t1": 9.4, "titik": [[lon,lat], ...], "ekor": [[lon,lat], ...], "ukuran": 0.085, "gerbong": 4}]
//   titik  = letak kepala kendaraan, dibagi rata menurut WAKTU dari t0 sampai t1 (sama dengan ujung garis rutenya)
//   ekor   = jalur di belakang titik awal, supaya gerbong belakang ikut menikung sebelum berangkat
//   ukuran = panjang satu badan, bagian dari jarak kamera (ukurannya tetap di layar pada semua ketinggian); boleh [[detik, ukuran], ...]
//   muncul/hilang = detik mulai tampil / selesai tampil (bawaan t0 - 0,3 dan t1 + 0,3)
import * as THREE from 'three';
import { clamp, E, smooth } from './util.js';

const lin = h => new THREE.Color().setStyle(h, THREE.SRGBColorSpace);
const bahan = (h, o = {}) => new THREE.MeshStandardMaterial({ color: lin(h), roughness: 0.42, metalness: 0.05, transparent: true, emissive: lin(h), emissiveIntensity: 0.16, ...o });      // sedikit cahaya sendiri: sisi yang membelakangi matahari tidak gelap
const KACA = () => bahan('#16263c', { roughness: 0.12, metalness: 0.35, emissive: lin('#20456e'), emissiveIntensity: 0.35 });

// penampang samping (maju = +z) ditarik selebar badan, tepinya dibulatkan
function tarik(P, lebar, tepi = 0.02) {
  const s = new THREE.Shape(P.map(p => new THREE.Vector2(p[0], p[1]))), g = new THREE.ExtrudeGeometry(s, { depth: Math.max(0.001, lebar - 2 * tepi), bevelEnabled: true, bevelThickness: tepi, bevelSize: tepi, bevelSegments: 4, steps: 1, curveSegments: 10 });
  g.translate(0, 0, -(lebar - 2 * tepi) / 2); g.rotateY(-Math.PI / 2); return g;
}
const kotak = (w, h, d, x, y, z) => { const g = new THREE.BoxGeometry(w, h, d); g.translate(x, y, z); return g; };
const mesh = (G, g, m) => { const o = new THREE.Mesh(g, m); o.frustumCulled = false; o.renderOrder = 12; G.add(o); return o; };

// warna: badan, garis utama, garis kedua, hidung, atap
export const CAT = {
  ka: { badan: '#f2f4f7', garis: '#f26a21', garis2: '#21409a', hidung: '#f2f4f7', atap: '#b9c0c9', lancip: 0.10 },
  krl: { badan: '#dfe4ea', garis: '#d8232a', garis2: '#f7b500', hidung: '#c9222a', atap: '#9aa3ad', lancip: 0.05 },
  mrt: { badan: '#eef1f4', garis: '#d42e2e', garis2: '#1d1f24', hidung: '#16181c', atap: '#c4cbd3', lancip: 0.07 },
  tebrau: { badan: '#d9dde3', garis: '#1f3f95', garis2: '#f5c518', hidung: '#1f3f95', atap: '#9aa3ad', lancip: 0.06 },
  ets: { badan: '#f4f6f8', garis: '#f6c40e', garis2: '#1c3f94', hidung: '#f6c40e', atap: '#c4cbd3', lancip: 0.30 },
  thai: { badan: '#dfe2e8', garis: '#6b2fa0', garis2: '#d4a72c', hidung: '#6b2fa0', atap: '#a9afb9', lancip: 0.08 },
};

function gerbong(c, kepala) {      // panjang 1, lebar 0,27, tinggi 0,33
  const G = new THREE.Group(), L = 0.48, W = 0.27, y0 = 0.055, y1 = 0.33, n = kepala ? c.lancip : 0, B = bahan(c.badan), A = bahan(c.atap, { roughness: 0.7 }), K = KACA(), R1 = bahan(c.garis), R2 = bahan(c.garis2), H = bahan(c.hidung), D = bahan('#22262c', { roughness: 0.9 });
  const P = kepala ? [[-L, y0], [L, y0], [L, y0 + 0.05], [L - n * 0.45, y0 + 0.135], [L - n, y1 - 0.015], [L - n - 0.03, y1], [-L, y1]] : [[-L, y0], [L, y0], [L, y1], [-L, y1]];
  mesh(G, tarik(P, W, 0.018), B);
  mesh(G, tarik([[-L + 0.02, y1 + 0.004], [L - n - 0.05, y1 + 0.004], [L - n - 0.07, y1 + 0.032], [-L + 0.04, y1 + 0.032]], W * 0.74, 0.01), A);      // atap
  for (const z of kepala ? [-0.26, 0.02] : [-0.27, 0, 0.27]) mesh(G, kotak(W * 0.42, 0.026, 0.13, 0, y1 + 0.052, z), A);      // pendingin udara
  const x = W / 2 + 0.003, kaca = (y1 - y0) * 0.30, yk = y0 + (y1 - y0) * 0.70, zk = kepala ? [-L + 0.05, L - n - 0.10] : [-L + 0.05, L - 0.05], m = kepala ? 5 : 6, pj = (zk[1] - zk[0]) / m;
  for (const s of [1, -1]) {
    for (let i = 0; i < m; i++) mesh(G, kotak(0.007, kaca, pj * 0.80, s * x, yk, zk[0] + pj * (i + 0.5)), K);
    mesh(G, kotak(0.006, 0.058, 2 * L - n * 0.7, s * x, y0 + 0.088, -n * 0.35), R1); mesh(G, kotak(0.006, 0.024, 2 * L - n * 0.4, s * x, y0 + 0.040, -n * 0.2), R2);
  }
  for (const z of [-0.30, 0.30]) { mesh(G, kotak(W * 0.80, 0.055, 0.20, 0, 0.030, z), D); }      // bogi
  if (kepala) {      // hidung: kaca depan, warna muka, lampu
    const a = Math.atan2(n * 0.55, y1 - 0.015 - y0 - 0.135), h = Math.hypot(n * 0.55, y1 - y0 - 0.15), g = new THREE.BoxGeometry(W * 0.80, h * 0.74, 0.012); g.rotateX(-a); g.translate(0, (y0 + 0.135 + y1 - 0.015) / 2 + 0.004, L - n * 0.725 + 0.018); mesh(G, g, K);
    mesh(G, kotak(W * 0.92, 0.055, 0.012, 0, y0 + 0.036, L + 0.016), H); for (const s of [1, -1]) mesh(G, kotak(0.045, 0.026, 0.014, s * W * 0.33, y0 + 0.056, L + 0.022), bahan('#fff6d8', { emissive: lin('#fff1c0'), emissiveIntensity: 2.4 }));
  } else mesh(G, kotak(W * 0.52, 0.20, 0.10, 0, y0 + 0.13, L + 0.02), D);      // sambungan antargerbong
  return G;
}
function lambung(P, t0, t1, susut = 0.90) {      // P: setengah garis tepi geladak [z, x] dari buritan ke haluan; lambung mengecil ke bawah
  const Q = [...P, ...P.slice(0, -1).reverse().map(([z, x]) => [z, -x])], n = Q.length, V = [], I = []; for (const [y, k] of [[t0, susut], [t1, 1]]) for (const [z, x] of Q) V.push(x * k, y, z * (k * 0.5 + 0.5));
  for (let i = 0; i < n; i++) { const j = (i + 1) % n; I.push(i, j, n + j, i, n + j, n + i); } const c = V.length / 3; V.push(0, t1, 0); for (let i = 0; i < n; i++) I.push(n + i, n + (i + 1) % n, c);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setIndex(I); const f = g.toNonIndexed(); f.computeVertexNormals(); return f;
}
function kapal(w) {      // kapal penumpang besar: lambung, garis air, bangunan bertingkat, cerobong
  const G = new THREE.Group(), B = bahan('#f5f7fa', { side: THREE.DoubleSide }), N = bahan(w?.lambung || '#1d4f9e', { side: THREE.DoubleSide }), M = bahan('#b3262b', { side: THREE.DoubleSide }), K = KACA(), T = bahan('#d9b38a', { roughness: 0.8 });
  const P = [[-0.50, 0.075], [-0.47, 0.085], [0.12, 0.088], [0.30, 0.070], [0.42, 0.036], [0.52, 0]];
  mesh(G, lambung(P.map(([z, x]) => [z * 0.985, x * 0.95]), -0.01, 0.022, 0.92), M); mesh(G, lambung(P, 0.020, 0.088, 0.93), N); mesh(G, lambung(P.map(([z, x]) => [z, x * 1.005]), 0.088, 0.104, 1), B);
  mesh(G, kotak(0.13, 0.002, 0.70, 0, 0.106, -0.10), T);
  for (const [lb, y, z0, z1] of [[0.150, 0.106, -0.42, 0.24], [0.138, 0.142, -0.40, 0.21], [0.124, 0.178, -0.33, 0.18], [0.112, 0.214, -0.10, 0.15]]) {
    mesh(G, tarik([[z0, y], [z1, y], [z1 - 0.018, y + 0.034], [z0 + 0.008, y + 0.034]], lb, 0.005), B); for (const s of [1, -1]) mesh(G, kotak(0.004, 0.013, (z1 - z0) * 0.90, s * (lb / 2 + 0.003), y + 0.019, (z0 + z1) / 2), K);
  }
  mesh(G, kotak(0.100, 0.018, 0.006, 0, 0.236, 0.146), K);
  mesh(G, tarik([[-0.27, 0.212], [-0.15, 0.212], [-0.165, 0.300], [-0.262, 0.300]], 0.060, 0.008), bahan(w?.cerobong || '#1d4f9e')); mesh(G, kotak(0.068, 0.020, 0.100, 0, 0.276, -0.212), bahan('#f2f4f7')); mesh(G, kotak(0.006, 0.090, 0.006, 0, 0.290, 0.06), B);
  for (const s of [1, -1]) for (let i = 0; i < 4; i++) mesh(G, kotak(0.016, 0.016, 0.055, s * 0.080, 0.150, -0.34 + i * 0.13), bahan('#f26a21'));      // sekoci
  return G;
}
function feri(w) {      // feri cepat: lambung lancip, kabin berkaca, atap
  const G = new THREE.Group(), B = bahan('#f5f7fa', { side: THREE.DoubleSide }), N = bahan(w?.lambung || '#f6c40e', { side: THREE.DoubleSide }), N2 = bahan(w?.garis || '#1c3f94', { side: THREE.DoubleSide }), K = KACA(), P = [[-0.48, 0.115], [0.10, 0.122], [0.32, 0.086], [0.52, 0]];
  mesh(G, lambung(P.map(([z, x]) => [z * 0.98, x * 0.94]), -0.01, 0.045, 0.90), N2); mesh(G, lambung(P, 0.045, 0.115, 0.95), N); mesh(G, lambung(P, 0.115, 0.128, 1), B);
  mesh(G, tarik([[-0.44, 0.128], [0.27, 0.128], [0.16, 0.222], [-0.43, 0.222]], 0.205, 0.012), B); mesh(G, tarik([[-0.36, 0.224], [0.11, 0.224], [0.05, 0.292], [-0.34, 0.292]], 0.165, 0.010), B);
  for (const s of [1, -1]) { mesh(G, kotak(0.006, 0.040, 0.56, s * 0.106, 0.180, -0.13), K); mesh(G, kotak(0.006, 0.028, 0.36, s * 0.0855, 0.262, -0.14), K); mesh(G, kotak(0.006, 0.013, 0.58, s * 0.106, 0.143, -0.13), N2); }
  const g = new THREE.BoxGeometry(0.150, 0.046, 0.006); g.rotateX(-0.72); g.translate(0, 0.262, 0.088); mesh(G, g, K); mesh(G, kotak(0.006, 0.085, 0.006, 0, 0.335, -0.10), B); mesh(G, kotak(0.050, 0.010, 0.012, 0, 0.345, -0.10), B);
  return G;
}
function bus(w) {
  const G = new THREE.Group(), B = bahan(w?.badan || '#1aa7dc'), P2 = bahan(w?.garis || '#f4f6f8'), K = KACA(), D = bahan('#1b1e23', { roughness: 0.9 }), W = 0.31;
  mesh(G, tarik([[-0.48, 0.07], [0.48, 0.07], [0.48, 0.24], [0.455, 0.405], [-0.47, 0.405]], W, 0.022), B); mesh(G, kotak(W * 0.80, 0.030, 0.74, 0, 0.435, -0.05), P2);
  for (const s of [1, -1]) { mesh(G, kotak(0.006, 0.125, 0.84, s * (W / 2 + 0.003), 0.305, -0.02), K); mesh(G, kotak(0.006, 0.030, 0.94, s * (W / 2 + 0.003), 0.145, 0), P2); for (const z of [-0.29, 0.29]) { const g = new THREE.CylinderGeometry(0.068, 0.068, 0.05, 20); g.rotateZ(Math.PI / 2); g.translate(s * (W / 2 - 0.012), 0.066, z); mesh(G, g, D); } for (const z of [-0.30, -0.10, 0.10, 0.30]) mesh(G, kotak(0.008, 0.130, 0.012, s * (W / 2 + 0.004), 0.305, z), B); }
  const g = new THREE.BoxGeometry(W * 0.86, 0.160, 0.008); g.rotateX(-0.14); g.translate(0, 0.300, 0.492); mesh(G, g, K); for (const s of [1, -1]) mesh(G, kotak(0.055, 0.030, 0.012, s * W * 0.33, 0.125, 0.505), bahan('#fff6d8', { emissive: lin('#fff1c0'), emissiveIntensity: 2.2 }));
  return G;
}

function teksturBayang() { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 2, 32, 32, 32); g.addColorStop(0, 'rgba(0,0,0,.85)'); g.addColorStop(0.55, 'rgba(0,0,0,.5)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.scale(1, 2); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); }
function teksturBuih() {      // jejak air berbentuk V di belakang kapal
  const c = document.createElement('canvas'); c.width = 256; c.height = 512; const x = c.getContext('2d'); x.filter = 'blur(5px)';
  for (const s of [1, -1]) { const g = x.createLinearGradient(0, 512, 0, 0); g.addColorStop(0, 'rgba(255,255,255,.95)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.beginPath(); x.moveTo(128, 505); x.lineTo(128 + s * 120, 0); x.lineTo(128 + s * 78, 0); x.closePath(); x.fill(); }
  const g = x.createLinearGradient(0, 512, 0, 90); g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.beginPath(); x.moveTo(108, 512); x.lineTo(148, 512); x.lineTo(160, 90); x.lineTo(96, 90); x.closePath(); x.fill(); return new THREE.CanvasTexture(c);
}

export class Kendaraan {
  constructor(D, peta, scene) {
    this.peta = peta; this.L = []; const bg = teksturBayang(), bh = teksturBuih();
    for (const o of D.peta.kendaraan || []) {
      const kereta = (o.jenis || 'kereta') === 'kereta', c = typeof o.warna === 'string' ? CAT[o.warna] || CAT.ka : { ...CAT.ka, ...(o.warna || {}) }, n = kereta ? o.gerbong || 4 : 1, B = [], air = o.jenis === 'kapal' || o.jenis === 'feri';
      for (let i = 0; i < n; i++) {
        const g = new THREE.Group(), isi = kereta ? gerbong(c, i === 0) : o.jenis === 'kapal' ? kapal(o.warna) : o.jenis === 'feri' ? feri(o.warna) : bus(o.warna); g.add(isi);
        const b = new THREE.Mesh(new THREE.PlaneGeometry(air ? 0.36 : 0.62, 1.34), new THREE.MeshBasicMaterial({ map: bg, transparent: true, depthWrite: false, depthTest: false, opacity: 0.6 })); b.rotation.x = -Math.PI / 2; b.position.set(0.05, 0.002, -0.03); b.renderOrder = 10; b.frustumCulled = false; g.add(b); let buih = null;
        if (air) { buih = new THREE.Mesh(new THREE.PlaneGeometry(0.85, 2.1), new THREE.MeshBasicMaterial({ map: bh, transparent: true, depthWrite: false, depthTest: false, opacity: 0.85 })); buih.rotation.x = -Math.PI / 2; buih.position.set(0, 0.003, -0.62); buih.renderOrder = 9; buih.frustumCulled = false; g.add(buih); }
        g.visible = false; scene.add(g); B.push({ g, b, buih });
      }
      // jalur lengkap (ekor + titik) dengan jarak kumulatif
      const T = o.titik.map(p => peta.xz(...p)), e = (o.ekor || []).map(p => peta.xz(...p)), J = [...e, ...T], Q = [0]; for (let i = 1; i < J.length; i++) Q.push(Q[i - 1] + Math.hypot(J[i][0] - J[i - 1][0], J[i][1] - J[i - 1][1]));
      this.L.push({ o, B, J, Q, n0: e.length, nt: T.length, arah: null });
    }
  }
  di(q, s) {      // titik pada jarak s; di luar jalur diteruskan lurus
    const { J, Q } = q, m = J.length; if (m < 2) return J[0];
    if (s <= 0) { let j = 1; while (j < m - 1 && Q[j] < 1e-4) j++; const d = Q[j] || 1, k = s / d; return [J[0][0] + (J[j][0] - J[0][0]) * k, J[0][1] + (J[j][1] - J[0][1]) * k]; }
    if (s >= Q[m - 1]) { let j = m - 2; while (j > 0 && Q[m - 1] - Q[j] < 1e-4) j--; const d = Q[m - 1] - Q[j] || 1, k = (s - Q[m - 1]) / d; return [J[m - 1][0] + (J[m - 1][0] - J[j][0]) * k, J[m - 1][1] + (J[m - 1][1] - J[j][1]) * k]; }
    let a = 0, b = m - 1; while (b - a > 1) { const c = (a + b) >> 1; if (Q[c] <= s) a = c; else b = c; } const k = (s - Q[a]) / (Q[b] - Q[a] || 1); return [J[a][0] + (J[b][0] - J[a][0]) * k, J[a][1] + (J[b][1] - J[a][1]) * k];
  }
  tick(t, cam) {
    const U = this.peta.uni, lk = U.uLeng ? U.uLeng.value : 0;
    for (const q of this.L) {
      const o = q.o, m0 = o.muncul ?? o.t0 - 0.3, m1 = o.hilang ?? o.t1 + 0.3, on = t >= m0 && t <= m1 + 0.25; for (const b of q.B) b.g.visible = on; if (!on) continue;
      const u = clamp((t - o.t0) / Math.max(1e-3, o.t1 - o.t0)) * (q.nt - 1), i = Math.min(q.nt - 2, Math.floor(u)), s0 = q.Q[q.n0 + i] + (q.Q[q.n0 + i + 1] - q.Q[q.n0 + i]) * (u - i), kp = this.di(q, s0);
      const jauh = Math.hypot(kp[0] - cam.position.x, kp[1] - cam.position.z), d = Math.hypot(jauh, cam.position.y); let uk = o.ukuran ?? 0.085; if (Array.isArray(uk)) { let j = 0; while (j < uk.length - 2 && t > uk[j + 1][0]) j++; const [a, b] = [uk[j], uk[Math.min(j + 1, uk.length - 1)]]; uk = a[1] + (b[1] - a[1]) * smooth(a[0], b[0] + 1e-6, t); }
      const k0 = d * uk, tampil = E.outBack(clamp((t - m0) / 0.45)) * (1 - E.inCubic(clamp((t - m1) / 0.25))), jalan = clamp(Math.min(t - o.t0, o.t1 - t) / 0.3), k = k0 * Math.max(0.02, tampil);
      q.B.forEach((b, j) => {
        const sd = s0 - k * (0.10 + j * 1.045), A = this.di(q, sd + k * 0.34), C = this.di(q, sd - k * 0.34), x = (A[0] + C[0]) / 2, z = (A[1] + C[1]) / 2, r2 = (x - cam.position.x) ** 2 + (z - cam.position.z) ** 2;
        b.g.position.set(x, this.peta.h(x, z) + k * 0.012 - lk * r2, z); const ar = Math.atan2(A[0] - C[0], A[1] - C[1]); b.g.rotation.set(0, ar, 0);
        if (o.jenis === 'kapal' || o.jenis === 'feri') { b.g.rotation.z = Math.sin(t * 1.9) * 0.022; b.g.rotation.x = Math.sin(t * 1.4 + 1) * 0.014; b.buih.material.opacity = 0.9 * jalan * clamp(tampil); b.buih.position.y = 0.003; }
        else b.g.position.y += k * 0.003 * Math.sin(t * 21 + j * 1.7) * jalan;
        b.g.scale.setScalar(Math.max(1e-4, k)); b.b.material.opacity = 0.55 * clamp(tampil);
      });
      q.kepala = q.B[0].g.position;
    }
  }
}
