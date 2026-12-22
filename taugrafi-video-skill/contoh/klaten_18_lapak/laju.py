# laju kamera di layar: layar/detik = km per detik dibagi tinggi bidang pandang; putaran derajat/detik
import json,math
d=json.load(open('proyek3d.json')); K=sorted([dict(k) for a in d['adegan'] for k in a.get('kamera3d',[])],key=lambda k:k['t'])
E={'lin':lambda u:u,'inOutSine':lambda u:-(math.cos(math.pi*u)-1)/2,'inCubic':lambda u:u**3,'outCubic':lambda u:1-(1-u)**3,'inOutCubic':lambda u:4*u**3 if u<.5 else 1-(-2*u+2)**3/2}
def P(t):
    i=max([j for j,k in enumerate(K) if k['t']<=t] or [0])
    if i>=len(K)-1: k=K[-1]; return k['lon'],k['lat'],k['jarak_km'],k['arah']
    a,b=K[i],K[i+1]; u=E[b['ease']](min(1,max(0,(t-a['t'])/max(1e-3,b['t']-a['t'])))); l=lambda n:a[n]+(b[n]-a[n])*u
    return l('lon'),l('lat'),math.exp(math.log(a['jarak_km'])*(1-u)+math.log(b['jarak_km'])*u),l('arah')
v=[]; h=.1; t=2.0
while t<164.4:
    a,b=P(t),P(t+h); s=math.hypot((b[0]-a[0])*110.3,(b[1]-a[1])*110.6)/h/(.73*(a[2]+b[2])/2); z=abs(math.log(b[2]/a[2]))/h; r=abs(b[3]-a[3])/h; v.append((t,s,z,r,b[2])); t+=h
for a in d['adegan']:
    w=[x for x in v if a['t0']<=x[0]<a['t1']]
    if w: m=max(w,key=lambda x:x[1]); q=max(w,key=lambda x:x[3]); z=max(w,key=lambda x:x[2]); print(f"{a['wav'][3:-4]:12s} geser maks {m[1]:.2f} layar/dtk @{m[0]-a['t0']:.1f}  putar maks {q[3]:.0f}°/dtk @{q[0]-a['t0']:.1f}  zoom maks {z[2]:.2f}/dtk @{z[0]-a['t0']:.1f}  jarak {min(x[4] for x in w):.1f}-{max(x[4] for x in w):.1f} km")
