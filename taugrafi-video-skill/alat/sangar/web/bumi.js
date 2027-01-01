// Bumi 3D: pengganti Peta untuk gaya realistis (opsional, "peta": {"bumi": {...}}).
// Ubin citra bertingkat (quadtree) seperti Google Earth: tajam dari ketinggian sebuah pulau sampai atap toko, tanpa lompatan antarzoom.
// + bangunan 3D dari denah & tinggi asli (atap = citra satelitnya sendiri), tajuk pohon, lalu lintas, awan & bayangannya, laut berkilau,
//   kabut atmosfer, lengkung bumi. Antarmukanya sama dengan Peta (xz, lonlat, v3, h, load, build, tick, uni, C, R, K, EX).
// Data disiapkan siapkan_bumi.py: ubin/<z>_<x>_<y>.jpg, dem_*.bin, kota_*.bin, orto_*.jpg.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { clamp, hash, smooth, rng } from './util.js';
import { merc } from './peta.js';

const KM_EQ = 40075.016686, RB = 6371;
const kunci = (z, x, y) => z + '_' + x + '_' + y;

// tengara kota (opsional): peta.bumi.tengara = [{"jenis":"monas","lonlat":[..],"bersih_m":70}] ; ukuran asli dalam meter, bangunan OSM di tempat itu dibuang
function badan(U, L, warna, kilap = 0) {      // L = [[tinggi, setengah lebar], ...] penampang persegi
  const P = [], N = [], I = []; const k = Math.PI / 4;
  for (let i = 0; i < L.length - 1; i++) for (let s = 0; s < 4; s++) { const [h0, r0] = L[i], [h1, r1] = L[i + 1], a = k + s * Math.PI / 2, b = a + Math.PI / 2, q = Math.SQRT2, T = (r, u, h) => [Math.cos(u) * r * q, h, Math.sin(u) * r * q], v = [T(r0, a, h0), T(r0, b, h0), T(r1, b, h1), T(r1, a, h1)], m = (a + b) / 2, dn = r0 - r1, dh = Math.max(h1 - h0, 1e-6), l = Math.hypot(dn, dh), n = [Math.cos(m) * dh / l, dn / l, Math.sin(m) * dh / l], c = P.length / 3; for (const w of v) { P.push(...w); N.push(...n); } I.push(c, c + 2, c + 1, c, c + 3, c + 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { ...U, uW: { value: new THREE.Color(warna) }, uKl: { value: kilap } }, vertexShader: 'varying vec3 vN, vP; void main(){ vN = normalize(mat3(modelMatrix)*normal); vec4 w = modelMatrix*vec4(position,1.0); vP = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }',
    fragmentShader: 'uniform vec3 uSun, uW, uKabut, uCam; uniform float uRapat, uKl, uExpo; varying vec3 vN, vP; void main(){ vec3 n = normalize(vN), v = normalize(uCam - vP); float l = max(dot(n, uSun), 0.0), s = pow(max(dot(n, normalize(uSun + v)), 0.0), 24.0); vec3 c = uW*(0.34 + 0.86*l)*uExpo*0.8 + uKl*s*vec3(1.0,0.85,0.5); gl_FragColor = vec4(mix(c, uKabut, 1.0 - exp(-distance(uCam, vP)*uRapat)), 1.0); }' }));
  m.frustumCulled = false; m.renderOrder = 1; return m;
}
const TENGARA = {
  monas(U, EB) { const g = new THREE.Group(), k = 1 / 1000, q = L => L.map(([h, r]) => [h * k * EB, r * k]);
    g.add(badan(U, q([[0, 58], [3, 58], [3, 0.1]]), '#a9a294'), badan(U, q([[3, 9], [8, 11], [13, 16], [17, 22.5], [19, 22.5], [19, 0.1]]), '#d9d5cb'), badan(U, q([[19, 6.4], [30, 4.8], [50, 3.7], [80, 2.9], [108, 2.5], [112, 3.2], [115, 5.4], [117.5, 5.4], [117.5, 0.1]]), '#efece4'));
    g.add(badan(U, q([[117.5, 1.6], [120, 3.0], [124, 3.2], [128, 2.0], [132, 0.2]]), '#f2b632', 0.9)); return g; },
};
export class Bumi {
  constructor(D, base) {
    this.D = D; this.base = base; this.B = D.peta.bumi; this.G = D.gaya || {};
    const [lon, lat] = D.peta.pusat; [this.Xc, this.Yc] = merc(lon, lat);
    this.K = KM_EQ * Math.cos(lat * Math.PI / 180); this.EX = this.G.relief || 1.35;
    this.C = this.xz(...(this.B.tengah || D.peta.pusat)); this.R = this.B.skala_km || 2;      // R = skala efek (pin, garis), bukan luas peta
    this.zMaks = this.B.zoom_umum || 15; this.zMin = this.B.zoom_min || 5; this.amb = this.B.ambang || 1.15;
    this.ubin = new Map(); this.tek = new Map(); this.pakai = 0; this.pilih = [];
    this.rinci = (this.B.titik || []).map(p => ({ xz: this.xz(p.lon, p.lat), r: p.r_km || 1.2, z: p.zoom || 19 }));
  }
  xz(lon, lat) { const [X, Y] = merc(lon, lat); return [(X - this.Xc) * this.K, (Y - this.Yc) * this.K]; }
  lonlat(x, z) { const X = this.Xc + x / this.K, Y = this.Yc + z / this.K; return [X * 360 - 180, Math.atan(Math.sinh(Math.PI * (1 - 2 * Y))) * 180 / Math.PI]; }
  v3(lon, lat, up = 0) { const [x, z] = this.xz(lon, lat); return new THREE.Vector3(x, this.h(x, z) + up, z); }

