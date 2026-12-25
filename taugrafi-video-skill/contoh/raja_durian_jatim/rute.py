import json,urllib.request,time
P=dict(nganjuk=(111.7703,-7.7296),pasuruan=(112.9411,-7.7982),jombang=(112.3709,-7.7089),lumajang=(113.2673,-7.9878),malang=(112.7513,-8.2129),banyuwangi=(114.2211,-8.2372),trenggalek=(111.6981,-8.2612)); K=list(P)
for a,b in zip(K,K[1:]):
    u=f"https://router.project-osrm.org/route/v1/driving/{P[a][0]},{P[a][1]};{P[b][0]},{P[b][1]}?overview=simplified&geometries=geojson"
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'VideoMapTool/0.2'}),timeout=40)); json.dump(d,open(f'osrm_{a}_{b}.json','w')); r=d['routes'][0]; print(a,b,round(r['distance']/1000),'km',len(r['geometry']['coordinates'])); time.sleep(1.2)
