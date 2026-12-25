"""Rute jalan per ruas dari OSRM publik, dipakai semua video daftar tempat. Jalankan di folder proyek:
  python3 rute_ruas.py tugumuda-pemuda pemuda-pakrt      baca titik.json {nama: [lon, lat]}, tulis osrm_<a>_<b>.json"""
import json,os,time,urllib.request,sys
T=json.load(open('titik.json')); 
for a,b in [x.split('-') for x in sys.argv[1:]]:
    f=f'osrm_{a}_{b}.json'
    if os.path.exists(f): continue
    u=f"https://router.project-osrm.org/route/v1/driving/{T[a][0]},{T[a][1]};{T[b][0]},{T[b][1]}?overview=full&geometries=geojson"
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'VideoMapTool/0.2'}),timeout=40)); json.dump(d,open(f,'w')); r=d['routes'][0]; print(a,b,round(r['distance']/1000,1),'km',round(r['duration']/60),'menit',len(r['geometry']['coordinates'])); time.sleep(1.1)