  async load() {
    this.dem = [];
    for (const e of this.B.dem) { const s = 1 / 2 ** e.z; this.dem.push({ X0: e.x0 * s, Y0: e.y0 * s, X1: e.x1 * s, Y1: e.y1 * s, gw: e.gw, gh: e.gh, H: new Float32Array(await (await fetch(this.base + e.dem)).arrayBuffer()) }); }
    this.dem.sort((a, b) => (a.X1 - a.X0) - (b.X1 - b.X0));      // paling rinci dulu
    this.awanTek = await this.gambar(this.B.awan || 'awan.png', false); this.awanTek.wrapS = this.awanTek.wrapT = THREE.RepeatWrapping;
  }
  async gambar(f, warna = true, aniso = 8) {
    const r = await fetch(this.base + f); if (!r.ok) return null;
    const bmp = await createImageBitmap(await r.blob(), { imageOrientation: 'flipY', ...(warna ? {} : { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }) });
    const t = new THREE.Texture(bmp); if (warna) t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = aniso; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; return t;
  }
  hL(L, X, Y) {
    const u = (X - L.X0) / (L.X1 - L.X0), v = (Y - L.Y0) / (L.Y1 - L.Y0); if (u < 0 || u > 1 || v < 0 || v > 1) return null;
    const fx = u * (L.gw - 1), fy = v * (L.gh - 1), i = Math.min(L.gw - 2, Math.floor(fx)), j = Math.min(L.gh - 2, Math.floor(fy)), a = fx - i, b = fy - j, H = L.H, w = L.gw;
    return [(H[j * w + i] * (1 - a) + H[j * w + i + 1] * a) * (1 - b) + (H[(j + 1) * w + i] * (1 - a) + H[(j + 1) * w + i + 1] * a) * b, Math.min(u, 1 - u, v, 1 - v)];
  }
  h(x, z) {      // tinggi tanah (km, sudah dibesarkan); peta rinci melebur ke peta kasar di tepinya
    const X = this.Xc + x / this.K, Y = this.Yc + z / this.K; let sisa = 1, hh = 0;
    for (const L of this.dem) { const q = this.hL(L, X, Y); if (!q) continue; const w = L === this.dem[this.dem.length - 1] ? 1 : smooth(0, 0.12, q[1]); hh += sisa * w * q[0]; sisa *= 1 - w; if (sisa < 1e-3) break; }
    return Math.max(hh, 0) / 1000 * this.EX;
  }

