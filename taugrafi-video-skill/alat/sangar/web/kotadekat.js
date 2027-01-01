// Kota 3D di dekat titik untuk peta biasa (opsional: "3d": {"kota_dekat": [...]}, datanya dari siapkan_kota.py): bangunan bertinggi asli beratap
// citra satelit, pohon, bayangan, mobil, dan motor. Muncul larut saat kamera turun. Mesin bangunannya sama dengan gaya Bumi 3D.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { clamp, hash, smooth } from './util.js';
import { Bumi, BAYANG, FS_KOTA, FS_POHON, ORTO, UDARA, VS_KOTA, VS_POHON } from './bumi.js';

const MUNCUL = 'uniform float uMuncul; float butir(vec2 p){ return fract(52.9829189*fract(dot(floor(p), vec2(0.06711056, 0.00583715)))); }\n';
const LARUT = ' if (uMuncul < 0.999 && butir(gl_FragCoord.xy) > uMuncul) discard; ';
const CAHAYA = `uniform vec4 uBlob[6], uRing[6]; uniform vec3 uBlobCol[6], uRingCol[6]; uniform float uRingW;
vec3 denyut(vec3 c, vec3 w){ for (int i=0;i<6;i++){ vec4 b = uBlob[i]; if (b.w > 0.001) { vec2 d = w.xz - b.xy; float a = atan(d.y, d.x), rr = b.z*(1.0 + 0.10*sin(a*3.0 + float(i)*1.7) + 0.05*sin(a*5.0 + float(i)*0.6 + uTime*0.6)), q = length(d); c = mix(c, uBlobCol[i], 0.42*smoothstep(rr, rr*0.9, q)*b.w); c += uBlobCol[i]*smoothstep(rr*0.86, rr*0.985, q)*smoothstep(rr*1.05, rr*0.985, q)*b.w*2.0; }
  vec4 g = uRing[i]; if (g.w > 0.001) c += uRingCol[i]*exp(-pow((length(w.xz - g.xy) - g.z)/(uRingW + 0.05*g.z), 2.0))*g.w*2.4; } return c; }\n`;      // cincin dan bidang pin yang sama dengan peta, ikut merambat di atap dan tembok
const sisip = (S, a, b) => { if (!S.includes(a)) throw new Error('kotadekat: jangkar shader tidak ketemu: ' + a.slice(0, 50)); return S.replace(a, b); };
const FS_K = sisip(sisip(MUNCUL + 'uniform float uTime;\n' + CAHAYA + FS_KOTA, 'void main(){ vec3 n = normalize(vN), arah', 'void main(){' + LARUT + 'vec3 n = normalize(vN), arah'), '  c *= mix(0.40, 1.0, bola(vW, uSun)); gl_FragColor', '  c = denyut(c, vW); gl_FragColor');
const FS_P = sisip(MUNCUL + FS_POHON, 'void main(){ vec3 c = orto', 'void main(){' + LARUT + 'vec3 c = orto');
const VS_T = 'varying vec3 vW; varying float vD; varying vec2 vQ; void main(){ vQ = uv; vW = position; vec4 mv = viewMatrix*vec4(position,1.0); vD = length(mv.xyz); gl_Position = projectionMatrix*mv; }';
const FS_T = ORTO + UDARA + BAYANG + 'uniform float uExpo, uSat, uMuncul, uTime; uniform vec3 uCam; varying vec3 vW; varying float vD; varying vec2 vQ;\n' + CAHAYA + `void main(){ vec3 c = orto(vW.xz); float l = dot(c, vec3(0.299,0.587,0.114)); c = max(mix(vec3(l), c, uSat) - 0.010, 0.0)*1.10; c *= 0.62 + 0.38*bayang(vW, 0.00035); c = denyut(c, vW);
  float a = smoothstep(1.0, 0.72, max(abs(vQ.x), abs(vQ.y)))*uMuncul; gl_FragColor = vec4(udara(redam(c*uExpo), vD, uCam.y, normalize(vW - uCam)), a); }`;
