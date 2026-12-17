// Ilustrasi rekonstruksi 3D untuk kartu foto (tanpa gambar AI / tanpa foto berhak cipta).
// window.renderIlustrasi(spec) -> dataURL PNG. Satuan meter. Model bawaan: tugu_pal_putih, tugu_golong_gilig,
// puing_tugu, panggung_krapyak; primitif: kotak, silinder, bola, kerucut. Label & penggaris digambar 2D.
import * as THREE from 'three';
import { MODEL, bahan, teksTanah } from './model3d.js';

const BASE = new URLSearchParams(location.search).get('proj') || '/proj/';
const lin = h => new THREE.Color(h);

// ---------------------------------------------------------------- suasana
const SUASANA = {
  siang: { atas: '#3f86d8', bawah: '#cfe3f4', matahari: [40, 60, 25], cahaya: 3.0, langit: 1.0, tanah: 0.9, kabut: '#cfe3f4' },
  senja: { atas: '#2a2f6b', bawah: '#ff9e5e', matahari: [-50, 18, 30], cahaya: 3.2, langit: 0.6, tanah: 0.5, kabut: '#f2a273', warna: '#ffc58a' },
  malam: { atas: '#05081a', bawah: '#1c2d5a', matahari: [-30, 40, 20], cahaya: 0.9, langit: 0.35, tanah: 0.3, kabut: '#1c2d5a', warna: '#9fb7ff' },
};

let R = null;
async function siapkan() {
  R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  R.setPixelRatio(1); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
  R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.05; R.outputColorSpace = THREE.SRGBColorSpace;
  for (const [n, f] of [['TG Tebal', 'Poppins-ExtraBold.ttf'], ['TG Semi', 'Poppins-SemiBold.ttf']]) {
    try { const ff = new FontFace(n, `url(${BASE}fonts/${f})`); await ff.load(); document.fonts.add(ff); } catch (e) { console.log('[ilustrasi] font gagal ' + f); }
  }
  bahan(); window.SIAP_ILUS = true;
}

