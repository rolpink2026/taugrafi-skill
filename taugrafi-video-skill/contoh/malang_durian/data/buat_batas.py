import pyogrio, shapely, json
from shapely.geometry import mapping
z='/tmp/claude-0/s/929158380875/scratchpad/batas_hdx/idn.gdb.zip'; O='/tmp/claude-0/s/929158380875/scratchpad/malang/data/'
F=[]; SM={}
for kab in ('Malang','Kota Malang','Kota Batu'):
    m,_,g,f=pyogrio.raw.read('/vsizip/'+z,layer='idn_admin3',where=f"adm2_name='{kab}'",columns=['adm3_name','adm2_name']); N=f[list(m['fields']).index('adm3_name')]; SM[kab]=[]
    for n,q in zip(N,shapely.from_wkb(g)):
        q=shapely.make_valid(q); SM[kab].append(q); q=max(getattr(q,'geoms',[q]),key=lambda x:x.area)
        if kab!='Kota Batu': F.append(dict(type='Feature',properties=dict(nama=n,kab=kab),geometry=mapping(shapely.set_precision(q.simplify(.0002),1e-6))))
    print(kab,len(N),sorted(N))
json.dump(dict(type='FeatureCollection',features=F),open(O+'kec.geojson','w'))
def satu(L):
    U=shapely.make_valid(shapely.union_all([shapely.buffer(q,.00006) for q in L])); U=max(getattr(U,'geoms',[U]),key=lambda x:x.area); return U.simplify(.0003)
U=satu(SM['Malang']+SM['Kota Malang']); K=satu(SM['Kota Malang']); print('gabungan',[round(v,3) for v in U.bounds],'lubang',len(U.interiors),[round(i.length,2) for i in U.interiors],'titik',len(U.exterior.coords))
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(nama='Malang'),geometry=dict(type='Polygon',coordinates=[[ [round(a,5),round(b,5)] for a,b in U.exterior.coords]]))]),open(O+'kab.json','w'))
