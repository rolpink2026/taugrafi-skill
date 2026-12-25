import json,urllib.request,time
# jalankan untuk pasangan: stasiun-balaikota, balaikota-masbur, masbur-kamulyan, kamulyan-kamulyan2, og-happy (ubah baris for)
P=dict(og=(112.663318,-8.1306309),stasiun=(112.6370,-7.9775),balaikota=(112.6357558,-7.9793368),masbur=(112.6097939,-7.9484897),kamulyan=(112.6087736,-7.929685),kamulyan2=(112.6211587,-7.9060532),happy=(112.617872,-8.0649472))
for a,b in (('og','happy'),('kamulyan2','og')):
    u=f"https://router.project-osrm.org/route/v1/driving/{P[a][0]},{P[a][1]};{P[b][0]},{P[b][1]}?overview=full&geometries=geojson"
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'VideoMapTool/0.2'}),timeout=40)); json.dump(d,open(f'osrm_{a}_{b}.json','w')); r=d['routes'][0]; print(a,b,round(r['distance']/1000,2),'km',round(r['duration']/60),'mnt',len(r['geometry']['coordinates']),'jepretan ujung (m)',[round(w['distance']) for w in d['waypoints']]); time.sleep(1.2)
