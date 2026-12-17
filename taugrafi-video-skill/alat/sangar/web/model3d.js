// Model 3D landmark (satuan meter) dipakai ilustrasi kartu dan peta: Tugu Pal Putih, Golong Gilig (asli/hologram),
// puing tugu, Panggung Krapyak. Panggil bahan() sekali sebelum membuat model.
import * as THREE from 'three';
const lin = h => new THREE.Color(h);

// ---------------------------------------------------------------- tekstur prosedural
export function kanvas(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; }
export function acak(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return (s >>> 0) / 4294967296; }; }
export function teksTanah() {      // plaza batu di tengah, aspal + marka di perempatan, rumput di sudut (120 m)
  const c = kanvas(2048, 2048, (g, w) => {
    const r = acak(3), m = w / 120;
    g.fillStyle = '#3b3f44'; g.fillRect(0, 0, w, w);
    for (let i = 0; i < 26000; i++) { g.fillStyle = `rgba(${r() > 0.5 ? 255 : 0},${r() > 0.5 ? 255 : 0},${r() > 0.5 ? 255 : 0},0.035)`; g.fillRect(r() * w, r() * w, 2, 2); }
    // rumput di empat sudut
    g.fillStyle = '#4d6b3a';
    for (const [sx, sy] of [[0, 0], [1, 0], [0, 1], [1, 1]]) g.fillRect(sx ? w / 2 + 9 * m : 0, sy ? w / 2 + 9 * m : 0, w / 2 - 9 * m, w / 2 - 9 * m);
    for (let i = 0; i < 9000; i++) { const x = r() * w, y = r() * w; if (Math.abs(x - w / 2) > 9 * m && Math.abs(y - w / 2) > 9 * m) { g.fillStyle = `rgba(${40 + r() * 40},${80 + r() * 50},${30 + r() * 30},0.5)`; g.fillRect(x, y, 3, 3); } }
    // marka jalan putus-putus
    g.strokeStyle = 'rgba(240,240,230,0.8)'; g.lineWidth = 0.18 * m; g.setLineDash([3 * m, 3 * m]);
    g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, w / 2 - 15 * m); g.moveTo(w / 2, w / 2 + 15 * m); g.lineTo(w / 2, w);
    g.moveTo(0, w / 2); g.lineTo(w / 2 - 15 * m, w / 2); g.moveTo(w / 2 + 15 * m, w / 2); g.lineTo(w, w / 2); g.stroke(); g.setLineDash([]);
    // plaza bundar batu
    g.fillStyle = '#b9b1a3'; g.beginPath(); g.arc(w / 2, w / 2, 12 * m, 0, 7); g.fill();
    g.strokeStyle = 'rgba(80,70,60,0.35)'; g.lineWidth = 2;
    for (let k = 1; k < 12; k++) { g.beginPath(); g.arc(w / 2, w / 2, k * m, 0, 7); g.stroke(); }
    for (let a = 0; a < 48; a++) { g.beginPath(); g.moveTo(w / 2 + Math.cos(a / 48 * 6.283) * 2 * m, w / 2 + Math.sin(a / 48 * 6.283) * 2 * m); g.lineTo(w / 2 + Math.cos(a / 48 * 6.283) * 12 * m, w / 2 + Math.sin(a / 48 * 6.283) * 12 * m); g.stroke(); }
    g.strokeStyle = '#e9e4da'; g.lineWidth = 0.35 * m; g.beginPath(); g.arc(w / 2, w / 2, 12 * m, 0, 7); g.stroke();
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function teksPlester(base = '#e9e3d6', noda = 0.25, seed = 5) {   // plester tua bernoda
  const c = kanvas(512, 512, (g, w) => {
    const r = acak(seed); g.fillStyle = base; g.fillRect(0, 0, w, w);
    for (let i = 0; i < 900; i++) { const x = r() * w, y = r() * w, rr = 4 + r() * 40; const gr = g.createRadialGradient(x, y, 0, x, y, rr);
      gr.addColorStop(0, `rgba(60,55,45,${noda * r() * 0.35})`); gr.addColorStop(1, 'rgba(60,55,45,0)'); g.fillStyle = gr; g.fillRect(x - rr, y - rr, rr * 2, rr * 2); }
    for (let i = 0; i < 60; i++) { const x = r() * w; const gr = g.createLinearGradient(0, 0, 0, w); gr.addColorStop(0, `rgba(40,40,35,${noda * 0.25})`); gr.addColorStop(1, 'rgba(40,40,35,0)'); g.fillStyle = gr; g.fillRect(x, 0, 2 + r() * 6, w * (0.2 + r() * 0.6)); }
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}

// ---------------------------------------------------------------- bahan
export const M = {};
export function bahan() {
  if (M.putih) return;
  M.putih = new THREE.MeshStandardMaterial({ color: '#f4f0e6', roughness: 0.72, map: teksPlester('#f2ede2', 0.12, 9) });
  M.emas = new THREE.MeshStandardMaterial({ color: '#e0a83e', metalness: 0.85, roughness: 0.28, emissive: '#3a2400', emissiveIntensity: 0.25 });
  M.batu = new THREE.MeshStandardMaterial({ color: '#b8b0a2', roughness: 0.9, map: teksPlester('#c2b9aa', 0.6, 13) });
  M.tua = new THREE.MeshStandardMaterial({ color: '#f1ede4', roughness: 0.9, map: teksPlester('#e6e1d6', 0.42, 21), side: THREE.DoubleSide });
  M.gelap = new THREE.MeshStandardMaterial({ color: '#2b2622', roughness: 0.9 });
  M.holo = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { uCol: { value: new THREE.Color(0.25, 0.95, 1.0) } },
    vertexShader: 'varying vec3 vN; varying vec3 vV; varying float vY; void main(){ vec4 w = modelMatrix*vec4(position,1.0); vY = w.y; vN = normalize(mat3(modelMatrix)*normal); vV = normalize(cameraPosition - w.xyz); gl_Position = projectionMatrix*viewMatrix*w; }',
    fragmentShader: 'uniform vec3 uCol; varying vec3 vN; varying vec3 vV; varying float vY; void main(){ float f = pow(1.0-abs(dot(normalize(vN), vV)), 2.2); float s = 0.55+0.45*step(0.5, fract(vY*2.2)); float a = (0.10 + 0.9*f)*s; gl_FragColor = vec4(uCol*a*1.6, a); }',
  });
}

// ---------------------------------------------------------------- model
function kotak(w, h, d, m, y = 0) { const o = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); o.position.y = y + h / 2; o.castShadow = o.receiveShadow = true; return o; }
function tangga(g, ukuran, m) { let y = 0; for (const [s, h] of ukuran) { g.add(kotak(s, h, s, m, y)); y += h; } return y; }

function tuguPalPutih() {
  const g = new THREE.Group();
  let y = tangga(g, [[7.2, 0.55], [5.8, 0.55], [4.6, 0.7]], M.putih);
  const ped = kotak(3.0, 3.2, 3.0, M.putih, y); g.add(ped);
  for (let k = 0; k < 4; k++) {   // panel hias keemasan di keempat sisi
    const p = kotak(1.7, 2.0, 0.08, M.emas, y + 0.6); const a = k * Math.PI / 2;
    p.position.x = Math.sin(a) * 1.52; p.position.z = Math.cos(a) * 1.52; p.rotation.y = a; g.add(p);
    const q = kotak(1.2, 1.4, 0.1, M.putih, y + 0.9); q.position.x = Math.sin(a) * 1.56; q.position.z = Math.cos(a) * 1.56; q.rotation.y = a; g.add(q);
  }
  y += 3.2; g.add(kotak(3.5, 0.35, 3.5, M.putih, y)); y += 0.35; g.add(kotak(3.1, 0.25, 3.1, M.emas, y)); y += 0.25;
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(1.0, 1.6, 6.4, 4, 1), M.putih); shaft.rotation.y = Math.PI / 4;
  shaft.position.y = y + 3.2; shaft.castShadow = true; g.add(shaft); y += 6.4;
  const band = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.35, 4), M.emas); band.rotation.y = Math.PI / 4; band.position.y = y + 0.17; g.add(band); y += 0.35;
  const cone = new THREE.Mesh(new THREE.ConeGeometry(0.72, 3.4, 24), M.emas); cone.position.y = y + 1.7; cone.castShadow = true; g.add(cone);
  const hel = []; for (let i = 0; i <= 120; i++) { const u = i / 120, r = 0.74 * (1 - u) + 0.04, a = u * Math.PI * 9; hel.push(new THREE.Vector3(Math.cos(a) * r, y + u * 3.35, Math.sin(a) * r)); }
  g.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(hel), 240, 0.07, 6), M.emas));
  g.userData.tinggi = y + 3.4;
  return g;
}

