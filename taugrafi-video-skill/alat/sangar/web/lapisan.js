// Lapisan di atas peta: garis batas bercahaya, tirai cahaya, sungai mengalir, pin + sorot cahaya, rute.
import * as THREE from 'three';
import { Line2 } from 'three/addons/lines/Line2.js';
import { LineGeometry } from 'three/addons/lines/LineGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { LineSegments2 } from 'three/addons/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/addons/lines/LineSegmentsGeometry.js';
import { E, clamp, prog, spring, hash, warna, hexRGB, smooth } from './util.js';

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
    this.buildWilayah(); this.buildSungai(); this.buildPin(); this.buildRute(); this.buildArus();
  }
  buildWilayah() {
    const W = this.D.wilayah || []; if (W.length < 3) return;
    const pts = W.map(([lo, la]) => this.peta.xz(lo, la)); pts.push(pts[0]);
    const p3 = rapat(this.peta, pts, 0.3, 0.14);
    this.batas = garis(p3, linC('#ffcf4a', 1.7), 3.0); this.scene.add(this.batas);
    this.batasHalo = garis(p3, linC('#ff9d1a', 0.6), 7, { order: 5 }); this.scene.add(this.batasHalo);
    // kilatan cahaya yang berlari mengelilingi batas
    this.batasArus = garis(p3, linC('#fff1c2', 4.5), 4.6, { dashed: true, dash: 1.4, gap: 11, order: 7 }); this.scene.add(this.batasArus);
    // tirai cahaya sepanjang batas
    const n = p3.length, pos = new Float32Array(n * 2 * 3), top = new Float32Array(n * 2), s = new Float32Array(n * 2); let acc = 0;
    for (let i = 0; i < n; i++) {
      if (i) acc += Math.hypot(p3[i][0] - p3[i - 1][0], p3[i][2] - p3[i - 1][2]);
      for (let k = 0; k < 2; k++) { const q = i * 2 + k; pos.set([p3[i][0], p3[i][1] - 0.1, p3[i][2]], q * 3); top[q] = k; s[q] = acc; }
    }
    const idx = []; for (let i = 0; i < n - 1; i++) { const a = i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('aTop', new THREE.BufferAttribute(top, 1)); g.setAttribute('aS', new THREE.BufferAttribute(s, 1)); g.setIndex(idx);
    this.tiraiLen = acc;
    this.tirai = new THREE.Mesh(g, new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
      uniforms: { uH: { value: 0 }, uT: { value: 0 }, uA: { value: 0 }, uP: { value: 0 }, uLen: { value: acc }, uCol: { value: linC('#ffb02e', 1.0) } },
      vertexShader: 'attribute float aTop, aS; uniform float uH; varying float vH, vS; void main(){ vH = aTop; vS = aS; vec3 p = position; p.y += aTop*uH; gl_Position = projectionMatrix*modelViewMatrix*vec4(p,1.0); }',
      fragmentShader: `uniform float uT, uA, uP, uLen; uniform vec3 uCol; varying float vH, vS;
        void main(){ if (vS > uP*uLen) discard; float a = pow(1.0-vH, 1.7);
          float scan = exp(-pow((vH - fract(uT*0.45 + vS*0.004))*7.0, 2.0))*0.6;
          float stripe = 0.75 + 0.25*sin(vS*1.3 - uT*4.0);
          float head = smoothstep(uP*uLen - 6.0, uP*uLen, vS) * (1.0 - step(0.999, uP));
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
      const p3 = rapat(this.peta, pts, 0.25, 0.1);
      const a = garis(p3, linC('#2fe6ff', 1.6), 6), b = garis(p3, linC('#d8ffff', 3.5), 4, { dashed: true, dash: 0.35, gap: 1.6, order: 7 });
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
    for (const [nama, p] of Object.entries(this.D.peta.penanda || {})) {
      const col = warna(p.warna);
      const grp = new THREE.Group();
      const pin = new THREE.Mesh(pinG, new THREE.MeshStandardMaterial({ color: linC(col), emissive: linC(col), emissiveIntensity: 0.65, roughness: 0.3, metalness: 0.05 }));
      const dot = new THREE.Mesh(new THREE.CircleGeometry(0.17, 24), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.15, 1.15, 1.15) }));
      const beam = new THREE.Mesh(beamG, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
        uniforms: { uT: { value: 0 }, uA: { value: 0 }, uCol: { value: linC(col, 2.2) } },
        vertexShader: 'varying vec2 vU; void main(){ vU = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
        fragmentShader: 'uniform float uT, uA; uniform vec3 uCol; varying vec2 vU; void main(){ float a = pow(1.0-vU.y,1.6); float s = 0.65+0.35*step(0.5, fract(vU.y*7.0 - uT*1.4)); float k = a*s*uA*0.5; gl_FragColor = vec4(uCol*k, k); }' }));
      const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: linC(col, 1.3), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
      grp.add(pin); this.scene.add(grp); this.scene.add(beam); this.scene.add(dot); this.scene.add(glow);
      pin.renderOrder = 8; dot.renderOrder = 9; beam.renderOrder = 7; glow.renderOrder = 7;
      const base = this.peta.v3(p.lonlat[0], p.lonlat[1], 0);
      this.pins[nama] = { nama, col, grp, pin, dot, beam, glow, base, t: null, label: [] };
    }
    // waktu muncul & jendela label dari semua adegan
    for (const a of this.D.adegan) for (const g of a.gumpalan || []) {
      const P = this.pins[g.penanda]; if (!P) continue;
      if (P.t === null || g.t < P.t) P.t = g.t;
      P.label.push([a.t0, a.t1, g.label !== false, g.t]);
    }
  }
  buildArus() {   // denyut cahaya "lalu lintas" di jalan utama/kedua dalam kotak wilayah (mode neon)
    const O = this.peta.osm, B = this.peta.detBox; if (!O || !B) return;
    const pos = [], col = [];
    const CL = { tol: [3.2, 1.7, 3.0], utama: [3.4, 1.5, 2.3], kedua: [1.5, 2.8, 3.4] };
    for (const kl of ['tol', 'utama', 'kedua']) for (const ln of (O.jalan[kl] || [])) {
      const P = ln.map(([lo, la]) => this.peta.xz(lo, la));
      if (!P.some(([x, z]) => x > B.x && x < B.z && z > B.y && z < B.w)) continue;
      for (let i = 0; i < P.length - 1; i++) {
        const [ax, az] = P[i], [bx, bz] = P[i + 1];
        pos.push(ax, this.peta.h(ax, az) + 0.08, az, bx, this.peta.h(bx, bz) + 0.08, bz); col.push(...CL[kl], ...CL[kl]);
      }
    }
    if (!pos.length) return;
    const g = new LineSegmentsGeometry(); g.setPositions(pos); g.setColors(col);
    const m = new LineMaterial({ vertexColors: true, linewidth: 2.4, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      dashed: true, dashSize: 0.22, gapSize: 1.9, worldUnits: false });
    m.resolution.set(1080, 1920);
    this.arus = new LineSegments2(g, m); this.arus.computeLineDistances(); this.arus.renderOrder = 6; this.arus.frustumCulled = false;
    this.scene.add(this.arus);
  }
  buildRute() {   // opsional: peta.rute = [{titik:[[lon,lat],..], warna, t, durasi}]
    this.rute = (this.D.peta.rute || []).map(r => {
      const pts = r.titik.map(([lo, la]) => this.peta.xz(lo, la));
      const p3 = rapat(this.peta, pts, 0.3, 0.18);
      const a = garis(p3, linC(r.warna || 'oranye', 2.6), 7), h = garis(p3, linC(r.warna || 'oranye', 1.2), 18, { order: 5 });
      this.scene.add(a); this.scene.add(h);
      const ikon = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: linC('#ffffff', 4), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }));
      this.scene.add(ikon);
      return { r, a, h, p3, ikon };
    });
  }

  // ------------------------------------------------------------ per frame
  tick(t, cam, S) {
    const U = this.peta.uni;
    // wilayah: garis digambar, tirai naik, luar meredup, dalam berpendar
    if (this.batas) {
      const t0 = S.wilayahT, p = prog(t, t0, 2.0, E.inOutCubic);
      const n = this.batas.userData.n, k = Math.max(0, Math.floor(n * p));
      this.batas.geometry.instanceCount = k; this.batasHalo.geometry.instanceCount = k;
      const vis = t >= t0 ? 1 : 0;
      this.batas.material.opacity = vis; this.batasHalo.material.opacity = 0.55 * vis;
      this.batasArus.geometry.instanceCount = k; this.batasArus.material.opacity = 0.95 * prog(t, t0 + 1.9, 0.5);
      this.batasArus.material.dashOffset = -t * 7;
      const tip = this.batasPts[Math.min(this.batasPts.length - 1, k)];
      this.kepala.visible = p > 0 && p < 1; if (tip) this.kepala.position.set(tip[0], tip[1] + 0.05, tip[2]);
      const d = cam.position.distanceTo(this.kepala.position); this.kepala.scale.setScalar(0.05 * d);
      const rise = prog(t, t0 + 0.2, 1.6, E.outCubic), settle = prog(t, t0 + 2.2, 1.5, E.inOutSine);
      this.tirai.material.uniforms.uH.value = (2.6 * rise - 1.5 * settle) * S.tiraiK;
      this.tirai.material.uniforms.uA.value = rise * (0.85 - 0.25 * settle);
      this.tirai.material.uniforms.uP.value = p; this.tirai.material.uniforms.uT.value = t;
      U.uDim.value = 0.62 * prog(t, t0 + 0.3, 1.2, E.inOutSine) * S.redup;
      U.uTintAmt.value = 0.10 * prog(t, t0 + 0.3, 1.2) * (1 + 1.6 * Math.exp(-Math.max(0, t - t0 - 1.5) * 1.2));
    }
    if (this.arus) { this.arus.material.opacity = clamp(S.neonDalam ?? 0) * 0.95; this.arus.material.dashOffset = -t * 1.6; this.arus.visible = this.arus.material.opacity > 0.01; }
    // sungai: digambar lalu mengalir
    for (const s of this.sungai) {
      const t0 = S.sungaiT ?? 1e9, p = prog(t, t0, 1.8, E.inOutCubic), k = Math.floor(s.a.userData.n * p);
      s.a.geometry.instanceCount = k; s.b.geometry.instanceCount = k;
      s.a.material.opacity = t >= t0 ? 0.95 * S.sungaiA : 0; s.b.material.opacity = t >= t0 ? 0.9 * S.sungaiA : 0;
      s.b.material.dashOffset = -t * 1.1;
    }
    // pin + gumpalan + riak
    let bi = 0;
    for (const P of Object.values(this.pins)) {
      if (P.t === null || t < P.t - 0.6) { P.grp.visible = P.beam.visible = P.dot.visible = P.glow.visible = false; P.labelA = 0; continue; }
      P.grp.visible = P.beam.visible = P.dot.visible = P.glow.visible = true;
      const lt = t - P.t, dist = cam.position.distanceTo(P.base), sc = clamp(dist / 19, 0.9, 4.5);
      // jatuh dari langit lalu memantul
      const fall = clamp((lt + 0.45) / 0.45), drop = 1 - E.inCubic(fall);
      const bounce = lt > 0 ? Math.exp(-lt * 6) * Math.abs(Math.sin(lt * 14)) * 0.9 : 0;
      const hover = 0.9 * sc + 0.08 * sc * Math.sin(t * 2.2 + P.base.x);
      P.grp.position.set(P.base.x, P.base.y + hover + (drop * 14 + bounce) * sc, P.base.z);
      const sq = lt > 0 ? 1 + 0.35 * Math.exp(-lt * 9) * Math.sin(lt * 30) : 1;
      P.grp.scale.set(sc / Math.sqrt(sq), sc * sq, sc / Math.sqrt(sq));
      P.grp.rotation.y = t * 0.8;
      const head = P.grp.position.clone().add(new THREE.Vector3(0, 1.0 * sc * sq, 0));
      P.dot.position.copy(head).add(cam.position.clone().sub(head).normalize().multiplyScalar(0.44 * sc));
      P.dot.quaternion.copy(cam.quaternion); P.dot.scale.setScalar(sc);
      const beamA = prog(t, P.t + 0.1, 0.5, E.outCubic);
      P.beam.position.copy(P.base); P.beam.scale.set(sc * 1.4, (3 + 7 * beamA) * sc, sc * 1.4);
      P.beam.material.uniforms.uA.value = beamA * S.sorot; P.beam.material.uniforms.uT.value = t;
      P.glow.position.copy(P.base).add(new THREE.Vector3(0, 0.15, 0));
      P.glow.scale.setScalar(sc * (1.9 + 0.25 * Math.sin(t * 3 + P.base.z))); P.glow.material.opacity = 0.8 * beamA;
      P.head = head; P.sc = sc;
      // gumpalan warna (gaya Tau Grafi) + riak sonar di relief
      if (bi < 6) {
        const r = 3.1 * E.outBack(clamp(lt / 0.55));
        U.uBlob.value[bi].set(P.base.x, P.base.z, Math.max(0, r), lt > 0 ? 1 : 0); U.uBlobCol.value[bi].copy(linC(P.col, 1));
        const rp = ((lt % 2.6) + 2.6) % 2.6, first = lt < 1.4 ? lt : rp;
        U.uRing.value[bi].set(P.base.x, P.base.z, 0.4 + 7 * E.outCubic(clamp(first / 1.4)), lt > 0 ? (1 - clamp(first / 1.4)) * (lt < 1.4 ? 1.3 : 0.45) : 0);
        U.uRingCol.value[bi].copy(linC(P.col, 1.2)); bi++;
      }
      // label muncul +0,45 dtk sesudah mendarat (dalam jendela adegan yang memakainya)
      let la = 0; for (const [a0, a1, on, tg] of P.label) if (on && t >= a0 && t < a1) la = prog(t, Math.max(tg, a0) + 0.4, 0.35);
      P.labelA = la;
    }
    for (; bi < 6; bi++) { U.uBlob.value[bi].w = 0; U.uRing.value[bi].w = 0; }
    // percikan cahaya saat pin mendarat
    this.fx.length = 0;
    for (const P of Object.values(this.pins)) if (P.t !== null && t > P.t && t < P.t + 0.9) this.fx.push({ pos: P.base, t: t - P.t, col: P.col, sc: P.sc });
    // rute (opsional)
    for (const R of this.rute) {
      const p = prog(t, R.r.t || 0, R.r.durasi || 3, E.inOutSine), k = Math.floor(R.a.userData.n * p);
      R.a.geometry.instanceCount = k; R.h.geometry.instanceCount = k;
      R.a.material.opacity = t >= (R.r.t || 0) ? 1 : 0; R.h.material.opacity = 0.45 * R.a.material.opacity;
      const q = R.p3[Math.min(R.p3.length - 1, k)]; R.ikon.visible = t >= (R.r.t || 0); R.ikon.position.set(q[0], q[1] + 0.2, q[2]);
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