const VS_M = 'attribute float aK; varying vec3 vN, vC; varying float vK, vD; void main(){ vK = aK; vN = normalize(mat3(instanceMatrix)*normal); vC = instanceColor; vec4 mv = viewMatrix*instanceMatrix*vec4(position,1.0); vD = -mv.z; gl_Position = projectionMatrix*mv; }';
const FS_M = MUNCUL + `uniform vec3 uSun; varying vec3 vN, vC; varying float vK, vD; void main(){` + LARUT + `float l = 0.45 + 0.80*max(dot(normalize(vN), uSun), 0.0); vec3 c = vC;
  if (vK > 0.5 && vK < 1.5) c = mix(vC, vec3(0.05,0.07,0.10), step(normalize(vN).y, 0.6)*0.92); else if (vK > 1.5 && vK < 2.5) c = vec3(0.03); else if (vK > 2.5 && vK < 3.5) c = vec3(1.25,1.15,0.85); else if (vK > 3.5) c = vec3(0.95,0.06,0.04);
  gl_FragColor = vec4(c*(vK > 2.5 ? 1.0 : l), 1.0); }`;      // aK: 0 badan, 1 kaca, 2 ban dan kolong, 3 lampu depan, 4 lampu belakang

const kotak = (w, h, l, y, z, k, x = 0) => { const g = new THREE.BoxGeometry(w, h, l); g.translate(x, y, z); g.setAttribute('aK', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count).fill(k), 1)); return g; };
// depan = +z
const MOBIL = () => mergeGeometries([kotak(1.78, 0.62, 4.2, 0.72, 0, 0), kotak(1.58, 0.58, 2.2, 1.30, -0.2, 1), kotak(1.50, 0.06, 2.0, 1.61, -0.2, 0), kotak(1.86, 0.34, 3.5, 0.28, 0, 2), kotak(0.34, 0.16, 0.06, 0.80, 2.11, 3, 0.62), kotak(0.34, 0.16, 0.06, 0.80, 2.11, 3, -0.62), kotak(0.34, 0.16, 0.06, 0.84, -2.11, 4, 0.62), kotak(0.34, 0.16, 0.06, 0.84, -2.11, 4, -0.62)]);
const MOTOR = () => mergeGeometries([kotak(0.16, 0.58, 0.58, 0.30, 0.66, 2), kotak(0.16, 0.58, 0.58, 0.30, -0.66, 2), kotak(0.36, 0.34, 1.35, 0.66, 0, 2), kotak(0.50, 0.62, 0.40, 1.16, -0.12, 0), kotak(0.66, 0.14, 0.52, 1.20, 0.16, 0), kotak(0.30, 0.30, 0.34, 1.62, -0.06, 0), kotak(0.20, 0.14, 0.06, 0.94, 0.72, 3), kotak(0.20, 0.10, 0.06, 0.80, -0.72, 4)]);
const CAT = [[0.90, 0.90, 0.92], [0.90, 0.90, 0.92], [0.62, 0.64, 0.67], [0.09, 0.09, 0.11], [0.09, 0.09, 0.11], [0.62, 0.05, 0.05], [0.09, 0.19, 0.45], [0.70, 0.60, 0.40]];
const JAKET = [[0.04, 0.52, 0.16], [0.04, 0.52, 0.16], [0.75, 0.08, 0.08], [0.08, 0.10, 0.14], [0.08, 0.10, 0.14], [0.10, 0.28, 0.62], [0.88, 0.62, 0.10], [0.80, 0.80, 0.82]];