function tuguGolongGilig(holo) {
  const g = new THREE.Group(), m = holo ? M.holo : M.putih;
  let y = tangga(g, [[7.4, 0.7], [6.0, 0.6]], m);
  const pl = new THREE.Mesh(new THREE.CylinderGeometry(2.4, 2.6, 1.5, 40), m); pl.position.y = y + 0.75; g.add(pl); y += 1.5;
  const sh = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 1.15, 18.6, 40, 1), m); sh.position.y = y + 9.3; g.add(sh); y += 18.6;
  const rg = new THREE.Mesh(new THREE.CylinderGeometry(1.3, 1.1, 0.5, 40), m); rg.position.y = y + 0.25; g.add(rg); y += 0.5;
  const ball = new THREE.Mesh(new THREE.SphereGeometry(1.75, 40, 28), m); ball.position.y = y + 1.6; g.add(ball);
  g.userData.tinggi = y + 3.35;
  if (holo) {          // garis tepi bercahaya
    const lm = new THREE.LineBasicMaterial({ color: new THREE.Color(0.5, 1.6, 1.9), transparent: true, opacity: 0.85, blending: THREE.AdditiveBlending });
    g.children.slice().forEach(o => { const e = new THREE.LineSegments(new THREE.EdgesGeometry(o.geometry, 20), lm); e.position.copy(o.position); e.rotation.copy(o.rotation); g.add(e); });
  } else g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  return g;
}

