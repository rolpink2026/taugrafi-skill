// Durian raksasa untuk gaya Bumi 3D: jatuh dari langit di titik toko, debu mengepul, lalu terbelah memperlihatkan dagingnya.
// Pakai: peta.penanda["NAMA"].durian = {"jenis": "musangking", "belah": 0.7, "jari_m": 46} ; mendarat pada waktu gumpalan pin itu.
import * as THREE from 'three';
import { clamp, E, hash, rng, smooth } from './util.js';

// warna: pangkal duri, tengah, ujung, daging (sRGB); bentuk: lebar, tinggi, jumlah & panjang duri
export const RAGAM = {
  musangking: { w: ['#4d5a26', '#a3a856', '#c9b074'], d: '#f7b90a', lebar: 0.80, n: 640, duri: 0.150 },
  blackthorn: { w: ['#434f33', '#8f9468', '#4a3b2c'], d: '#f29412', lebar: 0.94, n: 880, duri: 0.125 },
  bawor: { w: ['#5a5a28', '#b0a357', '#c69a5a'], d: '#f0a43a', lebar: 0.86, n: 700, duri: 0.142 },
  montong: { w: ['#75652f', '#c2ad62', '#b8904f'], d: '#f8dd86', lebar: 0.74, n: 600, duri: 0.165 },
  anyep: { w: ['#4a5128', '#8d9150', '#94845a'], d: '#d9d2b4', lebar: 0.80, n: 640, duri: 0.150 },
};
const lin = h => new THREE.Color().setStyle(h, THREE.SRGBColorSpace);
function bising(x, y, z) { const f = (a, b, c) => hash(a * 1.3 + b * 57.1 + c * 113.7), i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), s = q => q * q * (3 - 2 * q), u = s(x - i), v = s(y - j), w = s(z - k), L = (a, b, q) => a + (b - a) * q;
  return L(L(L(f(i, j, k), f(i + 1, j, k), u), L(f(i, j + 1, k), f(i + 1, j + 1, k), u), v), L(L(f(i, j, k + 1), f(i + 1, j, k + 1), u), L(f(i, j + 1, k + 1), f(i + 1, j + 1, k + 1), u), v), w) * 2 - 1; }

