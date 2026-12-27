"""garis jalan per ruas dari OSRM (berputar dari alun-alun, balik ke jalan raya)"""
import json,urllib.request,time
T=json.load(open('jarak.json'))['titik']; R=[('alun','kuning'),('kuning','win'),('win','organik'),('organik','upin'),('upin','parmin'),('parmin','kliwon'),('kliwon','gin')]
for a,b in R:
    u=f"https://router.project-osrm.org/route/v1/driving/{T[a][0]},{T[a][1]};{T[b][0]},{T[b][1]}?overview=full&geometries=geojson"
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'VideoMapTool/0.2'}),timeout=40)); json.dump(d,open(f'osrm_{a}_{b}.json','w')); r=d['routes'][0]; print(a,b,round(r['distance']/1000,1),'km',len(r['geometry']['coordinates'])); time.sleep(.6)
