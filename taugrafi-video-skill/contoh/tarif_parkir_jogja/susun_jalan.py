"""106 jalan -> garis di peta, dipotong di batas Kota Yogyakarta. Menulis data/jalan.json"""
import json, math
from daftar_jalan import K
from shapely.geometry import shape, LineString, mapping
from shapely.ops import unary_union, linemerge
kota = unary_union([shape(f['geometry']) for f in json.load(open('data/area.geojson'))['features'] if f['properties']['nama'] == 'Kota Yogyakarta']).buffer(.00025)
d = json.load(open('segmen.geojson')); N = {}
for f in d['features']:
    p = f['properties']; n = (p.get('names') or {}).get('primary')
    if n and p.get('class') not in ('footway', 'service', 'steps', 'cycleway', 'path', 'pedestrian') and f['geometry']['type'] == 'LineString': N.setdefault(n, []).append(shape(f['geometry']))
A = {'Pangeran Diponegoro': ['Diponegoro'], 'AM Sangaji': ['AM Sangaji', 'A.M. Sangaji', 'A. M. Sangaji', 'Am. Sangaji'], 'Jendral Sudirman': ['Jenderal Sudirman'], 'Asemgede': ['Asem Gede'], 'Dr. Sardjito': ['Profesor Dokter Sardjito'], 'Dr. Wahidin': ['Dokter Wahidin Sudiro Husodo', 'Dokter Wahidin'], 'Gejayan': ['Affandi'], 'C. Simanjuntak': ['Cornelis Simanjuntak', 'C. Simanjuntak'],
 'Cik Ditiro': ['Cik di Tiro'], 'FM Noto': ['Faridan Muridan Noto'], 'Ahmad Jazuli': ['Ahmad Jajuli'], 'KH Ahmad Dahlan': ['Kyai Haji Ahmad Dahlan'], 'RE Martadinata': ['R.E. Martadinata', 'Re. Martadinata'], 'Wakhid Hasyim': ['K. Haji Wakhid Hasyim'], 'Mayjend Sutoyo': ['Mayor Jenderal Sutoyo'], 'MT Haryono': ['M. T. Haryono'], 'HOS Cokroaminoto': ['Haji Oemar Said Cokroaminoto'],
 'Kapten Tendean': ['Kapten Pierre Tendean'], 'DI Panjaitan': ['Mayor Jenderal Donald Isaac Panjaitan'], 'Kemetiran': ['Kemetiran', 'Kemetiran Kidul', 'Kemetiran Lor'], 'Namburan': ['Namburan Kidul', 'Namburan Lor'], 'Gajahmada': ['Gajah Mada'], 'M. Suryotomo': ['Mayor Suryotomo'], 'Dr. Sutomo': ['Dokter Sutomo'], 'M. Supeno': ['Menteri Supeno'],
 'Brigjen Katamso': ['Brigadir Jenderal Katamso'], 'Kolonel Sugiyono': ['Kolonel Sugiono'], 'Tamansiswa': ['Taman Siswa'], 'I Dewa Nyoman Oka': ['Nyoman Oka', 'I Dewa Nyoman Oka'], 'Krasak': ['Krasak', 'Krasak Timur'], 'Amri Yahya': ['Profesor Dokter Ki Amri Yahya'], 'S. Parman': ['Letnan Jenderal Parman', 'Letnan Jenderal S. Parman'], 'Letjen Suprapto': ['Letnan Jenderal Suprapto'],
 'Masjid Pakualaman': ['Masjid'], 'Bintaran': ['Bintaran Kulon', 'Bintaran Wetan', 'Bintaran Kidul'], 'Balerejo': ['Balirejo']}
K1 = 110.3
def meter(g): return LineString([((x - 110.37) * K1 * 1000, (y + 7.8) * 110574) for x, y in g.coords]).length
O, hilang = {}, []
for k, v in K.items():
    O[k] = []
    for n in v:
        G = []
        for a in A.get(n, [n]): G += next((N[q] for q in ('Jalan ' + a, a) if q in N), [])
        if n == 'Masjid Pakualaman': G = [g for g in G if abs(g.centroid.x - 110.3745) < .003 and abs(g.centroid.y + 7.8008) < .003]
        if n == 'Lawu': G = [g for g in G if abs(g.centroid.x - 110.376) < .012 and abs(g.centroid.y + 7.788) < .01]
        if n == 'AM Sangaji': G += [g for q in ('Jalan P. Mangkubumi', 'Jalan Pangeran Mangkubumi') for g in N.get(q, []) if g.centroid.y > -7.7829]      # utara Tugu masih bernama Mangkubumi di data peta
        u = unary_union(G).intersection(kota) if G else None
        P = []
        if u and not u.is_empty:
            q = [g for g in (u.geoms if hasattr(u, 'geoms') else [u]) if g.geom_type == 'LineString']; m = linemerge(q) if len(q) > 1 else (q[0] if q else None)
            P = [] if m is None else [g.simplify(.00002) for g in (m.geoms if hasattr(m, 'geoms') else [m]) if meter(g) > 25]
        if not P: hilang.append((k, n)); continue
        P.sort(key=meter, reverse=True); O[k].append(dict(nama=n, m=round(sum(map(meter, P))), garis=[[[round(x, 6), round(y, 6)] for x, y in g.coords] for g in P]))
json.dump(O, open('data/jalan.json', 'w'), ensure_ascii=False)
print({k: (len(v), sum(len(q['garis']) for q in v), round(sum(q['m'] for q in v) / 1000, 1)) for k, v in O.items()}, 'tidak ada di peta:', hilang)