function bentuk(v, R, bibit) {      // bola -> durian: lonjong, sedikit berjuring lima
  const a = Math.atan2(v.z, v.x), r = 1 + 0.040 * Math.cos(5 * a + bibit) * (1 - v.y * v.y) + 0.055 * bising(v.x * 1.3 + bibit, v.y * 1.3, v.z * 1.3);
  return new THREE.Vector3(v.x * r * R.lebar, v.y * r, v.z * r * R.lebar);
}
function kulit(R, bibit) {          // inti + duri bersegi; aH = 0 pangkal .. 1 ujung
  const P = [], N = [], H = [], S = [], tri = (a, b, c, ha, hb, hc, s) => { const n = new THREE.Vector3().subVectors(b, a).cross(new THREE.Vector3().subVectors(c, a)).normalize(); for (const [p, h] of [[a, ha], [b, hb], [c, hc]]) { P.push(p.x, p.y, p.z); N.push(n.x, n.y, n.z); H.push(h); S.push(s); } };
  const g = new THREE.IcosahedronGeometry(1, 12), q = g.attributes.position; for (let i = 0; i < q.count; i += 3) { const t = [0, 1, 2].map(k => bentuk(new THREE.Vector3(q.getX(i + k), q.getY(i + k), q.getZ(i + k)).normalize(), R, bibit).multiplyScalar(0.93)); tri(...t, 0, 0, 0, 0); }
  const r = rng(91 + bibit * 7), G = Math.PI * (3 - Math.sqrt(5));
  for (let i = 0; i < R.n; i++) {
    const y = 1 - 2 * (i + 0.5) / R.n, s = Math.sqrt(1 - y * y), v = new THREE.Vector3(s * Math.cos(G * i), y, s * Math.sin(G * i)); v.x += (r() - 0.5) * 0.03; v.z += (r() - 0.5) * 0.03; v.normalize();
    const c = bentuk(v, R, bibit).multiplyScalar(0.925), n = new THREE.Vector3(v.x / R.lebar, v.y, v.z / R.lebar).normalize(), t1 = new THREE.Vector3(0, 1, 0).cross(n).normalize(), t2 = n.clone().cross(t1), jr = 1.98 / Math.sqrt(R.n) * (0.92 + 0.16 * r()), h = R.duri * (0.78 + 0.42 * r()) * (1 - 0.30 * Math.abs(y) ** 3), a0 = r() * 6.28, m = 5 + (r() < 0.4 ? 1 : 0), sd = r();
    const al = [], tg = [], uj = c.clone().addScaledVector(n, h).addScaledVector(t1, (r() - 0.5) * 0.03).addScaledVector(t2, (r() - 0.5) * 0.03 - 0.012); for (let k = 0; k < m; k++) { const a = a0 + k * 2 * Math.PI / m, u = Math.cos(a), w = Math.sin(a); al.push(c.clone().addScaledVector(t1, u * jr).addScaledVector(t2, w * jr)); tg.push(c.clone().addScaledVector(n, h * 0.42).addScaledVector(t1, u * jr * 0.47).addScaledVector(t2, w * jr * 0.47)); }
    for (let k = 0; k < m; k++) { const l = (k + 1) % m; tri(al[k], al[l], tg[l], 0.02, 0.02, 0.45, sd); tri(al[k], tg[l], tg[k], 0.02, 0.45, 0.45, sd); tri(tg[k], tg[l], uj, 0.45, 0.45, 1, sd); }
  }
  const tk = new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(0, 0.88, 0), new THREE.Vector3(0.02, 1.10, 0.01), new THREE.Vector3(0.09, 1.34, 0.03)]), 12, 0.070, 12).toNonIndexed(), p = tk.attributes.position, nn = tk.attributes.normal; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(nn.getX(i), nn.getY(i), nn.getZ(i)); H.push(-1); S.push(0.5); }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.setAttribute('aH', new THREE.Float32BufferAttribute(H, 1)); o.setAttribute('aS', new THREE.Float32BufferAttribute(S, 1)); return o;
}
function isi(R, bibit) {            // muka belahan (bidang x = 0, menghadap +x): empulur putih + dua rongga + pongge
  const sh = []; for (let i = 0; i < 96; i++) { const a = i / 96 * Math.PI * 2, p = bentuk(new THREE.Vector3(0, Math.sin(a), Math.cos(a)), R, bibit).multiplyScalar(0.915); sh.push([p.z, p.y]); }
  const P = [], N = [], H = [], S = [], n = 26, put = (x, y, z, nx, ny, nz, h, s) => { P.push(x, y, z); N.push(nx, ny, nz); H.push(h); S.push(s); };
  for (let i = 0; i < 96; i++) for (let k = 0; k < n; k++) { const a = sh[i], b = sh[(i + 1) % 96], q = k / n, w = (k + 1) / n; const T = [[a, q], [b, q], [b, w], [a, q], [b, w], [a, w]]; for (const [c, t] of T) put(0, c[1] * t, c[0] * t, 1, 0, 0, 2, 0); }      // H = 2: empulur
  const r = rng(5 + bibit);
  for (const sisi of [-1, 1]) for (const [y, uk] of [[0.385, 0.250], [0.02, 0.285], [-0.36, 0.250]]) {
    const g = new THREE.IcosahedronGeometry(1, 14), p = g.attributes.position, f = r() * 20; for (let i = 0; i < p.count; i++) { const v = new THREE.Vector3(p.getX(i), p.getY(i), p.getZ(i)).normalize(), l = 0.085 * Math.exp(-(((v.z * 0.8 + 0.16 * Math.sin(v.y * 3 + f)) / 0.16) ** 2)) * (v.x > 0 ? 1 : 0), q = 1 + 0.17 * bising(v.x * 1.4 + f, v.y * 1.4, v.z * 1.4) + 0.050 * bising(v.x * 4 + f, v.y * 2.2, v.z * 4) + 0.016 * bising(v.x * 13 + f, v.y * 4, v.z * 13) - l * 1.35; p.setXYZ(i, v.x * q * uk * 0.80, v.y * q * uk * 1.02, v.z * q * uk * 0.80); }
    const m = g.index ? g : g; m.deleteAttribute('normal'); m.deleteAttribute('uv'); const id = new Map(), nr = []; for (let i = 0; i < p.count; i += 3) { const a = new THREE.Vector3().fromBufferAttribute(p, i), b = new THREE.Vector3().fromBufferAttribute(p, i + 1), c = new THREE.Vector3().fromBufferAttribute(p, i + 2), nn = b.clone().sub(a).cross(c.clone().sub(a)); for (const v of [a, b, c]) { const k = v.toArray().map(q => Math.round(q * 1e4)).join(); (id.get(k) || id.set(k, new THREE.Vector3()).get(k)).add(nn); nr.push(k); } }
    for (let i = 0; i < p.count; i++) { const k = id.get(nr[i]).clone().normalize(); put(p.getX(i) + 0.045, p.getY(i) + y, p.getZ(i) + sisi * 0.335 * R.lebar / 0.82, k.x, k.y, k.z, 3, f); }      // H = 3: daging
  }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); o.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); o.setAttribute('aH', new THREE.Float32BufferAttribute(H, 1)); o.setAttribute('aS', new THREE.Float32BufferAttribute(S, 1)); return o;
}
const VS = 'attribute float aH, aS; varying float vH, vS, vD; varying vec3 vN, vP, vW; void main(){ vH = aH; vS = aS; vP = position; vN = normalize(mat3(modelMatrix)*normal); vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; vec4 mv = viewMatrix*w; vD = length(mv.xyz); gl_Position = projectionMatrix*mv; }';
const FS = `uniform vec3 uSun, uKabut, uCam, uW0, uW1, uW2, uDg; uniform float uExpo, uRapat, uPotong, uLb; varying float vH, vS, vD; varying vec3 vN, vP, vW;
float h3(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7)))*43758.5453); } float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
void main(){ if (uPotong != 0.0 && vH < 1.5 && vP.x*uPotong < 0.0) discard; vec3 n = normalize(vN), v = normalize(uCam - vW), h = normalize(v + uSun); if (dot(n, v) < 0.0 && vH < 1.5) n = -n; float nl = dot(n, uSun), am = 0.5 + 0.5*n.y; vec3 c, langit = mix(vec3(0.30,0.27,0.22), vec3(0.50,0.62,0.82), am);
  if (vH > 2.5) { vec3 q = vP*vec3(34.0,9.0,34.0) + vS, b = vec3(n3(q), n3(q + 7.0), n3(q + 13.0)) - 0.5, b2 = vec3(n3(vP*70.0 + vS), n3(vP*70.0 + 5.0), n3(vP*70.0 + 11.0)) - 0.5; float lk = n3(vP*vec3(9.0,3.5,9.0) + vS*1.7); n = normalize(n + b*0.62 + b2*0.20); nl = dot(n, uSun);
    float w = clamp(nl*0.60 + 0.40, 0.0, 1.0), s = pow(max(dot(n, h), 0.0), 22.0)*0.16 + pow(max(dot(n, h), 0.0), 90.0)*0.16, k = n3(vP*5.0 + vS); vec3 d = mix(uDg*vec3(0.80,0.62,0.42), uDg, smoothstep(0.10, 0.55, lk)); d = mix(d, mix(uDg, vec3(1.0,0.90,0.62), 0.55), smoothstep(0.55, 0.95, k)*0.55);
    c = d*(w*w*1.10*vec3(1.0,0.96,0.88) + langit*0.44) + uDg*vec3(0.20,0.08,0.01)*(1.0 - w) + s*vec3(1.0,0.96,0.88); }
  else if (vH > 1.5) { vec2 q = vec2(abs(vP.z)/uLb, vP.y); float rg = length((q - vec2(0.408, 0.0))/vec2(0.345, 0.755)), tepi = length(q/vec2(0.93, 0.93)); vec3 pt = mix(vec3(0.80,0.75,0.58), vec3(0.88,0.85,0.72), n3(vec3(vP.yz*9.0, 1.0))); pt = mix(pt, vec3(0.60,0.60,0.30), smoothstep(0.93, 1.0, tepi)); c = mix(vec3(0.34,0.25,0.12), pt, smoothstep(0.90, 1.02, rg)); c *= max(nl, 0.0)*1.05 + 0.42*langit + 0.10; }
  else if (vH < -0.5) { c = mix(vec3(0.16,0.10,0.05), vec3(0.34,0.24,0.13), n3(vP*vec3(30.0,6.0,30.0))); c *= max(nl,0.0)*1.1 + 0.5*langit; }
  else { float k = n3(vP*3.2), m = n3(vP*11.0 + vS*9.0); vec3 w = mix(uW0, uW1, smoothstep(0.02, 0.50, vH)); w = mix(w, uW2, smoothstep(0.66, 1.0, vH)*0.85); w *= mix(0.72, 1.28, k)*mix(0.86, 1.14, m)*mix(0.86, 1.14, vS); w = mix(w, w*vec3(1.25,1.05,0.62), smoothstep(0.45, 0.80, n3(vP*1.7 + 4.0))*0.7);
    float ao = mix(0.30, 1.0, smoothstep(0.0, 0.50, vH)), s = pow(max(dot(n, h), 0.0), 26.0)*0.20*ao, fr = pow(1.0 - max(dot(n, v), 0.0), 4.0)*0.16; c = w*(max(nl, 0.0)*1.70*vec3(1.0,0.95,0.86) + langit*0.78)*ao + s + fr*langit*ao; }
  c *= uExpo*1.02; { float l = max(dot(c, vec3(0.299,0.587,0.114)), 1e-4); if (l > 0.60) c *= (0.60 + (l - 0.60)*0.42)/l; } gl_FragColor = vec4(mix(c, uKabut, 1.0 - exp(-vD*uRapat)), 1.0); }`;

