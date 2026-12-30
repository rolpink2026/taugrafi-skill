import json,urllib.request,time
P=dict(majalengka=(108.3672,-6.7813),cianjur=(107.1651,-6.7828),subang=(107.6886,-6.6541),tasik=(108.2536,-7.4835),ciamis=(108.5342,-7.5582),pangandaran=(108.5114,-7.5900),sukabumi=(106.4990,-6.9574),bogor=(106.6338,-6.6143)); K=list(P)
for a,b in zip(K,K[1:]):
    u=f"https://router.project-osrm.org/route/v1/driving/{P[a][0]},{P[a][1]};{P[b][0]},{P[b][1]}?overview=simplified&geometries=geojson"
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'VideoMapTool/0.2'}),timeout=40)); json.dump(d,open(f'osrm_{a}_{b}.json','w')); r=d['routes'][0]; print(a,b,round(r['distance']/1000),'km',len(r['geometry']['coordinates'])); time.sleep(1.2)
