// Lapisan di atas peta: garis batas bercahaya, tirai cahaya, sungai mengalir, pin + sorot cahaya, rute.
import * as THREE from 'three';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { LineSegments2 } from 'three/addons/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/addons/lines/LineSegmentsGeometry.js';
import { E, clamp, prog, spring, hash, warna, hexRGB, smooth } from './util.js';
import { MODEL, bahan } from './model3d.js';

const linC = (h, k = 1) => { const c = new THREE.Color().setRGB(...hexRGB(warna(h)), THREE.SRGBColorSpace); return c.multiplyScalar(k); };

// rapatkan polyline (km) lalu tempelkan ke relief
function rapat(peta, pts, step = 0.25, up = 0.12) {
  const out = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [ax, az] = pts[i], [bx, bz] = pts[i + 1], L = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.ceil(L / step));
    for (let k = 0; k < n; k++) { const x = ax + (bx - ax) * k / n, z = az + (bz - az) * k / n; out.push([x, peta.h(x, z) + up, z]); }
  }
  const [x, z] = pts[pts.length - 1]; out.push([x, peta.h(x, z) + up, z]);
  return out;
}
function catmull(pts, seg = 8) {   // haluskan titik sungai/rute
  if (pts.length < 3) return pts;
  const v = pts.map(([x, z]) => new THREE.Vector3(x, 0, z));
  return new THREE.CatmullRomCurve3(v, false, 'centripetal').getPoints((pts.length - 1) * seg).map(p => [p.x, p.z]);
}
function garis(pts3, col, width, opt = {}) {
  const g = new LineGeometry(); g.setPositions(pts3.flat());
  const m = new LineMaterial({ color: col, linewidth: width, transparent: true, depthTest: true, depthWrite: false, worldUnits: false,
    dashed: !!opt.dashed, dashSize: opt.dash || 1, gapSize: opt.gap || 1 });
  m.resolution.set(1080, 1920);
  const l = new Line2(g, m); if (opt.dashed) l.computeLineDistances();
  l.renderOrder = opt.order || 6; l.frustumCulled = false; l.userData.n = pts3.length - 1;
  return l;
}

