// Lapisan "nyata" (opsional, "3d": {"nyata": true}): awan 3D berlapis yang bisa ditembus kamera + bayangannya di tanah, laut berkilau,
// matahari dari samping, kabut jarak, sinar matahari, percikan di ujung rute. Mati bila tidak diminta: video lama tidak berubah.
import * as THREE from 'three';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { E, hash, rng, clamp, prog } from './util.js';

const LAPIS = 8;      // helai per gugus awan
// tingkat awan: lebar gumpalan (km), tinggi dasar, tebal, jarak kamera tempat ia hidup [mulai, penuh, penuh, habis]
const TINGKAT = [
  { l: 150, y: 24, h: 9, d: [260, 420, 3000, 6000], a: 0.80, tt: 0 },
  { l: 34, y: 15, h: 3.0, d: [52, 78, 240, 420], a: 0.80, tt: 0.055 },
  { l: 11, y: 8.5, h: 1.3, d: [13, 22, 62, 95], a: 0.78, tt: 0.055 },
  { l: 5, y: 6.2, h: 0.7, d: [2, 3.2, 14, 24], a: 0.62, tt: 0.04 },
];
const smo = (a, b, x) => { const u = Math.max(0, Math.min(1, (x - a) / (b - a))); return u * u * (3 - 2 * u); };

