"""papan daftar lengkap 106 jalan (foto/daftar.png), isinya dari daftar_jalan.py"""
from PIL import Image,ImageDraw,ImageFont
from daftar_jalan import K
W=2080; TB=lambda s: ImageFont.truetype('fonts/Poppins-ExtraBold.ttf',s); SM=lambda s: ImageFont.truetype('fonts/Poppins-SemiBold.ttf',s)
J={'tugu':('KAWASAN TUGU','#e11d48'),'kotabaru':('KOTABARU','#f26b1d'),'titiknol':('TITIK NOL','#16a34a'),'mandala':('MANDALA KRIDA','#1e6fe8'),'beteng':('POJOK BETENG','#8b3fd9'),'tiga':('KAWASAN III','#d6336c')}
B=[]
for k,v in K.items(): B+=[('judul',k)]+[('isi',n) for n in v]
KOL=3; BR=62; HJ=78; h=[HJ if b[0]=='judul' else BR for b in B]; tot=sum(h)
# bagi ke 3 kolom: potong boleh di tengah kelompok, judul tidak boleh di dasar kolom
C=[[] for _ in range(KOL)]; c=0; y=0; sasaran=tot/KOL+30
for b,t in zip(B,h):
    if c<KOL-1 and y+t+(BR if b[0]=='judul' else 0)>sasaran: c+=1; y=0
    C[c].append(b); y+=t
T=max(sum(HJ if b[0]=='judul' else BR for b in q) for q in C); AT=212; H=AT+T+70
i=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(i); d.rounded_rectangle((0,0,W-1,H-1),48,fill='#fffdf6'); d.rounded_rectangle((0,0,W-1,178),48,fill='#0b5fc4'); d.rectangle((0,100,W-1,178),fill='#0b5fc4')
d.rounded_rectangle((48,34,158,144),22,fill='#ffffff'); d.text((103,90),'P',font=TB(88),fill='#0b5fc4',anchor='mm')
d.text((196,62),'106 JALAN, TARIF PARKIR BARU',font=TB(62),fill='#ffffff',anchor='lm'); d.text((196,130),'Motor Rp2.000  ·  Mobil Rp5.000  ·  sekali bayar',font=SM(44),fill='#ffe17a',anchor='lm')
for n,q in enumerate(C):
    x=52+n*((W-60)//KOL); y=AT
    for t,v in q:
        if t=='judul': w=d.textlength(J[v][0]+f'  {len(K[v])}',font=TB(42)); d.rounded_rectangle((x-10,y+6,x+w+26,y+HJ-10),16,fill=J[v][1]); d.text((x+8,y+6+(HJ-16)/2),J[v][0]+f'  {len(K[v])}',font=TB(42),fill='#ffffff',anchor='lm'); y+=HJ
        else: d.ellipse((x,y+BR/2-7,x+14,y+BR/2+7),fill='#9aa4b2'); d.text((x+30,y+BR/2),v,font=SM(45),fill='#16202e',anchor='lm'); y+=BR
i.save('foto/daftar.png'); print(i.size,'di layar',round(H/2),'px; huruf',45/2)
