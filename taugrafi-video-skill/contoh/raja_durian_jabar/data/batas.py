import pyogrio,shapely,json
O='data/'
m,_,g,f=pyogrio.raw.read('/vsizip/../batas_hdx/idn.gdb.zip',layer='idn_admin2',columns=['adm2_name','adm1_name'],where="adm1_name='Jawa Barat'"); c=list(m['fields']); N=f[c.index('adm2_name')]; print(len(N),sorted(N))
F=[];G=[]
for n,q in zip(N,shapely.from_wkb(g)):
    q=shapely.make_valid(q); G.append(q); b=max([x for y in getattr(q,'geoms',[q]) for x in getattr(y,'geoms',[y]) if x.geom_type=='Polygon'],key=lambda x:x.area); p=b.simplify(.0012); F.append(dict(type='Feature',properties=dict(nama=n),geometry=dict(type='Polygon',coordinates=[[[round(a,5),round(d,5)] for a,d in p.exterior.coords]])))
json.dump(dict(type='FeatureCollection',features=F),open(O+'kab_semua.geojson','w'))
U=shapely.make_valid(shapely.union_all([shapely.buffer(q,.0006) for q in G])); P=sorted([x for y in getattr(U,'geoms',[U]) for x in getattr(y,'geoms',[y]) if x.geom_type=='Polygon'],key=lambda x:-x.area); U=P[0].simplify(.0025); print([round(x.area,3) for x in P[:4]])
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(nama='Jawa Barat'),geometry=dict(type='Polygon',coordinates=[[[round(a,5),round(d,5)] for a,d in U.exterior.coords]]))]),open(O+'prov.json','w')); print('titik',len(U.exterior.coords),[round(v,2) for v in U.bounds])
K=dict(majalengka=[108.3672453,-6.7813441],cianjur=[107.1650608,-6.7827765],subang=[107.6885731,-6.6540586],tasik=[108.2535766,-7.4834581],ciamis=[108.534234,-7.5581624],pangandaran=[108.5113861,-7.5899853],sukabumi=[106.4990401,-6.9573763],bogor=[106.6338396,-6.6143272])
from shapely.geometry import shape,Point
for k,v in K.items(): print(k,[q['properties']['nama'] for q in F if shape(q['geometry']).contains(Point(v))])