export class KotaDekat {
  constructor(D, base, peta, scene) {
    this.D = D; this.base = base; this.peta = peta; this.scene = scene; this.G = { ...D.gaya, tinggi_bangunan: D.gaya.tinggi_bangunan ?? 1.15 }; this.B = {}; this.renderer = peta.renderer; [this.Xc, this.Yc, this.K] = [peta.Xc, peta.Yc, peta.K];
    const U = peta.uni, o = this.G.kota_opsi || {}; this.o = { dekat: 2.6, jauh: 4.6, mobil: 1, motor: 1, besar: 1.6, ...o };
    this.uni = { uTime: U.uTime, uSun: { value: U.uSun.value.clone() }, uCam: { value: new THREE.Vector3() }, uLeng: { value: 0 }, uKabut: { value: new THREE.Color(0.60, 0.73, 0.90) }, uRapat: { value: 0.004 }, uExpo: { value: (this.G.terang || 1.25) * (o.terang ?? 1) }, uSat: { value: 1.12 },
      uGp: { value: new THREE.Vector4(0, 0, 0, 0) }, uGp2: { value: new THREE.Vector3() }, uSd: { value: null }, uSM: { value: new THREE.Matrix4() }, uSA: { value: 0 }, uBola: { value: new THREE.Vector4(0, 0, 0, 0) }, uBlob: U.uBlob, uBlobCol: U.uBlobCol, uRing: U.uRing, uRingCol: U.uRingCol, uRingW: U.uRingW, uMuncul: { value: 0 } };
    this.kota = D.peta.kota.map(k => ({ ...k, xz: peta.xz(k.lon, k.lat) }));
    const buat = (g, n, C, biji) => { g.scale(0.001, 0.001, 0.001); const m = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ uniforms: this.uni, vertexShader: VS_M, fragmentShader: FS_M, transparent: true }), n); m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); for (let i = 0; i < n; i++) m.instanceColor.setXYZ(i, ...C[Math.floor(hash(i * biji) * C.length)]); m.frustumCulled = false; m.renderOrder = 3; m.visible = false; scene.add(m); return m; };
    const P = this.o.parkir; this.mobil = buat(MOBIL(), P ? 1600 : 900, CAT, 5.3); this.motor = buat(MOTOR(), P ? 3400 : 1400, JAKET, 7.1);
  }
  xz(lon, lat) { return this.peta.xz(lon, lat); }
  h(x, z) { return this.peta.h(x, z); }
  jarak(K, cam) { return Math.hypot(cam.position.x - K.xz[0], cam.position.z - K.xz[1], cam.position.y - this.h(...K.xz)); }
  async siap(cam) {      // muat kota yang didekati, buang yang sudah jauh
    for (const K of this.kota) { const q = this.jarak(K, cam); if (q < this.o.jauh + 0.6 && !K.g) await this.bangun(K); else if (q > this.o.jauh + 2.5 && K.g) { this.buangKota(K); K.tanah = null; } }
  }
  async bangun(K) {
    await this.bangunKota(K); const g = K.g;      // bangunan, pohon, dan bayangannya: kode yang sama dengan Bumi 3D
    g.traverse(o => { if (!o.material?.uniforms) return; const lama = o.material, pohon = o.isInstancedMesh; o.material = new THREE.ShaderMaterial({ uniforms: K.U, vertexShader: pohon ? VS_POHON : VS_KOTA, fragmentShader: pohon ? FS_P : FS_K, side: THREE.DoubleSide, transparent: true }); o.renderOrder = 3; lama.dispose(); });      // transparent = digambar sesudah tanah, tetap padat
    const n = 200, r = this.o.tanah ?? 0.59, pos = [], uv = [], idx = [], [cx, cz] = K.xz;      // tanah: citra tajam yang menerima bayangan bangunan
    for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const a = i / n * 2 - 1, b = j / n * 2 - 1, x = cx + a * r, z = cz + b * r; pos.push(x, this.h(x, z) + 0.0008, z); uv.push(a, b); }
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, c = a + n + 1; idx.push(a, c, a + 1, a + 1, c, c + 1); }
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); q.setIndex(idx);
    const t = new THREE.Mesh(q, new THREE.ShaderMaterial({ uniforms: K.U, vertexShader: VS_T, fragmentShader: FS_T, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -300 })); t.frustumCulled = false; t.renderOrder = 1.5; g.add(t); K.tanah = t;
  }
  isiLalin(K) {      // K.jalan: [[geser lajur (m), jalan besar 0/1, [[lon, lat], ...]], ...]
    K.J = K.jalan.map(([lj, besar, L]) => { const p = L.map(q => this.xz(...q)), s = [0]; for (let i = 1; i < p.length; i++) s.push(s[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); return { p, s, L: s[s.length - 1], lj, besar }; }).filter(j => j.L > 0.03);
  }
  sebar(K, M, t, jenis) {      // kendaraan berjalan di lajur kiri, dua arah; jaraknya acak supaya tidak seperti kereta
    const motor = jenis === 'motor', maks = M.instanceMatrix.count, m = new THREE.Matrix4(), b = this.o.besar * (motor ? 1.15 : 1); let n = M.count;
    K.J.forEach((j, a) => { const jarak = (motor ? (j.besar ? 0.017 : 0.045) : (j.besar ? 0.030 : 0.13)) / (motor ? this.o.motor : this.o.mobil); for (const arah of [1, -1]) { const jml = Math.max(hash(a * 3.3 + arah) < j.L / jarak ? 1 : 0, Math.floor(j.L / jarak));
      for (let k = 0; k < jml && n < maks; k++) {
        const id = a * 131 + k * 7 + (arah > 0 ? 0 : 3) + (motor ? 977 : 0), v = (j.besar ? 1 : 0.62) * (motor ? 0.0085 + 0.0055 * hash(id * 1.7) : 0.0070 + 0.0035 * hash(a * 9.7 + arah)); let s = (k * jarak + hash(id) * jarak * 0.55 + v * t) % j.L; if (arah < 0) s = j.L - s; let i = 0; while (i < j.s.length - 2 && j.s[i + 1] < s) i++;
        const A = j.p[i], B = j.p[i + 1], L = j.s[i + 1] - j.s[i] || 1, u = (s - j.s[i]) / L, dx = (B[0] - A[0]) / L * arah, dz = (B[1] - A[1]) / L * arah, lj = j.lj * (motor ? 1.05 + 0.45 * hash(id * 9.1) : 0.75) / 1000, x = A[0] + (B[0] - A[0]) * u + dz * lj, z = A[1] + (B[1] - A[1]) * u - dx * lj;
        m.set(-dz * b, 0, dx * b, x, 0, b, 0, this.h(x, z) + 0.0015, dx * b, 0, dz * b, z, 0, 0, 0, 1); M.setMatrixAt(n++, m);
      } } }); M.count = n; M.instanceMatrix.needsUpdate = true;
  }
  parkirkan(K) {      // kota_opsi.parkir: [[geser dari sumbu (m, + = kiri arah garis), [[lon, lat], ...]], ...] -> deretan motor lalu mobil, diam di tepi jalan
    const b = this.o.besar; K.P = { motor: [], mobil: [] };
    this.o.parkir.forEach(([gs, L], a) => {
      const p = L.map(q => this.xz(...q)), s = [0]; for (let i = 1; i < p.length; i++) s.push(s[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); const T = s[s.length - 1]; let u = 0.012, n = 0, i = 0;
      const taruh = (jenis, lebar, tegak) => { while (i < s.length - 2 && s[i + 1] < u) i++; const A = p[i], B = p[i + 1], l = s[i + 1] - s[i] || 1, k = (u - s[i]) / l, dx = (B[0] - A[0]) / l, dz = (B[1] - A[1]) / l, g = gs / 1000, x = A[0] + (B[0] - A[0]) * k + dz * g, z = A[1] + (B[1] - A[1]) * k - dx * g, q = Math.sign(gs) * (0.94 + 0.12 * hash(n + a * 7.7)); u += lebar * b / 1000; n++;
        if (Math.hypot(x - K.xz[0], z - K.xz[1]) < (this.o.parkir_km ?? 0.75)) K.P[jenis].push(tegak ? [x, z, dz * q, -dx * q] : [x, z, dx, dz]); };      // motor menghadap trotoar, mobil sejajar jalan
      while (u < T - 0.012) { const h = hash(a * 3.1 + n * 0.37); if (h < 0.30) { u += 0.016; n++; continue; } const m = h < 0.78, j = m ? 9 + Math.floor(9 * hash(n * 1.9 + a)) : 2 + Math.floor(3 * hash(n * 2.3 + a)); for (let c = 0; c < j && u < T - 0.008; c++) taruh(m ? 'motor' : 'mobil', m ? 0.82 : 5.0, m); u += 0.006; }
    });
  }
  parkir(K) {
    if (!K.P) this.parkirkan(K); const m = new THREE.Matrix4(), b = this.o.besar;
    for (const [jenis, M] of [['motor', this.motor], ['mobil', this.mobil]]) { let n = M.count; const maks = M.instanceMatrix.count, c = b * (jenis === 'motor' ? 1.05 : 0.95); for (const [x, z, dx, dz] of K.P[jenis]) { if (n >= maks) break; m.set(-dz * c, 0, dx * c, x, 0, c, 0, this.h(x, z) + 0.0015, dx * c, 0, dz * c, z, 0, 0, 0, 1); M.setMatrixAt(n++, m); } M.count = n; M.instanceMatrix.needsUpdate = true; }
  }
  tick(t, ps, cam) {
    const U = this.uni; U.uCam.value.copy(cam.position); let dk = null; this.mobil.count = this.motor.count = 0;
    for (const K of this.kota) if (K.g) { const q = this.jarak(K, cam); K.g.visible = q < this.o.jauh; if (K.g.visible && (!dk || q < dk[0])) dk = [q, K]; }
    const m = dk ? 1 - smooth(this.o.dekat, this.o.jauh, dk[0]) : 0; U.uMuncul.value = m; if (dk) U.uSun.value.copy(dk[1].U.uSun.value);
    const dekat = dk && dk[0] < 2.2; if (dekat) for (const K of this.kota) if (K.g && K.J && this.jarak(K, cam) < 2.2) { this.sebar(K, this.mobil, t, 'mobil'); this.sebar(K, this.motor, t, 'motor'); if (this.o.parkir && K === dk[1]) this.parkir(K); }
    this.mobil.visible = this.motor.visible = !!dekat;
  }
}
for (const n of ['gambar', 'bangunKota', 'bayangkan', 'tanamPohon', 'buangKota']) KotaDekat.prototype[n] = Bumi.prototype[n];
