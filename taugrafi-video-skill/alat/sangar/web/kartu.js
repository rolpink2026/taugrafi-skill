// Kartu foto 3D (lapisan atas): masuk berputar dengan pegas, melayang, kilau menyapu, Ken Burns, keluar membalik.
import * as THREE from 'three';
import { E, clamp, prog, spring } from './util.js';

const W = 1080, H = 1920, FOV = 30, DIST = 10;
const PX = H / (2 * DIST * Math.tan(FOV * Math.PI / 360));   // piksel per satuan pada jarak kartu

export class Kartu {
  constructor(D, base) {
    this.D = D; this.base = base;
    this.scene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(FOV, W / H, 0.1, 100);
    this.items = [];
    const G = D.gaya || {};
    this.kw = (G.kartu_ukuran || [760, 560])[0]; this.kh = (G.kartu_ukuran || [760, 560])[1]; this.ky = G.kartu_y || 585;
  }
  async load() {
    const loader = async f => {
      const r = await fetch(this.base + f); const bmp = await createImageBitmap(await r.blob(), { imageOrientation: 'flipY' });
      const t = new THREE.Texture(bmp); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.generateMipmaps = true;
      t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; t.needsUpdate = true; return { t, ar: bmp.width / bmp.height };
    };
    const w = this.kw / PX, h = this.kh / PX;
    for (const a of this.D.adegan) {
      if (!a.kartu) continue;
      const { t: tex, ar } = await loader(a.kartu);
      const geo = new THREE.PlaneGeometry(w, h, 1, 1);
      const mat = new THREE.ShaderMaterial({
        transparent: true, depthTest: false, depthWrite: false, toneMapped: false,
        uniforms: { map: { value: tex }, uSize: { value: new THREE.Vector2(this.kw, this.kh) }, uAr: { value: ar }, uKB: { value: 0 },
                    uSheen: { value: -1 }, uA: { value: 1 }, uBorder: { value: 13 }, uRad: { value: 30 } },
        vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
        fragmentShader: `uniform sampler2D map; uniform vec2 uSize; uniform float uAr, uKB, uSheen, uA, uBorder, uRad; varying vec2 vUv;
          float sdR(vec2 p, vec2 b, float r){ vec2 q = abs(p)-b+r; return length(max(q,0.0)) + min(max(q.x,q.y),0.0) - r; }
          void main(){
            vec2 p = (vUv-0.5)*uSize; float d = sdR(p, uSize*0.5, uRad);
            float a = 1.0 - smoothstep(-1.2, 0.8, d); if (a <= 0.0) discard;
            float din = sdR(p, uSize*0.5-uBorder, uRad-uBorder*0.6);
            vec2 uv = vUv - 0.5; float car = uSize.x/uSize.y;
            if (uAr > car) uv.x *= car/uAr; else uv.y *= uAr/car;
            float z = 1.0 + 0.09*uKB; uv = uv/z + vec2(0.018, -0.012)*uKB + 0.5;
            vec3 img = texture2D(map, uv).rgb;
            float vg = smoothstep(0.95, 0.35, length(vUv-0.5)*1.25); img *= mix(0.86, 1.0, vg);
            vec3 c = mix(img, vec3(1.0), smoothstep(-0.8, 0.8, din));
            float s = vUv.x + vUv.y*0.55 - uSheen; float sh = exp(-s*s*90.0)*0.55 + exp(-s*s*900.0)*0.35;
            c += sh;
            gl_FragColor = vec4(c, a*uA); }`,
      });
      const mesh = new THREE.Mesh(geo, mat);
      const shadow = new THREE.Mesh(new THREE.PlaneGeometry(w * 1.12, h * 1.16), new THREE.ShaderMaterial({
        transparent: true, depthTest: false, depthWrite: false, toneMapped: false, uniforms: { uA: { value: 0.5 } },
        vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
        fragmentShader: 'uniform float uA; varying vec2 vUv; void main(){ vec2 q = abs(vUv-0.5)*2.0; float d = max(q.x*1.0, q.y*1.0); float a = smoothstep(1.0, 0.72, d)*uA; gl_FragColor = vec4(0.0,0.0,0.0,a); }',
      }));
      const grp = new THREE.Group(); grp.add(shadow); grp.add(mesh);
      shadow.position.set(0.05, -0.1, -0.05);
      grp.visible = false; this.scene.add(grp);
      this.items.push({ a, grp, mesh, shadow });
    }
  }
  // posisi layar (px dari atas) -> satuan dunia kartu
  tick(t, yawVel = 0) {
    let info = null;
    for (const it of this.items) {
      const { a, grp, mesh, shadow } = it;
      const tin = a.kartu_t ?? a.t0 + 0.05, tout = a.t1 - 0.3, last = a === this.D.adegan[this.D.adegan.length - 1];
      if (t < tin - 0.01 || t > a.t1 + 0.01) { grp.visible = false; continue; }
      grp.visible = true;
      const kin = spring(t - tin, 1.7, 0.5), kout = last ? prog(t, this.D.T - 3.0, 0.45, E.inCubic) : prog(t, tout, 0.3, E.inCubic);
      const fly = 1 - clamp(kin);
      const y0 = (H / 2 - this.ky) / PX;
      grp.position.set(0, y0 - fly * 0.35 + 0.025 * Math.sin(t * 1.3) + kout * 0.8, -DIST - fly * 3);
      grp.rotation.set(0.04 * Math.sin(t * 0.9) - fly * 0.25 + kout * 0.4, (1 - kin) * -1.75 + 0.05 * Math.sin(t * 0.7) + yawVel + kout * 1.6, (1 - kin) * 0.18 + 0.012 * Math.sin(t * 0.5));
      const sc = (0.75 + 0.25 * kin) * (1 - 0.18 * kout); grp.scale.setScalar(sc);
      const al = clamp((t - tin) / 0.12) * (1 - kout);
      mesh.material.uniforms.uA.value = al; shadow.material.uniforms.uA.value = 0.45 * al;
      mesh.material.uniforms.uKB.value = clamp((t - a.t0) / (a.t1 - a.t0));
      mesh.material.uniforms.uSheen.value = -0.6 + 2.6 * prog(t, tin + 0.25, 0.7, E.inOutSine);
      if (al > 0.3) info = { a, alpha: al, x: 540, y: this.ky + (this.kh / 2) * sc + 28 - (grp.position.y - y0) * PX };
    }
    return info;
  }
}
