// Foto hidup: foto diam + peta kedalaman (<nama>.dalam.png, dibuat kedalaman.py) -> kamera virtual bergerak masuk, benda depan menonjol.
import * as THREE from 'three';
const W = 1080, H = 1920;
export class FotoHidup {
  constructor() {
    this.r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); this.r.setPixelRatio(1); this.r.setSize(W, H, false); this.r.outputColorSpace = THREE.LinearSRGBColorSpace; this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.sc = new THREE.Scene(); this.T = new Map();
    this.u = { uF: { value: null }, uD: { value: null }, uS: { value: new THREE.Vector2(1, 1) }, uP: { value: new THREE.Vector2() }, uG: { value: new THREE.Vector2() }, uZ: { value: 0 }, uK: { value: 0 } };
    this.sc.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: this.u, depthTest: false, vertexShader: 'varying vec2 v; void main(){ v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: `varying vec2 v; uniform sampler2D uF, uD; uniform vec2 uS, uP, uG; uniform float uZ, uK;
        void main(){ vec2 c = v - 0.5; vec2 dasar = uP + c*uS; float d = 0.5; vec2 q = dasar;      // cari titik foto yang jatuh di piksel ini setelah digeser menurut kedalamannya
          for (int i=0;i<7;i++){ d = texture2D(uD, q).r - 0.45; q = dasar - (uG*d + c*uS*uZ*d); }
          vec3 k = texture2D(uF, q).rgb; float jauh = smoothstep(0.30, -0.20, d); if (uK > 0.0) { vec3 b = vec3(0.0); float n = 0.0; for (int x=-2;x<=2;x++) for (int y=-2;y<=2;y++) { b += texture2D(uF, q + vec2(float(x),float(y))*uK*jauh*uS*0.0016).rgb; n += 1.0; } k = b/n; }
          gl_FragColor = vec4(k, 1.0); }` })));
  }
  tek(img, mip) { let t = this.T.get(img); if (!t) { t = new THREE.Texture(img); t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = mip; t.minFilter = mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.needsUpdate = true; this.T.set(img, t); } return t; }
  // k = kemajuan 0..1 popup; zoom & fokus sama artinya dengan penuh(); gerak = arah geser kamera virtual
  gambar(img, dalam, k, zoom, fokus, gerak = [1, 0.35], kuat = 1, buram = 0, ukuran = null) {      // ukuran [lebar, tinggi]: foto mendatar utuh untuk kartu (gerak3d); kosong = selayar 1080 x 1920 seperti semula
    const [w0, h0] = ukuran || [W, H]; if ((this.lb ?? W) !== w0 || (this.tg ?? H) !== h0) { this.r.setSize(w0, h0, false); this.lb = w0; this.tg = h0; }
    const ar = img.width / img.height, cw = Math.min(1, (w0 / h0) / ar) / zoom, ch = Math.min(1, ar / (w0 / h0)) / zoom, m = (f, s) => Math.min(1 - s / 2, Math.max(s / 2, f)), s = k * 2 - 1;
    this.u.uF.value = this.tek(img, true); this.u.uD.value = this.tek(dalam, false); this.u.uS.value.set(cw, -ch); this.u.uP.value.set(m(fokus[0], cw), m(fokus[1], ch)); this.u.uG.value.set(gerak[0] * 0.060 * s * cw * kuat, gerak[1] * 0.040 * s * ch * kuat); this.u.uZ.value = (0.05 + 0.20 * k) * kuat; this.u.uK.value = buram;      // latar buram hanya bila diminta: penonton menganggapnya foto pecah
    this.r.render(this.sc, this.cam); return this.r.domElement;
  }
}
