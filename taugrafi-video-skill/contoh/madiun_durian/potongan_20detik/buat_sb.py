# Nama pengulas diganti PENGULAS 1-4 karena repo ini publik. Nama aslinya ada di data Google Maps kiriman user.
import json,wave,os,math
VO=json.load(open('scenes_vo.json')); JEDA=.45; NO={k:i for i,(k,_) in enumerate(VO)}
def dur(i,k): w=wave.open(f'vo/{i}_{k}.wav'); return w.getnframes()/w.getframerate()
KATA=json.load(open('kata.json')) if os.path.exists('kata.json') else {}
def tk(a,kata,bawaan,n=0):
    c=[t for w,t in KATA.get(str(NO[a]),[]) if w.lower().strip('.,?!')==kata.lower().strip('.,?!')]; return round(c[n],2) if len(c)>n else bawaan
P=[110.3785799,-7.6107304]; TENGAH=[110.385,-7.665]; PIN='GUDANG DURIAN MADDING'; SK=24.8/18; DP=1.7; EKOR=.8
F=json.load(open('fakta_semua.json'))['tempat'][0]
S=[dict(vo=v,wav=f'vo/{i}_{k}.wav',kartu=None,radar=False) for i,(k,v) in enumerate(VO)]; L=[dur(i,k)+JEDA for i,(k,_) in enumerate(VO)]; T0=[.5]; [T0.append(T0[-1]+x) for x in L]
s=lambda k:S[NO[k]]; l=lambda k:L[NO[k]]; tt=lambda k,x=0:T0[NO[k]]+x; ujung=lambda k,x=0:tt(k)+l(k)+x
KAM=[]
def kunci(t,p,d,m,a,ease='inOutSine',off=0.,**k): KAM.append(dict(t=round(t,3),lon=round(p[0],6),lat=round(p[1],6),jarak_km=round(d,3),miring=round(m,2),arah=round(a,2),off=round(off,3),ease=ease,**k))
def stiker(teks,t,d,fs=50,**k): return dict(jenis='stiker',teks=teks,pemicu=round(t,2),durasi=round(d,2),fs='|'.join(str(round(float(f)*1.75)) for f in str(fs).split('|')),**k)
def layar(n,t,d,objek,kr,**k): return dict(jenis='layar',gambar=f'foto/{n}.jpg',objek=objek,pemicu=round(t,2),durasi=round(d,2),penanda=PIN,kredit='Foto: Google Maps · '+kr,**k)
VID=lambda n:json.load(open(f'foto/vid_{n}.json'))
def kv(n,t,judul,kr,**k): return dict(video=VID(n),masuk='impak',pemicu=round(t,2),judul=judul,kredit='VIDEO: GOOGLE MAPS · '+kr,x=540,zoom=1.0,fokus=[.5,.5],**k)
def susun(t,d,isi): return dict(jenis='susun',pemicu=round(t,2),durasi=round(d,2),isi=isi)
def kata(t,sampai,nama,teks,sorot,y,warna,**o):
    U=[u for u in F['ulasan_teks'] if u.get('nama')==nama and teks in u['teks']]; assert len(U)==1,(nama,teks); assert all(q in teks for q,_ in sorot); u=U[0]
    return dict(jenis='ulasan',pemicu=round(t,2),durasi=round(sampai-t,2),y=y,bintang=u['bintang'],waktu=u['waktu'],nama=nama,teks=('' if u['teks'].startswith(teks) else '… ')+teks+('' if u['teks'].endswith(teks) else ' …'),isi=[dict(teks=q,pemicu=round(p,2)) for q,p in sorot],warna=warna,sumber='Ulasan Google Maps · dibaca 29 Des 2026',**o)
# 1. hook: foto antrean asli + kartu nomor 438
T=l('hook'); a1,a2,a3=tk('hook','nomor',1.35),tk('hook','empat',2.0),tk('hook','delapan!',3.0)
s('hook').update(judul=None,pil=[],peta=dict(lon=TENGAH[0],lat=TENGAH[1],zoom=11,gumpalan=[]),popup=[layar('antre',-1.2,T+1.2-.05,'tempat','PENGULAS 1',fokus=[.5,.5]),stiker('BELI DURIAN|AJA ANTRE!',-.9,T+.5,x=540,y=462,fs='60|70',warna='krem|kuning',rot=-.03),
  susun(a1-.15,T-a1+.05,[kv('tiket',a1-.15,'KARTU ANTREANNYA','PENGULAS 1',y=925,w=968,h=626,rot=-.025,fs=42,warna='hijau')]),stiker('NOMOR 438!',a2-.05,T-a2-.3,x=540,y=1378,fs=60,warna='merah',rot=-.03)])
# 2. tempatnya
T=l('tempat'); b1,b2,b3,b4=tk('tempat','gudang',.25),tk('tempat','turi,',1.6),tk('tempat','hujan',2.9),tk('tempat','tetap',3.8)
s('tempat').update(judul=PIN,judul_pemicu=round(max(.45,b1),2),pil=[dict(teks='TURI · KAB. SLEMAN',warna='oranye',pemicu=round(b2-.1,2),sampai=round(b3-.05,2))],peta=dict(lon=P[0],lat=P[1],zoom=15,gumpalan=[dict(penanda=PIN,pemicu=.35)]),
  info=[dict(pemicu=.75,durasi=round(b3-.8,2),y=900,cap_y=-34,cepat=2.8,warna='oranye',nama='Gudang Durian Madding',lokasi='Sempu, Wonokerto, Kec. Turi',rating=F['rating'],ulasan=F['ulasan'],baris=[dict(ikon='jam',teks='09.00–19.00'),dict(ikon='telp',teks=F['telepon'])],foto='foto/depan.jpg',kredit='GOOGLE MAPS')],
  popup=[susun(b3-.1,T-b3-.15,[kv('ramai',b3-.1,'ANTRE PILIH DURIAN','PENGULAS 1',y=740,w=860,h=560,rot=.02,fs=38,warna='oranye')]),kata(b3+.15,T-.25,'PENGULAS 1','suasana hujan deras tapi pengunjung tetap full.',[('hujan deras',b3+.2),('pengunjung tetap full.',b4)],1186,'oranye')])
