// Gedung 3D dari OSM (bangunan.bin dari siapkan3d.py): ekstrusi tapak, atap genteng/beton, jendela menyala saat malam.
// Format: Float32 [n, tinggi_m, x0, z0, x1, z1, ...] (km lokal, sama dengan Peta.xz).
import * as THREE from 'three';

export class Bangunan {
  constructor(D, base, peta) { this.D = D; this.base = base; this.peta = peta; this.G = D.gaya || {}; this.mesh = null; }

  async load(scene) {
    const f = this.D.peta.bangunan; if (!f) return;
    const buf = new Float32Array(await (await fetch(this.base + f)).arrayBuffer());
    const P = this.peta, kH = (this.G.bangunan_tinggi || 1.6) / 1000;     // meter -> km (dibesarkan sedikit)
    const pos = [], nor = [], inf = [], idx = []; let v = 0, nb = 0;
    const add = (x, y, z, nx, ny, nz, id, hl, hb) => { pos.push(x, y, z); nor.push(nx, ny, nz); inf.push(id, hl, hb); return v++; };
    for (let i = 0; i < buf.length;) {
      const n = buf[i], hm = buf[i + 1]; i += 2;
      const xs = [], zs = []; for (let k = 0; k < n; k++) { xs.push(buf[i++]); zs.push(buf[i++]); }
      // arah putaran: pastikan berlawanan jarum jam (dilihat dari atas, sumbu z ke selatan)
      let a2 = 0; for (let k = 0; k < n; k++) { const j = (k + 1) % n; a2 += xs[k] * zs[j] - xs[j] * zs[k]; }
      if (a2 < 0) { xs.reverse(); zs.reverse(); }     // a2 > 0 -> normal keluar = (dz, -dx)
      let base = 1e9; for (let k = 0; k < n; k++) base = Math.min(base, P.h(xs[k], zs[k]));
      const y0 = base - 0.002, y1 = base + hm * kH, id = ((nb * 0.6180339887) % 1);
      // dinding: satu quad per sisi, normal datar
      for (let k = 0; k < n; k++) {
        const j = (k + 1) % n, dx = xs[j] - xs[k], dz = zs[j] - zs[k], L = Math.hypot(dx, dz); if (L < 1e-6) continue;
        const nx = dz / L, nz = -dx / L;
        const a = add(xs[k], y0, zs[k], nx, 0, nz, id, 0, hm), b = add(xs[j], y0, zs[j], nx, 0, nz, id, 0, hm);
        const c = add(xs[j], y1, zs[j], nx, 0, nz, id, hm, hm), d = add(xs[k], y1, zs[k], nx, 0, nz, id, hm, hm);
        idx.push(a, b, c, a, c, d);
      }
      // atap datar: triangulasi tapak
      const pts = xs.map((x, k) => new THREE.Vector2(x, zs[k]));
      let tri; try { tri = THREE.ShapeUtils.triangulateShape(pts, []); } catch (e) { tri = []; }
      const r0 = v; for (let k = 0; k < n; k++) add(xs[k], y1, zs[k], 0, 1, 0, id, hm, hm);
      for (const [p, q, r] of tri) idx.push(r0 + p, r0 + r, r0 + q);
      nb++;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
    g.setAttribute('aInfo', new THREE.Float32BufferAttribute(inf, 3));
    g.setIndex(v > 65535 ? new THREE.Uint32BufferAttribute(idx, 1) : new THREE.Uint16BufferAttribute(idx, 1));
    const U = P.uni;
    this.mat = new THREE.ShaderMaterial({
      uniforms: { uNight: U.uNightOut, uSun: U.uSun, uFogCol: U.uFogCol, uFogDen: U.uFogDen, uExpo: U.uExpo, uLampu: { value: 1 }, uMeriah: U.uMeriah },
      vertexShader: VS, fragmentShader: FS, side: THREE.DoubleSide,
    });
    this.mesh = new THREE.Mesh(g, this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 2;
    scene.add(this.mesh);
    console.log(`[sangar] gedung 3D: ${nb} bangunan, ${v} titik, ${idx.length / 3} segitiga`);
  }
}

const VS = `attribute vec3 aInfo; varying vec3 vN; varying vec3 vW; varying vec3 vInfo; varying float vDepth;
void main(){ vec4 w = modelMatrix*vec4(position,1.0); vW = w.xyz; vN = normal; vInfo = aInfo;
  vec4 mv = viewMatrix*w; vDepth = -mv.z; gl_Position = projectionMatrix*mv; }`;

const FS = `uniform float uNight, uFogDen, uExpo, uLampu, uMeriah; uniform vec3 uSun, uFogCol;
varying vec3 vN; varying vec3 vW; varying vec3 vInfo; varying float vDepth;
float h1(float n){ return fract(sin(n*127.1 + 3.3)*43758.5453); }
float h2(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
void main(){
  vec3 n = normalize(vN); float id = vInfo.x, hl = vInfo.y, hb = vInfo.z;
  bool atap = n.y > 0.5;
  vec3 dinding = mix(vec3(0.84,0.80,0.72), vec3(0.95,0.93,0.88), h1(id*13.1));
  if (h1(id*7.3) < 0.16) dinding = vec3(0.80,0.68,0.52);
  if (hb > 14.0) dinding = mix(vec3(0.70,0.76,0.82), vec3(0.88,0.90,0.92), h1(id*2.1));   // gedung tinggi: kaca/beton
  vec3 atapc = mix(vec3(0.58,0.25,0.14), vec3(0.74,0.36,0.19), h1(id*3.7));             // genteng tanah liat
  if (hb > 12.0 || h1(id*5.1) < 0.14) atapc = mix(vec3(0.45,0.46,0.48), vec3(0.60,0.61,0.62), h1(id*9.9));
  vec3 c = atap ? atapc : dinding;
  float lam = max(dot(n, uSun), 0.0);
  c *= 0.50 + 0.62*lam;
  if (!atap) c *= 0.62 + 0.38*smoothstep(0.0, 3.5, hl);          // gelap di kaki tembok
  // malam: tembok biru gelap, jendela kuning hangat (acak per gedung & lantai)
  vec3 cm = mix(c*vec3(0.06,0.065,0.11) + vec3(0.004,0.005,0.012), c*vec3(0.09,0.10,0.17) + vec3(0.008,0.010,0.022), uMeriah);
  float glow = 0.0;
  if (!atap) {
    vec3 tg = normalize(vec3(-n.z, 0.0, n.x));
    float u = dot(vW, tg)*1000.0/2.8, w = hl/3.3;
    vec2 sel = floor(vec2(u, w)), f = fract(vec2(u, w));
    float jen = step(0.22, f.x)*step(f.x, 0.78)*step(0.28, f.y)*step(f.y, 0.78);
    float nyala = step(0.62, h2(sel + vec2(id*91.7, id*13.3)));
    float jauh = clamp(fwidth(u)*0.9, 0.0, 1.0);                   // jauh: rata-rata cahaya jendela
    glow = mix(jen*nyala, 0.075, jauh) * step(0.9, hb - hl + 0.05) * step(0.6, hl);
    glow *= 0.75 + 0.5*h1(id*21.0);
  } else glow = 0.05*h1(id*4.4);
  vec3 lampu = mix(vec3(1.0,0.70,0.38), vec3(0.85,0.92,1.0), step(0.8, h1(id*33.3))) * 1.45;
  c = mix(c, cm, uNight) + lampu*glow*uNight*uLampu;
  c *= uExpo;
  float fg = 1.0 - exp(-pow(uFogDen*vDepth, 2.0));
  c = mix(c, uFogCol, fg);
  gl_FragColor = vec4(c, 1.0);
}`;