function derau(n = 512) {      // derau berulang tanpa sambungan: R awan bergumpal, G riak halus
  const r = rng(77), P = {}; const kisi = (k, s) => P[k + '_' + s] ||= Float32Array.from({ length: k * k }, () => r());
  const nilai = (u, v, k, s) => { const G = kisi(k, s), x = u * k, y = v * k, i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, A = a * a * a * (a * (a * 6 - 15) + 10), B = b * b * b * (b * (b * 6 - 15) + 10), q = (p, w) => G[((w % k) + k) % k * k + ((p % k) + k) % k];
    return (q(i, j) * (1 - A) + q(i + 1, j) * A) * (1 - B) + (q(i, j + 1) * (1 - A) + q(i + 1, j + 1) * A) * B; };
  const D = new Uint8Array(n * n * 4); let mn = 9, mx = -9; const F = new Float32Array(n * n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const u = i / n, v = j / n; let a = 0, w = 0.5, g = 0, wg = 0.5;
    for (let o = 0; o < 6; o++) { const m = nilai(u, v, 4 << o, o); a += w * (o < 2 ? m : 1 - Math.abs(2 * m - 1)); w *= 0.5; }
    for (let o = 0; o < 3; o++) { g += wg * nilai(u, v, 32 << o, 10 + o); wg *= 0.5; }
    F[j * n + i] = a; mn = Math.min(mn, a); mx = Math.max(mx, a); D[(j * n + i) * 4 + 1] = Math.round(255 * g / 0.875); D[(j * n + i) * 4 + 3] = 255;
  }
  for (let k = 0; k < n * n; k++) D[k * 4] = Math.round(255 * (F[k] - mn) / (mx - mn));
  const t = new THREE.DataTexture(D, n, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}

const PADAT = `float padat(sampler2D N, vec2 p, float T){ return texture2D(N, p*0.25 + vec2(T*0.0030, T*0.0012)).r*0.58 + texture2D(N, p*0.81 + vec2(-T*0.0042, T*0.0050) + 0.37).r*0.25 + texture2D(N, p*2.9 + vec2(T*0.011, 0.0) + 0.61).r*0.17; }\n`;

export function fsNyata(S) {      // disisipkan ke shader peta; tiap jangkar wajib ada
  const ganti = (a, b) => { if (!S.includes(a)) throw new Error('shader peta berubah: jangkar "nyata" tidak ketemu: ' + a.slice(0, 50)); S = S.replace(a, b); };
  ganti('  c *= (0.74 + 0.48*lam) * (1.0 - 0.22*(1.0 - n.y));\n', `  float laut = (1.0 - smoothstep(0.02, 0.07, vW.y)) * smoothstep(0.012, 0.055, c.b - c.r) * (1.0 - smoothstep(0.30, 0.45, c.g));
  { float sr = clamp((lam - uSun.y)*1.9, -0.62, 0.75); c *= (1.0 + sr) * mix(vec3(0.84,0.94,1.12), vec3(1.10,1.02,0.90), clamp(0.5 + sr, 0.0, 1.0)); }\n`);
  ganti('  c *= mix(1.0, 0.68, smoothstep(0.56, 0.78, cs)*uCloud);', `  float by = 0.0; for (int i=0;i<4;i++) if (uTkt[i].w > 0.01) by += uTkt[i].w * smoothstep(uTutup + uTkt[i].z, uTutup + uTkt[i].z + 0.13, padat(uDerau, (vW.xz + uSunG*uTkt[i].y)/uTkt[i].x, uTime));
  c *= 1.0 - 0.50*clamp(by, 0.0, 1.0);
  if (laut > 0.01) {
    vec3 V = normalize(cameraPosition - vW); vec2 g = vec2(0.0); float e = 0.02;
    for (int i=0;i<4;i++) if (uTkt[i].w > 0.01) { vec2 q = vW.xz/(uTkt[i].x*0.40); vec2 a = q + vec2(uTime*0.012, uTime*0.007), b = q*2.7 - vec2(uTime*0.017, -uTime*0.011);
      g += uTkt[i].w*(vec2(texture2D(uDerau, a+vec2(e,0.0)).g - texture2D(uDerau, a-vec2(e,0.0)).g, texture2D(uDerau, a+vec2(0.0,e)).g - texture2D(uDerau, a-vec2(0.0,e)).g) + 0.7*vec2(texture2D(uDerau, b+vec2(e,0.0)).g - texture2D(uDerau, b-vec2(e,0.0)).g, texture2D(uDerau, b+vec2(0.0,e)).g - texture2D(uDerau, b-vec2(0.0,e)).g)); }
    vec3 nl = normalize(vec3(-g.x*0.20, 1.0, -g.y*0.20)), H = normalize(V + uKilau); float nh = max(dot(nl, H), 0.0), fr = pow(1.0 - max(dot(nl, V), 0.0), 3.0);
    vec3 air = c*vec3(0.72,1.06,1.24) + vec3(0.002,0.020,0.036); air = mix(air, vec3(0.20,0.42,0.62), fr*0.42); air += vec3(1.0,0.84,0.58)*(pow(nh, 420.0)*1.15 + pow(nh, 60.0)*0.13)*(1.0 - 0.75*clamp(by, 0.0, 1.0));
    c = mix(c, air, laut);
  }`);
  ganti('  c *= uExpo;\n', `  if (uLampu.w > 0.001) { float dl = length(vW.xz - uLampu.xy)/uLampu.z; c += (c*2.2 + vec3(0.10,0.07,0.02))*vec3(1.0,0.80,0.42)*exp(-dl*dl)*uLampu.w; }\n  c *= uExpo;\n`);
  return 'uniform sampler2D uDerau; uniform vec4 uTkt[4]; uniform vec4 uLampu; uniform vec3 uKilau; uniform vec2 uSunG; uniform float uTutup;\n' + PADAT + S;
}

export class Nyata {
  constructor(D, peta) {
    this.D = D; this.peta = peta; const o = D.gaya.nyata === true ? {} : D.gaya.nyata; this.o = { awan: 1, sinar: 1, percik: 1, kabut: 1, tutup: 0.445, ...o };
    const m = new THREE.Vector3(-0.66, 0.50, -0.56).normalize(); this.sun = m;
    this.u = { uDerau: { value: derau() }, uTkt: { value: TINGKAT.map(k => new THREE.Vector4(k.l, k.y, 0, 0)) }, uLampu: { value: new THREE.Vector4() }, uKilau: { value: new THREE.Vector3(0, 1, 0) }, uSunG: { value: new THREE.Vector2(m.x, m.z).multiplyScalar(1 / m.y) }, uTutup: { value: this.o.tutup } };
  }
  build(scene) {
    this.peta.uni.uSun.value.copy(this.sun); this.awan = [];
    const pos = [], h = [], idx = []; for (let i = 0; i < LAPIS; i++) { const b = i * 4; for (const [x, z] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { pos.push(x, 0, z); h.push(i / (LAPIS - 1)); } idx.push(b, b + 2, b + 1, b, b + 3, b + 2); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aH', new THREE.Float32BufferAttribute(h, 1)); g.setIndex(idx);
    TINGKAT.forEach((k, i) => {
      const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false,
        uniforms: { uDerau: this.u.uDerau, uTutup: this.u.uTutup, uTime: this.peta.uni.uTime, uFogCol: this.peta.uni.uFogCol, uFogDen: this.peta.uni.uFogDen, uP: { value: new THREE.Vector4() }, uF: { value: new THREE.Vector4() }, uL: { value: k.l }, uTt: { value: k.tt }, uTk: { value: new THREE.Vector2(...[[1, 5], [6, 17], [13, 32], [10, 26]][i]) }, uH: { value: k.h }, uA: { value: 0 }, uSunX: { value: new THREE.Vector2(this.sun.x, this.sun.z).normalize() } },
        vertexShader: `attribute float aH; uniform vec4 uP; uniform float uH; varying vec3 vW; varying float vH, vD; void main(){ vH = aH; vec3 w = vec3(uP.x + position.x*uP.w, uP.y + aH*uH, uP.z + position.z*uP.w); vW = w; vec4 mv = viewMatrix*vec4(w,1.0); vD = -mv.z; gl_Position = projectionMatrix*mv; }`,
        fragmentShader: `uniform sampler2D uDerau; uniform float uTutup, uTime, uFogDen, uL, uH, uA, uTt; uniform vec2 uTk; uniform vec3 uFogCol; uniform vec4 uF; uniform vec2 uSunX; varying vec3 vW; varying float vH, vD;\n${PADAT}
          void main(){ float rp = length(vW.xz - uF.xy); float bersih = mix(uF.w, 1.0, smoothstep(uF.z, uF.z*2.6, rp)); if (bersih < 0.01) discard;
            vec3 V = vW - cameraPosition; float acak = fract(52.9829189*fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) - 0.5, hh = clamp(vH + acak*0.1429*0.8, 0.0, 1.0); vec2 p = (vW.xz + V.xz/min(-0.35*length(V), V.y)*(hh - vH)*uH)/uL; float d = padat(uDerau, p, uTime), th = uTutup + uTt + 0.02 + 0.17*hh*hh + (1.0-bersih)*0.10; float a = smoothstep(th, th + 0.070, d); if (a < 0.01) discard;
            float sd = padat(uDerau, p + uSunX*0.10, uTime), terang = clamp(0.5 + (d - sd)*4.2, 0.0, 1.0);
            vec3 c = mix(vec3(0.44,0.55,0.72), vec3(1.10,1.10,1.10), clamp(0.18 + 0.60*hh + 0.42*(terang - 0.35), 0.0, 1.0));
            float f = 1.0 - exp(-pow(uFogDen*vD, 2.0)); c = mix(c, uFogCol, f*0.75);
            float dekat = smoothstep(uH*uTk.x, uH*uTk.y, length(cameraPosition - vW)); gl_FragColor = vec4(c, a*uA*bersih*dekat*0.66*(1.0 - 0.6*f)); }` });
      const M = new THREE.Mesh(g, m); M.frustumCulled = false; M.renderOrder = 4; scene.add(M); this.awan.push(M);
    });
    // percikan di ujung rute
    const N = this.N = 110, q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3)); q.setAttribute('aS', new THREE.BufferAttribute(new Float32Array(N), 1)); q.setAttribute('aA', new THREE.BufferAttribute(new Float32Array(N), 1));
    this.percik = new THREE.Points(q, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, fog: false,
      vertexShader: 'attribute float aS, aA; varying float vA; void main(){ vA = aA; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); gl_PointSize = aS; }',
      fragmentShader: 'varying float vA; void main(){ float r = length(gl_PointCoord-0.5)*2.0; float a = pow(max(0.0, 1.0-r), 2.0)*vA; gl_FragColor = vec4(vec3(2.4,1.75,0.8)*a, a); }' }));
    this.percik.frustumCulled = false; this.percik.renderOrder = 9; scene.add(this.percik);
  }
  tick(t, ps, cam, lap) {      // sesudah lap.tick
    const d = ps.p.d, P = this.peta, U = P.uni, b = ps.p.bear * Math.PI / 180, [x, z] = ps.target; this.tembus = 0;
    TINGKAT.forEach((k, i) => {
      const w = smo(k.d[0], k.d[1], d) * (1 - smo(k.d[2], k.d[3], d)), M = this.awan[i], u = M.material.uniforms, up = i === 3 ? P.h(x, z) : 0, A = w * k.a * this.o.awan;
      this.u.uTkt.value[i].set(k.l, k.y, k.tt, w); M.visible = A > 0.01; u.uA.value = A; u.uP.value.set(cam.position.x, k.y + up, cam.position.z, Math.max(d * 9, k.l * 7)); u.uF.value.set(x, z, d * (this.o.lapang ?? (i ? 0.165 : 0.075)), 0.06);
    });
    for (const k of TINGKAT.slice(0, 2)) { const q = (cam.position.y - k.y - 0.5 * k.h) / (k.h * 1.6); this.tembus = Math.max(this.tembus, Math.exp(-q * q) * clamp((Math.abs(this.vy(t)) / k.h - 3) / 6)); }
    const s = Math.cos(0.62), r = b + 0.42; this.u.uKilau.value.set(Math.sin(r) * s, Math.sin(0.62), -Math.cos(r) * s).normalize();
    if (this.o.kabut) U.uFogDen.value = 0.085 * this.o.kabut / d;
    // lampu dan percikan mengikuti kepala garis
    let H = null; for (const R of lap.rute) if (R.r.kepala !== false && !R.r.putus) { const t0 = R.r.t || 0, D = R.r.durasi || 3; if (t >= t0 && t < t0 + D + 0.7) H = { R, t0, D }; }
    const G = this.percik.geometry.attributes, L = this.u.uLampu.value; L.w = 0; this.percik.visible = !!H && !!this.o.percik;
    if (H) {
      const n = H.R.a.userData.n, di = q => H.R.p3[Math.max(0, Math.min(H.R.p3.length - 1, Math.floor(n * prog(q, H.t0, H.D, E.inOutSine))))], k0 = di(t), jauh = cam.position.distanceTo(new THREE.Vector3(...k0)), hidup = 1 - clamp((t - H.t0 - H.D) / 0.7); L.set(k0[0], k0[2], 0.085 * jauh, 0.55 * hidup);
      for (let i = 0; i < this.N; i++) { const um = 0.35 + 0.75 * hash(i * 3.7), f = (t / um + hash(i * 1.3)) % 1, s0 = t - f * um, q = di(s0), mati = s0 < H.t0 || s0 > H.t0 + H.D, a = hash(i * 7.9 + Math.floor(t / um + hash(i * 1.3)) * 0.77) * 6.283, v = 0.010 + 0.030 * hash(i * 5.1), rr = jauh * v * E.outCubic(f), naik = jauh * (0.034 * f - 0.030 * f * f) * (0.4 + hash(i * 2.2));
        G.position.setXYZ(i, q[0] + Math.cos(a) * rr, q[1] + naik + 0.004 * jauh, q[2] + Math.sin(a) * rr); G.aS.setX(i, (10 + 26 * hash(i * 4.4)) * (1 - 0.5 * f)); G.aA.setX(i, mati ? 0 : (1 - f) * (1 - f) * 0.95); }
      G.position.needsUpdate = G.aS.needsUpdate = G.aA.needsUpdate = true;
    }
  }
  vy(t) { const K = this.kam; if (!K) return 0; const a = K.param(t - 0.1), b = K.param(t + 0.1), y = q => q.d * Math.cos(q.tilt * Math.PI / 180); return (y(b) - y(a)) / 0.2; }      // laju naik/turun (km per detik)
}

export function sinarPass() {      // berkas matahari dari sudut kiri atas, bergerak pelan
  return new ShaderPass({ uniforms: { tDiffuse: { value: null }, uT: { value: 0 }, uK: { value: 0.5 }, uTembus: { value: 0 } }, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uT, uK, uTembus; varying vec2 vUv;
      float h1(float x){ return fract(sin(x*127.1)*43758.5453); } float n1(float x){ float i = floor(x), f = fract(x); f = f*f*(3.0-2.0*f); return mix(h1(i), h1(i+1.0), f); }
      void main(){ vec4 c = texture2D(tDiffuse, vUv); vec2 q = vec2(vUv.x*0.5625, vUv.y) - vec2(-0.05, 1.10); float a = atan(q.x, -q.y), r = length(q);
        float s = n1(a*15.0 + uT*0.16)*0.6 + n1(a*37.0 - uT*0.23)*0.4; s = smoothstep(0.42, 0.95, s)*smoothstep(1.35, 0.10, r); float m = exp(-r*3.4);
        c.rgb += vec3(1.0,0.84,0.58)*(s*0.17 + m*0.17)*uK; c.rgb = mix(c.rgb, vec3(0.90,0.93,0.97), uTembus); gl_FragColor = c; }` });
}
