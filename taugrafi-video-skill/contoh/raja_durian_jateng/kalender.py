"""Papan kalender 14 lokasi x 12 bulan (gambar PNG 2x). python3 kalender.py -> foto/kal8.png, foto/kal14.png"""
import os; D=os.getcwd()      # jalankan di folder proyek
import json,subprocess,html
W=dict(ungu='#8b46e0',oranye='#f0781e',hijau='#22a04a',emas='#e8a800',biru='#2478e0',merah='#e0353a',pink='#e8479a',toska='#12a5a0')
R=[('Kecapi','Jepara','merah',[11,12,1,2]),('Randulanang','Klaten','oranye',[12,1,2,3]),('Ngropoh','Temanggung','hijau',[2,3,4]),('Gembongan','Banjarnegara','ungu',[6,7,9,11,12,1,2,3]),('Rogoselo','Pekalongan','emas',[8,1,2,3]),('Wilayu','Wonosobo','biru',[9,10,12,1]),('Suran','Magelang','toska',[10,11,12,1,2]),('Criwik','Rembang','pink',[11,12,1,2]),
   ('Lembasari','Tegal','biru',[12,1]),('Alasmalang','Banyumas','oranye',[11,12,1,2]),('Bantarbarang','Purbalingga','ungu',[9,10,11]),('Hulosobo','Purworejo','hijau',[12,1,2]),('Brongkol','Kab. Semarang','merah',[12,1,2,3]),('Gempolan','Karanganyar','pink',[12,1,2,3]),('Pogog','Wonogiri','toska',[12,1,2,3,4])]
B='J F M A M J J A S O N D'.split()
def buat(n,keluar):
    b=''
    for i,(l,k,w,m) in enumerate(R):
        sel=''.join(f'<i class="{"on" if j+1 in m else ""} {"kiri" if j+1 in m and j not in m else ""} {"kanan" if j+1 in m and j+2 not in m else ""}" style="--c:{W[w]}"></i>' for j in range(12))
        b+=f'<div class="r {"k" if i>=n else ""} {"garis" if i==8 else ""}"><span style="--c:{W[w]}"><b>{l}</b><em>{k}</em></span><p>{sel}</p></div>'
    h=f'''<style>@font-face{{font-family:P;src:url(file://{D}/fonts/Poppins-ExtraBold.ttf)}}@font-face{{font-family:S;src:url(file://{D}/fonts/Poppins-SemiBold.ttf)}}
*{{margin:0;box-sizing:border-box}}body{{width:1000px;background:transparent;font-family:P}}.x{{background:#fffdf7;border-radius:34px;overflow:hidden;border:6px solid #fff}}h1{{background:linear-gradient(90deg,#c9202b,#f0542e);color:#fff;font-size:42px;padding:16px 28px 14px;line-height:1.1}}
.h,.r{{display:flex;align-items:center;height:68px;padding:0 18px 0 0}}.h{{height:48px;background:#2b2320;color:#ffe14d;font-size:27px}}.h span,.r span{{width:330px;flex:none;padding-left:24px}}.h span{{color:#fff;font:22px S}}.h p,.r p{{display:flex;flex:1}}.h p u{{flex:1;text-align:center;text-decoration:none}}
.r{{border-bottom:2px solid #eee6d6}}.r.garis{{border-top:5px solid #2b2320}}.r span{{border-left:12px solid var(--c);line-height:1.02;height:52px;padding-left:14px;display:flex;flex-direction:column;justify-content:center}}.r b{{font-size:30px;color:#1b1714}}.r em{{font:22px S;color:#6b6157;font-style:normal}}
.r i{{flex:1;height:40px;background:linear-gradient(90deg,#efe7d8 2px,transparent 2px)}}.r i.on{{background:var(--c)}}.r i.kiri{{border-radius:20px 0 0 20px}}.r i.kanan{{border-radius:0 20px 20px 0}}.r i.kiri.kanan{{border-radius:20px}}.r.k *{{visibility:hidden}}.f{{font:21px S;color:#5c5148;padding:10px 24px 12px;background:#fbf3e2}}</style>
<div class=x><h1>KALENDER DURIAN JAWA TENGAH</h1><div class=h><span>Lokasi</span><p>{''.join(f'<u>{q}</u>' for q in B)}</p></div>{b}<div class=f>Bulan panen dari berita dan data 2023–2026. Musim bisa geser, tanya dulu. Mei paling sepi.</div></div>'''
    open('kal.html','w').write(h)
    open('kal.cjs','w').write(f"const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch(),p=await b.newPage({{viewport:{{width:1000,height:1400}},deviceScaleFactor:1.5}});await p.goto('file://{D}/kal.html');await p.waitForTimeout(300);await (await p.$('.x')).screenshot({{path:'{keluar}',omitBackground:true}});await b.close()}})()"); subprocess.run(['node','kal.cjs'],check=True)
buat(15,'foto/kal15_stiker.png'); from PIL import Image; print(Image.open('foto/kal15_stiker.png').size)
