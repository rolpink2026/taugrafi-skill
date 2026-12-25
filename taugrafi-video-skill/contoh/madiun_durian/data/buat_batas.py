import pyogrio,shapely,json,math,sys
from shapely.geometry import mapping,Point
S='/tmp/claude-0/s/929158380875/scratchpad/'; z=S+'batas_hdx/idn.gdb.zip'
def bikin(nama,daftar,O):
    F=[]; SM={}
    for kab in daftar:
        m,_,g,f=pyogrio.raw.read('/vsizip/'+z,layer='idn_admin3',where=f"adm2_name='{kab}'",columns=['adm3_name','adm2_name']); N=f[list(m['fields']).index('adm3_name')]; SM[kab]=[]
        for n,q in zip(N,shapely.from_wkb(g)):
            q=shapely.make_valid(q); SM[kab].append(q); q=max(getattr(q,'geoms',[q]),key=lambda x:x.area); F.append(dict(type='Feature',properties=dict(nama=n,kab=kab),geometry=mapping(shapely.set_precision(q.simplify(.0002),1e-6))))
        print(kab,len(N),sorted(N))
    json.dump(dict(type='FeatureCollection',features=F),open(O+'kec.geojson','w'))
    U=shapely.make_valid(shapely.union_all([shapely.buffer(q,.00006) for k in daftar for q in SM[k]])); U=max(getattr(U,'geoms',[U]),key=lambda x:x.area).simplify(.0003)
    json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(nama=nama),geometry=dict(type='Polygon',coordinates=[[[round(a,5),round(b,5)] for a,b in U.exterior.coords]]))]),open(O+'kab.json','w'))
    b=U.bounds; c=((b[0]+b[2])/2,(b[1]+b[3])/2); R=max(math.hypot((x-c[0])*110.3,(y-c[1])*110.6) for x,y in U.exterior.coords); print(nama,[round(v,3) for v in b],'pusat',[round(v,3) for v in c],'R',round(R,1),'titik',len(U.exterior.coords))
bikin('Madiun',['Madiun','Kota Madiun'],S+'madiun/data/'); bikin('Kota Semarang',['Kota Semarang'],S+'semarang/data/')