export class DurianRaksasa {
  constructor(D, peta, scene) {
    this.D = D; this.peta = peta; this.scene = scene; this.L = []; const U = peta.uni; U.uBola = U.uBola || { value: new THREE.Vector4(0, 0, 0, 0) };
    for (const [nama, p] of Object.entries(D.peta.penanda || {})) if (p.durian) this.L.push({ nama, p, o: p.durian });
    const g = new THREE.PlaneGeometry(1, 1), c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), r = rng(12); for (let i = 0; i < 60; i++) { const a = r() * 6.28, d = r() * 30, q = 16 + r() * 22, gr = x.createRadialGradient(64 + Math.cos(a) * d, 64 + Math.sin(a) * d, 0, 64 + Math.cos(a) * d, 64 + Math.sin(a) * d, q); gr.addColorStop(0, 'rgba(255,255,255,0.10)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = gr; x.fillRect(0, 0, 128, 128); }
    this.debu = []; const t = new THREE.CanvasTexture(c); for (let i = 0; i < 46; i++) { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, color: 0xcabfa8 })); m.visible = false; m.renderOrder = 9; m.frustumCulled = false; scene.add(m); this.debu.push(m); }
    this.geo = {};
  }
  buat(q) {
    const j = q.o.jenis || 'musangking', R = RAGAM[j] || RAGAM.musangking; if (!this.geo[j]) this.geo[j] = [kulit(R, 2), isi(R, 2)]; const [k, i] = this.geo[j], U = this.peta.uni; q.g = new THREE.Group(); q.bag = [];
    for (const s of [1, -1]) { const P = new THREE.Group(), u = { uSun: U.uSunK || U.uSun, uKabut: U.uKabut, uCam: U.uCam, uExpo: U.uExpo, uRapat: U.uRapat, uW0: { value: lin(R.w[0]) }, uW1: { value: lin(R.w[1]) }, uW2: { value: lin(R.w[2]) }, uDg: { value: lin(q.o.daging?.[s > 0 ? 0 : 1] || R.d) }, uPotong: { value: s }, uLb: { value: R.lebar } };
      const a = new THREE.Mesh(k, new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: FS, side: THREE.DoubleSide, transparent: true })), b = new THREE.Mesh(i, a.material); if (s > 0) b.rotation.y = Math.PI; a.position.y = b.position.y = 1; for (const m of [a, b]) { m.frustumCulled = false; m.renderOrder = 8; P.add(m); } q.g.add(P); q.bag.push({ P, b, s }); }
    q.g.visible = false; this.scene.add(q.g); q.dasar = this.peta.v3(...q.p.lonlat, 0);
  }
  tick(t, cam, pins) {
    const U = this.peta.uni; U.uBola.value.w = 0; if (U.uGp) U.uGp.value.w = 0; for (const m of this.debu) m.visible = false; let nd = 0;
    for (const q of this.L) {
      const P = pins[q.nama]; if (!P || P.t === null) continue; const t0 = (q.o.t ?? P.t), lt = t - t0, d = cam.position.distanceTo(q.dasar || (q.dasar = this.peta.v3(...q.p.lonlat, 0))), rk = (q.o.jari_m || 40) / 1000; const pakai = d < (q.o.terlihat_km || 7) && lt > -0.75 && t < (q.o.sampai ?? 1e9);
      if (!pakai) { if (q.g) q.g.visible = false; if (d < (q.o.terlihat_km || 7) && !this.D.gaya?.pin_lembut) { P.grp.visible = P.dot.visible = P.beam.visible = P.glow.visible = false; P.head = null; } continue; }
      if (!q.g) this.buat(q); const lembut = this.D.gaya?.pin_lembut; if (!lembut) P.grp.visible = P.dot.visible = P.beam.visible = P.glow.visible = false; q.g.visible = true;
      const f = clamp((lt + 0.6) / 0.6), jatuh = (1 - Math.pow(f, 1.7)) * 1.0, pantul = lt > 0 ? Math.exp(-lt * 6) * Math.abs(Math.sin(lt * 9.5)) * 0.16 * rk : 0, tb = q.o.belah === false ? 0 : E.inOutCubic(clamp((lt - (q.o.belah ?? 0.75)) / 0.75)), duduk = -0.10 * rk;
      q.g.position.set(q.dasar.x, q.dasar.y + jatuh + pantul + duduk, q.dasar.z); q.g.scale.setScalar(rk); const hadap = Math.atan2(cam.position.x - q.dasar.x, cam.position.z - q.dasar.z);      // belahan selalu menghadap kamera saat mulai terbuka
      if (q.hadap === undefined || lt < (q.o.belah ?? 0.75)) q.hadap = hadap; let dh = hadap - q.hadap; dh = Math.atan2(Math.sin(dh), Math.cos(dh)); q.g.rotation.y = q.hadap + dh * 0.85 + (1 - f) * 2.2 * 0;
      for (const b of q.bag) { b.b.visible = tb > 0.002; b.P.rotation.set(-0.30 * tb, b.s * 1.30 * tb, -b.s * 0.13 * tb); b.P.position.set(b.s * 0.86 * tb, 0.06 * tb, 0.10 * tb); }
      const pusat = new THREE.Vector3(q.dasar.x, q.dasar.y + jatuh + rk * 0.9, q.dasar.z); U.uBola.value.set(pusat.x, pusat.y, pusat.z, rk * (0.92 + 0.35 * tb));
      if (U.uGp && lt > -0.05) { const y = q.g.rotation.y; U.uGp.value.set(q.dasar.x, q.dasar.z, rk * 0.66, clamp((lt + 0.05) / 0.12)); U.uGp2.value.set(Math.cos(y) * 0.86 * rk * tb, -Math.sin(y) * 0.86 * rk * tb, q.dasar.y - 0.002); }
      if (P.tapak && lt > 0 && P.lembut < 0.05 && q.o.tapak !== false) { const m = P.tapak.material.uniforms; P.tapak.visible = true; P.tapak.position.copy(q.dasar); P.tapak.scale.setScalar(rk * 4.7 * E.outBack(clamp(lt / 0.6))); m.uT.value = t; m.uA.value = 0.95 * clamp(lt / 0.10) * (1 - smooth(1.2, 3.2, d)); m.uIsi.value = 0.42; m.uKejut.value = lt / 1.1; }      // zona cahaya + riak di sekitar durian yang mendarat
      if (!lembut || P.lembut < 0.25) P.head = pusat.clone().add(new THREE.Vector3(0, rk * 1.18, 0)); if (lt < 0.05) P.labelMini = 0; else if (lembut && P.lembut < 0.25) P.labelMini = 0;      // nama toko sudah jadi judul
      if (lt > 0 && lt < 1.5) for (let i = 0; i < 46 && nd < 46; i++) { const m = this.debu[nd++], a = hash(i * 3.1) * 6.28, v = 0.6 + hash(i * 7.7) * 0.9, e = E.outCubic(clamp(lt / 1.5)), s = rk * (0.45 + 1.25 * e * v); m.visible = true; m.position.set(q.dasar.x + Math.cos(a) * rk * (0.6 + 2.1 * e * v), q.dasar.y + rk * (0.10 + 0.55 * e * hash(i * 1.9)), q.dasar.z + Math.sin(a) * rk * (0.6 + 2.1 * e * v)); m.scale.setScalar(s); m.quaternion.copy(cam.quaternion); m.material.opacity = 0.85 * (1 - smooth(0.25, 1.5, lt)) * smooth(0, 0.06, lt); }
    }
  }
}