function puingTugu() {    // tiang silinder patah tiga + bola terguling
  const g = new THREE.Group(), r = acak(77);
  const seg = (len, x, z, ry, rz) => {
    const geo = new THREE.CylinderGeometry(1.0, 1.05, len, 32, 6); const P = geo.attributes.position;
    for (let i = 0; i < P.count; i++) { const yy = P.getY(i); if (Math.abs(Math.abs(yy) - len / 2) < 0.01) P.setY(i, yy + (r() - 0.5) * 0.7); }
    geo.computeVertexNormals(); const o = new THREE.Mesh(geo, M.batu); o.rotation.set(0, ry, Math.PI / 2 + rz); o.position.set(x, 1.0, z); o.castShadow = o.receiveShadow = true; g.add(o);
  };
  seg(6.5, -1, 2, 0.35, 0.02); seg(7.2, 5, -3, -0.6, -0.03); seg(4.8, -6, -4, 1.1, 0.0);
  const b = new THREE.Mesh(new THREE.SphereGeometry(1.75, 32, 20), M.batu); b.position.set(2.5, 1.4, 5.5); b.castShadow = true; g.add(b);
  for (let i = 0; i < 60; i++) { const s = 0.15 + r() * 0.55; const o = kotak(s, s * 0.7, s, M.batu, 0); o.position.set((r() - 0.5) * 16, s * 0.3, (r() - 0.5) * 14); o.rotation.set(r(), r(), r()); g.add(o); }
  return g;
}

function dindingLengkung(w, h, tebal, bukaan) {   // dinding dengan lubang pintu/jendela berpuncak lengkung
  const s = new THREE.Shape(); s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, h); s.lineTo(-w / 2, h); s.lineTo(-w / 2, 0);
  for (const [cx, y0, bw, bh] of bukaan) {
    const p = new THREE.Path(), r = bw / 2; p.moveTo(cx - r, y0); p.lineTo(cx + r, y0); p.lineTo(cx + r, y0 + bh - r);
    p.absarc(cx, y0 + bh - r, r, 0, Math.PI, false); p.lineTo(cx - r, y0); s.holes.push(p);
  }
  const geo = new THREE.ExtrudeGeometry(s, { depth: tebal, bevelEnabled: false }); geo.translate(0, 0, -tebal / 2);
  const uv = geo.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) / 6, uv.getY(i) / 6);
  return geo;
}
function panggungKrapyak() {   // 17,60 × 14,80 m, tinggi 7,35 m (Tim Ahli Cagar Budaya Bantul); pintu & jendela lengkung tiap sisi
  const g = new THREE.Group(), L = 17.6, Wd = 14.8, Ht = 7.35, t = 0.9, lt = 3.6;
  const sisi = (w) => {
    const b = [[0, 0, 1.75, 2.35 + 0.5], [-w * 0.3, 0.9, 1.45, 1.35 + 0.5], [w * 0.3, 0.9, 1.45, 1.35 + 0.5],
               [0, lt + 0.35, 1.75, 2.35], [-w * 0.3, lt + 0.9, 1.45, 1.6], [w * 0.3, lt + 0.9, 1.45, 1.6]];
    return dindingLengkung(w, Ht, t, b);
  };
  const add = (geo, x, z, ry) => { const o = new THREE.Mesh(geo, M.tua); o.position.set(x, 0, z); o.rotation.y = ry; o.castShadow = o.receiveShadow = true; g.add(o); };
  add(sisi(L), 0, Wd / 2 - t / 2, 0); add(sisi(L), 0, -Wd / 2 + t / 2, Math.PI);
  add(sisi(Wd - 2 * t), L / 2 - t / 2, 0, Math.PI / 2); add(sisi(Wd - 2 * t), -L / 2 + t / 2, 0, -Math.PI / 2);
  g.add(kotak(L - 0.2, 0.35, Wd - 0.2, M.tua, lt)); g.add(kotak(L + 0.3, 0.3, Wd + 0.3, M.tua, Ht));
  // tembok pagar atap
  for (const [w, d, x, z] of [[L + 0.3, 0.3, 0, Wd / 2], [L + 0.3, 0.3, 0, -Wd / 2], [0.3, Wd + 0.3, L / 2, 0], [0.3, Wd + 0.3, -L / 2, 0]]) { const o = kotak(w, 0.7, d, M.tua, Ht + 0.3); o.position.x = x; o.position.z = z; g.add(o); }
  // sekat dalam + bayangan pintu
  g.add(kotak(L - 2 * t, 0.05, Wd - 2 * t, M.gelap, 0.01));
  const pil = kotak(1.2, lt, 1.2, M.tua, 0); g.add(pil);
  g.userData.tinggi = Ht + 1.0;
  return g;
}

export const MODEL = { tugu_pal_putih: tuguPalPutih, tugu_golong_gilig: () => tuguGolongGilig(false), hologram_golong_gilig: () => tuguGolongGilig(true),
  puing_tugu: puingTugu, panggung_krapyak: panggungKrapyak };