  // ------------------------------------------------------------------ pemilihan ubin
  zBatas(cx, cz, r) { let z = this.zMaks; for (const q of this.rinci) if (Math.hypot(cx - q.xz[0], cz - q.xz[1]) < q.r + r * 0.71) z = Math.max(z, q.z); return z; }
  pilihUbin(cam) {
    const out = [], f = 960 / Math.tan(cam.fov * Math.PI / 360), P = cam.position, M = new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    const fr = new THREE.Frustum().setFromProjectionMatrix(M), box = new THREE.Box3(), sph = new THREE.Vector3(), jauh = this.B.jauh_km || 900 + P.y * 14;
    const telusur = (z, x, y) => {
      const s = 1 / 2 ** z, uk = s * this.K, x0 = (x * s - this.Xc) * this.K, z0 = (y * s - this.Yc) * this.K, cx = x0 + uk / 2, cz = z0 + uk / 2;
      const dx = Math.max(x0 - P.x, 0, P.x - x0 - uk), dz = Math.max(z0 - P.z, 0, P.z - z0 - uk), dh = Math.hypot(dx, dz); if (dh > jauh) return;
      const hT = z > 9 ? this.h(cx, cz) : 0, naik = z > 11 ? 0.35 : 3.6 * this.EX, turun = this.lengkung * (Math.hypot(cx - P.x, cz - P.z) + uk) ** 2;
      box.min.set(x0, Math.min(0, hT - naik) - turun, z0); box.max.set(x0 + uk, hT + naik, z0 + uk); if (!fr.intersectsBox(box)) return;
      const dy = Math.max(P.y - (hT + (z > 11 ? 0 : 0)), 0.02), d = Math.hypot(dh, z > 11 ? Math.max(dy - 0.05, 0.02) : Math.max(P.y - 1.5, 0.05)), px = uk / 256 * f / d;
      if (px > this.amb && z < this.zBatas(cx, cz, uk)) { for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) telusur(z + 1, 2 * x + i, 2 * y + j); return; }
      if (z >= this.zMin) out.push({ z, x, y, x0, z0, uk, px, d }); else for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) telusur(z + 1, 2 * x + i, 2 * y + j);
    };
    this.lengkung = (this.G.lengkung ?? 1) / (2 * RB) * smooth(90, 420, P.y);
    const n0 = 2 ** this.zMin, a = Math.floor(this.Xc * n0), b = Math.floor(this.Yc * n0); for (let y = b - 2; y <= b + 2; y++) for (let x = a - 3; x <= a + 3; x++) telusur(this.zMin, x, y);
    return out;
  }
  perlu(cam) { const S = new Set(); for (const u of this.pilihUbin(cam)) { S.add(kunci(u.z, u.x, u.y)); if (u.z > this.zMin) S.add(kunci(u.z - 1, u.x >> 1, u.y >> 1)); } return [...S]; }
  async muat(z, x, y) {      // tekstur ubin; kalau tidak ada, pakai leluhur terdekat
    const k = kunci(z, x, y); let e = this.tek.get(k);
    if (!e) { e = { janji: this.gambar(`ubin/${k}.jpg`).catch(() => null) }; this.tek.set(k, e); e.tex = await e.janji; } else if (e.tex === undefined) await e.janji;
    e.pakai = this.pakai; return e.tex;
  }
  async sumber(z, x, y) { for (let q = 0; z - q >= this.zMin; q++) { const t = await this.muat(z - q, x >> q, y >> q); if (t) { const n = 2 ** q; return { t, s: 1 / n, ox: (x - ((x >> q) << q)) / n, oy: 1 - ((y - ((y >> q) << q)) + 1) / n }; } } return null; }
  async siap(cam) {          // dipanggil sebelum menggambar frame: muat semua ubin yang dibutuhkan
    this.pakai++; this.pilih = this.pilihUbin(cam);
    await Promise.all(this.pilih.map(async u => { u.a = await this.sumber(u.z, u.x, u.y); u.b = u.z > this.zMin ? await this.sumber(u.z - 1, u.x >> 1, u.y >> 1) : u.a; if (u.z > this.zMin && u.b) { const s = u.b.s / 2; u.b = { t: u.b.t, s, ox: u.b.ox + (u.x & 1) * s, oy: u.b.oy + (1 - (u.y & 1)) * s }; } }));
    if (this.tek.size > 420) for (const [k, e] of this.tek) if (e.pakai < this.pakai - 6 && e.tex) { e.tex.image.close?.(); e.tex.dispose(); this.tek.delete(k); }
    if (this.ubin.size > 420) for (const [k, m] of this.ubin) if (m.userData.pakai < this.pakai - 6) { m.geometry.dispose(); m.material.dispose(); this.scene.remove(m); this.ubin.delete(k); }
    for (const K of this.kota) { const q = Math.hypot(cam.position.x - K.xz[0], cam.position.z - K.xz[1]); K.dekat = q < 9 && cam.position.y < 9; if (K.dekat && !K.g) await this.bangunKota(K); }
    for (const K of this.kota) if (!K.dekat && K.g && Math.hypot(cam.position.x - K.xz[0], cam.position.z - K.xz[1]) > 30) this.buangKota(K);
  }
  geoUbin(u) {
    const n = u.z >= 17 ? 6 : u.z >= 14 ? 14 : 30, w = n + 3, pos = new Float32Array(w * w * 3), uv = new Float32Array(w * w * 2), nor = new Float32Array(w * w * 3), rok = u.uk * (u.z > 13 ? 0.02 : 0.05); let q = 0;
    const e = Math.max(u.uk / n, 0.03);
    for (let j = -1; j <= n + 1; j++) for (let i = -1; i <= n + 1; i++) {      // baris terluar = rok penutup celah antarubin
      const a = clamp(i, 0, n) / n, b = clamp(j, 0, n) / n, x = a * u.uk, z = b * u.uk, X = u.x0 + x, Z = u.z0 + z, tepi = i < 0 || j < 0 || i > n || j > n, y = this.h(X, Z);
      pos.set([x, y - (tepi ? rok : 0), z], q * 3); uv.set([a, 1 - b], q * 2);
      const v = new THREE.Vector3(this.h(X - e, Z) - this.h(X + e, Z), 2 * e, this.h(X, Z - e) - this.h(X, Z + e)).normalize(); nor.set([v.x, v.y, v.z], q * 3); q++;
    }
    const idx = []; for (let j = 0; j < w - 1; j++) for (let i = 0; i < w - 1; i++) { const a = j * w + i, c = a + w; idx.push(a, c, a + 1, a + 1, c, c + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setIndex(idx); return g;
  }

  build(scene) {
    this.scene = scene; this.kota = (this.B.kota || []).map(k => ({ ...k, xz: this.xz(k.lon, k.lat) }));
    const V4 = n => Array.from({ length: n }, () => new THREE.Vector4()), CO = n => Array.from({ length: n }, () => new THREE.Color());
    const sun = new THREE.Vector3(...(this.G.matahari || [0.55, 0.72, -0.42])).normalize();
    this.uni = {      // sebagian hanya supaya Lapisan & suasana lama tetap jalan
      uTime: { value: 0 }, uSun: { value: sun }, uDim: { value: 0 }, uTintAmt: { value: 0 }, uBlob: { value: V4(6) }, uBlobCol: { value: CO(6) }, uRing: { value: V4(6) }, uRingCol: { value: CO(6) },
      uCam: { value: new THREE.Vector3() }, uF: { value: 2637 }, uAmb: { value: this.amb }, uLeng: { value: 1 / (2 * RB) }, uAwan: { value: this.awanTek }, uAwanA: { value: 0 }, uAwanB: { value: new THREE.Vector2() },
      uKabut: { value: new THREE.Color(0.60, 0.73, 0.90) }, uRapat: { value: this.G.kabut_bumi ?? 0.012 }, uExpo: { value: this.G.terang || 1.25 }, uSat: { value: this.G.jenuh ?? 1.12 }, uTumbuh: { value: 1 }, uGp: { value: new THREE.Vector4(0, 0, 0, 0) }, uGp2: { value: new THREE.Vector3() }, uGerak: { value: 0 },
      uBlobN: { value: this.G.bulatan ?? 1 }, uSd: { value: null }, uSM: { value: new THREE.Matrix4() }, uSA: { value: 0 }, uSunK: { value: sun.clone() }, uBola: { value: new THREE.Vector4() },
    };
    scene.fog = null; this.buildLangit(scene); this.buildAwan(scene); this.buildLalin(scene);
  }
  bahanUbin(u) {
    return new THREE.ShaderMaterial({ uniforms: { ...this.uni, uA: { value: null }, uB: { value: null }, uUA: { value: new THREE.Vector3(1, 0, 0) }, uUB: { value: new THREE.Vector3(1, 0, 0) }, uTx: { value: u.uk / 256 }, uAda: { value: 1 } }, vertexShader: VS_UBIN, fragmentShader: FS_UBIN });
  }
  tick(t, cam, S) {
    const U = this.uni; U.uTime.value = t; U.uCam.value.copy(cam.position); U.uLeng.value = (this.G.lengkung ?? 1) / (2 * RB) * smooth(90, 420, cam.position.y); U.uF.value = 960 / Math.tan(cam.fov * Math.PI / 360);
    for (const m of this.ubin.values()) m.visible = false;
    for (const u of this.pilih) {
      const k = kunci(u.z, u.x, u.y); let m = this.ubin.get(k); if (!u.a) continue;
      if (!m) { m = new THREE.Mesh(this.geoUbin(u), this.bahanUbin(u)); m.position.set(u.x0, 0, u.z0); m.frustumCulled = false; m.renderOrder = 0; m.updateMatrixWorld(); this.scene.add(m); this.ubin.set(k, m); }
      const M = m.material.uniforms; M.uA.value = u.a.t; M.uUA.value.set(u.a.s, u.a.ox, u.a.oy); M.uB.value = (u.b || u.a).t; M.uUB.value.set((u.b || u.a).s, (u.b || u.a).ox, (u.b || u.a).oy); m.visible = true; m.userData.pakai = this.pakai;
    }
    this.langit.position.copy(cam.position); this.langit.scale.setScalar(Math.min(cam.far * 0.92, 60000) / 100);
    // awan: samar saat kamera dekat tanah, penuh dari ketinggian; bergerak pelan; menembus lapisan = putih sesaat
    const y = cam.position.y, g = this.G.awan_bumi ?? 0.85, H = this.tinggiAwan; U.uAwanB.value.set(t * 0.012, t * 0.004); U.uAwanA.value = g * smooth(5, 45, y) * (1 - 0.5 * smooth(150, 700, y));
    for (const a of this.awan) { const jauh = Math.min(900 + y * 10, 5200); a.position.set(cam.position.x, a.userData.h, cam.position.z); a.scale.set(jauh, 1, jauh); a.material.uniforms.uA2.value = g * (y > a.userData.h ? smooth(a.userData.h * 2.5, a.userData.h * 22, y) * (1 - 0.45 * smooth(150, 700, y)) : smooth(a.userData.h, a.userData.h * 0.4, y) * 0.25); a.visible = a.material.uniforms.uA2.value > 0.01; }
    this.kabutAwan = g * Math.exp(-(((y - H) / (H * 0.16)) ** 2));
    let dk = null; for (const K of this.kota) if (K.g) { K.g.visible = K.dekat; if (K.dekat) { const q = Math.hypot(cam.position.x - K.xz[0], cam.position.z - K.xz[1]); if (!dk || q < dk[0]) dk = [q, K]; } }
    U.uSA.value = dk && dk[1].rt ? 1 : 0; if (U.uSA.value) { U.uSd.value = dk[1].rt.depthTexture; U.uSM.value.copy(dk[1].U.uSM.value); U.uSunK.value.copy(dk[1].U.uSun.value); }
    this.tickLalin(t);
  }

  // ------------------------------------------------------------------ langit & awan
  buildLangit(scene) {
    this.langit = new THREE.Mesh(new THREE.SphereGeometry(100, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: this.uni, vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
      fragmentShader: `varying vec3 vP; uniform vec3 uSun, uKabut, uCam; void main(){ vec3 d = normalize(vP); float tinggi = clamp(uCam.y/90.0, 0.0, 1.0), y = d.y + sqrt(max(uCam.y,0.0)*2.0/6371.0);
        vec3 atas = mix(vec3(0.10,0.27,0.62), vec3(0.004,0.008,0.03), tinggi), hz = mix(uKabut*1.05, vec3(0.42,0.66,0.98), tinggi);
        float k = pow(clamp(y*mix(1.6, 7.0, tinggi), 0.0, 1.0), mix(0.55, 0.5, tinggi)); vec3 c = mix(hz, atas, k);
        float s = max(dot(d, uSun), 0.0); c += vec3(1.0,0.86,0.62)*(pow(s, 900.0)*6.0 + pow(s, 24.0)*0.22 + pow(s, 5.0)*0.08); gl_FragColor = vec4(c, 1.0); }` }));
    this.langit.renderOrder = -10; this.langit.frustumCulled = false; scene.add(this.langit);
  }
  buildAwan(scene) {
    this.awan = []; this.tinggiAwan = this.B.tinggi_awan_km || 2.6;
    const g = new THREE.PlaneGeometry(2, 2, 96, 96); g.rotateX(-Math.PI / 2);
    for (const [k, dh] of [[0, 0], [1, 0.22], [2, 0.5]]) {
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...this.uni, uA2: { value: 0 }, uLap: { value: k } }, vertexShader: VS_AWAN, fragmentShader: FS_AWAN }));
      m.userData.h = this.tinggiAwan * (1 + dh); m.renderOrder = 4 + k * 0.1; m.frustumCulled = false; scene.add(m); this.awan.push(m);
    }
  }

  // ------------------------------------------------------------------ kota 3D di tiap titik
  async bangunKota(K) {
    const d = new Float32Array(await (await fetch(this.base + K.berkas)).arrayBuffer()), g = new THREE.Group(); K.g = g; this.scene.add(g);
    K.o1 = await this.gambar(K.orto1); K.o2 = K.orto2 ? await this.gambar(K.orto2) : K.o1;
    const kotak = e => { const s = 1 / 2 ** e.z; return new THREE.Vector4((e.x0 * s - this.Xc) * this.K, (e.y0 * s - this.Yc) * this.K, (e.x1 * s - this.Xc) * this.K, (e.y1 * s - this.Yc) * this.K); };
    const U = { ...this.uni, uO1: { value: K.o1 }, uO2: { value: K.o2 }, uK1: { value: kotak(K.k1) }, uK2: { value: kotak(K.k2 || K.k1) }, uAsal: { value: new THREE.Vector2(...K.xz) }, uTitik: { value: new THREE.Vector4(...K.xz, 0, 0) } };
    K.U = U; const [cx, cz] = K.xz, EB = this.G.tinggi_bangunan ?? 1.25;
    // format: [n, tinggi_m, jenis_atap, warna, x0, z0, ...] titik km lokal terhadap pusat kota (sudah digeser supaya pas dengan citra)
    let P = [], N = [], T = [], I = [], C = 0; const potong = 60000;
    const jadikan = () => { if (!I.length) return; const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); q.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); q.setAttribute('aT', new THREE.Float32BufferAttribute(T, 4)); q.setIndex(I);
      const m = new THREE.Mesh(q, new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS_KOTA, fragmentShader: FS_KOTA })); m.position.set(cx, 0, cz); m.frustumCulled = false; m.renderOrder = 1; g.add(m); P = []; N = []; T = []; I = []; C = 0; };
    const v = (x, y, z, n, a, b, c, e) => { P.push(x, y, z); N.push(n[0], n[1], n[2]); T.push(a, b, c, e); return C++; };
    let jml = 0; const tg = (this.B.tengara || []).map(m => { const [x, z] = this.xz(...m.lonlat); return { m, x, z, r: (m.bersih_m ?? 60) / 1000 }; }).filter(q => Math.hypot(q.x - cx, q.z - cz) < 2.5);
    for (let i = 0; i < d.length;) {
      const n = d[i], H = d[i + 1] * EB / 1000, at = d[i + 2], w = d[i + 3], p = []; for (let k = 0; k < n; k++) p.push([d[i + 4 + 2 * k], d[i + 5 + 2 * k]]); i += 4 + 2 * n; jml++;
      if (tg.some(q => Math.hypot(p.reduce((a, c) => a + c[0], 0) / n + cx - q.x, p.reduce((a, c) => a + c[1], 0) / n + cz - q.z) < q.r)) continue;      // diganti model tengara
      let b = 1e9; for (const q of p) b = Math.min(b, this.h(cx + q[0], cz + q[1])); const y0 = b - 0.002, y1 = b + H; let s = 0;
      for (let k = 0; k < n; k++) {      // dinding: aT = (meter mendatar, tinggi meter, warna, 0)
        const a = p[k], q = p[(k + 1) % n], L = Math.hypot(q[0] - a[0], q[1] - a[1]); if (L < 1e-5) continue; const nn = [-(q[1] - a[1]) / L, 0, (q[0] - a[0]) / L], hm = d[i - 4 - 2 * n + 1];
        const A = v(a[0], y0, a[1], nn, s, 0, w, hm), B = v(q[0], y0, q[1], nn, s + L * 1000, 0, w, hm), D2 = v(q[0], y1, q[1], nn, s + L * 1000, hm, w, hm), E2 = v(a[0], y1, a[1], nn, s, hm, w, hm); I.push(A, B, D2, A, D2, E2); s += L * 1000;
      }
      if (at > 0 && n === 4) {      // atap limasan: bubungan sepanjang sisi panjang, menjorok sedikit
        const l1 = Math.hypot(p[1][0] - p[0][0], p[1][1] - p[0][1]), l2 = Math.hypot(p[2][0] - p[1][0], p[2][1] - p[1][1]), q = l1 >= l2 ? p : [p[1], p[2], p[3], p[0]], pj = Math.max(l1, l2), lb = Math.min(l1, l2), m = [(q[0][0] + q[2][0]) / 2, (q[0][1] + q[2][1]) / 2], ov = 1 + 0.0012 / lb;
        const o = q.map(c => [m[0] + (c[0] - m[0]) * ov, m[1] + (c[1] - m[1]) * ov]), ux = (q[1][0] - q[0][0]) / pj, uz = (q[1][1] - q[0][1]) / pj, r = Math.max(0.0002, (pj - lb * (at > 1 ? 0.15 : 0.85)) / 2), yr = y1 + lb * 0.30 * EB, r1 = [m[0] - ux * r, m[1] - uz * r], r2 = [m[0] + ux * r, m[1] + uz * r];
        const muka = pts => { const a = pts[0], b = pts[1], c = pts[2], e1 = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], e2 = [c[0] - a[0], c[1] - a[1], c[2] - a[2]]; let nn = [e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]; const L = Math.hypot(...nn) || 1; nn = nn.map(x => x / L * (nn[1] < 0 ? -1 : 1)); const id = pts.map(c => v(c[0], c[1], c[2], nn, 0, 0, w, -1)); for (let k = 1; k < id.length - 1; k++) I.push(id[0], id[k], id[k + 1]); };
        const y = y1 - 0.0002; muka([[o[0][0], y, o[0][1]], [o[1][0], y, o[1][1]], [r2[0], yr, r2[1]], [r1[0], yr, r1[1]]]); muka([[o[2][0], y, o[2][1]], [o[3][0], y, o[3][1]], [r1[0], yr, r1[1]], [r2[0], yr, r2[1]]]); muka([[o[1][0], y, o[1][1]], [o[2][0], y, o[2][1]], [r2[0], yr, r2[1]]]); muka([[o[3][0], y, o[3][1]], [o[0][0], y, o[0][1]], [r1[0], yr, r1[1]]]);
      } else { const t = THREE.ShapeUtils.triangulateShape(p.map(q => new THREE.Vector2(q[0], q[1])), []), id = p.map(q => v(q[0], y1, q[1], [0, 1, 0], 0, 0, w, -1)); for (const f of t) { const [a, b, c] = f.map(k => p[k]), hadap = (b[1] - a[1]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[1] - a[1]); if (hadap > 0) I.push(id[f[0]], id[f[1]], id[f[2]]); else I.push(id[f[0]], id[f[2]], id[f[1]]); } }      // selalu menghadap ke atas
      if (C > potong) jadikan();
    }
    jadikan(); let np = 0;
    if (K.pohon) np = await this.tanamPohon(K, U);
    for (const q of tg) if (TENGARA[q.m.jenis]) { const o = TENGARA[q.m.jenis](U, EB); o.position.set(q.x, this.h(q.x, q.z), q.z); o.rotation.y = (q.m.putar || 0) * Math.PI / 180; g.add(o); }
    this.bayangkan(K);
    if (K.jalan) this.isiLalin(K);
    console.log(`[sangar] kota ${K.nama}: ${jml} bangunan, ${np} pohon`);
  }
  bayangkan(K) {      // peta bayangan sekali saja: kota dan matahari sama-sama diam
    const az = (K.matahari ?? 60) * Math.PI / 180, el = 50 * Math.PI / 180, d = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), -Math.cos(az) * Math.cos(el)), S = 1.15, [cx, cz] = K.xz, y = this.h(cx, cz), c = new THREE.OrthographicCamera(-S, S, S, -S, 0.05, 7);
    K.U.uSun = { value: d }; c.position.set(cx + d.x * 3.5, y + d.y * 3.5, cz + d.z * 3.5); c.lookAt(cx, y, cz); c.updateMatrixWorld(); const n = 4096, rt = new THREE.WebGLRenderTarget(n, n, { depthTexture: new THREE.DepthTexture(n, n, THREE.FloatType) }), sc = new THREE.Scene();
    this.scene.remove(K.g); sc.add(K.g); sc.overrideMaterial = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, colorWrite: false }); const R = this.renderer, lama = R.getRenderTarget(); R.setRenderTarget(rt); R.clear(); R.render(sc, c); R.setRenderTarget(lama); sc.remove(K.g); this.scene.add(K.g);
    K.rt = rt; K.U.uSd = { value: rt.depthTexture }; K.U.uSM = { value: new THREE.Matrix4().multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse) }; K.U.uSA = { value: 1 }; K.g.traverse(o => { if (o.material?.uniforms) for (const q of ['uSun', 'uSd', 'uSM', 'uSA']) o.material.uniforms[q] = K.U[q]; });
  }
  async tanamPohon(K, U) {      // tajuk pohon: bola tak beraturan, warnanya diambil dari citra di bawahnya
    const d = new Float32Array(await (await fetch(this.base + K.pohon)).arrayBuffer()), n = d.length / 4; if (!n) return 0;
    const gum = (r, x, y, z, q) => { const g = new THREE.IcosahedronGeometry(r, 1), a = g.attributes.position; for (let i = 0; i < a.count; i++) { const X = a.getX(i), Y = a.getY(i), Z = a.getZ(i), k = 0.78 + 0.36 * hash(Math.round(X * 50 / r) * 1.3 + Math.round(Y * 50 / r) * 2.7 + Math.round(Z * 50 / r) * 5.1 + q); a.setXYZ(i, X * k, Y * k, Z * k); } g.translate(x, y, z); return g; };
    const ico = mergeGeometries([gum(0.72, 0, 0.18, 0, 1), gum(0.52, 0.46, -0.12, 0.14, 2), gum(0.50, -0.36, -0.08, 0.34, 3), gum(0.50, -0.12, -0.16, -0.48, 4), gum(0.40, 0.30, 0.26, -0.28, 5)]); ico.computeVertexNormals();
    const m = new THREE.InstancedMesh(ico, new THREE.ShaderMaterial({ uniforms: U, vertexShader: VS_POHON, fragmentShader: FS_POHON }), n), M = new THREE.Matrix4(), [cx, cz] = K.xz;
    for (let i = 0; i < n; i++) { const x = d[4 * i], z = d[4 * i + 1], r = d[4 * i + 2] / 1000, t = d[4 * i + 3] / 1000 * 1.2, s = hash(i * 3.7) * 6.28, c = Math.cos(s), e = Math.sin(s), y = this.h(cx + x, cz + z) + t * 0.62; M.set(r * c, 0, r * e, x, 0, t * 0.5, 0, y, -r * e, 0, r * c, z, 0, 0, 0, 1); m.setMatrixAt(i, M); }
    m.position.set(cx, 0, cz); m.frustumCulled = false; m.renderOrder = 2; K.g.add(m); return n;
  }
  buangKota(K) { K.g.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); this.scene.remove(K.g); for (const t of [K.o1, K.o2]) { t?.image?.close?.(); t?.dispose(); } K.rt?.depthTexture?.dispose(); K.rt?.dispose(); K.rt = null; K.g = null; }

  // ------------------------------------------------------------------ lalu lintas
  buildLalin(scene) {
    const kotak = (w, h, l, y, z) => { const g = new THREE.BoxGeometry(w, h, l); g.translate(0, y, z); return g; }, bd = kotak(1.8, 0.75, 4.3, 0.75, 0), kb = kotak(1.6, 0.62, 2.3, 1.42, -0.15);
    const cat = (g, v) => { g.setAttribute('aK', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count).fill(v), 1)); return g; };
    const g = mergeGeometries([cat(bd, 0), cat(kb, 1)]); g.scale(0.001, 0.001, 0.001); this.nMobil = 700;
    this.mobil = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ uniforms: this.uni, vertexShader: 'attribute float aK; varying vec3 vN, vC; varying float vK, vD; void main(){ vK = aK; vN = normalize(mat3(instanceMatrix)*normal); vC = instanceColor; vec4 mv = viewMatrix*instanceMatrix*vec4(position,1.0); vD = -mv.z; gl_Position = projectionMatrix*mv; }',
      fragmentShader: 'uniform vec3 uSun, uKabut; uniform float uRapat; varying vec3 vN, vC; varying float vK, vD; void main(){ float l = 0.42 + 0.75*max(dot(normalize(vN), uSun), 0.0); vec3 c = mix(vC, vec3(0.05,0.07,0.10), vK*step(vN.y, 0.6)*0.9)*l; gl_FragColor = vec4(mix(c, uKabut, 1.0-exp(-vD*uRapat)), 1.0); }' }), this.nMobil);
    this.mobil.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(this.nMobil * 3), 3); this.mobil.frustumCulled = false; this.mobil.renderOrder = 2; this.mobil.visible = false; scene.add(this.mobil); this.jalur = [];
    const W = [[0.92, 0.92, 0.93], [0.92, 0.92, 0.93], [0.62, 0.64, 0.67], [0.10, 0.10, 0.12], [0.10, 0.10, 0.12], [0.62, 0.06, 0.06], [0.10, 0.20, 0.45], [0.72, 0.62, 0.42]]; for (let i = 0; i < this.nMobil; i++) this.mobil.instanceColor.setXYZ(i, ...W[Math.floor(hash(i * 5.3) * W.length)]);
  }
  isiLalin(K) {      // K.jalan: [[lebar_jalur_m, [[lon,lat],...]], ...] jalan besar di sekitar titik
    K.J = K.jalan.map(([lj, L]) => { const p = L.map(q => this.xz(...q)), s = [0]; for (let i = 1; i < p.length; i++) s.push(s[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); return { p, s, L: s[s.length - 1], lj }; }).filter(j => j.L > 0.06);
  }
  tickLalin(t) {
    const K = this.kota.find(k => k.g && k.dekat && k.J && k.J.length); this.mobil.visible = !!K; if (!K) return;
    const J = K.J, tot = J.reduce((a, j) => a + j.L, 0), M = new THREE.Matrix4(), jarak = Math.max(0.022, tot * 2 / this.nMobil); let n = 0;
    for (let a = 0; a < J.length && n < this.nMobil; a++) for (const arah of [1, -1]) {
      const j = J[a], m = Math.floor(j.L / jarak); for (let k = 0; k < m && n < this.nMobil; k++) {
        const id = a * 131 + k * 7 + (arah > 0 ? 0 : 3), v = 0.0075 + 0.005 * hash(id * 1.7); let s = (k * jarak + hash(id) * jarak * 0.6 + v * t) % j.L; if (arah < 0) s = j.L - s; let i = 0; while (i < j.s.length - 2 && j.s[i + 1] < s) i++;
        const A = j.p[i], B = j.p[i + 1], L = j.s[i + 1] - j.s[i] || 1, u = (s - j.s[i]) / L, dx = (B[0] - A[0]) / L * arah, dz = (B[1] - A[1]) / L * arah, lj = (j.lj * (0.55 + 0.9 * Math.round(hash(id * 9.1)))) / 1000, x = A[0] + (B[0] - A[0]) * u + dz * lj, z = A[1] + (B[1] - A[1]) * u - dx * lj, b = 1.15;
        M.set(-dz * b, 0, dx * b, x, 0, b, 0, this.h(x, z) + 0.0004, dx * b, 0, dz * b, z, 0, 0, 0, 1); this.mobil.setMatrixAt(n++, M);
      }
    }
    this.mobil.count = n; this.mobil.instanceMatrix.needsUpdate = true;
  }
}

