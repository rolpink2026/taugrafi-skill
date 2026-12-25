#!/usr/bin/env python3
"""Buat taugrafi-skill.skill: SATU berkas yang tinggal diklik "simpan" di aplikasi Claude. Dipakai kalau user minta "skill yang tinggal klik".
  python3 kemas_skill.py <folder_keluaran>
Isinya hanya taugrafi-skill. Bagian videonya diambil dan diperbarui dari GitHub oleh taugrafi-skill/alat/perbarui.py, jadi push dulu sebelum mengirim."""
import os, re, sys, zipfile
if len(sys.argv) != 2: sys.exit(__doc__)
s = 'taugrafi-skill'; A = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', s)); K = sys.argv[1]; os.makedirs(K, exist_ok=True); F = []
for r, d, f in os.walk(A): d[:] = sorted(x for x in d if x != '__pycache__'); F += [os.path.relpath(os.path.join(r, n), A).replace(os.sep, '/') for n in sorted(f) if not n.endswith('.pyc')]
m = re.match(r'---\n(.*?)\n---', open(os.path.join(A, 'SKILL.md'), encoding='utf-8').read(), re.S)[1]; n = len(re.search(r'^description: *(.+)$', m, re.M)[1]); mb = sum(os.path.getsize(os.path.join(A, x)) for x in F) / 1e6
if n > 1024 or mb > 28 or len(F) > 187 or 'alat/perbarui.py' not in F: sys.exit(f'tidak memenuhi syarat akun Claude: deskripsi {n} huruf, {mb:.1f} MB, {len(F)} berkas')
o = os.path.join(K, s + '.skill')
with zipfile.ZipFile(o, 'w', zipfile.ZIP_DEFLATED) as z: [z.write(os.path.join(A, x), f'{s}/{x}') for x in F]
print(f'{o}: {len(F)} berkas, {mb:.1f} MB, deskripsi {n} huruf')
