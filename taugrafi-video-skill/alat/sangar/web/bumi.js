// Bumi 3D untuk pembuka "superhero dari luar angkasa": bola bumi bertekstur citra dunia (Esri World Imagery z4, Mercator)
// + awan prosedural + cahaya atmosfer di tepi bumi (limb). Opsional: gaya "bumi": true (file bumi.jpg di folder proyek).
// Bola dipasang bersinggungan dengan peta lokal di titik pusat (x=z=0): normal atas = lon/lat pusat peta.
// gaya: bumi (true), bumi_gambar ('bumi.jpg'), bumi_turun_km 1.2 (jarak permukaan bola di bawah peta), bumi_atmosfer 1.03 (radius ×),
//       bumi_awan 0.55, bumi_langit_km [40, 320] (rentang ketinggian: langit biru -> angkasa hitam & bintang)
import * as THREE from 'three';

const RP = 6371;
const VS = `varying vec3 vO; varying vec3 vWp; void main(){ vO = position; vec4 w = modelMatrix * vec4(position,1.0); vWp = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
const FS = `
uniform sampler2D map; uniform vec3 uE, uU, uN, uSun, uCen; uniform float uTime, uCloud, uNight;
varying vec3 vO; varying vec3 vWp;
float h21(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
float fbm(vec2 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 5; i++) { s += a*vn(p); p = p*2.03 + 7.3; a *= 0.5; } return s; }
void main(){
  vec3 n = normalize(vO);
  vec3 e = n.x*uE + n.y*uU + (-n.z)*uN;               // ECEF
  float lat = asin(clamp(e.z, -1.0, 1.0)), lon = atan(e.y, e.x);
  float la = clamp(lat, -1.4844, 1.4844);              // batas Mercator ±85,05°
  float v = 0.5 - log(tan(0.7853982 + la*0.5)) / 6.2831853, u = lon / 6.2831853 + 0.5;
  vec3 c = texture2D(map, vec2(u, v)).rgb;
  c = pow(c, vec3(1.0)) * 1.12;
  float cl = fbm(vec2(lon*9.0 + uTime*0.012, lat*14.0)) ;
  float cl2 = fbm(vec2(lon*26.0 - uTime*0.02, lat*40.0) + 11.0);
  float cov = smoothstep(0.50, 0.78, cl*0.75 + cl2*0.35) * uCloud;
  c = mix(c, vec3(0.97, 0.98, 1.0), cov);
  vec3 nw = normalize(vWp - uCen);
  float d = clamp(dot(nw, normalize(uSun))*1.15 + 0.38, 0.0, 1.0);
  c *= mix(0.12, 1.0, d);
  c = mix(c, c*vec3(0.30,0.40,0.70), uNight);          // malam: biru gelap
  gl_FragColor = vec4(c, 1.0);
}`;
const AVS = `varying vec3 vNv; void main(){ vNv = normalize(normalMatrix * normal); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`;
const AFS = `varying vec3 vNv; uniform vec3 uCol; uniform float uK;
void main(){ float i = pow(max(0.0, 0.72 - dot(vNv, vec3(0.0,0.0,1.0))), 3.0) * uK; gl_FragColor = vec4(uCol * i, i); }`;

export class Bumi {
  constructor(D, peta, base) { this.D = D; this.peta = peta; this.base = base; this.G = D.gaya || {}; this.on = !!this.G.bumi; }
  async load() {
    if (!this.on) return;
    const r = await fetch(this.base + (this.G.bumi_gambar || 'bumi.jpg'));
    if (!r.ok) { console.log('[sangar] bumi.jpg tidak ada'); this.on = false; return; }
    const bmp = await createImageBitmap(await r.blob());
    const t = new THREE.Texture(bmp); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 8;
    t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true; this.tex = t;
  }
  build(scene) {
    if (!this.on) return;
    const [lon, lat] = this.D.peta.pusat, la = lat * Math.PI / 180, lo = lon * Math.PI / 180;
    const U = new THREE.Vector3(Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la));
    const E = new THREE.Vector3(-Math.sin(lo), Math.cos(lo), 0);
    const N = new THREE.Vector3(-Math.sin(la) * Math.cos(lo), -Math.sin(la) * Math.sin(lo), Math.cos(la));
    this.cen = new THREE.Vector3(0, -RP - (this.G.bumi_turun_km ?? 1.2), 0);
    this.uni = { map: { value: this.tex }, uE: { value: E }, uU: { value: U }, uN: { value: N }, uSun: { value: new THREE.Vector3(0.45, 0.8, 0.35) },
      uCen: { value: this.cen }, uTime: { value: 0 }, uCloud: { value: this.G.bumi_awan ?? 0.55 }, uNight: { value: 0 } };
    this.planet = new THREE.Mesh(new THREE.SphereGeometry(RP, 256, 128), new THREE.ShaderMaterial({ uniforms: this.uni, vertexShader: VS, fragmentShader: FS, fog: false }));
    this.planet.position.copy(this.cen); this.planet.renderOrder = -0.5; this.planet.frustumCulled = false; scene.add(this.planet);
    const k = this.G.bumi_atmosfer ?? 1.03;
    this.atm = new THREE.Mesh(new THREE.SphereGeometry(RP * k, 128, 64), new THREE.ShaderMaterial({
      side: THREE.BackSide, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
      uniforms: { uCol: { value: new THREE.Color(0.30, 0.62, 1.0) }, uK: { value: 1.6 } }, vertexShader: AVS, fragmentShader: AFS }));
    this.atm.position.copy(this.cen); this.atm.renderOrder = -0.4; this.atm.frustumCulled = false; scene.add(this.atm);
  }
  // 0 = di tanah, 1 = di angkasa (ketinggian kamera di rentang bumi_langit_km)
  angkasa(alt) { const [a, b] = this.G.bumi_langit_km || [40, 320]; const x = Math.min(1, Math.max(0, (alt - a) / (b - a))); return x * x * (3 - 2 * x); }
  tick(t, S) { if (!this.on) return; this.uni.uTime.value = t; this.uni.uNight.value = (S && S.malam) || 0; }
}