const LENG = 'uniform float uLeng; uniform vec3 uCam; float turun(vec2 p){ vec2 d = p - uCam.xz; return uLeng*dot(d,d); }\n';
export const UDARA = `uniform vec3 uKabut, uSun; uniform float uRapat;
vec3 udara(vec3 c, float d, float hKam, vec3 arah){      // kabut atmosfer: tebal di dekat tanah, menipis dengan ketinggian kamera; hangat ke arah matahari
  float e = uRapat/(1.0 + max(hKam,0.0)*0.28), f = 1.0 - exp(-d*e); vec3 k = uKabut + vec3(0.30,0.18,0.02)*pow(max(dot(arah,uSun),0.0), 6.0); return mix(c, k, clamp(f, 0.0, 0.94)); }
vec3 redam(vec3 c){ float l = max(dot(c, vec3(0.299,0.587,0.114)), 1e-4); return l > 0.66 ? c*((0.66 + (l - 0.66)*0.40)/l) : c; }      // atap putih & pasir tidak menyala\n`;
const AWAN = 'uniform sampler2D uAwan; uniform vec2 uAwanB; uniform float uAwanA; float awan(vec2 p, float lap){ vec2 q = p*0.0105 + uAwanB*0.10 + lap*vec2(0.13,0.07); float a = texture2D(uAwan, q).r, b = texture2D(uAwan, p*0.0021 + uAwanB*0.03 + 0.37).g; float c = texture2D(uAwan, p*0.00047 + 0.11).g; return smoothstep(0.62 + lap*0.08, 0.98 + lap*0.04, a*0.66 + b*0.36 + c*0.26 - 0.02); }\n';

