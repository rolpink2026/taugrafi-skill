"""batas durian impor: satu cincin (Thailand + Semenanjung + Sumatra + Jawa, disambung koridor tipis) + 8 area menyala. Sumber: Natural Earth 10m admin-1 (domain publik)."""
import pyogrio, shapely, json
from shapely.geometry import LineString
from shapely.ops import unary_union
z='/vsizip//tmp/claude-0/s/929158380875/scratchpad/impor/data/ne/ne.zip'; O='/tmp/claude-0/s/929158380875/scratchpad/impor/data/'
m,_,g,f=pyogrio.raw.read(z,columns=['name','admin'],where="admin IN ('Malaysia','Thailand','Indonesia')"); c=list(m['fields']); A,N=f[c.index('admin')],f[c.index('name')]; G=[shapely.make_valid(q) for q in shapely.from_wkb(g)]
def ambil(neg,nama=None): return unary_union([q.buffer(.004) for a,n,q in zip(A,N,G) if a==neg and (nama is None or n in nama)])
def pol(q): return sorted([p for p in getattr(q,'geoms',[q]) if p.geom_type=='Polygon'],key=lambda p:-p.area)
SEM=('Johor','Kedah','Kelantan','Kuala Lumpur','Melaka','Negeri Sembilan','Pahang','Perak','Perlis','Pulau Pinang','Putrajaya','Selangor','Terengganu'); SUM=('Aceh','Sumatera Utara','Sumatera Barat','Riau','Jambi','Sumatera Selatan','Bengkulu','Lampung'); JAW=('Banten','Jakarta Raya','Jawa Barat','Jawa Tengah','Yogyakarta','Jawa Timur')
s=.014; utara=pol(unary_union([ambil('Thailand'),ambil('Malaysia',SEM)]))[0].simplify(s); sumatra=pol(ambil('Indonesia',SUM))[0].simplify(s); jawa=pol(ambil('Indonesia',JAW))[0].simplify(s)
U=unary_union([utara,sumatra,jawa,LineString([(103.62,1.45),(103.15,.15)]).buffer(.012,cap_style='flat'),LineString([(105.55,-5.62),(106.15,-6.2)]).buffer(.012,cap_style='flat')]); print(U.geom_type); U=pol(U)[0]
R=lambda q:[[round(a,4),round(b,4)] for a,b in q.exterior.coords]
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(nama='Asal dan penjual durian impor'),geometry=dict(type='Polygon',coordinates=[R(U)]))]),open(O+'wil.json','w'))
P=pol(ambil('Malaysia',('Pulau Pinang',))); print('Pinang',[(round(p.area,4),round(p.centroid.x,2)) for p in P[:3]]); dar=next(p for p in P if p.centroid.x>100.35); pul=next(p for p in P if p.centroid.x<100.35)
AR={'Thailand':pol(ambil('Thailand'))[:3],'Kelantan':pol(ambil('Malaysia',('Kelantan',)))[:1],'Penang daratan':[dar],'Penang pulau':[pul],'Selangor':pol(ambil('Malaysia',('Selangor','Kuala Lumpur','Putrajaya')))[:1],'Johor':pol(ambil('Malaysia',('Johor',)))[:1],'Jawa':pol(ambil('Indonesia',('Banten','Jakarta Raya','Jawa Barat')))[:1]+pol(ambil('Indonesia',('Jawa Timur',)))[:2],'Sumatra':pol(ambil('Indonesia',('Sumatera Utara',)))[:1]+pol(ambil('Indonesia',('Sumatera Selatan','Lampung')))[:1]}
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(nama=k),geometry=dict(type='MultiPolygon',coordinates=[[R(q.simplify(.004))] for q in v])) for k,v in AR.items()]),open(O+'area.geojson','w')); print('titik',len(U.exterior.coords),[round(v,1) for v in U.bounds],{k:len(v) for k,v in AR.items()})
