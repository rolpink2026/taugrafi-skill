// Kameramen drone: kunci otomatis dari storyboard (menukik, orbit pelan, kibas cepat antar adegan, terbang ke tiap pin,
// naik menjauh di akhir) + getaran halus + hentakan zoom di kata penting. Bisa ditimpa per adegan dengan `kamera3d`.
import * as THREE from 'three';
import { E, clamp, lerp, fbm1, pulse, deg } from './util.js';

export class Kamera {
  constructor(D, peta, lap) {
    this.D = D; this.peta = peta; this.lap = lap;
    this.C = peta.C; this.R = peta.R; this.keys = this.auto();
    // kamera_mdpl: tinggi dasar kamera dikunci per kunci (mdpl) lalu diinterpolasi halus, tidak mengikuti naik-turun tanah di bawahnya
    if ((D.gaya || {}).kamera_mdpl) for (const k of this.keys) k.hy = peta.h(k.x, k.z);
    // slow-motion: [{t, durasi, laju}] -> kamera melambat (laju 0,25 = 4x lebih lambat) lalu mengejar di detik berikutnya
    const G = D.gaya || {}, sm = [...(G.slowmo || [])];
    if ((G.pembuka ?? 'superhero') === 'superhero' && G.slowmo_mendarat !== false) sm.push({ t: (G.mendarat_t ?? 1.85) - 0.2, durasi: 0.9, laju: 0.28 });
    for (const a of D.adegan) for (const g of a.gumpalan || []) if (G.slowmo_pin && g.t > a.t0 + 0.2) sm.push({ t: g.t - 0.1, durasi: 0.5, laju: 0.4 });
    const dt = 1 / 240, N = Math.ceil((D.T + 2) / dt) + 1, tab = new Float32Array(N);
    const v = t => { let s = 1; for (const w of sm) { const u = (t - w.t) / w.durasi, kej = (t - w.t - w.durasi) / (w.durasi * 1.4);
      if (u >= 0 && u <= 1) s -= (1 - w.laju) * Math.sin(Math.PI * u);                                   // melambat
      if (kej >= 0 && kej <= 1) s += (1 - w.laju) * Math.sin(Math.PI * kej) / 1.4; } return s; };          // mengejar (luas sama)
    for (let i = 1; i < N; i++) tab[i] = tab[i - 1] + v(i * dt) * dt;
    this.slowmo = sm; this.tmap = t => { const f = clamp(t, 0, (N - 1) * dt) / dt, i = Math.floor(f); return i >= N - 1 ? tab[N - 1] + (t - (N - 1) * dt) : tab[i] + (tab[i + 1] - tab[i]) * (f - i); };
    this.cam = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.3, 5000);
  }
  at(lon, lat) { return this.peta.xz(lon, lat); }
  auto() {
    const D = this.D, R = this.R, C = this.C, K = [], A = D.adegan, T = D.T;
    const pinXZ = n => { const p = D.peta.penanda[n]; return p ? this.at(...p.lonlat) : C; };
    const push = (t, o) => K.push({ t, x: C[0], z: C[1], d: 3 * R, tilt: 50, bear: 0, fov: 40, off: 0.1, ease: 'inOutSine', ...o });
    const fok = a => a.fokus ? this.at(a.fokus.lon, a.fokus.lat) : C;
    // pola sudut pandang per adegan (variasi: orbit, miring rendah, dari samping)
    const POLA = [{ tilt: 60, d: 2.3, db: 105 }, { tilt: 68, d: 1.35, db: 140 }, { tilt: 55, d: 2.5, db: -125 }, { tilt: 50, d: 2.6, db: 95 }, { tilt: 63, d: 1.8, db: 120 }];
    let bear = -14, pi = 0;
    A.forEach((a, i) => {
      const card = !!a.kartu, off = card ? 0.1 : 0.0, tw = Math.min(0.5, (a.t1 - a.t0) * 0.2);
      if (a.kamera3d) {      // ditimpa manual dari storyboard: target lon/lat atau nama penanda; jarak ×R (≤10) / km (>10) / jarak_km
        for (const k of a.kamera3d) {
          const pn = k.penanda && D.peta.penanda[k.penanda];
          const [x, z] = pn ? this.at(...pn.lonlat) : k.lon !== undefined ? this.at(k.lon, k.lat) : fok(a);
          let d = k.jarak_km ?? (k.jarak || 3) * (k.jarak > 10 ? 1 : R), mir = k.miring ?? 50;
          if (k.radius_km != null) { const h = k.tinggi_km ?? 1; d = Math.hypot(k.radius_km, h); mir = Math.atan2(k.radius_km, h) * 180 / Math.PI; }   // orbit: radius putar + ketinggian tetap
          push(k.t, { x: x + (k.geser_x || 0), z: z + (k.geser_z || 0), d, tilt: mir, bear: k.arah ?? bear, fov: k.fov || 40, off: k.off ?? off, ease: k.ease || 'inOutCubic' });
        }
        bear = K[K.length - 1].bear; return;
      }
      const [fx, fz] = fok(a);
      if (i === 0 && (D.gaya?.pembuka ?? 'superhero') === 'superhero') {   // terjun superhero: makin cepat, tembus awan, rem dekat, lalu naik
        const wt = a.wilayah_t ?? (a.t0 + 2.3), tl = D.gaya?.mendarat_t ?? 1.85;
        const sp = D.gaya?.spiral ?? 220, jauh = D.gaya?.pembuka_jauh ?? 1;   // pembuka_jauh: pengali jarak sesudah mendarat (wilayah luas: 0,3)   // derajat putaran selama terjun
        push(0, { x: fx, z: fz, d: (D.gaya?.terjun_dari ?? 7) * R, tilt: 38, bear: -sp, fov: 58, off: 0 });
        push(tl - 0.3, { x: fx, z: fz, d: 0.42 * R, tilt: 52, bear: -18, fov: 66, off: 0, ease: 'inCubic' });
        push(tl, { x: fx, z: fz, d: 0.26 * R, tilt: 54, bear: 0, fov: 40, off: 0, ease: 'outCubic' });
        push(Math.max(tl + 0.8, wt - 0.2), { x: fx, z: fz, d: 0.33 * R, tilt: 58, bear: 38, fov: 40, off: 0, ease: 'inOutSine' });
        push(Math.max(tl + 2.2, wt + 1.4), { x: fx, z: fz - 0.05 * R, d: 2.6 * R * jauh, tilt: 44, bear: 70, off, ease: 'inOutCubic' });
        push(a.t1 - 0.3, { x: fx, z: fz - 0.08 * R, d: 2.9 * R * jauh, tilt: 50, bear: 16, off, ease: 'inOutSine' });
        bear = 16; return;
      }
      if (i === 0) {   // menukik dari langit ke wilayah (gaya lama: pembuka "lama")
        push(0, { x: fx, z: fz, d: 14 * R, tilt: 0, bear: -38, fov: 42, off: 0 });
        push(1.75, { x: fx, z: fz, d: 5.0 * R, tilt: 20, bear: -16, off: 0.05, ease: 'outExpo' });
        push(a.t1 - 0.3, { x: fx, z: fz - 0.08 * R, d: 2.9 * R, tilt: 50, bear: 16, off, ease: 'inOutSine' });
        bear = 16; return;
      }
      const gs = (a.gumpalan || []).filter(g => g.t > a.t0 + 0.2).sort((p, q) => p.t - q.t);
      if (!card && gs.length) {   // adegan peta: ikhtisar lalu terbang ke tiap penanda
        push(a.t0 + tw, { x: fx, z: fz, d: 3.9 * R, tilt: 28, bear: bear + 14, off: 0, ease: 'inOutCubic' });
        let b = bear + 14;
        gs.forEach((g, k) => {
          const [px, pz] = pinXZ(g.penanda); b += 16;
          const tStart = Math.max(g.t - 0.35, K[K.length - 1].t + 0.05);
          const hold = tStart - K[K.length - 1].t, kk = k === 0 && hold > 1.2;   // tahan lama: dorong maju pelan + memutar
          push(tStart, { ...K[K.length - 1], t: tStart, ease: 'inOutSine', d: K[K.length - 1].d * (kk ? 0.8 : 0.97), bear: K[K.length - 1].bear + (kk ? 14 : 2), tilt: K[K.length - 1].tilt + (kk ? 9 : 0) });
          push(g.t + 0.45, { x: px, z: pz + 0.25 * R, d: 1.25 * R, tilt: 52, bear: b, off: 0, ease: 'inOutCubic' });
          const nx = gs[k + 1] ? gs[k + 1].t - 0.4 : Math.min(a.t1 - 1.8, g.t + 1.6);
          if (nx > g.t + 0.6) push(nx, { x: px, z: pz + 0.2 * R, d: 1.12 * R, tilt: 55, bear: b + 7, off: 0, ease: 'inOutSine' });
        });
        const ps = gs.map(g => pinXZ(g.penanda)), mx = ps.reduce((s, p) => s + p[0], 0) / ps.length, mz = ps.reduce((s, p) => s + p[1], 0) / ps.length;
        const tb = Math.max(K[K.length - 1].t + 0.6, a.t1 - 1.5);
        push(tb, { x: mx, z: mz + 0.2 * R, d: 2.6 * R, tilt: 40, bear: b + 10, off: 0, ease: 'inOutCubic' });
        push(a.t1 - 0.25, { x: mx, z: mz + 0.2 * R, d: 2.45 * R, tilt: 42, bear: b + 14, off: 0, ease: 'inOutSine' });
        bear = b + 14; return;
      }
      const P = POLA[pi++ % POLA.length]; bear += P.db;
      let tx = fx, tz = fz;
      const pins = Object.keys(D.peta.penanda || {}).filter(n => this.lap.pins[n] && this.lap.pins[n].t !== null && this.lap.pins[n].t < a.t0);
      if (pins.length && !a.fokus) { const ps = pins.map(pinXZ); tx = ps.reduce((s, p) => s + p[0], 0) / ps.length; tz = ps.reduce((s, p) => s + p[1], 0) / ps.length; }
      push(a.t0 + tw, { x: tx, z: tz, d: P.d * R, tilt: P.tilt, bear, off, ease: 'inOutCubic' });
      const last = i === A.length - 1;
      if (last) {          // penutup: orbit lalu naik menjauh (crane)
        push(T - 3.0, { x: tx, z: tz, d: P.d * R * 0.93, tilt: P.tilt + 3, bear: bear + 14, off, ease: 'inOutSine' });
        push(T, { x: tx, z: tz - 0.1 * R, d: 4.6 * R, tilt: 24, bear: bear + 40, off: 0, ease: 'inOutSine' });
      } else push(a.t1 - 0.3, { x: tx, z: tz, d: P.d * R * 0.9, tilt: P.tilt + 3, bear: bear + 22, off, ease: 'inOutSine' });
      bear += last ? 40 : 22;
    });
    return K.sort((p, q) => p.t - q.t);
  }
  param(t) {
    const K = this.keys; let i = 0;
    while (i < K.length - 1 && K[i + 1].t <= t) i++;
    if (i >= K.length - 1 || t <= K[0].t) { const k = t <= K[0].t ? K[0] : K[K.length - 1]; return { ...k }; }
    const a = K[i], b = K[i + 1], u = (E[b.ease] || E.inOutSine)(clamp((t - a.t) / Math.max(1e-3, b.t - a.t)));
    return { x: lerp(a.x, b.x, u), z: lerp(a.z, b.z, u), d: Math.exp(lerp(Math.log(a.d), Math.log(b.d), u)),
             tilt: lerp(a.tilt, b.tilt, u), bear: lerp(a.bear, b.bear, u), fov: lerp(a.fov, b.fov, u), off: lerp(a.off, b.off, u),
             hy: a.hy != null ? lerp(a.hy, b.hy, u) : undefined };
  }
  // pasang kamera pada waktu t; hentak = daftar waktu hentakan zoom
  pose(t, hentak = [], guncang = [], gempa = []) {
    const p = this.param(this.tmap ? this.tmap(t) : t), cam = this.cam, s = p.d / 40;
    const G = this.D.gaya || {}, kh = G.hentak ?? 0.4, kg = p.tilt > 68 ? 0 : (G.guncang ?? 0.5), kn = G.goyang ?? 0.5;   // bidikan rendah: pin disembunyikan -> tanpa guncang
    let fov = p.fov; for (const h of hentak) fov -= 3.2 * kh * pulse(t - h, 0.9);
    let jy = 0; for (const g of guncang) { const lt = t - g; if (lt > 0 && lt < 0.6) jy += kg * 0.012 * p.d * Math.exp(-lt * 9) * Math.sin(lt * 46); }
    let gx = 0, gz = 0, roll = 0;
    for (const g of gempa) {   // gempa: guncangan besar meluruh (x, z, y + putar)
      const lt = t - g.t; if (lt < 0 || lt > (g.d || 1.8)) continue;
      const a = (g.kuat || 1) * Math.exp(-lt * 1.9) * clamp(lt / 0.05);
      gx += 0.05 * p.d * a * fbm1(t * 21 + 1.3); gz += 0.05 * p.d * a * fbm1(t * 19 + 7.1);
      jy += 0.035 * p.d * a * fbm1(t * 27 + 3.7); roll += 0.045 * a * fbm1(t * 15 + 5.5);
    }
    const x = p.x + fbm1(t * 0.31) * 0.3 * s * kn + gx, z = p.z + fbm1(t * 0.27 + 5) * 0.3 * s * kn + gz;
    const tilt = deg(clamp(p.tilt + fbm1(t * 0.23 + 9) * 0.6 * kn, 0.01, 84)), bear = deg(p.bear + fbm1(t * 0.2 + 3) * 0.7 * kn);
    const ty = p.hy ?? this.peta.h(x, z);
    const f = new THREE.Vector3(Math.sin(tilt) * Math.sin(bear), -Math.cos(tilt), -Math.sin(tilt) * Math.cos(bear));
    const pos = new THREE.Vector3(x, ty, z).addScaledVector(f, -p.d); pos.y += jy;
    const g = this.peta.h(pos.x, pos.z) + Math.max(0.06, (this.D.gaya?.kamera_min ?? 0.05) * this.R); if (pos.y < g) pos.y = g;
    cam.position.copy(pos); cam.rotation.set(-(Math.PI / 2 - tilt), -bear, roll, 'YXZ');
    cam.near = clamp(p.d * 0.01, 0.008, 0.3); cam.far = Math.max(300, p.d * 60);
    cam.fov = fov; cam.setViewOffset(1080, 1920, 0, -p.off * 1920, 1080, 1920);
    cam.updateProjectionMatrix(); cam.updateMatrixWorld(true);
    return { p, bear: p.bear, target: [p.x, p.z], tilt: p.tilt };
  }
}