window.renderIlustrasi = async (S) => {
  const w = S.w || 1520, h = S.h || 1120; R.setSize(w, h, false);
  const sc = new THREE.Scene(), su = { ...SUASANA[S.suasana || 'siang'], ...(S.langit || {}) };
  // langit gradasi
  const sky = new THREE.Mesh(new THREE.SphereGeometry(900, 32, 16), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false,
    uniforms: { a: { value: lin(su.atas) }, b: { value: lin(su.bawah) } },
    vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: 'uniform vec3 a, b; varying vec3 p; void main(){ float y = clamp(normalize(p).y*1.6+0.05, 0.0, 1.0); gl_FragColor = vec4(mix(b, a, pow(y, 0.7)), 1.0); }' }));
  sc.add(sky); sc.fog = new THREE.Fog(lin(su.kabut), 80, 420);
  const tanah = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), new THREE.MeshStandardMaterial({ map: teksTanah(), roughness: 0.95 }));
  tanah.rotation.x = -Math.PI / 2; tanah.receiveShadow = true; sc.add(tanah);
  const luar = new THREE.Mesh(new THREE.PlaneGeometry(2000, 2000), new THREE.MeshStandardMaterial({ color: '#3f5a33', roughness: 1 }));
  luar.rotation.x = -Math.PI / 2; luar.position.y = -0.02; sc.add(luar);
  sc.add(new THREE.HemisphereLight(lin(su.atas).lerp(new THREE.Color('#ffffff'), 0.5), lin('#4a4030'), su.langit));
  const sun = new THREE.DirectionalLight(lin(su.warna || '#fff6e8'), su.cahaya); sun.position.set(...su.matahari); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -40, right: 40, top: 40, bottom: -40, near: 1, far: 200 }); sun.shadow.bias = -0.0005;
  sc.add(sun);
  const objs = [];
  for (const o of S.objek || []) {
    const m = (MODEL[o.jenis] || (() => new THREE.Group()))(); m.position.set(...(o.pos || [0, 0, 0])); m.rotation.y = (o.putar || 0) * Math.PI / 180;
    m.scale.setScalar(o.skala || 1); sc.add(m); objs.push(m);
    if (o.lampu) { const l = new THREE.PointLight(lin(o.lampu), 60, 30); l.position.set(m.position.x, (m.userData.tinggi || 10) * 0.5, m.position.z + 4); sc.add(l); }
  }
  const cam = new THREE.PerspectiveCamera(S.kamera?.fov || 35, w / h, 0.5, 2000);
  cam.position.set(...(S.kamera?.pos || [20, 8, 30])); cam.lookAt(new THREE.Vector3(...(S.kamera?.lihat || [0, 8, 0])));
  R.render(sc, cam);
  // komposisi 2D: gambar 3D + label + penggaris + lencana
  const out = document.createElement('canvas'); out.width = w; out.height = h; const g = out.getContext('2d');
  g.drawImage(R.domElement, 0, 0);
  const vg = g.createRadialGradient(w / 2, h / 2, h * 0.35, w / 2, h / 2, h * 0.85); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.35)'); g.fillStyle = vg; g.fillRect(0, 0, w, h);
  const P = v => { const q = new THREE.Vector3(...v).project(cam); return [(q.x + 1) / 2 * w, (1 - q.y) / 2 * h]; };
  const GAYA = { cyan: ['rgba(4,30,40,0.82)', '#7ff6ff', '#38e8ff'], putih: ['rgba(255,255,255,0.94)', '#1b2230', '#ffffff'], emas: ['rgba(30,20,4,0.85)', '#ffd76a', '#ffc83d'], merah: ['rgba(60,6,10,0.85)', '#ffd0d0', '#ff4d5e'] };
  for (const r of S.penggaris || []) {
    const [x0, y0] = P(r.dari), [x1, y1] = P(r.ke), col = GAYA[r.gaya || 'cyan'][2];
    g.save(); g.strokeStyle = col; g.lineWidth = 4; g.shadowColor = col; g.shadowBlur = 12; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();
    for (const [x, y] of [[x0, y0], [x1, y1]]) { g.beginPath(); g.moveTo(x - 22, y); g.lineTo(x + 22, y); g.stroke(); }
    g.restore();
  }
  for (const l of S.label || []) {
    let [x, y] = l.pos ? P(l.pos) : l.layar; x += l.dx || 0; y += l.dy || 0;
    const [bg, fg, garis] = GAYA[l.gaya || 'putih'], fs = l.ukuran || 46;
    g.save(); g.font = `${fs}px "TG Tebal"`; g.letterSpacing = '2px'; const tw = g.measureText(l.teks).width;
    const bw = tw + fs * 1.1, bh = fs * 1.55; g.translate(x, y); g.rotate((l.miring || 0) * Math.PI / 180);
    g.shadowColor = 'rgba(0,0,0,0.45)'; g.shadowBlur = 18; g.shadowOffsetY = 6;
    g.beginPath(); g.roundRect(-bw / 2, -bh / 2, bw, bh, bh / 2); g.fillStyle = bg; g.fill(); g.shadowColor = 'transparent';
    g.lineWidth = 3; g.strokeStyle = garis; g.stroke();
    g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(l.teks, 0, fs * 0.04);
    if (l.sub) { g.font = `${fs * 0.5}px "TG Semi"`; g.fillStyle = garis; g.fillText(l.sub, 0, bh / 2 + fs * 0.5); }
    g.restore();
  }
  if (S.vs) {   // lencana VS di tengah
    const [x, y] = S.vs; g.save(); g.translate(x, y); g.rotate(-0.12);
    g.shadowColor = 'rgba(0,0,0,0.5)'; g.shadowBlur = 24; g.beginPath();
    for (let i = 0; i < 24; i++) { const a = i / 24 * Math.PI * 2, rr = i % 2 ? 96 : 120; g.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
    g.closePath(); g.fillStyle = '#ffd23f'; g.fill(); g.shadowColor = 'transparent'; g.lineWidth = 6; g.strokeStyle = '#1b1204'; g.stroke();
    g.font = '96px "TG Tebal"'; g.fillStyle = '#e11d48'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 10; g.strokeStyle = '#1b1204';
    g.strokeText('VS', 0, 6); g.fillText('VS', 0, 6); g.restore();
  }
  sc.traverse(o => { if (o.geometry) o.geometry.dispose(); });
  return out.toDataURL('image/png');
};

siapkan().catch(e => { console.log('[ilustrasi] GAGAL ' + e.stack); window.GAGAL = String(e); });
