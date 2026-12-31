// Peta 3D: proyeksi, relief dari DEM, citra satelit, langit, awan, debu cahaya.
import * as THREE from 'three';
import { hexRGB, hash, rng, warna } from './util.js';
import { Nyata, fsNyata } from './nyata.js';

const KM_EQ = 40075.016686;
export const merc = (lon, lat) => {
  const r = lat * Math.PI / 180;
  return [(lon + 180) / 360, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2];
};

export class Peta {
  constructor(D, base) {
    this.D = D; this.base = base;
    const [lon, lat] = D.peta.pusat;
    [this.Xc, this.Yc] = merc(lon, lat);
    this.K = KM_EQ * Math.cos(lat * Math.PI / 180);     // km per satuan dunia (zoom 0)
    this.EX = (D.gaya && D.gaya.relief) || 1.7;          // pembesaran relief
    // pusat & jari-jari wilayah (km): dasar skala semua efek (kabupaten ±19 km, kota ±4 km)
    const W = D.wilayah || []; this.C = [0, 0]; this.R = 20;
    if (W.length > 2) {
      const P = W.map(([lo, la]) => this.xz(lo, la));
      this.C = [P.reduce((a, p) => a + p[0], 0) / P.length, P.reduce((a, p) => a + p[1], 0) / P.length];
      this.R = Math.max(...P.map(p => Math.hypot(p[0] - this.C[0], p[1] - this.C[1]))) * 0.85;
    }
  }
  // lon/lat -> koordinat lokal km (x timur, z selatan)
  xz(lon, lat) { const [X, Y] = merc(lon, lat); return [(X - this.Xc) * this.K, (Y - this.Yc) * this.K]; }
  lonlat(x, z) { const X = this.Xc + x / this.K, Y = this.Yc + z / this.K; return [X * 360 - 180, Math.atan(Math.sinh(Math.PI * (1 - 2 * Y))) * 180 / Math.PI]; }
  v3(lon, lat, up = 0) { const [x, z] = this.xz(lon, lat); return new THREE.Vector3(x, this.h(x, z) + up, z); }