export class Lapisan {
  constructor(D, peta, scene) {
    this.D = D; this.peta = peta; this.scene = scene; this.fx = [];
    this.R = peta.R; this.up = Math.max(0.012, 0.0065 * peta.R);   // skala: semua ukuran km relatif jari-jari wilayah
    this.G = D.gaya || {};
    this.buildWilayah(); this.buildSungai(); this.buildPin(); this.buildRute(); this.buildArus(); this.buildModel();
  }
  buildWilayah() {
    const W = this.D.wilayah || []; if (W.length < 3) return;
    const pts = W.map(([lo, la]) => this.peta.xz(lo, la)); pts.push(pts[0]);
    const R = this.R, p3 = rapat(this.peta, pts, Math.min(0.3, 0.016 * R), this.up * 1.1);
    const wb = this.G.warna_batas || '#ffcf4a', wh = this.G.warna_batas_halo || '#ff9d1a';
    this.batas = garis(p3, linC(wb, 1.7), 3.0); this.scene.add(this.batas);
    this.batasHalo = garis(p3, linC(wh, 0.6), 7, { order: 5 }); this.scene.add(this.batasHalo);
    // kilatan cahaya yang berlari mengelilingi batas
    this.batasArus = garis(p3, linC('#fff1c2', 4.5), 4.6, { dashed: true, dash: 0.074 * R, gap: 0.58 * R, order: 7 }); this.scene.add(this.batasArus);
    // tirai cahaya sepanjang batas
    const n = p3.length, pos = new Float32Array(n * 2 * 3), top = new Float32Array(n * 2), s = new Float32Array(n * 2); let acc = 0;
    for (let i = 0; i < n; i++) {
      if (i) acc += Math.hypot(p3[i][0] - p3[i - 1][0], p3[i][2] - p3[i - 1][2]);
      for (let k = 0; k < 2; k++) { const q = i * 2 + k; pos.set([p3[i][0], p3[i][1] - 0.005 * R, p3[i][2]], q * 3); top[q] = k; s[q] = acc; }
    }
    const idx = []; for (let i = 0; i < n - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('aTop', new THREE.BufferAttribute(top, 1)); g.setAttribute('aS', new THREE.BufferAttribute(s, 1)); g.setIndex(idx);
    this.tiraiLen = acc;
    this.tirai = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
      uniforms: { uH: { value: 0 }, uT: { value: 0 }, uA: { value: 0 }, uP: { value: 0 }, uLen: { value: acc }, uS: { value: 1 / (0.053 * R) }, uCol: { value: linC(this.G.warna_tirai || '#ffb02e', 1.0) } },
      vertexShader: 'attribute float aTop, aS; uniform float uH; varying float vH, vS; void main(){ vH = aTop; vS = aS; vec3 p = position; p.y += aTop*uH; gl_Position = projectionMatrix*modelViewMatrix*vec4(p,1.0); }',
      fragmentShader: `uniform float uT, uA, uP, uLen, uS; uniform vec3 uCol; varying float vH, vS;
        void main(){ if (vS > uP*uLen) discard; float a = pow(1.0-vH, 1.7); float sv = vS*uS;
          float scan = exp(-pow((vH - fract(uT*0.45 + sv*0.004))*7.0, 2.0))*0.6;
          float stripe = 0.75 + 0.25*sin(sv*1.3 - uT*4.0);
          float head = smoothstep(uP*uLen - 5.96/uS, uP*uLen, vS) * (1.0 - step(0.999, uP));
          float k = (a*stripe + scan*(1.0-vH) + head*1.5*(1.0-vH)) * uA;
          gl_FragColor = vec4(uCol*k, k); }`,
    }));
    this.tirai.renderOrder = 7; this.tirai.frustumCulled = false; this.scene.add(this.tirai);
    // kepala komet saat garis digambar
    this.kepala = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: linC('#ffd36b', 4), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
    this.kepala.renderOrder = 8; this.scene.add(this.kepala); this.batasPts = p3;
  }
  buildSungai() {
    this.sungai = (this.D.peta.sungai || []).map(s => {
      const pts = catmull(s.titik.map(([lo, la]) => this.peta.xz(lo, la)), 10);
      const p3 = rapat(this.peta, pts, Math.min(0.25, 0.013 * this.R), this.up * 0.8);
      const a = garis(p3, linC('#2fe6ff', 1.6), 6), b = garis(p3, linC('#d8ffff', 3.5), 4, { dashed: true, dash: 0.018 * this.R, gap: 0.084 * this.R, order: 7 });
      this.scene.add(a); this.scene.add(b);
      return { s, a, b, p3 };
    });
  }
  buildPin() {
    this.pins = {};
    const prof = []; const C = 1.0, R = 0.42;
    for (let k = 0; k <= 12; k++) { const y = C * k / 12; prof.push(new THREE.Vector2(R * 0.97 * Math.pow(k / 12, 0.85), y)); }
    for (let k = 1; k <= 16; k++) { const a = -Math.PI / 2 + Math.PI * k / 16 * 0.999; prof.push(new THREE.Vector2(Math.max(0.0001, Math.cos(a) * R), C + R * Math.sin(a) + 0.0)); }
    const pinG = new THREE.LatheGeometry(prof.map(p => new THREE.Vector2(Math.max(p.x, 0.0001), p.y)), 32);
    const beamG = new THREE.CylinderGeometry(0.1, 0.32, 1, 24, 1, true); beamG.translate(0, 0.5, 0);
    const tapakG = this.G.pin_lembut ? new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2) : null;      // pin_lembut: gumpalan cahaya gaya popup sebagai bidang di tanah, ukurannya mengikuti layar
    for (const [nama, p] of Object.entries(this.D.peta.penanda || {})) {
      const col = warna(p.warna);
      const grp = new THREE.Group();
      const pin = new THREE.Mesh(pinG, new THREE.MeshStandardMaterial({ color: linC(col), emissive: linC(col), emissiveIntensity: 0.65, roughness: 0.3, metalness: 0.05 }));
      const dot = new THREE.Mesh(new THREE.CircleGeometry(0.17, 24), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.15, 1.15, 1.15) }));
      const beam = new THREE.Mesh(beamG, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
        uniforms: { uT: { value: 0 }, uA: { value: 0 }, uCol: { value: linC(col, 2.2) } },
        vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
        fragmentShader: 'uniform float uT, uA; uniform vec3 uCol; varying vec2 vU; void main(){ float a = pow(1.0-vU.y,1.6); float s = 0.65+0.35*step(0.5, fract(vU.y*7.0 - uT*1.4)); float k = a*s*uA*0.5; gl_FragColor = vec4(uCol*k, k); }' }));
      if (tapakG) beam.material.fragmentShader = 'uniform float uT, uA; uniform vec3 uCol; varying vec2 vU; void main(){ float a = pow(1.0-vU.y,1.6); float s = 0.72+0.28*smoothstep(0.35, 0.65, fract(vU.y*7.0 - uT*1.4)); float k = a*s*uA*0.42; gl_FragColor = vec4(uCol*k, k); }';
      const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: linC(col, 1.3), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
      const tapak = tapakG ? new THREE.Mesh(tapakG, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, uniforms: { uT: { value: 0 }, uA: { value: 0 }, uIsi: { value: 1 }, uKejut: { value: -1 }, uS: { value: Object.keys(this.pins).length * 1.7 }, uCol: { value: linC(col, 1.15) } },
        vertexShader: 'varying vec2 vP; void main(){ vP = position.xz; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
        fragmentShader: `uniform float uT, uA, uIsi, uKejut, uS; uniform vec3 uCol; varying vec2 vP;
          float riak(float d, float q){ q = fract(q); float r = mix(0.12, 0.97, 1.0 - pow(1.0 - q, 2.4)), w = 0.010 + 0.022*r; return exp(-pow((d - r)/w, 2.0))*(1.0 - q)*(1.0 - q); }
          void main(){ float d = length(vP), a = atan(vP.y, vP.x), rr = 0.50*(1.0 + 0.10*sin(a*3.0 + uS) + 0.05*sin(a*5.0 + uS*0.6 + uT*0.6));
            float isi = smoothstep(rr, rr*0.90, d)*(0.26 + 0.16*smoothstep(0.0, rr, d))*uIsi, tepi = smoothstep(rr*0.86, rr*0.985, d)*smoothstep(rr*1.06, rr*0.985, d), rk = riak(d, uT/2.6 + uS*0.13)*0.85 + riak(d, uT/2.6 + uS*0.13 + 0.5)*0.85;
            float kj = uKejut >= 0.0 && uKejut < 1.0 ? exp(-pow((d - 0.98*(1.0 - pow(1.0 - uKejut, 2.6)))/0.05, 2.0))*(1.0 - uKejut)*1.4 : 0.0, inti = smoothstep(0.075, 0.045, d)*(0.75 + 0.25*sin(uT*4.0));
            float A = clamp(isi + tepi*0.95 + rk*0.75 + kj + inti*0.9*uIsi, 0.0, 1.0)*uA*smoothstep(1.0, 0.94, d); vec3 c = uCol*(1.0 + tepi*0.9 + rk*0.5 + kj*0.8); c = mix(c, vec3(1.35), clamp(inti*uIsi + tepi*0.18, 0.0, 1.0)); gl_FragColor = vec4(c, A); }` })) : null;
      if (tapak) { tapak.renderOrder = 6; tapak.frustumCulled = false; tapak.visible = false; this.scene.add(tapak); }
      grp.add(pin); this.scene.add(grp); this.scene.add(beam); this.scene.add(dot); this.scene.add(glow);
      pin.renderOrder = 8; dot.renderOrder = 9; beam.renderOrder = 7; glow.renderOrder = 7;
      const base = this.peta.v3(p.lonlat[0], p.lonlat[1], 0);
      this.pins[nama] = { nama, col, grp, pin, dot, beam, glow, tapak, base, t: null, label: [], gumpal: p.gumpal, angkat: p.angkat_km || 0 };
    }
    // waktu muncul & jendela label dari semua adegan
    for (const a of this.D.adegan) for (const g of a.gumpalan || []) {
      const P = this.pins[g.penanda]; if (!P) continue;
      if (P.t === null || g.t < P.t) P.t = g.t;
      P.label.push([a.t0, a.t1, g.label !== false, g.t]);
      if (g.denyut) (P.denyut ||= []).push({ t0: a.t0 + g.denyut.mulai, t1: g.denyut.sampai != null ? a.t0 + g.denyut.sampai : a.t1, r: g.denyut.r_km, bidang: g.denyut.bidang_km, tempo: g.denyut.tempo ?? 2.6, kuat: g.denyut.kuat ?? 0.45 });      // opsional: cincin sonar PERSIS Wonogiri (satu cincin tiap 2,6 dtk, melebar 1,4 dtk, kuat 0,45), dimulai saat rute tiba, ukurannya dalam km
    }
  }
  buildModel() {   // ikon landmark 3D (skala dibesarkan) di lokasi asli: peta.model = [{jenis, lonlat, skala, t, hilang_t}]
    const L = this.D.peta.model || []; this.model = [];
    if (!L.length) return;
    bahan();
    for (const m of L) {
      const g = (MODEL[m.jenis] || (() => new THREE.Group()))(), k = (m.skala || 8) / 1000;
      const base = this.peta.v3(m.lonlat[0], m.lonlat[1], 0);
      g.position.copy(base); g.rotation.y = (m.putar || 0) * Math.PI / 180; g.visible = false;
      g.traverse(o => { if (o.isMesh || o.isLine) { o.renderOrder = 8; o.frustumCulled = false; } });
      this.scene.add(g); this.model.push({ m, g, k });
    }
  }
  buildArus() {   // denyut cahaya "lalu lintas" di jalan utama/kedua dalam kotak wilayah (mode neon)
    const O = this.peta.osm, B = this.peta.detBox; if (!O || !B) return;
    const pos = [], col = [];
    const k = this.G.arus_terang ?? 0.6, CL = { tol: [3.2 * k, 1.7 * k, 3.0 * k], utama: [3.4 * k, 1.5 * k, 2.3 * k], kedua: [1.5 * k, 2.8 * k, 3.4 * k] };
    for (const kl of ['tol', 'utama', 'kedua']) for (const ln of (O.jalan[kl] || [])) {
      const P = ln.map(([lo, la]) => this.peta.xz(lo, la));
      if (!P.some(([x, z]) => x > B.x && x < B.z && z > B.y && z < B.w)) continue;
      for (let i = 0; i < P.length - 1; i++) {
        const [ax, az] = P[i], [bx, bz] = P[i + 1];
        const u = this.up * 0.7; pos.push(ax, this.peta.h(ax, az) + u, az, bx, this.peta.h(bx, bz) + u, bz); col.push(...CL[kl], ...CL[kl]);
      }
    }
    if (!pos.length) return;
    const g = new LineSegmentsGeometry(); g.setPositions(pos); g.setColors(col);
    const m = new LineMaterial({ vertexColors: true, linewidth: 2.4, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      dashed: true, dashSize: 0.0116 * this.R, gapSize: 0.1 * this.R, worldUnits: false });
    m.resolution.set(1080, 1920);
    this.arus = new LineSegments2(g, m); this.arus.computeLineDistances(); this.arus.renderOrder = 6; this.arus.frustumCulled = false;
    this.scene.add(this.arus);
  }
  buildRute() {   // opsional: peta.rute = [{titik:[[lon,lat],..], warna, t, durasi, putus, lebar, kepala}]
    this.rute = (this.D.peta.rute || []).map(r => {
      const pts = r.titik.map(([lo, la]) => this.peta.xz(lo, la)), R = this.R;
      const p3 = rapat(this.peta, pts, r.langkah ?? Math.min(0.3, 0.016 * R), this.up * (r.naik || 1.4));      // langkah besar = titik dipakai apa adanya (waktu garis ditentukan penyusun adegan)
      const lb = r.lebar || 7, op = r.putus ? { dashed: true, dash: (r.putus[0] ?? 0.04) * R, gap: (r.putus[1] ?? 0.03) * R } : {};
      const a = garis(p3, linC(r.warna || 'oranye', r.terang || 2.6), lb, op), h = garis(p3, linC(r.warna || 'oranye', 1.2), lb * 2.5, { order: 5 });
      if (r.halo === false) h.visible = false;
      if (r.tembus) a.material.depthTest = h.material.depthTest = false;
      if (r.putus) a.computeLineDistances();
      if (r.lengkung && this.peta.uni.uLeng) for (const m of [a.material, h.material]) m.onBeforeCompile = s => {      // opsional: garis ikut lengkung bumi (rute ratusan km, gaya Bumi 3D)
        s.uniforms.uLeng = this.peta.uni.uLeng; s.uniforms.uCamL = this.peta.uni.uCam; s.vertexShader = 'uniform float uLeng; uniform vec3 uCamL; vec3 lengkungkan(vec3 p) { vec2 d = p.xz - uCamL.xz; return vec3(p.x, p.y - uLeng * dot(d, d), p.z); }\n' + s.vertexShader.replace('vec4( instanceStart, 1.0 )', 'vec4( lengkungkan( instanceStart ), 1.0 )').replace('vec4( instanceEnd, 1.0 )', 'vec4( lengkungkan( instanceEnd ), 1.0 )');
      };
      this.scene.add(a); this.scene.add(h);
      const ikon = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: linC('#ffffff', 4), transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending }));
      ikon.renderOrder = 9;   // kepala rute selalu di atas permukaan peta (citra detail bisa menutupinya)
      this.scene.add(ikon);
      return { r, a, h, p3, ikon, c0: a.material.color.clone() };
    });
  }

  // ------------------------------------------------------------ per frame
  tick(t, cam, S) {
    const U = this.peta.uni;
    // kamera mendatar (bidikan rendah): sorot, gumpalan, riak, garis diredam supaya tidak silau
    const dv = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion), tiltDeg = Math.acos(clamp(-dv.y, -1, 1)) * 180 / Math.PI;
    const rendah = 1 - smooth(64, 78, tiltDeg); this.rendah = rendah;
    for (const M of this.model || []) {
      const t0 = M.m.t ?? 0, t1 = M.m.hilang_t ?? 1e9, on = t >= t0 && t < t1 + 0.4;
      M.g.visible = on; if (!on) continue;
      const k = E.outBack(clamp((t - t0) / 0.8)) * (1 - prog(t, t1, 0.4, E.inCubic));
      M.g.scale.set(M.k * Math.max(0.01, k), M.k * Math.max(0.01, k), M.k * Math.max(0.01, k));
    }
    // wilayah: garis digambar, tirai naik, luar meredup, dalam berpendar
    if (this.batas) {
      const t0 = S.wilayahT, p = prog(t, t0, 2.0, E.inOutCubic), R = this.R;
      const n = this.batas.userData.n, k = Math.max(0, Math.floor(n * p));
      this.batas.geometry.instanceCount = k; this.batasHalo.geometry.instanceCount = k;
      const vis = t >= t0 ? 1 : 0;
      this.batas.material.opacity = vis; this.batasHalo.material.opacity = 0.55 * vis;
      this.batasArus.geometry.instanceCount = k; this.batasArus.material.opacity = 0.95 * prog(t, t0 + 1.9, 0.5);
      this.batasArus.material.dashOffset = -t * 0.37 * R;
      const tip = this.batasPts[Math.min(this.batasPts.length - 1, k)];
      this.kepala.visible = p > 0 && p < 1; if (tip) this.kepala.position.set(tip[0], tip[1] + 0.05, tip[2]);
      const d = cam.position.distanceTo(this.kepala.position); this.kepala.scale.setScalar(0.05 * d);
      const rise = prog(t, t0 + 0.2, 1.6, E.outCubic), settle = prog(t, t0 + 2.2, 1.5, E.inOutSine);
      this.tirai.material.uniforms.uH.value = (0.137 * R * rise - 0.079 * R * settle) * S.tiraiK;
      this.tirai.material.uniforms.uA.value = rise * (0.85 - 0.25 * settle);
      this.tirai.material.uniforms.uP.value = p; this.tirai.material.uniforms.uT.value = t;
      U.uDim.value = 0.62 * prog(t, t0 + 0.3, 1.2, E.inOutSine) * S.redup;
      U.uTintAmt.value = 0.10 * (this.G.rona_wilayah ?? 1) * (this.peta.area ? this.peta.area.dk ?? 1 : 1) * prog(t, t0 + 0.3, 1.2) * (1 + 1.6 * Math.exp(-Math.max(0, t - t0 - 1.5) * 1.2));
    }
    if (this.arus) { this.arus.material.opacity = clamp(S.neonDalam ?? 0) * 0.95; this.arus.material.dashOffset = -t * 0.084 * this.R; this.arus.visible = this.arus.material.opacity > 0.01; }
    // sungai: digambar lalu mengalir
    for (const s of this.sungai) {
      const t0 = S.sungaiT ?? 1e9, p = prog(t, t0, 1.8, E.inOutCubic), k = Math.floor(s.a.userData.n * p);
      s.a.geometry.instanceCount = k; s.b.geometry.instanceCount = k;
      s.a.material.opacity = t >= t0 ? 0.95 * S.sungaiA : 0; s.b.material.opacity = t >= t0 ? 0.9 * S.sungaiA : 0;
      s.b.material.dashOffset = -t * 0.058 * this.R;
    }
    // pin + gumpalan + riak
    let bi = 0;
    for (const P of Object.values(this.pins)) {
      if (P.t === null || t < P.t - 0.6) { P.grp.visible = P.beam.visible = P.dot.visible = P.glow.visible = false; if (P.tapak) P.tapak.visible = false; P.labelA = 0; continue; }
      if (this.G.pin_lembut) { P.base0 ||= P.base.clone(); P.base.copy(P.base0); P.base.y -= (this.peta.lengkung || 0) * ((P.base0.x - cam.position.x) ** 2 + (P.base0.z - cam.position.z) ** 2); }      // ikut lengkung bumi, supaya pin tidak bergeser dari petanya saat zoom
      const lt = t - P.t, dist = cam.position.distanceTo(P.base);
      // pin lain yang terlalu dekat kamera (bukan pin adegan ini) jadi gumpalan raksasa buram -> sembunyikan sementara
      let aktif = false; for (const [a0, a1, , tg] of P.label) if (t >= a0 && t < a1 && t >= tg - 0.6) aktif = true;
      if (!aktif && lt > 0.5 && dist < (this.G.pin_sembunyi_dekat ?? 0) * this.R) { P.grp.visible = P.beam.visible = P.dot.visible = P.glow.visible = false; P.labelA = P.labelMini = 0; P.head = null; continue; }
      P.grp.visible = P.dot.visible = P.glow.visible = P.beam.visible = true;   // pin selalu tampil (sorot & pendar saja yang diredam di bidikan rendah)
      const sembunyi = this.G.pin_sembunyi_rendah && this.rendah <= 0.04;   // gaya lama (sumbu_filosofi): pin hilang di bidikan rendah
      if (sembunyi) P.grp.visible = P.dot.visible = P.glow.visible = P.beam.visible = false;
      const sc = clamp(dist / 19, (this.G.pin_min ?? 0.02) * this.R, this.G.pin_maks ?? 6) * (this.G.pin_skala || 1);
      // pin_lembut {dekat, jauh} km: pin & cahayanya mengecil dan memudar pelan saat didekati (atau muncul pelan saat ditinggal)
      const PL = this.G.pin_lembut, lx = PL ? clamp(Math.log(dist / PL.dekat) / Math.log(PL.jauh / PL.dekat)) : 1, v = lx * lx * (3 - 2 * lx); P.lembut = v;
      // jatuh dari langit lalu memantul
      const fall = clamp((lt + 0.45) / 0.45), drop = 1 - E.inCubic(fall);
      const bounce = lt > 0 ? Math.exp(-lt * 6) * Math.abs(Math.sin(lt * 14)) * 0.9 : 0;
      const hover = (this.G.pin_lembut ? 0.62 : 0.9) * sc + P.angkat + 0.08 * sc * Math.sin(t * 2.2 + P.base.x);
      P.grp.position.set(P.base.x, P.base.y + hover + (drop * (this.G.pin_jatuh ?? 14) + bounce) * sc, P.base.z);
      const sq = lt > 0 ? 1 + 0.35 * Math.exp(-lt * 9) * Math.sin(lt * 30) : 1;
      P.grp.scale.set(sc / Math.sqrt(sq), sc * sq, sc / Math.sqrt(sq)); if (PL) P.grp.scale.multiplyScalar(Math.max(v, 1e-3));
      P.grp.rotation.y = t * 0.8;
      const head = P.grp.position.clone().add(new THREE.Vector3(0, 1.0 * sc * sq * (PL ? v : 1), 0));
      P.dot.position.copy(head).add(cam.position.clone().sub(head).normalize().multiplyScalar(0.44 * sc * (PL ? v : 1)));
      P.dot.quaternion.copy(cam.quaternion); P.dot.scale.setScalar(PL ? sc * Math.max(v, 1e-3) : sc);
      const beamA = prog(t, P.t + 0.1, 0.5, E.outCubic);
      P.beam.position.copy(P.base); P.beam.scale.set(sc * 1.4, (3 + 7 * beamA) * sc, sc * 1.4);
      if (PL) { const jauh = clamp((dist - 260) / 500), m = P.tapak.material.uniforms; P.tapak.position.copy(P.base); P.tapak.scale.setScalar(sc * 2.3 * (1 - 0.42 * jauh) * (1 + 0.5 * (1 - v)) * Math.max(0.01, E.outBack(clamp(lt / 0.55)))); m.uT.value = t; m.uA.value = v * clamp(lt / 0.12) * (1 - 0.25 * jauh); m.uIsi.value = 1 - 0.45 * jauh; m.uKejut.value = lt > 0 ? lt / 0.9 : -1; P.tapak.visible = lt > 0 && v > 0.005; }
      P.beam.material.uniforms.uA.value = beamA * S.sorot * (PL ? v : rendah); P.beam.material.uniforms.uT.value = t;
      P.glow.position.copy(P.base).add(new THREE.Vector3(0, 0.008 * this.R, 0));
      P.glow.scale.setScalar(sc * (1.9 + 0.25 * Math.sin(t * 3 + P.base.z))); P.glow.material.opacity = (PL ? 0.45 : 0.8) * beamA * (PL ? v : 0.3 + 0.7 * rendah);
      P.head = sembunyi ? null : head; P.sc = sc;
      // gumpalan warna (gaya Tau Grafi) + riak sonar di relief
      if (bi < 6) {
        const r = 0.163 * this.R * (P.gumpal ?? 1) * E.outBack(clamp(lt / 0.55));
        U.uBlob.value[bi].set(P.base.x, P.base.z, Math.max(0, r), lt > 0 ? 0.25 + 0.75 * rendah : 0); U.uBlobCol.value[bi].copy(linC(P.col, 1));
        const rp = ((lt % 2.6) + 2.6) % 2.6, first = lt < 1.4 ? lt : rp;
        const rk = this.G.riak_skala ?? 1;   // riak sonar: 0,3 untuk wilayah luas (kabupaten) supaya tidak menutupi peta
        U.uRing.value[bi].set(P.base.x, P.base.z, (0.021 * this.R + 0.37 * this.R * E.outCubic(clamp(first / 1.4))) * rk, lt > 0 ? (1 - clamp(first / 1.4)) * (lt < 1.4 ? 1.3 : 0.45) * rendah : 0);
        U.uRingCol.value[bi].copy(linC(P.col, 1.2)); P.slot = bi; bi++;
      }
      // label muncul +0,45 dtk sesudah mendarat (dalam jendela adegan yang memakainya)
      let la = 0; for (const [a0, a1, on, tg] of P.label) if (on && t >= a0 && t < a1) la = prog(t, Math.max(tg, a0) + 0.4, 0.35);
      P.labelA = la; P.labelMini = prog(t, P.t + 0.85, 0.4); if (PL) { P.labelA *= v; P.labelMini *= v; P.grp.visible = P.dot.visible = P.beam.visible = P.glow.visible = v > 0.005; if (v < 0.02) P.head = null; }
    }
    for (; bi < 6; bi++) { U.uBlob.value[bi].w = 0; U.uRing.value[bi].w = 0; }
    for (const P of Object.values(this.pins)) for (const q of P.denyut || []) if (t >= q.t0 && t < q.t1) {
      const i = P.slot ?? 5, u = (t - q.t0) % q.tempo, redup = clamp((q.t1 - t) / 0.3);
      for (let k = 0; k < 2; k++) {      // cincin kedua menyusul selagi cincin pertama masih memudar
        const lama = u + k * q.tempo, e = clamp(lama / 1.4), R = U.uRing.value[(i + k) % 6]; if (k && (lama > t - q.t0 || e >= 1)) break;
        R.set(P.base.x, P.base.z, q.r * (0.054 + 0.946 * E.outCubic(e)), (1 - e) * q.kuat * redup); U.uRingCol.value[(i + k) % 6].copy(linC(P.col, 1.2));
      }
      if (q.bidang) { U.uBlob.value[i].set(P.base.x, P.base.z, Math.max(0, q.bidang * E.outBack(clamp((t - q.t0) / 0.55))), redup); U.uBlobCol.value[i].copy(linC(P.col, 1)); }
    }
    // percikan cahaya saat pin mendarat
    this.fx.length = 0;
    for (const P of Object.values(this.pins)) if (P.t !== null && t > P.t && t < P.t + 0.9) this.fx.push({ pos: P.base, t: t - P.t, col: P.col, sc: P.sc });
    // rute (opsional)
    for (const R of this.rute) {
      const p = prog(t, R.r.t || 0, R.r.durasi || 3, E.inOutSine), k = Math.floor(R.a.userData.n * p);
      R.a.geometry.instanceCount = k; R.h.geometry.instanceCount = k;
      R.a.material.opacity = t >= (R.r.t || 0) ? 1 : 0; R.h.material.opacity = 0.45 * R.a.material.opacity;
      if (R.r.putus) R.a.material.dashOffset = -t * (R.r.alir ?? 0) * this.R;
      R.a.material.color.copy(R.c0).multiplyScalar(0.45 + 0.55 * this.rendah); R.h.material.opacity *= 0.3 + 0.7 * this.rendah;
      if (R.r.hilang != null) { const f = 1 - clamp((t - (R.r.t || 0) - R.r.hilang) / 0.5); R.a.material.opacity *= f; R.h.material.opacity *= f; }      // garis memudar sekian detik sesudah mulai
      const q = R.p3[Math.min(R.p3.length - 1, k)]; R.ikon.visible = t >= (R.r.t || 0) && (R.r.kepala !== false) && p < 1; R.ikon.position.set(q[0], q[1] + this.up * (R.r.kepala_naik ?? 1), q[2]); if (R.r.lengkung && U.uLeng) R.ikon.position.y -= U.uLeng.value * ((q[0] - cam.position.x) ** 2 + (q[2] - cam.position.z) ** 2);
      R.ikon.scale.setScalar(0.06 * cam.position.distanceTo(R.ikon.position));
    }
  }
}

let _glow = null;
export function glowTex() {
  if (_glow) return _glow;
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.18, 'rgba(255,255,255,0.55)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.12)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  _glow = new THREE.CanvasTexture(c); return _glow;
}
