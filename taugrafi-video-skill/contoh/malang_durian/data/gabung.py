import json,shapely
from shapely.geometry import shape,mapping
p='/tmp/claude-0/s/929158380875/scratchpad/malang/data/kec.geojson'; d=json.load(open(p)); F={(f['properties']['nama'],f['properties'].get('kab')):shape(f['geometry']) for f in d['features']}
def g(nama,L):
    U=shapely.union_all([shapely.buffer(F[k],.0002) for k in L]).buffer(-.00015); print(nama,U.geom_type,len(getattr(U,'geoms',[U]))); U=max(getattr(U,'geoms',[U]),key=lambda x:x.area); return dict(type='Feature',properties=dict(nama=nama,kab='gabungan'),geometry=dict(type='Polygon',coordinates=[[ [round(a,6),round(b,6)] for a,b in U.simplify(.0002).exterior.coords]]))
d['features']=[f for f in d['features'] if f['properties'].get('kab')!='gabungan']+[g('Kota Malang',[k for k in F if k[1]=='Kota Malang']),g('Ngantang-Kasembon',[('Ngantang','Malang'),('Kasembon','Malang')])]; json.dump(d,open(p,'w')); print(len(d['features']))