  async load() {
    const get = async (f, type) => { const r = await fetch(this.base + f); if (!r.ok) throw new Error('gagal memuat ' + f); return type === 'buf' ? r.arrayBuffer() : r.blob(); };
    const lepas = t => { t.onUpdate = () => { t.onUpdate = null; t.image.close?.(); }; return t; };      // sesudah terpasang di GPU, salinan di memori dibuang (±1,5 GB per pekerja)
    const tex = async f => {
      const bmp = await createImageBitmap(await get(f), { imageOrientation: 'flipY' });
      const t = new THREE.Texture(bmp); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false;
      t.anisotropy = 4; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; return lepas(t);
    };
    this.L = [];
    for (const key of ['jauh', 'dekat']) {
      const e = this.D.peta[key]; if (!e) continue;
      const s = 1 / Math.pow(2, e.z);
      const L = { key, e, X0: e.x0 * s, Y0: e.y0 * s, X1: e.x1 * s, Y1: e.y1 * s, gw: e.gw, gh: e.gh,
        H: new Float32Array(await get(e.dem, 'buf')), tex: await tex(e.img) };
      if (e.jalan) {      // jarak ke jalan (meter) -> garis putih transparan di shader; data, bukan warna: tanpa mipmap & tanpa konversi warna
        const T = new THREE.Texture(await createImageBitmap(await get(e.jalan), { imageOrientation: 'flipY', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }));
        T.flipY = false; T.generateMipmaps = false; T.minFilter = T.magFilter = THREE.LinearFilter; T.needsUpdate = true; L.jalan = lepas(T);
      }
      this.L.push(L);
    }
    this.rinci = [];      // petak citra zoom tinggi (opsional), ditempel di shader di atas citra dasar
    for (const e of this.D.peta.rinci || []) {
      const s = 1 / Math.pow(2, e.z), x = X => (X * s - this.Xc) * this.K, z = Y => (Y * s - this.Yc) * this.K, T = await tex(e.img); T.anisotropy = 8;
      this.rinci.push({ tex: T, box: new THREE.Vector4(x(e.x0), z(e.y0), x(e.x1), z(e.y1)), tepi: this.D.gaya?.rinci_tepi ?? 0.09 });
    }
    this.area = null;     // area menyala (opsional): tekstur jarak ke batas kabupaten + tiap area
    if (this.D.peta.area) {
      const e = this.D.peta.area, T = []; for (const f of e.img) { const q = new THREE.Texture(await createImageBitmap(await get(f), { imageOrientation: 'flipY', colorSpaceConversion: 'none', premultiplyAlpha: 'none' })); q.flipY = false; q.generateMipmaps = false; q.minFilter = q.magFilter = THREE.LinearFilter; q.needsUpdate = true; T.push(q); }
      const a = this.xz(...e.sudut[0]), b = this.xz(...e.sudut[1]); this.area = { e, T, box: new THREE.Vector4(a[0], a[1], b[0], b[1]), rmaks: Math.hypot(b[0] - a[0], b[1] - a[1]) };
    }
    this.near = this.L.find(l => l.key === 'dekat'); this.far = this.L.find(l => l.key === 'jauh');
    this.osm = null;
    if (this.D.peta.osm) { try { this.osm = await (await fetch(this.base + this.D.peta.osm)).json(); } catch (e) { console.log('osm gagal: ' + e); } }
  }
  // lapisan neon dari OSM: jalan per kelas, sungai, waduk -> kanvas (garis inti + pendar) dalam ruang Mercator.
  // Dua tekstur: "lebar" (seluas citra dekat) dan "rinci" (kotak wilayah + margin) supaya garis tetap tajam saat kamera dekat.
  neonKanvas(X0, Y0, X1, Y1, w, h, k) {
    const O = this.osm, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
    g.fillStyle = '#000'; g.fillRect(0, 0, w, h);
    const sx = w / (X1 - X0), sy = h / (Y1 - Y0);
    const path = (pts, close) => {
      g.beginPath();
      for (let i = 0; i < pts.length; i++) { const [X, Y] = merc(pts[i][0], pts[i][1]); const x = (X - X0) * sx, y = (Y - Y0) * sy; i ? g.lineTo(x, y) : g.moveTo(x, y); }
      if (close) g.closePath();
    };
    g.lineJoin = g.lineCap = 'round';
    const N = { tol: '#ff4fe0', utama: '#ff3d9a', kedua: '#2fe0ff', ketiga: '#5d7dff', kecil: '#3a4cd6', rel: '#b06bff', sungai: '#2f8bff', air: '#3fb0ff',
                ...((this.D.gaya && this.D.gaya.neon_warna) || {}) };
    for (const a of O.air) { path(a, true); g.globalAlpha = 0.45; g.fillStyle = '#0a2f7a'; g.fill(); g.globalAlpha = 0.9; g.strokeStyle = N.air; g.lineWidth = 1.4 * k; g.stroke(); }
    for (const [kl, ln] of O.sungai) { path(ln); g.globalAlpha = kl === 'river' ? 0.9 : 0.35; g.strokeStyle = N.sungai; g.lineWidth = (kl === 'river' ? 1.8 : 0.9) * k; g.stroke(); }
    const ST = [['kecil', 0.30, 0.8], ['ketiga', 0.62, 1.2], ['rel', 0.8, 1.3], ['kedua', 0.95, 1.7], ['utama', 1, 2.3], ['tol', 1, 2.8]];
    for (const [kl, al, lw] of ST) { g.globalAlpha = al; g.strokeStyle = N[kl]; g.lineWidth = lw * k; for (const ln of (O.jalan[kl] || [])) { path(ln); g.stroke(); } }
    g.globalAlpha = 1;
    const b = document.createElement('canvas'); b.width = w; b.height = h; const gb = b.getContext('2d');
    gb.filter = `blur(${Math.max(2, 4 * k)}px)`; gb.drawImage(c, 0, 0); gb.filter = 'none';
    g.globalCompositeOperation = 'lighter'; g.globalAlpha = 0.9; g.drawImage(b, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = true; t.generateMipmaps = true;
    t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 8; t.needsUpdate = true; return t;
  }
  neonTex() {
    if (!this.osm) return null;
    const L = this.near, ar = L.gh / L.gw;
    const lw = ar > 1 ? Math.round(4096 / ar) : 4096, pxL = lw / ((L.X1 - L.X0) * this.K);
    const lebar = this.neonKanvas(L.X0, L.Y0, L.X1, L.Y1, lw, ar > 1 ? 4096 : Math.round(4096 * ar), Math.min(4, Math.max(0.5, pxL * this.R / 1013)));
    // kotak rinci: batas wilayah + margin 14%
    const ring = this.D.wilayah || [];
    let X0 = L.X0, Y0 = L.Y0, X1 = L.X1, Y1 = L.Y1;
    if (ring.length > 2) {
      const M = ring.map(([lo, la]) => merc(lo, la)), xs = M.map(m => m[0]), ys = M.map(m => m[1]);
      const mx = (Math.max(...xs) - Math.min(...xs)) * 0.14, my = (Math.max(...ys) - Math.min(...ys)) * 0.14;
      X0 = Math.max(L.X0, Math.min(...xs) - mx); X1 = Math.min(L.X1, Math.max(...xs) + mx);
      Y0 = Math.max(L.Y0, Math.min(...ys) - my); Y1 = Math.min(L.Y1, Math.max(...ys) + my);
    }
    const r2 = (Y1 - Y0) / (X1 - X0), S = (this.D.gaya && this.D.gaya.neon_px) || 4096;
    const w = r2 > 1 ? Math.round(S / r2) : S, h = r2 > 1 ? S : Math.round(S * r2);
    const kpx = w / ((X1 - X0) * this.K) * this.R / 760;   // tebal garis ∝ px/km × skala wilayah (tetap tipis di layar)
    const rinci = this.neonKanvas(X0, Y0, X1, Y1, w, h, Math.min(5, Math.max(0.6, kpx)));
    this.detBox = new THREE.Vector4((X0 - this.Xc) * this.K, (Y0 - this.Yc) * this.K, (X1 - this.Xc) * this.K, (Y1 - this.Yc) * this.K);
    return { lebar, rinci };
  }
  // tinggi (km, sudah dibesarkan) di titik lokal x,z
  h(x, z) {
    const X = this.Xc + x / this.K, Y = this.Yc + z / this.K;
    for (const L of [this.near, this.far]) {
      if (!L) continue;
      const u = (X - L.X0) / (L.X1 - L.X0), v = (Y - L.Y0) / (L.Y1 - L.Y0);
      if (u < 0 || u > 1 || v < 0 || v > 1) continue;
      const fx = u * (L.gw - 1), fy = v * (L.gh - 1), i = Math.min(L.gw - 2, Math.floor(fx)), j = Math.min(L.gh - 2, Math.floor(fy));
      const a = fx - i, b = fy - j, H = L.H, w = L.gw;
      const m = (H[j * w + i] * (1 - a) + H[j * w + i + 1] * a) * (1 - b) + (H[(j + 1) * w + i] * (1 - a) + H[(j + 1) * w + i + 1] * a) * b;
      return Math.max(m, 0) / 1000 * this.EX;
    }
    return 0;
  }

  build(scene) {
    this.scene = scene;
    const lin = h => new THREE.Color().setRGB(...hexRGB(h), THREE.SRGBColorSpace);
    const G = this.D.gaya || {};
    this.fogCol = lin(G.kabut || '#a9c0d3');
    scene.fog = new THREE.FogExp2(this.fogCol, G.kabut_rapat || 0.0042);
    this.uni = {
      uTime: { value: 0 }, uSun: { value: new THREE.Vector3(0.45, 0.8, 0.35).normalize() },
      uDim: { value: 0 }, uTint: { value: lin('#ffb72b') }, uTintAmt: { value: 0 },
      uBlob: { value: Array.from({ length: 6 }, () => new THREE.Vector4()) },
      uBlobCol: { value: Array.from({ length: 6 }, () => new THREE.Color()) },
      uRing: { value: Array.from({ length: 6 }, () => new THREE.Vector4()) },
      uRingCol: { value: Array.from({ length: 6 }, () => new THREE.Color()) },
      uFogCol: { value: this.fogCol }, uFogDen: { value: G.kabut_rapat || 0.0042 },
      uCloud: { value: 1 }, uExpo: { value: G.terang || 1.18 }, uSat: { value: 1.1 },
      uNightIn: { value: 0 }, uNightOut: { value: 0 }, uNeonIn: { value: 0 }, uNeonOut: { value: 0 },
      uRevC: { value: new THREE.Vector2() }, uRevR: { value: 1e5 }, uRevBase: { value: 1 },
      uNeonGain: { value: G.neon_terang ?? 0.75 }, uMeriah: { value: G.cahaya === 'meriah' ? 1 : 0 }, uRevW: { value: 0.03 * this.R }, uRevRamp: { value: 0.08 * this.R }, uRingW: { value: (G.riak_lebar ?? 0.0085) * this.R },
    };
    this.nyata = G.nyata ? new Nyata(this.D, this) : null;      // opsional: awan 3D, laut berkilau, matahari samping (nyata.js)
    this.dayFog = this.fogCol.clone(); this.nightFog = lin(G.kabut_malam || '#0e1a30');
    this.daySky = lin(G.langit || '#163a66'); this.nightSky = lin('#03070f');
    const neon = this.neonTex();
    this.meshes = [];
    for (const L of this.L) {
      const isNear = L === this.near;
      const g = this.grid(L, isNear);
      const m = new THREE.ShaderMaterial({
        uniforms: { ...this.uni, ...(this.nyata?.u || {}), map: { value: L.tex }, uMask: { value: isNear ? this.maskTex() : null }, uMaskOn: { value: isNear ? 1 : 0 },
                    uNeonTex: { value: isNear && neon ? neon.lebar : null }, uNeonDet: { value: isNear && neon ? neon.rinci : null },
                    uDetBox: { value: this.detBox || new THREE.Vector4() }, uNeonOn: { value: isNear && neon ? 1 : 0 },
                    uEdge: { value: isNear && this.far ? 0.035 : 0 } },
        vertexShader: VS, fragmentShader: (q => this.nyata ? fsNyata(q) : q)(this.rinci.length || L.jalan || this.area ? fsTambah(this.rinci.length, !!L.jalan, this.area ? this.area.e : null) : FS), transparent: isNear && !!this.far, depthWrite: true,
      });
      if (L.jalan) Object.assign(m.uniforms, { uJln: { value: L.jalan }, uJlnM: { value: L.e.jalan_m || 96 }, uJlnA: { value: G.jalan_putih_alfa ?? 1 } });
      if (this.area) { this.area.T.forEach((q, i) => { m.uniforms['uAr' + i] = { value: q }; }); Object.assign(m.uniforms, this.area.u ||= { uArB: { value: this.area.box }, uArS: { value: Math.max(0.35, this.R / 32) }, uArK: { value: this.area.e.isi.map(() => new THREE.Vector4()) }, uArC: { value: this.area.e.isi.map(a => lin(warna(a.warna))) }, uArP: { value: this.area.e.isi.map(a => new THREE.Vector2(...this.xz(...a.asal))) } }); }
      this.rinci.forEach((r, i) => { m.uniforms['uRc' + i] = { value: r.tex }; m.uniforms['uRb' + i] = { value: r.box }; m.uniforms['uRt' + i] = { value: r.tepi }; });
      const mesh = new THREE.Mesh(g, m); mesh.renderOrder = isNear ? 1 : 0; mesh.frustumCulled = false;
      scene.add(mesh); this.meshes.push(mesh);
    }
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(2500, 32, 16), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false, fog: false,
      uniforms: { top: { value: this.daySky.clone() }, hor: { value: this.fogCol } },
      vertexShader: 'varying vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
      fragmentShader: 'uniform vec3 top, hor; varying vec3 vP; void main(){ float y = normalize(vP).y; vec3 c = mix(hor, top, pow(clamp(y,0.0,1.0),0.55)); gl_FragColor = vec4(c,1.0); }',
    }));
    this.sky.renderOrder = -1; scene.add(this.sky);
    this.buildClouds(scene); this.buildDust(scene); this.nyata?.build(scene);
  }

  grid(L, isNear) {
    const { gw, gh, H } = L, n = gw * gh;
    const pos = new Float32Array(n * 3), uv = new Float32Array(n * 2);
    const nr = this.near, far = !isNear && nr;
    for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) {
      const k = j * gw + i, u = i / (gw - 1), v = j / (gh - 1);
      const X = L.X0 + (L.X1 - L.X0) * u, Y = L.Y0 + (L.Y1 - L.Y0) * v;
      let y = Math.max(H[k], -40) / 1000 * this.EX;
      if (far) {      // relief jauh diturunkan di bawah area dekat supaya tidak tembus
        const a = (X - nr.X0) / (nr.X1 - nr.X0), b = (Y - nr.Y0) / (nr.Y1 - nr.Y0);
        const e = Math.min(a, 1 - a, b, 1 - b);
        if (e > 0.04) y -= Math.max(0.05, 0.03 * this.R) * Math.min(1, (e - 0.04) / 0.03);
      }
      pos[k * 3] = (X - this.Xc) * this.K; pos[k * 3 + 1] = y; pos[k * 3 + 2] = (Y - this.Yc) * this.K;
      uv[k * 2] = u; uv[k * 2 + 1] = 1 - v;
    }
    const idx = new Uint32Array((gw - 1) * (gh - 1) * 6); let q = 0;
    for (let j = 0; j < gh - 1; j++) for (let i = 0; i < gw - 1; i++) {
      const a = j * gw + i, b = a + 1, c = a + gw, d = c + 1;
      idx[q++] = a; idx[q++] = c; idx[q++] = b; idx[q++] = b; idx[q++] = c; idx[q++] = d;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeVertexNormals();
    return g;
  }

  maskTex() {   // topeng wilayah (putih di dalam) selaras dengan citra dekat
    const L = this.near, w = 1024, h = Math.round(1024 * L.gh / L.gw);
    const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
    g.fillStyle = '#000'; g.fillRect(0, 0, w, h);
    const ring = this.D.wilayah || [];
    if (ring.length > 2) {
      g.filter = 'blur(2px)'; g.fillStyle = '#fff'; g.beginPath();
      ring.forEach(([lo, la], i) => { const [X, Y] = merc(lo, la); const px = (X - L.X0) / (L.X1 - L.X0) * w, py = (Y - L.Y0) / (L.Y1 - L.Y0) * h; i ? g.lineTo(px, py) : g.moveTo(px, py); });
      g.closePath(); g.fill();
    }
    const t = new THREE.CanvasTexture(c); t.flipY = true; t.needsUpdate = true; return t;
  }

  // awan: gugus gumpalan bertekstur (4 varian) di ketinggian ±1,2-2 km nyata; area cerita (penanda) dibiarkan bersih.
  // Malam: abu-biru gelap, bagian yang dekat kota disinari jingga (polusi cahaya). Memudar bila kamera terlalu dekat.
  awanTex(seed) {
    const c = document.createElement('canvas'); c.width = 512; c.height = 320; const g = c.getContext('2d'), r = rng(seed);
    for (let i = 0; i < 60; i++) {
      const t = i / 60, x = 256 + (r() - 0.5) * 330 * (0.4 + 0.6 * Math.sin(t * Math.PI)), y = 190 - r() * 120 * Math.sin(t * Math.PI) - r() * 30, rad = 34 + r() * 70 * Math.sin(t * Math.PI + 0.3);
      const gr = g.createRadialGradient(x, y, 0, x, y, rad);
      gr.addColorStop(0, 'rgba(255,255,255,0.78)'); gr.addColorStop(0.55, 'rgba(255,255,255,0.38)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
      g.fillStyle = gr; g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill();
    }
    g.globalCompositeOperation = 'source-atop';        // bayangan bawah awan
    const sh = g.createLinearGradient(0, 60, 0, 300); sh.addColorStop(0, 'rgba(255,255,255,0)'); sh.addColorStop(0.55, 'rgba(150,160,182,0.45)'); sh.addColorStop(1, 'rgba(95,105,128,0.85)');
    g.fillStyle = sh; g.fillRect(0, 0, 512, 320);
    g.globalCompositeOperation = 'destination-out';    // tepi berserabut
    for (let i = 0; i < 900; i++) { const x = r() * 512, y = r() * 320, rr = 2 + r() * 9; g.fillStyle = `rgba(0,0,0,${0.05 + r() * 0.12})`; g.beginPath(); g.arc(x, y, rr, 0, 7); g.fill(); }
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
  }
  buildClouds(scene) {
    const G = this.D.gaya || {}, R = this.R, C = this.C, TX = [3, 11, 19, 27].map(k => this.awanTex(k));
    const bersih = Object.values(this.D.peta.penanda || {}).map(p => this.xz(...p.lonlat));
    const jarakBersih = G.awan_bersih_km ?? Math.max(2.2, 0.8 * R);
    this.clouds = []; const r = rng(41), span = Math.max(36, 9 * R), N = G.awan_jumlah ?? 70;
    let tries = 0;
    while (this.clouds.length < N * 6 && tries++ < N * 12) {
      const cx = C[0] + (r() - 0.5) * span, cz = C[1] + (r() - 0.5) * span;
      if (bersih.some(([x, z]) => Math.hypot(x - cx, z - cz) < jarakBersih)) continue;
      const alt = (G.awan_tinggi ?? 1.5) * this.EX * (0.85 + 0.35 * r()), sz = (G.awan_ukuran ?? 1.6) * (0.7 + 0.9 * r()), np = 4 + Math.floor(r() * 4);
      for (let k = 0; k < np; k++) {
        const m = new THREE.SpriteMaterial({ map: TX[Math.floor(r() * 4)], transparent: true, depthWrite: false, opacity: 0, fog: true });
        const s = new THREE.Sprite(m), w = sz * (0.7 + 0.6 * r());
        s.scale.set(w * 1.6, w, 1); m.rotation = (r() - 0.5) * 0.3;
        s.userData = { x: cx + (r() - 0.5) * sz * 1.6, z: cz + (r() - 0.5) * sz * 1.2, y: alt + (r() - 0.3) * sz * 0.25, o: 0.55 + 0.35 * r(), w,
                       kota: Math.exp(-Math.hypot(cx - C[0], cz - C[1]) / (1.4 * R)) };
        s.renderOrder = 5; scene.add(s); this.clouds.push(s);
      }
    }
    // terjun superhero: satu gugus awan tepat di jalur terjun supaya kamera menembus awan
    if (((G.pembuka ?? 'superhero') === 'superhero') && this.D.adegan[0]) {
      const f = this.D.adegan[0].fokus, [fx, fz] = f ? this.xz(f.lon, f.lat) : C, alt = (G.awan_tinggi ?? 1.5) * this.EX;
      for (let k = 0; k < 7; k++) {
        const m = new THREE.SpriteMaterial({ map: TX[k % 4], transparent: true, depthWrite: false, opacity: 0, fog: true }), s = new THREE.Sprite(m), w = 1.4 + r() * 1.2;
        s.scale.set(w * 1.6, w, 1); s.userData = { x: fx + (r() - 0.5) * 2.2, z: fz + (r() - 0.5) * 1.8, y: alt + (r() - 0.5) * 0.4, o: 0.85, w, kota: 0.6 };
        s.renderOrder = 5; scene.add(s); this.clouds.push(s);
      }
    }
    this.awanSpan = span;
    // bintang di kubah langit (ikut skala langit)
    const NS = 1800, pos = new Float32Array(NS * 3), sz = new Float32Array(NS), rs = rng(5);
    for (let i = 0; i < NS; i++) {
      const u = rs(), v = 0.04 + rs() * 0.96, th = u * Math.PI * 2, ph = Math.asin(v);
      pos.set([Math.cos(th) * Math.cos(ph) * 2350, Math.sin(ph) * 2350, Math.sin(th) * Math.cos(ph) * 2350], i * 3); sz[i] = 1 + rs() * rs() * 3.2;
    }
    const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); sg.setAttribute('aS', new THREE.BufferAttribute(sz, 1));
    this.bintang = new THREE.Points(sg, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending,
      uniforms: { uA: { value: 0 } },
      vertexShader: 'attribute float aS; varying float vS; void main(){ vS = aS; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); gl_PointSize = aS; }',
      fragmentShader: 'uniform float uA; varying float vS; void main(){ float r = length(gl_PointCoord-0.5)*2.0; float a = smoothstep(1.0, 0.0, r)*uA*min(1.0, vS*0.5); gl_FragColor = vec4(vec3(0.85,0.9,1.0)*a, a); }' }));
    this.bintang.frustumCulled = false; this.bintang.renderOrder = -1; this.sky.add(this.bintang);
  }
  buildDust(scene) {
    const N = 240; this.dustN = N;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3));
    const sz = new Float32Array(N); for (let i = 0; i < N; i++) sz[i] = 0.5 + hash(i * 3.1) * 1.3;
    g.setAttribute('aS', new THREE.BufferAttribute(sz, 1));
    this.dust = new THREE.Points(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      uniforms: { uScale: { value: 1000 }, uA: { value: 0.0 }, uK: { value: Math.max(1.5, 0.42 * this.R) / 8 }, uCol: { value: new THREE.Color(2.2, 1.6, 0.8) } },
      vertexShader: 'attribute float aS; uniform float uScale, uK; varying float vF; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0); gl_Position = projectionMatrix*mv; float d = -mv.z; gl_PointSize = clamp(aS*0.03*uK*uScale/d, 1.0, 90.0); vF = smoothstep(0.4*uK, 1.5*uK, d) * (1.0 - smoothstep(4.0*uK, 7.0*uK, d)); }',
      fragmentShader: 'uniform float uA; uniform vec3 uCol; varying float vF; void main(){ float r = length(gl_PointCoord-0.5)*2.0; float a = smoothstep(1.0,0.0,r); a = a*a*uA*vF; gl_FragColor = vec4(uCol*a, a); }',
    }));
    this.dust.frustumCulled = false; this.dust.renderOrder = 9; scene.add(this.dust);
  }

  tick(t, cam, opt) {
    if (this.area) {      // gelombang warna dari pin ke seluruh area, lalu mengendap; dekat permukaan warnanya menipis supaya peta tetap jelas
      const smo = (a, b, x) => { const u = Math.max(0, Math.min(1, (x - a) / (b - a))); return u * u * (3 - 2 * u); }, dk = 0.10 + 0.90 * smo(1.6, 4.8, cam.position.y - this.h(cam.position.x, cam.position.z)); this.area.dk = dk;
      this.area.e.isi.forEach((a, i) => {
        let k = 0, t0 = 0; for (const n of a.nyala) { const v = smo(n.t, n.t + 0.25, t) * (1 - smo(n.t1 - 0.5, n.t1, t)) * n.kuat; if (v > k) { k = v; t0 = n.t; } }
        const lt = t - t0, u = Math.max(0, Math.min(1, lt / 1.2)), r = (1 - Math.pow(1 - u, 3)) * this.area.rmaks * 0.55; this.area.u.uArK.value[i].set(k * a.kuat * dk * (0.66 + 0.34 * Math.exp(-Math.max(0, lt - 1.1) * 1.3)), Math.max(0.01, r), k * dk * (1 - smo(0.8, 1.2, lt)), k * (0.35 + 0.65 * dk));
      });
    }
    const U = this.uni;
    U.uTime.value = t;
    this.sky.position.copy(cam.position); this.sky.scale.setScalar(Math.min(1, cam.far * 0.8 / 2500));
    // suasana: siang -> senja -> malam neon
    const nt = opt.malam || 0;
    U.uNightOut.value = nt; U.uNightIn.value = opt.malamDalam ?? nt;
    U.uNeonIn.value = opt.neonDalam || 0; U.uNeonOut.value = opt.neonLuar || 0;
    if (opt.radar) { U.uRevC.value.set(opt.radar[0], opt.radar[1]); U.uRevR.value = opt.radar[2]; U.uRevBase.value = opt.radar[3] ?? 0; }
    this.fogCol.copy(this.dayFog).lerp(this.nightFog, nt);
    if (this.scene && this.scene.fog) this.scene.fog.color.copy(this.fogCol);
    this.sky.material.uniforms.top.value.copy(this.daySky).lerp(this.nightSky, nt);
    U.uCloud.value = 1 - 0.8 * nt; U.uSat.value = 1.1 - 0.2 * nt;
    // awan melayang pelan; opasitas per adegan
    const sp = this.awanSpan, ang = (this.D.gaya || {}).awan_angin ?? 0.012 * this.R;
    for (const s of this.clouds) {
      const u = s.userData, x = this.C[0] + (((u.x - this.C[0] + t * ang + sp / 2) % sp) + sp) % sp - sp / 2;
      s.position.set(x, u.y, u.z);
      const d = cam.position.distanceTo(s.position), dekat = Math.min(1, Math.max(0, (d - 0.35 * u.w) / (0.9 * u.w)));
      s.material.opacity = u.o * opt.awan * dekat * (1 - 0.25 * nt) * ((this.D.gaya || {}).awan_tebal ?? 0.55);
      const kota = u.kota * nt;      // malam: biru gelap + jingga dari lampu kota
      if ((this.D.gaya || {}).cahaya === 'meriah') s.material.color.setRGB(1 - 0.78 * nt + 0.55 * kota, 1 - 0.76 * nt + 0.30 * kota, 1 - 0.62 * nt + 0.12 * kota);
      else s.material.color.setRGB(1 - 0.86 * nt + 0.30 * kota, 1 - 0.85 * nt + 0.17 * kota, 1 - 0.74 * nt + 0.08 * kota);
    }
    if (this.bintang) this.bintang.material.uniforms.uA.value = Math.max(0, nt - 0.25) / 0.75;
    // debu cahaya di sekitar kamera (dibungkus dalam kotak 8 km)
    const P = this.dust.geometry.attributes.position, B = Math.max(1.5, 0.42 * this.R), c = cam.position;
    for (let i = 0; i < this.dustN; i++) {
      const ox = hash(i * 1.7) * B + t * 0.06 * (hash(i * 9.1) - 0.5), oy = hash(i * 2.9) * B + t * 0.03, oz = hash(i * 5.3) * B + t * 0.05;
      const w = (o, cc) => ((o - cc) % B + B) % B - B / 2 + cc;
      P.setXYZ(i, w(ox, c.x), w(oy, c.y), w(oz, c.z));
    }
    P.needsUpdate = true;
    this.dust.material.uniforms.uA.value = opt.debu;
    this.dust.material.uniforms.uScale.value = 1920 / 2 / Math.tan(cam.fov * Math.PI / 360);
  }
}