# 3. boleh diicip
T=l('icip'); c1,c2,c3,c4=tk('icip','boleh',1.3),tk('icip','diicip',1.6),tk('icip','nggak',2.4),tk('icip','ditukar.',3.4)
s('icip').update(judul=None,pil=[],peta=dict(lon=P[0],lat=P[1],zoom=15,gumpalan=[]),popup=[layar('daging',-.1,T+.05,'daging','PENGULAS 2',fokus=[.5,.5]),stiker('BOLEH|ICIP DULU!',c1-.1,T-c1-.42,x=540,y=478,fs='50|70',warna='krem|kuning',rot=-.04),
  kata(c1,T-.42,'PENGULAS 3','bebas memilih dan boleh diicipin dulu kalo ga manis boleh ditukar',[('boleh diicipin dulu',c2-.1),('kalo ga manis boleh ditukar',c3)],1190,'emas',ekor=False)])
# 4. jangan kesiangan
T=l('siang'); d1,d2,d3,d4=tk('siang','kesiangan',.7),tk('siang','ada',1.7),tk('siang','jam',2.5),tk('siang','montongnya',3.5); d5=tk('siang','habis.',4.3)
s('siang').update(judul=None,pil=[],peta=dict(lon=P[0],lat=P[1],zoom=15,gumpalan=[]),popup=[layar('palet',-.1,T+EKOR+.6,'tempat','PENGULAS 2',fokus=[.5,.5]),stiker('JANGAN|KESIANGAN!',d1-.25,T+EKOR-d1+.4,x=540,y=478,fs='54|70',warna='krem|merah',rot=-.04),
  kata(d2,T+EKOR+.3,'PENGULAS 4','baru jam 2 siang montongnya dah habis semua!',[('jam 2 siang',d3),('montongnya dah habis semua!',d4)],1140,'merah',ekor=False),stiker('BUKA JAM 09.00',d5+.1,T+EKOR-d5,x=540,y=1372,fs=50,warna='hijau',rot=-.02)])
# kamera
kunci(0,TENGAH,46,20,-14); kunci(ujung('hook',-.55),TENGAH,42,22,-8); M=tt('tempat',.55); kunci(M-.35,P,3.0,46,6,'inCubic',fov=60); kunci(M,P,DP,50,10,'outCubic'); kunci(ujung('tempat'),P,DP,50,26); kunci(ujung('icip'),P,DP,50,40); kunci(ujung('siang',EKOR),P,DP,50,58)
for q in KAM:
    a=max(i for i in range(len(L)) if T0[i]<=q['t']+1e-6 or i==0); t_=q.pop('t'); S[a].setdefault('kamera3d',[]).append(dict(pemicu=round(t_-T0[a],3),**q))
AREA=dict(berkas='data/kec.geojson',isi=[dict(nama='Turi',warna='emas',asal=P,nyala=[dict(adegan=1,pemicu=-.5,durasi=round(l('tempat')+.4,2),kuat=.7)])])
SB=dict(judul_video='Gudang Durian Madding',kredit='Citra: Esri · Peta: © OpenStreetMap, BPS/OCHA · Foto, video, ulasan: Google Maps 29 Des 2026',label_wilayah='SLEMAN',kata_kunci=['durian','antrean','empat','ratus','tiga','puluh','delapan','Gudang','Madding','Turi','Sleman','hujan','penuh','diicip','ditukar','kesiangan','dua','siang','montongnya','habis'],
  jeda_antar_adegan=JEDA,ekor=EKOR,peta=dict(mosaic=['mosaic_esri_z12.jpg','mosaic_esri_z14.jpg'],rinci=['rinci/turi16.jpg','rinci/madding.jpg'],jalan_putih=True,area=AREA,wilayah='data/kab.json',kamera=dict(lon=TENGAH[0],lat=TENGAH[1],zoom=11),penanda={PIN:dict(lonlat=P,warna='oranye',gumpal=round(.022*SK,4))},rute=[],model=[]),
  **{'3d':dict(acuan='jelajah_ulasan',cta_durasi=.02,bangunan_pusat=P,mendarat_t=round(M,2),terjun_dari=1.5,pembuka_jauh=.12,pin_min=round(.005*SK,5),pin_skala=.7,riak_skala=round(.018*SK,5),tilt_shift=0,blur_gerak=.2,riak_lebar=round(.0005*SK,6),rona_wilayah=.62,kabut_rapat=.0018,kilat_transisi=.3,pohon=False,bangunan=False,terang=1.4,tirai=1,tirai_jauh=True,redup=1.05,huruf='komik',kamera_min=round(.012*SK,5),foto_hidup=True,subtitle_rapi=True,pin_sembunyi_dekat=round(.035*SK,5))},adegan=S)
json.dump(SB,open('storyboard.json','w'),ensure_ascii=False,indent=1); print('durasi %.2f'%(T0[-1]+EKOR),[round(x,2) for x in T0])