export const BAYANG = `uniform vec4 uBola; float bola(vec3 w, vec3 s){ if (uBola.w <= 0.0) return 1.0; vec3 L = uBola.xyz - w; float t = dot(L, s); if (t < 0.0) return 1.0; return smoothstep(uBola.w*0.80, uBola.w*(1.04 + t*1.2), length(L - s*t)); }
uniform sampler2D uSd; uniform mat4 uSM; uniform float uSA; float bayang(vec3 w, float b){ if (uSA < 0.5) return 1.0; vec3 s = (uSM*vec4(w,1.0)).xyz*0.5 + 0.5; float e = min(min(s.x,1.0-s.x),min(s.y,1.0-s.y)); if (e < 0.001) return 1.0; float a = 0.0, z = s.z - b; const float p = 1.0/4096.0;
  a += step(z, texture2D(uSd, s.xy + vec2(-0.7,-0.3)*p).r); a += step(z, texture2D(uSd, s.xy + vec2(0.3,-0.8)*p).r); a += step(z, texture2D(uSd, s.xy + vec2(0.8,0.3)*p).r); a += step(z, texture2D(uSd, s.xy + vec2(-0.3,0.8)*p).r); return mix(1.0, a*0.25, smoothstep(0.0, 0.05, e)); }\n`;