const VS = `varying vec2 vUv; varying vec3 vW; varying vec3 vN; varying float vDepth;
void main(){ vUv = uv; vec4 w = modelMatrix * vec4(position,1.0); vW = w.xyz; vN = normalize(mat3(modelMatrix) * normal);
  vec4 mv = viewMatrix * w; vDepth = -mv.z; gl_Position = projectionMatrix * mv; }`;

const FS = `uniform sampler2D map; uniform sampler2D uMask; uniform sampler2D uNeonTex; uniform sampler2D uNeonDet; uniform vec4 uDetBox; uniform float uMaskOn, uNeonOn, uTime, uDim, uTintAmt, uFogDen, uCloud, uEdge, uExpo, uSat;
uniform float uNightIn, uNightOut, uNeonIn, uNeonOut, uRevR, uRevBase, uRevW, uRevRamp, uRingW, uNeonGain, uMeriah; uniform vec2 uRevC;
uniform vec3 uSun, uTint, uFogCol; uniform vec4 uBlob[6]; uniform vec3 uBlobCol[6]; uniform vec4 uRing[6]; uniform vec3 uRingCol[6];
varying vec2 vUv; varying vec3 vW; varying vec3 vN; varying float vDepth;
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float n2(vec2 p){ vec2 i=floor(p), f=fract(p); vec2 u=f*f*(3.0-2.0*f);
  return mix(mix(h2(i),h2(i+vec2(1.0,0.0)),u.x), mix(h2(i+vec2(0.0,1.0)),h2(i+vec2(1.0,1.0)),u.x), u.y); }
float fbm(vec2 p){ float a=0.0, w=0.5; for(int i=0;i<4;i++){ a+=w*n2(p); p=p*2.03+17.1; w*=0.5; } return a; }
void main(){
  vec3 c = texture2D(map, vUv).rgb;
  vec3 n = normalize(vN);
  float lam = max(dot(n, uSun), 0.0);
  c *= (0.74 + 0.48*lam) * (1.0 - 0.22*(1.0 - n.y));
  float l0 = dot(c, vec3(0.299,0.587,0.114)); c = mix(vec3(l0), c, uSat);
  float cs = fbm(vW.xz*0.05 + vec2(uTime*0.035, uTime*0.014));
  c *= mix(1.0, 0.68, smoothstep(0.56, 0.78, cs)*uCloud);
  float m = uMaskOn > 0.5 ? texture2D(uMask, vUv).r : 0.0;
  // malam: citra digelapkan & dibirukan, relief tetap terbaca
  float night = mix(uNightOut, uNightIn, m);
  float ln = dot(c, vec3(0.299,0.587,0.114));
  vec3 cn = mix(vec3(0.006,0.011,0.028) + ln*vec3(0.13,0.18,0.32) + c*0.05, vec3(0.010,0.018,0.042) + ln*vec3(0.17,0.24,0.42) + c*0.07, uMeriah);
  c = mix(c, cn, night);
  float l = dot(c, vec3(0.299,0.587,0.114));
  vec3 outside = mix(vec3(l), c, 0.35) * vec3(0.55,0.62,0.74);
  c = mix(c, outside, uDim*(1.0-m));
  c += uTint * uTintAmt * m * (0.8 + 0.2*sin(uTime*2.2));
  // neon OSM: muncul dari pusat radar (uRevC, jari-jari uRevR) dengan muka gelombang terang
  if (uNeonOn > 0.5) {
    vec3 ne = texture2D(uNeonTex, vUv).rgb;
    vec2 dq = (vW.xz - uDetBox.xy) / (uDetBox.zw - uDetBox.xy);
    float de = min(min(dq.x, 1.0-dq.x), min(dq.y, 1.0-dq.y));
    if (de > 0.0) ne = mix(ne, texture2D(uNeonDet, vec2(dq.x, 1.0-dq.y)).rgb, smoothstep(0.0, 0.025, de));
    float amt = mix(uNeonOut, uNeonIn, m);
    float dist = length(vW.xz - uRevC);
    float rev = max(uRevBase, smoothstep(uRevR, uRevR - uRevRamp, dist));
    float front = exp(-pow((dist - uRevR)/uRevW, 2.0));
    float shim = 0.82 + 0.18*sin(uTime*2.3 + vW.x*0.9 - vW.z*0.6);
    c += ne * amt * (rev*shim*1.9 + front*6.0) * uNeonGain;
    c += vec3(0.20,0.70,1.0) * front * amt * 0.22;
  }
  for(int i=0;i<6;i++){
    vec4 b = uBlob[i]; if(b.w <= 0.001) continue;
    vec2 d = vW.xz - b.xy; float ang = atan(d.y, d.x);
    float rr = b.z*(1.0 + 0.10*sin(ang*3.0 + float(i)*1.7) + 0.05*sin(ang*5.0 + float(i)*0.6 + uTime*0.6));
    float dist = length(d);
    float fill = smoothstep(rr, rr*0.9, dist);
    float rim = smoothstep(rr*0.86, rr*0.985, dist) * smoothstep(rr*1.05, rr*0.985, dist);
    c = mix(c, uBlobCol[i], 0.42*fill*b.w);
    c += uBlobCol[i]*rim*b.w*2.0;
  }
  for(int i=0;i<6;i++){
    vec4 g = uRing[i]; if(g.w <= 0.001) continue;
    float dist = length(vW.xz - g.xy);
    float band = exp(-pow((dist - g.z)/(uRingW+0.05*g.z), 2.0));
    c += uRingCol[i]*band*g.w*2.4;
  }
  c *= uExpo;
  float f = 1.0 - exp(-pow(uFogDen*vDepth, 2.0));
  c = mix(c, uFogCol, f);
  float a = 1.0;
  if (uEdge > 0.0) { float e = min(min(vUv.x, 1.0-vUv.x), min(vUv.y, 1.0-vUv.y)); a = smoothstep(0.0, uEdge, e); }
  gl_FragColor = vec4(c, a);
}`;

