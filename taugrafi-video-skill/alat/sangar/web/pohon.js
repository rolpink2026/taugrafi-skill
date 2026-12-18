// Pohon 3D di perbukitan/pegunungan: ditanam dari data, bukan acak bebas.
// Syarat titik: warna citra satelit = vegetasi (hijau gelap), DAN medan berbukit (lebih tinggi dari dataran
// sekitar atau lereng curam), DAN di luar kota (radius gedung). Satu InstancedMesh, tajuk tropis membulat.
// gaya: pohon (true/false), pohon_jarak_km 0.04, pohon_tinggi_m 20, pohon_skala 2.2, pohon_maks 70000, pohon_rapat 0.75,
//       pohon_radius_pin_km 7, pohon_bebas_pin_km 0.3, pohon_lantai_km 5,
//       pohon_lereng 0.10, pohon_naik_m 60, pohon_kota_km (bawaan = bangunan_radius_km + 0.6)
import * as THREE from 'three';
import { hash } from './util.js';

export class Pohon {
  constructor(D, peta) { this.D = D; this.peta = peta; this.G = D.gaya || {}; this.mesh = null; }

  piksel(L) {      // baca citra (ImageBitmap, sudah dibalik Y) -> fungsi warna di (X,Y) Mercator
    const img = L.tex.image, w = img.width, h = img.height;
    const c = new OffscreenCanvas(w, h), g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
    const d = g.getImageData(0, 0, w, h).data;
    return (X, Y) => {
      const u = (X - L.X0) / (L.X1 - L.X0), v = (Y - L.Y0) / (L.Y1 - L.Y0);
      if (u < 0 || u >= 1 || v < 0 || v >= 1) return null;
      const px = Math.floor(u * w), py = Math.floor((1 - v) * h);      // bitmap dibalik (flipY)
      const i = (Math.min(h - 1, py) * w + px) * 4; return [d[i], d[i + 1], d[i + 2]];
    };
  }

