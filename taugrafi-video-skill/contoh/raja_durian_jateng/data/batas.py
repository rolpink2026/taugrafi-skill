import pyogrio,shapely,json
O='data/'
m,_,g,f=pyogrio.raw.read('/vsizip/../batas_hdx/idn.gdb.zip',layer='idn_admin2',columns=['adm2_name','adm1_name'],where="adm1_name='Jawa Tengah'"); c=list(m['fields']); N=f[c.index('adm2_name')]; print(len(N),sorted(N))
F=[];G=[]
for n,q in zip(N,shapely.from_wkb(g)):
    q=shapely.make_valid(q); G.append(q); b=max([x for y in getattr(q,'geoms',[q]) for x in getattr(y,'geoms',[y]) if x.geom_type=='Polygon'],key=lambda x:x.area); p=b.simplify(.0012); F.append(dict(type='Feature',properties=dict(nama=n),geometry=dict(type='Polygon',coordinates=[[[round(a,5),round(d,5)] for a,d in p.exterior.coords]])))
json.dump(dict(type='FeatureCollection',features=F),open(O+'kab_semua.geojson','w'))
U=shapely.make_valid(shapely.union_all([shapely.buffer(q,.0006) for q in G])); P=sorted([x for y in getattr(U,'geoms',[U]) for x in getattr(y,'geoms',[y]) if x.geom_type=='Polygon'],key=lambda x:-x.area); U=P[0].simplify(.0025); print([round(x.area,3) for x in P[:4]])
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(nama='Jawa Tengah'),geometry=dict(type='Polygon',coordinates=[[[round(a,5),round(d,5)] for a,d in U.exterior.coords]]))]),open(O+'prov.json','w')); print('titik',len(U.exterior.coords),[round(v,2) for v in U.bounds])