// shader peta + n petak citra rinci (di dalam kotak uRb warna diganti citra zoom tinggi, tepinya memudar) + garis jalan putih
function fsTambah(n, jalan, area) {
  let u = '', c = '';
  for (let i = 0; i < n; i++) {
    u += `uniform sampler2D uRc${i}; uniform vec4 uRb${i}; uniform float uRt${i};\n`;
    c += `  { vec2 q = (vW.xz - uRb${i}.xy)/(uRb${i}.zw - uRb${i}.xy), dx = dFdx(q), dy = dFdy(q); float e = min(min(q.x, 1.0-q.x), min(q.y, 1.0-q.y));
    if (e > 0.0) c = mix(c, textureGrad(uRc${i}, vec2(q.x, 1.0-q.y), vec2(dx.x, -dx.y), vec2(dy.x, -dy.y)).rgb, smoothstep(0.0, uRt${i}, e)); }\n`;
  }
  if (jalan) {      // lebar asli dalam meter, tetapi tidak pernah lebih tipis dari beberapa piksel; gang hilang perlahan saat kamera jauh
    u += 'uniform sampler2D uJln; uniform float uJlnM, uJlnA;\n';
    c += `  { vec3 dj = texture2D(uJln, vUv).rgb*uJlnM; float mp = 1000.0*sqrt(max(1e-9, length(dFdx(vW.xz))*length(dFdy(vW.xz))));
    vec3 hw = min(max(vec3(7.0, 4.2, 2.4), vec3(2.3, 1.6, 1.05)*mp), vec3(0.6*uJlnM)), ada = step(dj, vec3(0.96*uJlnM));
    vec3 hl = ada*vec3(1.0, 1.0 - smoothstep(11.0, 19.0, mp), 1.0 - smoothstep(3.2, 6.5, mp));
    vec3 gr = (1.0 - smoothstep(hw - 0.6*mp, hw + 0.6*mp, dj))*hl*vec3(0.80, 0.64, 0.46), by = (1.0 - smoothstep(hw + 0.4*mp, hw + 2.4*mp, dj))*hl*vec3(0.34, 0.28, 0.20);
    c *= 1.0 - uJlnA*max(by.r, max(by.g, by.b)); c = mix(c, vec3(0.80), uJlnA*max(gr.r, max(gr.g, gr.b))); }\n`;
  }
  const a = '  vec3 c = texture2D(map, vUv).rgb;\n';
  if (!FS.includes(a)) throw new Error('shader peta berubah: jangkar citra rinci tidak ketemu');
  let S = FS.replace(a, a + c);
  if (area) {      // sd > 0 = di dalam (km). Kabupaten di saluran pertama, lalu tiap area
    const J = area.jangkau.toFixed(2), N = area.isi.length, sal = i => `s${i / 3 | 0}.${'rgb'[i % 3]}`;
    u += area.img.map((_, i) => `uniform sampler2D uAr${i};\n`).join('') + `uniform vec4 uArB; uniform float uArS; uniform vec4 uArK[${N}]; uniform vec3 uArC[${N}]; uniform vec2 uArP[${N}];\n`;
    const m0 = '  float m = uMaskOn > 0.5 ? texture2D(uMask, vUv).r : 0.0;\n', b0 = '  for(int i=0;i<6;i++){\n    vec4 b = uBlob[i];'; if (!S.includes(m0) || !S.includes(b0)) throw new Error('shader peta berubah: jangkar area tidak ketemu');
    S = S.replace(m0, `  vec2 aq = (vW.xz - uArB.xy)/(uArB.zw - uArB.xy); vec2 au = vec2(aq.x, 1.0-aq.y); float apx = max(1e-4, 0.5*(length(dFdx(vW.xz)) + length(dFdy(vW.xz))));
${area.img.map((_, i) => `  vec3 s${i} = texture2D(uAr${i}, clamp(au, 0.0, 1.0)).rgb;`).join('\n')}
  float m = smoothstep(-0.03 - apx, 0.03 + apx, (${sal(0)} - 0.5)*2.0*${J}) * step(0.0, min(min(aq.x, 1.0-aq.x), min(aq.y, 1.0-aq.y)));\n`);
    S = S.replace(b0, area.isi.map((_, i) => `  { vec4 k = uArK[${i}]; if (k.x + k.w > 0.002) { float sd = (${sal(i + 1)} - 0.5)*2.0*${J}, ins = smoothstep(-apx, apx, sd), d0 = length(vW.xz - uArP[${i}]), bk = 1.0 - smoothstep(k.y - 1.6*uArS, k.y, d0);
    vec3 C = uArC[${i}]; float mu = exp(-pow((d0 - k.y)/(0.55*uArS), 2.0))*k.z, lm = dot(c, vec3(0.299,0.587,0.114)), sp = exp(-pow((fract((vW.x*0.7 - vW.z)*0.030/uArS - uTime*0.17) - 0.5)*10.0, 2.0));
    c = mix(c, c*0.42 + C*(0.17 + 0.85*lm), ins*bk*k.x*0.66);
    c += C*ins*(exp(-max(sd, 0.0)/(0.60*uArS))*0.55*bk*k.x + mu*0.95 + sp*0.13*bk*k.x) + C*(1.0-ins)*exp(min(sd, 0.0)/(0.38*uArS))*0.34*bk*k.x;
    c = mix(c, mix(C, vec3(1.0), 0.55)*1.15, (1.0 - smoothstep(1.3*apx, 2.6*apx, abs(sd)))*bk*k.w); } }\n`).join('') + b0);
  }
  return u + S;
}
