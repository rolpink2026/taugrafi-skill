"""Jalur tiap kendaraan Jogja-Bangkok -> data/jalur.json. Rel: OpenStreetMap lewat brouter.de (profil rail); jalan: OSRM; laut dan MRT: titik kasar yang dihaluskan."""
import json,math,subprocess
from scipy.interpolate import CubicSpline
import numpy as np
rel=lambda *n:[p[:2] for k in n for p in json.load(open(f'data/rel_{k}.json'))['features'][0]['geometry']['coordinates']]
def halus(P,n=260):
    P=np.array(P,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t=np.linspace(0,s[-1],n); from scipy.interpolate import PchipInterpolator as C; q=np.c_[C(s,P[:,0])(t),C(s,P[:,1])(t)]
    k=max(3,n//40); R=[]
    for i in range(n): r=min(k,i,n-1-i); R.append(q[i-r:i+r+1].mean(0))
    return [[round(float(a),6),round(float(b),6)] for a,b in R]
def osrm(a,b,n):
    import os; f=f'data/osrm_{n}.json'
    if not os.path.exists(f): subprocess.run(['curl','-sS','-m','30','-A','VideoMapTool/0.2','-o',f,f'https://router.project-osrm.org/route/v1/driving/{a[0]},{a[1]};{b[0]},{b[1]}?overview=full&geometries=geojson'])
    d=json.load(open(f))['routes'][0]; print(n,'OSRM km',round(d['distance']/1000,1)); return d['geometry']['coordinates']
J={}
J['bengawan']=rel('senen'); J['krl']=rel('priok')
J['kelud']=halus([[106.8868,-6.0830],[106.8880,-6.0650],[106.93,-5.95],[107.05,-5.2],[107.18,-4.2],[107.12,-3.1],[107.16,-2.45],[106.85,-1.6],[106.1,-.5],[105.35,.45],[104.98,1.05],[104.72,1.33],[104.40,1.285],[104.15,1.245],[104.03,1.205],[104.002,1.183],[103.9985,1.1690]],500)
J['transbatam']=osrm((104.0060,1.1640),(104.0530,1.1310),'batam')
J['feri']=halus([[104.0600,1.1420],[104.0625,1.1500],[104.0640,1.1700],[104.0400,1.1960],[103.98,1.212],[103.90,1.222],[103.84,1.226],[103.806,1.2335],[103.7965,1.2480],[103.8045,1.2600],[103.8120,1.2632],[103.8190,1.2638]],300)
J['mrt']=halus([[103.8208,1.2654],[103.8300,1.2710],[103.8395,1.2805],[103.8335,1.2885],[103.8345,1.2940],[103.8318,1.3035],[103.8245,1.3045],[103.8190,1.3080],[103.8255,1.3200],[103.8395,1.3375],[103.8330,1.3545],[103.8332,1.3630],[103.8365,1.3715],[103.8360,1.3845],[103.8180,1.3975],[103.8020,1.4150],[103.7930,1.4275],[103.7865,1.4365]],300)
J['busw']=halus([[103.7865,1.4365],[103.7812,1.4378],[103.7750,1.4392],[103.7705,1.4412],[103.7692,1.4434],[103.7700,1.4450]],160); J['tebrau']=rel('wdlc')
J['jbkl']=rel('jbgem','gemser','serkaj','kajkl'); J['klpb']=rel('klrawang','rawipoh','ipohpb'); J['thai']=rel('bkk')
km=lambda P:sum(math.hypot((b[0]-a[0])*111.2*math.cos(math.radians(a[1])),(b[1]-a[1])*110.6) for a,b in zip(P,P[1:]))
T=0
for k,P in J.items(): d=km(P); T+=d; print(f'{k:11s}{d:8.1f} km  {len(P)} titik  {P[0]} -> {P[-1]}')
print('total',round(T)); json.dump(J,open('data/jalur.json','w'))