const VS_UBIN = LENG + `varying vec2 vUv; varying vec3 vW, vN; varying float vD; void main(){ vUv = uv; vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; vN = normal; vec4 mv = modelViewMatrix*vec4(position,1.0); vec4 tr = viewMatrix*vec4(0.0, turun(w.xz), 0.0, 0.0); mv -= tr; vD = length(mv.xyz); gl_Position = projectionMatrix*mv; }`;
const FS_UBIN = AWAN + UDARA + BAYANG + `uniform vec3 uSunK; uniform sampler2D uA, uB; uniform vec3 uUA, uUB, uCam; uniform float uTx, uF, uAmb, uExpo, uSat, uTime, uBlobN; uniform vec4 uBlob[6], uRing[6]; uniform vec3 uBlobCol[6], uRingCol[6]; varying vec2 vUv; varying vec3 vW, vN; varying float vD;
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); } float n2(vec2 p){ vec2 i=floor(p), f=fract(p), u=f*f*(3.0-2.0*f); return mix(mix(h2(i),h2(i+vec2(1,0)),u.x), mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),u.x), u.y); }
void main(){
  vec3 a = texture2D(uA, vUv*uUA.x + uUA.yz).rgb, b = texture2D(uB, vUv*uUB.x + uUB.yz).rgb; float px = uTx*uF/max(vD, 0.01); vec3 c = mix(b, a, smoothstep(0.52*uAmb, 0.80*uAmb, px));
  float l = dot(c, vec3(0.299,0.587,0.114)); vec3 n = normalize(vN), arah = normalize(vW - uCam);
  // laut & danau: datar, gelap, kebiruan -> gelombang halus + kilau matahari
  float air = smoothstep(0.004, 0.0, vW.y)*smoothstep(-0.01, 0.11, c.b - c.r)*smoothstep(0.40, 0.08, l);
  if (air > 0.01) { float s = clamp(uCam.y*0.035, 0.03, 4.0), hp = smoothstep(uCam.y*9.0 + 1.0, uCam.y*1.2, vD); vec2 q = vW.xz/s; vec3 nn = normalize(vec3((n2(q*2.1 + uTime*0.5) + 0.6*n2(q.yx*4.7 - uTime*0.7) - 0.8)*0.20*hp, 1.0, (n2(q.yx*2.3 + 9.0 - uTime*0.4) + 0.6*n2(q*5.1 + 4.0 + uTime*0.6) - 0.8)*0.20*hp)); vec3 r = reflect(arah, nn); float sp = max(dot(r, uSun), 0.0), gl = pow(sp, 90.0)*0.55 + pow(sp, 10.0)*0.16;
    float fr = pow(1.0 - max(-arah.y, 0.0), 4.0); c = mix(c, c*0.72 + vec3(0.012,0.055,0.105) + uKabut*0.30*fr, air*0.85) + vec3(1.0,0.93,0.78)*gl*air; }
  c = max(mix(vec3(l), c, uSat) - 0.010, 0.0)*1.10; float lam = max(dot(n, uSun), 0.0); c *= mix(1.0, 0.46 + 0.80*lam, 0.85*(1.0 - air));
  if (vD < 6.0) c *= mix(0.52, 1.0, mix(1.0, bayang(vW, 0.00035), smoothstep(6.0, 3.0, vD)))*mix(0.40, 1.0, bola(vW, uSunK));
  c *= 1.0 - 0.50*uAwanA*awan(vW.xz + uSun.xz/uSun.y*2.8, 0.0);
  for (int i=0;i<6;i++){ vec4 g = uRing[i]; if (g.w > 0.001) { float dd = length(vW.xz - g.xy); c += uRingCol[i]*exp(-pow((dd - g.z)/(0.0022 + 0.028*g.z), 2.0))*g.w*1.7; } vec4 q = uBlob[i]; if (uBlobN > 0.5 && q.w > 0.001) { float dd = length(vW.xz - q.xy); c = mix(c, uBlobCol[i], 0.20*smoothstep(q.z, q.z*0.2, dd)*q.w); c += uBlobCol[i]*smoothstep(q.z*0.90, q.z*0.985, dd)*smoothstep(q.z*1.04, q.z*0.985, dd)*q.w*1.6; } }
  c = redam(c*uExpo); gl_FragColor = vec4(udara(c, vD, uCam.y, arah), 1.0);
}`;

