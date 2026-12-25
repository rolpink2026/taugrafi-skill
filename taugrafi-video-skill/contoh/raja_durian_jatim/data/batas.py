import pyogrio, shapely, json
from shapely.geometry import mapping
z='/tmp/claude-0/s/929158380875/scratchpad/batas_hdx/idn.gdb.zip'; O='/tmp/claude-0/s/929158380875/scratchpad/jatim/data/'
print([l for l in pyogrio.list_layers('/vsizip/'+z)][:8])
m,_,g,f=pyogrio.raw.read('/vsizip/'+z,layer='idn_admin2',columns=['adm2_name','adm1_name'],where="adm1_name='Jawa Timur' OR adm1_name='East Java'"); c=list(m['fields']); N=f[c.index('adm2_name')]; print(len(N),sorted(N))
F=[]; G=[]
for n,q in zip(N,shapely.from_wkb(g)):
    q=shapely.make_valid(q); G.append(q); b=max([x for y in getattr(q,'geoms',[q]) for x in getattr(y,'geoms',[y]) if x.geom_type=='Polygon'],key=lambda x:x.area); p=b.simplify(.0012); F.append(dict(type='Feature',properties=dict(nama=n),geometry=dict(type='Polygon',coordinates=[[[round(a,5),round(d,5)] for a,d in p.exterior.coords]])))
json.dump(dict(type='FeatureCollection',features=F),open(O+'kab_semua.geojson','w'))
U=shapely.make_valid(shapely.union_all([shapely.buffer(q,.0006) for q in G])); P=sorted([x for y in getattr(U,'geoms',[U]) for x in getattr(y,'geoms',[y]) if x.geom_type=='Polygon'],key=lambda x:-x.area); print([round(x.area,3) for x in P[:5]]); from shapely.geometry import LineString; MD=max(P[1:],key=lambda x:x.area); U=shapely.union_all([P[0].simplify(.0025),MD.simplify(.0025),LineString([(112.7797,-7.235),(112.7797,-7.135)]).buffer(.0022,cap_style='flat')]); assert U.geom_type=='Polygon',U.geom_type
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(nama='Jawa Timur'),geometry=dict(type='Polygon',coordinates=[[[round(a,5),round(d,5)] for a,d in U.exterior.coords]]))]),open(O+'prov.json','w')); print('titik',len(U.exterior.coords),[round(v,2) for v in U.bounds])
