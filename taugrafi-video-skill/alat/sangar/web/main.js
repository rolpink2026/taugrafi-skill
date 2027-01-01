// Mesin video 3D "sangar": peta relief + neon OSM, kamera drone, kartu 3D, pasca-proses, hamparan 2D.
// Halaman ini dibuka oleh render3d.mjs (Chromium headless). window.renderAt(t) -> JPEG dataURL frame t (deterministik).
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Peta } from './peta.js';
import { Bumi } from './bumi.js';
import { DurianRaksasa } from './durian3d.js';
import { Kendaraan } from './kendaraan3d.js';
import { Lapisan } from './lapisan.js';
import { Kartu } from './kartu.js';
import { Kamera } from './kamera.js';
import { Hamparan } from './hamparan.js';
import { Bangunan } from './bangunan.js';
import { KotaDekat } from './kotadekat.js';
import { Pohon } from './pohon.js';
import { motionBlurPass, tiltShiftPass, gradePass } from './efek.js';
import { sinarPass } from './nyata.js';
import { E, clamp, lerp, smooth } from './util.js';

const W = 1080, H = 1920;
const BASE = new URLSearchParams(location.search).get('proj') || '/proj/';
const log = (...a) => console.log('[sangar] ' + a.join(' '));

async function mulai() {
  const t0 = performance.now();
  const D = await (await fetch(BASE + 'proyek3d.json')).json();
  const PRESET_CAHAYA = {
    meriah: { bloom_siang: 0.8, bloom_malam: 1.05, bloom_radius: 0.55, bloom_ambang: 1.0, neon_terang: 1.0, arus_terang: 1.0, tilt_shift: 3.2, debu: 1.0, ca: 1.0, hitam: 0, awan_tebal: 1.0 },
    sedang: { bloom_siang: 0.35, bloom_malam: 0.5, bloom_radius: 0.28, bloom_ambang: 1.15, neon_terang: 0.75, arus_terang: 0.6, tilt_shift: 1.6, debu: 0.4 },
    bersih: {},
  };
  if (D.gaya && D.gaya.cahaya) D.gaya = { ...(PRESET_CAHAYA[D.gaya.cahaya] || {}), ...D.gaya, ...(PRESET_CAHAYA[D.gaya.cahaya] || {}), ...(D.gaya.cahaya_timpa || {}) };
  const G = D.gaya || {}, A = D.adegan, FPS = D.FPS || 30;
  for (const a of A) a.pils = !a.pil ? [] : (Array.isArray(a.pil) ? a.pil : [a.pil]).filter(p => p && p.t != null).sort((p, q) => p.t - q.t);
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.toneMapping = THREE.NoToneMapping;
  const gl = renderer.getContext();
  log('GL', gl.getParameter(gl.VERSION), 'MAX_TEXTURE_SIZE', gl.getParameter(gl.MAX_TEXTURE_SIZE));

  // kartu adegan pembuka masuk sesudah batas wilayah tergambar
  const wt = A[0].wilayah_t ?? 2.3;
  if (A[0].kartu && A[0].kartu_t == null) A[0].kartu_t = Math.min(A[0].t1 - 1, (A[0].wilayah_t != null ? wt + 1.1 : A[0].t0 + 0.05));

  const scene = new THREE.Scene();
  const peta = D.peta.bumi ? new Bumi(D, BASE) : new Peta(D, BASE); peta.renderer = renderer; await peta.load(); peta.build(scene);
  scene.add(new THREE.HemisphereLight(0xdfeaff, 0x40402c, 1.3));
  const sun = new THREE.DirectionalLight(0xffffff, 2.4); sun.position.set(30, 60, 20); scene.add(sun);
  const bangunan = new Bangunan(D, BASE, peta); await bangunan.load(scene);
  const kotaD = D.peta.kota && !D.peta.bumi ? new KotaDekat(D, BASE, peta, scene) : null; if (kotaD) peta.siap = cam => kotaD.siap(cam);      // kota 3D di dekat titik (opsional)
  const pohon = new Pohon(D, peta); pohon.build(scene);
  const lap = new Lapisan(D, peta, scene), raksasa = D.peta.bumi ? new DurianRaksasa(D, peta, scene) : null;
  const kend = (D.peta.kendaraan || []).length ? new Kendaraan(D, peta, scene) : null;      // kendaraan 3D di ujung rute (opsional)
  const kam = new Kamera(D, peta, lap);
  const kartu = new Kartu(D, BASE); await kartu.load();
  const ham = new Hamparan(D, BASE, peta); await ham.load();

  // ---------------------------------------------------------------- pasca-proses
  const composer = new EffectComposer(renderer, (D.peta.bumi || kotaD) && (G.halus_tepi ?? 4) ? new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: G.halus_tepi ?? 4 }) : undefined); composer.setPixelRatio(1); composer.setSize(W, H);
  composer.addPass(new RenderPass(scene, kam.cam));
  const mb = motionBlurPass(); composer.addPass(mb); mb.uniforms.uK.value *= G.blur_gerak ?? 1;   // 0 = tanpa blur gerak
  const tsH = tiltShiftPass([1, 0]), tsV = tiltShiftPass([0, 1]); composer.addPass(tsH); composer.addPass(tsV);
  const sinar = peta.nyata?.o.sinar ? sinarPass() : null; if (sinar) composer.addPass(sinar); if (peta.nyata) peta.nyata.kam = kam;
  const kp = new RenderPass(kartu.scene, kartu.cam); kp.clear = false; composer.addPass(kp);
  // pendar (bloom): bawaan dibuat bersih — ambang tinggi + radius kecil supaya tidak berkabut. Bisa diatur di gaya.
  const BL = { siang: G.bloom_siang ?? 0.27, malam: G.bloom_malam ?? 0.4, radius: G.bloom_radius ?? 0.24, ambang: G.bloom_ambang ?? 1.18 };
  const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), BL.malam, BL.radius, BL.ambang); composer.addPass(bloom);
  composer.addPass(new OutputPass());
  const grade = gradePass(); composer.addPass(grade);

  // ---------------------------------------------------------------- jadwal & suasana
  const C = kam.C, R = kam.R, mode = G.mode || 'campur';
  const iPeta = A.map(a => !a.kartu);
  const hentak = [], guncang = [], SFX = [];
  const gempa = A.filter(a => a.gempa_t != null).map(a => ({ t: a.gempa_t, d: a.gempa_durasi || 1.8, kuat: a.gempa_kuat || 1 }));
  const superhero = (G.pembuka ?? 'superhero') === 'superhero', tMendarat = G.mendarat_t ?? 1.85;
  if (superhero) gempa.push({ t: tMendarat, d: 0.9, kuat: 0.55 });   // hentakan mendarat
  const sungaiT = A.find(a => a.sungai_t != null)?.sungai_t ?? null;
  const sungaiA = sungaiT != null ? A.find(a => a.sungai_t != null) : null;
  for (const a of A) {
    if (G.hentak_pil) for (const p of a.pils) hentak.push(p.t);
    if (a.judul && a.judul_t != null && G.guncang_judul) { hentak.push(a.judul_t + 0.1); guncang.push(a.judul_t + 0.12); }
    for (const g of a.gumpalan || []) if (g.t > a.t0 + 0.2) { hentak.push(g.t); guncang.push(g.t); }
    for (const p of a.popup || []) if (p.masuk === 'jleb') { const h = p.t + (p.jatuh ?? 0.22); hentak.push(h); guncang.push(h, h); }      // teks menghantam: kamera ikut terhentak
  }
  // efek suara (dibaca audio3d.py)
  const sfx = (t, j, v = 1) => { if (t >= 0 && t < D.T) SFX.push({ t: +t.toFixed(3), j, v }); };
  sfx(0.0, 'menukik'); for (const w of kam.slowmo || []) sfx(w.t - 0.05, 'lambat', 0.9); sfx(superhero ? tMendarat - 0.05 : 1.55, 'dentum', superhero ? 1 : 0.7); sfx(wt, 'kilau'); sfx(wt + 0.6, 'radar', 0.8);
  A.forEach((a, i) => {
    if (i > 0) sfx(a.t0 - 0.12, 'whoosh');
    if (a.kartu) sfx((a.kartu_t ?? a.t0 + 0.05) + 0.02, 'kibas', 0.8);
    if (!a.kartu && a.radar !== false) sfx(a.t0 + 0.25, 'radar');
    if (a.judul && a.judul_t != null) { sfx(a.judul_t + 0.08, 'hantam'); sfx(a.judul_t + 0.5, 'kilau', 0.7); }
    for (const p of a.pils) { sfx(p.t, 'pop'); sfx(p.t + 0.06, 'ding', 0.6); }
    if (a.gempa_t != null) sfx(a.gempa_t - 0.05, 'gempa');
    for (const f of a.foto || []) sfx(f.t, 'kibas', 0.9), sfx(f.t + 0.35, 'jepret', 0.8);
    for (const f of a.info || []) {      // kartu info: kibas masuk, tiap bintang menancap (dug), ding, chip pop, cap hantam
      sfx(f.t, 'kibas', 0.8);
      if (f.rating != null) { for (let b = 0; b < Math.ceil(Math.min(5, f.rating)); b++) sfx(f.t + (0.55 + b * 0.17 + 0.2) / (f.cepat || 1), 'dug', 0.45); sfx(f.t + 1.45 / (f.cepat || 1), 'ding', 0.7); }
      (f.baris || []).forEach((_, j) => sfx(f.t + (1.45 + j * 0.2) / (f.cepat || 1), 'pop', 0.45));
      if (f.cap) sfx(f.t + 2.5 / (f.cepat || 1), 'hantam', 0.9);
    }
    if (a.kembang_api_t != null) for (let b = 0; b < 7; b++) { sfx(a.kembang_api_t + b * 0.5, 'roket', 0.6); sfx(a.kembang_api_t + b * 0.5 + 0.35, 'ledak', 0.8); }
    for (const g of a.gumpalan || []) if (g.t > a.t0 + 0.2) { sfx(g.t - 0.45, 'jatuh', 0.7); sfx(g.t, 'dug'); if (g.label !== false) sfx(g.t + 0.42, 'pop', 0.7); }
    if (a.sungai_t != null) sfx(a.sungai_t, 'air', 0.8);
  });
  if (raksasa) for (const q of raksasa.L) { const t0 = q.o.t ?? lap.pins[q.nama]?.t; if (t0 == null) continue; sfx(t0 - 0.02, 'dentum', 0.9); sfx(t0, 'hantam', 0.6); if (q.o.belah !== false) { sfx(t0 + (q.o.belah ?? 0.75), 'krek', 1); sfx(t0 + (q.o.belah ?? 0.75), 'sabet', 0.6); } }   // durian raksasa mendarat lalu terbelah
  for (const k of D.peta.kendaraan || []) { const m = k.muncul ?? k.t0 - 0.3; sfx(m, 'pop', 0.8); if (k.bunyi) sfx(k.bunyi_t ?? k.t0, k.bunyi, 1); if ((k.jenis || 'kereta') === 'kereta') for (let q = k.t0 + 0.2; q < k.t1 - 0.5; q += 1.28) sfx(q, 'rel', 0.9); }      // klakson dan bunyi rel
  for (const r of D.peta.rute || []) if (r.t != null && r.bunyi !== false) sfx(r.t, r.putus ? 'kibas' : 'garis', r.putus ? 0.6 : 0.8);
  const ctaD = G.cta_durasi || 3.0;
  sfx(D.T - ctaD, 'whoosh'); sfx(D.T - ctaD + 1.35, 'klik'); sfx(D.T - ctaD + 1.4, 'ding'); sfx(D.T - ctaD + 1.42, 'kilau', 0.8);
  for (const [pt, pj, pv] of ham.popup.suara()) sfx(pt, pj, pv);   // suara popup & efek foto
  SFX.sort((p, q) => p.t - q.t);

  // tingkat suasana per adegan: [malam luar, malam dalam, neon dalam, neon luar]; bisa ditimpa per adegan (a.suasana)
  const PRESET = { siang: [0, 0, 0, 0], senja: [0.28, 0.40, 0.46, 0.10], petang: [0.55, 0.55, 0.8, 0.3], malam: [0.86, 0.80, 1.0, 0.42] };
  const LV = A.map((a, i) => {
    if (a.suasana) return typeof a.suasana === 'string' ? PRESET[a.suasana] || PRESET.senja
      : [a.suasana.malam ?? 0.5, a.suasana.malam_dalam ?? a.suasana.malam ?? 0.5, a.suasana.neon ?? 0.8, a.suasana.neon_luar ?? 0.3];
    if (mode === 'siang') return [0, 0, 0, 0];
    if (mode === 'neon' || iPeta[i]) return [0.86, 0.80, 1.0, 0.42];
    return i === 0 ? [0.22, 0.34, 0.40, 0.08] : [0.28, 0.40, 0.46, 0.10];
  });
  const sapuan = [{ t: wt + 0.6, c: C, d: 2.4, base: 0 }];
  A.forEach((a, i) => { if (iPeta[i] && i > 0 && a.radar !== false) sapuan.push({ t: a.t0 + 0.25, c: a.fokus ? peta.xz(a.fokus.lon, a.fokus.lat) : C, d: 2.6, base: 0.3 }); });
  const transisi = (t, f) => { let v = f(0); for (let i = 1; i < A.length; i++) v = lerp(v, f(i), smooth(A[i].t0 - 0.2, A[i].t0 + 0.7, t)); return v; };

  function suasana(t) {
    const r0 = mode === 'neon' ? smooth(0, 1.5, t) : smooth(wt + 0.5, wt + 2.2, t);
    const lv = [0, 1, 2, 3].map(j => transisi(t, i => LV[i][j]) * r0);
    let sw = null; for (const s of sapuan) if (t >= s.t) sw = s;
    let radar = [C[0], C[1], 0, 0];
    if (sw) { const k = (t - sw.t) / sw.d; radar = [sw.c[0], sw.c[1], k < 1 ? 0.3 + E.inOutSine(k) * 2.4 * R : 1e5, sw.base]; }
    const peta01 = transisi(t, i => iPeta[i] ? 1 : 0);
    return {
      malam: lv[0], malamDalam: lv[1], neonDalam: lv[2], neonLuar: lv[3], radar, peta01,
      awan: (G.awan3d ?? true) ? 1 : 0, debu: transisi(t, i => iPeta[i] ? 0.25 : 0.6) * (G.debu ?? 0.18), redup: G.redup ?? 1, tiraiK: (G.tirai ?? 1) * (G.tirai_jauh ? smooth(3, 13, kam.cam.position.y - peta.h(kam.cam.position.x, kam.cam.position.z)) : 1), sungaiA: 1, sorot: 1,
      wilayahT: wt, sungaiT: sungaiT ?? 1e9,
    };
  }
  const radarLewat = (S, xz) => { const r = S.radar; if (r[2] >= 1e4) return 1; return Math.max(r[3], clamp((r[2] - Math.hypot(xz[0] - r[0], xz[1] - r[1])) / (0.08 * R))); };
  // label sungai: titik di sekitar label_di
  const sungaiLab = lap.sungai.map(s => {
    const at = s.s.label_di ? peta.xz(...s.s.label_di) : [s.p3[0][0], s.p3[0][2]];
    let bi = 0, bd = 1e9; s.p3.forEach((p, i) => { const d = Math.hypot(p[0] - at[0], p[2] - at[1]); if (d < bd) { bd = d; bi = i; } });
    const P = i => { const p = s.p3[clamp(i, 0, s.p3.length - 1)]; return new THREE.Vector3(p[0], p[1], p[2]); };
    return { nama: s.s.nama || '', p0: P(bi - 6), p1: P(bi + 6) };
  });
  for (const a of D.adegan) for (const p of a.popup || []) if (p.jenis === 'papan') for (const q of p.isi || []) { const [x, z] = peta.xz(q.lon, q.lat); q.p3 = new THREE.Vector3(x, peta.h(x, z) + 0.004, z); }      // papan nama jalan (opsional)
  const pusatWilayah = new THREE.Vector3(C[0], peta.h(C[0], C[1]) + 0.3, C[1]);
  const v = new THREE.Vector3();
  const proj = p => { v.copy(p).project(kam.cam); return { x: (v.x + 1) / 2 * W, y: (1 - v.y) / 2 * H, on: v.z < 1 && Math.abs(v.x) < 1.4 && Math.abs(v.y) < 1.4 }; };
  const VP = new THREE.Matrix4(), VP0 = new THREE.Matrix4();

  // ---------------------------------------------------------------- satu frame
  function render(t) {
    const dt = 1 / FPS, S = suasana(t);
    kam.pose(t - dt, hentak, guncang, gempa); VP0.multiplyMatrices(kam.cam.projectionMatrix, kam.cam.matrixWorldInverse);
    const bPrev = kam.param(t - 0.12).bear;
    const ps = kam.pose(t, hentak, guncang, gempa); VP.multiplyMatrices(kam.cam.projectionMatrix, kam.cam.matrixWorldInverse);
    mb.uniforms.uInvVP.value.copy(VP).invert(); mb.uniforms.uPrevVP.value.copy(VP0);
    mb.uniforms.uPlaneY.value = peta.h(ps.p.x, ps.p.z);
    const ts = clamp((ps.tilt - 25) / 35) * (G.tilt_shift ?? 1.2);
    tsH.uniforms.uAmt.value = ts; tsV.uniforms.uAmt.value = ts;
    peta.tick(t, kam.cam, S); lap.tick(t, kam.cam, S); raksasa?.tick(t, kam.cam, lap.pins); kend?.tick(t, kam.cam); pohon.tick(S);
    if (kotaD) kotaD.tick(t, ps, kam.cam);
    if (peta.nyata) { peta.nyata.tick(t, ps, kam.cam, lap); if (sinar) { sinar.uniforms.uT.value = t; sinar.uniforms.uK.value = peta.nyata.o.sinar; sinar.uniforms.uTembus.value = 0.45 * peta.nyata.tembus; } }
    const yaw = clamp((ps.p.bear - bPrev) * Math.PI / 180 * 0.6, -0.3, 0.3);
    const kinfo = kartu.tick(t, yaw);
    bloom.strength = lerp(BL.siang, BL.malam, S.malam); bloom.radius = BL.radius; bloom.threshold = BL.ambang;
    grade.uniforms.uT.value = t; grade.uniforms.uBlack.value = (G.hitam ?? 0.035) * S.malam; grade.uniforms.uCA.value = G.ca ?? 0.35; grade.uniforms.uWarm.value = lerp(G.hangat ?? 0.3, -0.2, S.malam); if (G.vinyet != null) grade.uniforms.uVig.value = G.vinyet;
    grade.uniforms.uFade.value = 1; grade.uniforms.uFlash.value = 0;
    composer.render();
    const aPeta = transisi(t, i => iPeta[i] ? 1 : 0), cta = smooth(D.T - ctaD - 0.2, D.T - ctaD + 0.2, t);
    const hudA = Math.max(1 - smooth(2.4, 3.0, t), aPeta) * (1 - cta) * (G.hud === false ? 0 : 1);
    const chipA = (t < (A[0].kartu_t ?? 0) + 0.5 ? 1 : 1 - aPeta) * (1 - cta);
    const sa = sungaiA ? clamp((t - sungaiT - 1.0) / 0.4) * (1 - smooth(sungaiA.t1 - 0.4, sungaiA.t1 - 0.1, t)) : 0;
    const F = {
      t, adegan: A.find(a => t < a.t1) || A[A.length - 1], proj, kartu: kinfo, kartuMasuk0: A[0].kartu_t,
      cam: { target: ps.target, alt: kam.cam.position.y / peta.EX, bear: ps.p.bear }, hudA, chipA, petaA: 1 - cta,
      pins: Object.values(lap.pins), sungai: sungaiLab.map(s => ({ ...s, a: sa })), pusatWilayah,
      neonA: S.neonDalam * aPeta, radarLewat: xz => radarLewat(S, xz),
      kreditA: Math.max(1 - smooth(6, 6.6, t), aPeta * (1 - cta)),
      superhero: superhero ? tMendarat : null,
      guncang: gempa.reduce((m, g) => { const lt = t - g.t; return lt > 0 && lt < g.d ? Math.max(m, g.kuat * Math.exp(-lt * 1.9) * clamp(lt / 0.05)) : m; }, 0),
    };
    return ham.draw(t, renderer.domElement, F);
  }

  window.posisiPin = (nama, t) => { render(t); const p = Object.values(lap.pins).find(x => x.nama === nama); return p && p.head ? proj(p.head) : null; };   // titik pin di layar (transisi intro)
  window.renderAt = async (t, q = 0.92) => { await ham.popup.siapVideo(t); if (peta.siap) { kam.pose(t, hentak, guncang, gempa); await peta.siap(kam.cam); } return render(t).toDataURL('image/jpeg', q); };
  window.renderPolos = async (t, q = 0.96) => { if (peta.siap) { kam.pose(t, hentak, guncang, gempa); await peta.siap(kam.cam); } render(t); return renderer.domElement.toDataURL('image/jpeg', q); };   // gambar 3D saja tanpa teks & panel (sampul)
  window.ubinPerlu = (T) => { const S = new Set(); for (const t of T) { kam.pose(t, hentak, guncang, gempa); for (const k of peta.perlu(kam.cam)) S.add(k); } return [...S]; };   // rencana unduh ubin (gaya Bumi 3D)
  // potret 3D (untuk polaroid): {t, penanda|lon/lat, jarak_km, miring, arah, fov} -> JPEG tanpa teks
  window.renderPotret = async (P) => {
    const simpan = kam.keys, tm = kam.tmap; const pn = P.penanda && D.peta.penanda[P.penanda];
    const [x, z] = pn ? peta.xz(...pn.lonlat) : peta.xz(P.lon, P.lat);
    kam.keys = [{ t: 0, x, z, d: P.jarak_km, tilt: P.miring, bear: P.arah, fov: P.fov || 38, off: 0, ease: 'lin' }]; kam.tmap = null;
    const S = suasana(P.t); if (P.siang) Object.assign(S, { malam: 0, malamDalam: 0, neonDalam: 0, neonLuar: 0, radar: [0, 0, 1e5, 1] });
    kam.pose(P.t, [], [], []); peta.tick(P.t, kam.cam, S); lap.tick(P.t, kam.cam, S); pohon.tick(S);
    for (const Q of Object.values(lap.pins)) Q.grp.visible = Q.dot.visible = Q.glow.visible = Q.beam.visible = false;   // potret tanpa pin
    for (const b of peta.uni.uBlob.value) b.w = 0; for (const r of peta.uni.uRing.value) r.w = 0;
    for (const M of lap.model || []) { M.g.visible = true; M.g.scale.setScalar(M.k); }                                  // landmark selalu tampil
    if (lap.batas) { lap.batas.visible = lap.batasHalo.visible = lap.batasArus.visible = lap.tirai.visible = !P.siang; }
    mb.uniforms.uInvVP.value.copy(VP.multiplyMatrices(kam.cam.projectionMatrix, kam.cam.matrixWorldInverse)).invert(); mb.uniforms.uPrevVP.value.copy(VP);
    tsH.uniforms.uAmt.value = 0; tsV.uniforms.uAmt.value = 0; kartu.tick(-10, 0);
    composer.render(); kam.keys = simpan; kam.tmap = tm;
    if (lap.batas) lap.batas.visible = lap.batasHalo.visible = lap.batasArus.visible = lap.tirai.visible = true;
    return renderer.domElement.toDataURL('image/jpeg', 0.93);
  };
  window.INFO = { T: D.T, FPS, N: Math.round(D.T * FPS), muat_ms: Math.round(performance.now() - t0), kunci: kam.keys.length };
  window.SFX = SFX;
  log('siap dalam', window.INFO.muat_ms, 'ms');
  window.SIAP = true;
}

mulai().catch(e => { console.log('[sangar] GAGAL ' + (e && e.stack || e)); window.GAGAL = String(e && e.stack || e); });