const VS_AWAN = LENG + 'varying vec3 vW; varying float vD, vT; void main(){ vT = max(abs(position.x), abs(position.z)); vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; w.y -= turun(w.xz); vec4 mv = viewMatrix*w; vD = length(mv.xyz); gl_Position = projectionMatrix*mv; }';
const FS_AWAN = AWAN + UDARA + `uniform float uA2, uLap; uniform vec3 uCam; varying vec3 vW; varying float vD, vT; void main(){ float k = awan(vW.xz, uLap); if (k < 0.004) discard; float dpn = awan(vW.xz + uSun.xz*2.4, uLap), ls = clamp(0.62 + 0.55*(k - dpn) + 0.32*k, 0.0, 1.25);
  vec3 c = mix(vec3(0.55,0.62,0.74), vec3(1.10,1.07,1.02), ls); float a = k*uA2*(uLap < 0.5 ? 0.92 : 0.55)*smoothstep(1.0, 0.72, vT); gl_FragColor = vec4(udara(c, vD*0.7, uCam.y, normalize(vW - uCam)), a); }`;

const GEPENG = 'uniform vec4 uGp; uniform vec3 uGp2; float gepeng(vec2 p){ if (uGp.w < 0.001) return 0.0; vec2 a = p - uGp.xy, d = uGp2.xy; float t = clamp(dot(a, d)/max(dot(d, d), 1e-9), -1.0, 1.0); return uGp.w*smoothstep(uGp.z, uGp.z*0.84, length(a - d*t)); }\n';      // atap & pohon persis di bawah durian raksasa ikut rata
export const VS_KOTA = LENG + GEPENG + 'attribute vec4 aT; varying vec4 vT; flat varying float vA; varying vec3 vN, vW; varying float vD; void main(){ vT = aT; vA = fract(aT.z*0.61803); vN = normal; vec4 p = vec4(position,1.0), w = modelMatrix*p; float gp = gepeng(w.xz); p.y = mix(p.y, uGp2.z, gp); w.y = p.y; vW = w.xyz; vec4 mv = modelViewMatrix*p; vD = length(mv.xyz); gl_Position = projectionMatrix*mv; }';
export const ORTO = 'uniform sampler2D uO1, uO2; uniform vec4 uK1, uK2; vec3 orto(vec2 p){ vec2 a = (p - uK1.xy)/(uK1.zw - uK1.xy), b = (p - uK2.xy)/(uK2.zw - uK2.xy); float e = min(min(a.x, 1.0-a.x), min(a.y, 1.0-a.y)); vec3 k = texture2D(uO2, vec2(b.x, 1.0-b.y)).rgb, h = texture2D(uO1, vec2(a.x, 1.0-a.y)).rgb; return mix(k, h, smoothstep(0.0, 0.04, e)); }\n';
export const FS_KOTA = ORTO + UDARA + BAYANG + `uniform float uExpo, uSat; uniform vec3 uCam; varying vec4 vT; flat varying float vA; varying vec3 vN, vW; varying float vD; float h1(float x){ return fract(sin(x*78.233)*43758.5453); }
void main(){ vec3 n = normalize(vN), arah = normalize(vW - uCam), c; float lam = max(dot(n, uSun), 0.0), sh = vD < 5.0 ? bayang(vW + n*0.0006, 0.0004) : 1.0, ter = min(lam, lam*sh);
  if (vT.w < 0.0) { c = orto(vW.xz); float l = dot(c, vec3(0.299,0.587,0.114)); c = max(mix(vec3(l), c, uSat) - 0.010, 0.0)*1.10; c *= n.y > 0.985 ? 0.70 + 0.30*sh : 0.56 + 0.68*ter; }
  else { float k = h1(vA + 0.13), H = vT.w; vec3 cat = k < 0.46 ? vec3(0.78,0.76,0.71) : k < 0.60 ? vec3(0.72,0.65,0.53) : k < 0.71 ? vec3(0.58,0.61,0.62) : k < 0.80 ? vec3(0.66,0.52,0.41) : k < 0.88 ? vec3(0.52,0.62,0.57) : k < 0.94 ? vec3(0.70,0.59,0.60) : vec3(0.44,0.42,0.41);
    bool rumah = H < 7.2; float lt = rumah ? 3.6 : 3.4, u = vT.x/(rumah ? 3.6 + 1.8*h1(vA + 0.7) : 2.5 + 1.5*h1(vA + 0.7)), v = vT.y/lt; vec2 fw = vec2(fwidth(u), fwidth(v)) + 1e-4, f = vec2(fract(u), fract(v)); float id = h1(floor(u)*0.317 + floor(v)*0.713 + vA*3.0), lb = rumah ? 0.17 : 0.27, jarang = rumah ? step(0.42, id) : step(0.10, id); bool kc = H > 17.0 && h1(vA + 0.31) > 0.5; if (kc) { lb = 0.44; jarang = 1.0; }
    float mx = smoothstep(0.5 - lb - fw.x, 0.5 - lb + fw.x, f.x)*smoothstep(0.5 + lb + fw.x, 0.5 + lb - fw.x, f.x), my = smoothstep(0.30 - fw.y, 0.30 + fw.y, f.y)*smoothstep(0.78 + fw.y, 0.78 - fw.y, f.y), jauh = smoothstep(0.75, 0.30, max(fw.x, fw.y)); float jd = mix(lb*(rumah ? 0.5 : 0.85), mx*my*jarang, jauh);
    vec3 kaca = mix(vec3(0.045,0.060,0.080), vec3(0.30,0.40,0.52), 0.18 + 0.5*h1(id + 0.5)); if (kc) cat = mix(cat, vec3(0.40,0.48,0.54), 0.6); cat *= 0.90 + 0.14*h1(floor(vT.y*0.7) + vA); c = mix(cat*0.62, kaca, jd*0.92);
    c *= mix(0.86, 1.0, smoothstep(0.0, 0.05 + fw.y, abs(f.y - 0.02))*jauh + 1.0 - jauh); c *= (0.40 + 0.92*ter)*mix(0.52, 1.0, smoothstep(0.0, 4.0, vT.y)); }
  c *= mix(0.40, 1.0, bola(vW, uSun)); gl_FragColor = vec4(udara(redam(c*uExpo), vD, uCam.y, arah), 1.0); }`;
