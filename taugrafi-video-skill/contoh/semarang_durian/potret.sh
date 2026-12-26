#!/bin/bash
# potret.sh "t1,t2,.." "t3,.." -> tiap argumen satu proses; lembar.jpg hanya memuat detik yang diminta (berkas lama dibiarkan)
# ALAT=<folder taugrafi-video-skill/alat>, dijalankan di folder proyek
n=0; for a in "$@"; do n=$((n+1)); node ${ALAT:?isi ALAT}/sangar/render3d.mjs . --still "$a" > st_$n.log 2>&1 & [ $((n % 2)) = 0 ] && wait; done; wait
grep -h ERROR st_*.log | sort -u | head
python3 - "$@" <<'P'
import sys; from PIL import Image,ImageDraw
T=sorted(float(x) for a in sys.argv[1:] for x in a.split(',')); k=min(7,len(T)); w,h=286,508; b=-(-len(T)//k); S=Image.new('RGB',(k*w,b*(h+18)),'#111'); d=ImageDraw.Draw(S)
for i,t in enumerate(T):
    im=Image.open(f'pratinjau3d/t_{t:06.2f}.jpg').convert('RGB').resize((w-4,h),Image.LANCZOS); x,y=i%k*w,i//k*(h+18); S.paste(im,(x+2,y+16)); d.text((x+4,y+3),f'{t:.2f}',fill='#fff')
S.save('lihat.jpg',quality=90); print(len(T),S.size)
P