  build(scene) {
    const G = this.G; if (G.pohon !== true) return;      // opsional: gaya acuan (draf 9 NYE Jogja) tanpa pohon
    const P = this.peta, far = P.far || P.near; if (!far) return;
    const warnaFar = this.piksel(far), warnaNear = P.near && P.near !== far ? this.piksel(P.near) : null;
    const s = G.pohon_jarak_km ?? 0.04, maks = G.pohon_maks ?? 70000;
    const lereng = G.pohon_lereng ?? 0.10, naik = G.pohon_naik_m ?? 60;
    const kota = G.pohon_kota_km ?? ((G.bangunan_radius_km ?? 2.6) + 0.6);
    const pk = G.bangunan_pusat ? P.xz(...G.bangunan_pusat) : [0, 0];
    const mM = (x, z) => P.h(x, z) / P.EX * 1000;                       // tinggi asli (meter)
    // batas lapisan jauh dalam km lokal
    const x0 = (far.X0 - P.Xc) * P.K, x1 = (far.X1 - P.Xc) * P.K, z0 = (far.Y0 - P.Yc) * P.K, z1 = (far.Y1 - P.Yc) * P.K;
    const lebar = G.pohon_radius_km ?? Math.min(28, Math.max(x1 - x0, z1 - z0) / 2);
    const C = P.C;
    // dataran rujukan: tinggi minimum dalam jendela ±pohon_lantai_km (bawaan 5 km, grid kasar) -> "naik" = bukit/plato
    const nw = Math.round((G.pohon_lantai_km ?? 5) / 0.5), dk = 0.5, nx = Math.ceil((x1 - x0) / dk), nz = Math.ceil((z1 - z0) / dk), base = new Float32Array(nx * nz);
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) base[j * nx + i] = mM(x0 + (i + 0.5) * dk, z0 + (j + 0.5) * dk);
    const lantai = (x, z) => {
      const ci = Math.floor((x - x0) / dk), cj = Math.floor((z - z0) / dk); let m = 1e9;
      for (let j = cj - nw; j <= cj + nw; j++) for (let i = ci - nw; i <= ci + nw; i++) if (i >= 0 && j >= 0 && i < nx && j < nz) m = Math.min(m, base[j * nx + i]);
      return m;
    };
    // pohon diprioritaskan dekat pin (tempat yang dikunjungi kamera); di luar pohon_radius_pin_km tidak ditanam
    const pin = Object.values(this.D.peta.penanda || {}).map(p => P.xz(...p.lonlat)), rp = G.pohon_radius_pin_km ?? 7;
    const dPin = (x, z) => pin.length ? Math.min(...pin.map(q => Math.hypot(x - q[0], z - q[1]))) : Math.hypot(x - C[0], z - C[1]);
    let pts = [];
    const gx0 = Math.max(x0, C[0] - lebar), gx1 = Math.min(x1, C[0] + lebar), gz0 = Math.max(z0, C[1] - lebar), gz1 = Math.min(z1, C[1] + lebar);
    let k = 0;
    for (let z = gz0; z < gz1; z += s) for (let x = gx0; x < gx1; x += s) {
      k++;
      const jx = x + (hash(k * 1.37) - 0.5) * s * 0.9, jz = z + (hash(k * 2.71) - 0.5) * s * 0.9;
      if (Math.hypot(jx - pk[0], jz - pk[1]) < kota) continue;
      const dp = dPin(jx, jz); if (dp > rp || dp < (G.pohon_bebas_pin_km ?? 0.3)) continue;   // kaki pin tetap terlihat
      const X = P.Xc + jx / P.K, Y = P.Yc + jz / P.K;
      const c = (warnaNear && warnaNear(X, Y)) || warnaFar(X, Y); if (!c) continue;
      const [r, g, b] = c, lum = 0.3 * r + 0.59 * g + 0.11 * b;
      const hijau = (g - Math.max(r, b)) / Math.max(20, lum);            // > 0 = vegetasi
      if (hijau < 0.02 || lum > 150 || lum < 12) continue;
      const hm = mM(jx, jz);
      const e = 0.03, sl = Math.hypot(mM(jx + e, jz) - mM(jx - e, jz), mM(jx, jz + e) - mM(jx, jz - e)) / (2 * e * 1000);
      const bukit = Math.max(clamp01((hm - lantai(jx, jz) - naik * 0.5) / naik), clamp01((sl - lereng * 0.5) / lereng));
      if (bukit <= 0) continue;
      const peluang = (G.pohon_rapat ?? 0.75) * bukit * Math.min(1, 0.35 + hijau * 4) * Math.min(1, (165 - lum) / 70);
      if (hash(k * 5.19) > peluang) continue;
      pts.push([jx, jz, hash(k * 7.7), hash(k * 3.3), lum, dp]);
    }
    const semua = pts.length;
    if (pts.length > maks) { pts.sort((a, b) => a[5] - b[5]); pts.length = maks; }
    pts = pts.flatMap(p => p.slice(0, 5));
    const n = pts.length / 5; if (!n) { console.log('[sangar] pohon 3D: 0 (tak ada bukit bervegetasi)'); return; }
    // geometri pohon tropis satuan (tinggi 1): batang + tajuk 2 gumpal, warna per verteks
    const parts = [];
    const batang = new THREE.CylinderGeometry(0.045, 0.07, 0.45, 5, 1, true); batang.translate(0, 0.225, 0); parts.push([batang, [0.32, 0.22, 0.14]]);
    const t1 = new THREE.IcosahedronGeometry(0.36, 0); t1.scale(1, 0.82, 1); t1.translate(0, 0.66, 0); parts.push([t1, [0.16, 0.36, 0.13]]);
    const t2 = new THREE.IcosahedronGeometry(0.25, 0); t2.scale(1, 0.85, 1); t2.translate(0.13, 0.86, -0.05); parts.push([t2, [0.22, 0.45, 0.16]]);
    const pos = [], nor = [], col = [];
    for (const [g, c] of parts) {
      const q = g.toNonIndexed(); q.computeVertexNormals();
      const a = q.attributes.position, nn = q.attributes.normal;
      for (let i = 0; i < a.count; i++) { pos.push(a.getX(i), a.getY(i), a.getZ(i)); nor.push(nn.getX(i), nn.getY(i), nn.getZ(i)); const sh = 0.85 + 0.3 * (a.getY(i) - 0.4); col.push(c[0] * sh, c[1] * sh, c[2] * sh); }
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    this.mat = new THREE.MeshLambertMaterial({ vertexColors: true });
    const mesh = new THREE.InstancedMesh(geo, this.mat, n);
    const m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), v = new THREE.Vector3(), sc = new THREE.Vector3(), cc = new THREE.Color();
    const H0 = (G.pohon_tinggi_m ?? 20) * (G.pohon_skala ?? 2.2) / 1000;
    for (let i = 0; i < n; i++) {
      const x = pts[i * 5], z = pts[i * 5 + 1], r1 = pts[i * 5 + 2], r2 = pts[i * 5 + 3], lum = pts[i * 5 + 4];
      const hT = H0 * (0.65 + 0.7 * r1), w = hT * (0.85 + 0.4 * r2);
      q.setFromAxisAngle(up, r2 * 6.283); v.set(x, P.h(x, z) - 0.15 * hT, z); sc.set(w, hT, w);
      m.compose(v, q, sc); mesh.setMatrixAt(i, m);
      const k2 = 0.75 + 0.5 * r1 * (lum / 110);                         // ikuti terang-gelap citra
      cc.setRGB(k2 * (0.9 + 0.2 * r2), k2, k2 * (0.85 + 0.2 * r1)); mesh.setColorAt(i, cc);
    }
    mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
    mesh.frustumCulled = false; mesh.renderOrder = 3;
    scene.add(mesh); this.mesh = mesh;
    console.log(`[sangar] pohon 3D: ${n} pohon di perbukitan (dari ${semua} calon, jarak ${s * 1000} m)`);
  }

  tick(S) {      // malam: pohon menggelap kebiruan (tidak ikut terang lampu kota)
    if (!this.mat) return;
    const nt = S.malam || 0; this.mat.color.setRGB(1 - 0.82 * nt, 1 - 0.8 * nt, 1 - 0.7 * nt);
  }
}
const clamp01 = x => Math.max(0, Math.min(1, x));