export const VS_POHON = GEPENG + 'varying vec3 vN, vW, vL; varying float vD; void main(){ mat4 m = modelMatrix*instanceMatrix; vL = position; vN = normalize(mat3(m)*normal); vec4 w = m*vec4(position,1.0); w.y = mix(w.y, uGp2.z, gepeng(w.xz)); vW = w.xyz; vec4 mv = viewMatrix*w; vD = length(mv.xyz); gl_Position = projectionMatrix*mv; }';
export const FS_POHON = ORTO + UDARA + BAYANG + `uniform float uExpo, uSat; uniform vec3 uCam; varying vec3 vN, vW, vL; varying float vD; float h3(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7)))*43758.5453); }
void main(){ vec3 c = orto(vW.xz), n = normalize(vN); float l = dot(c, vec3(0.299,0.587,0.114)); vec3 hj = vec3(0.14,0.24,0.09)*(0.6 + 2.6*l); c = mix(c, hj, 0.35 + 0.4*smoothstep(0.30, 0.50, l)); c = mix(vec3(dot(c, vec3(0.299,0.587,0.114))), c, uSat);
  float r = h3(floor(vL*7.0) + floor(vW.xzx*300.0)*0.01), lam = max(dot(n, uSun), 0.0)*(vD < 4.0 ? mix(0.35, 1.0, bayang(vW + n*0.001, 0.0008)*bola(vW, uSun)) : 1.0); c *= (0.42 + 0.92*lam)*(0.76 + 0.42*r)*mix(0.55, 1.0, smoothstep(-0.7, 0.5, vL.y)); gl_FragColor = vec4(udara(c*uExpo, vD, uCam.y, normalize(vW - uCam)), 1.0); }`;
