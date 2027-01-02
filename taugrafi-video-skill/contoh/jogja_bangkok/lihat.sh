# lihat.sh "t1,t2,..." keluar.jpg kolom lebar
M=/home/user/taugrafi-skill/taugrafi-video-skill/alat/sangar; T=$(echo "$1" | tr ',' '\n'); n=$(echo "$T" | wc -l)
A=$(echo "$T" | awk 'NR%2==1' | paste -sd,); B=$(echo "$T" | awk 'NR%2==0' | paste -sd,)
node $M/render3d.mjs $PWD --still "$A" > still_a.log 2>&1 & [ -n "$B" ] && node $M/render3d.mjs $PWD --still "$B" > still_b.log 2>&1; wait
python3 - "$1" "$2" "${3:-6}" "${4:-380}" <<'P'
import sys,glob
from PIL import Image,ImageDraw,ImageFont
T=[float(x) for x in sys.argv[1].split(',')]; k=int(sys.argv[3]); w=int(sys.argv[4]); h=w*16//9; M=Image.new('RGB',(w*k,h*-(-len(T)//k))); d=ImageDraw.Draw(M); f=ImageFont.truetype('fonts/Poppins-SemiBold.ttf',22)
for i,t in enumerate(T):
    im=Image.open(f'pratinjau3d/t_{t:06.2f}.jpg').resize((w,h),Image.LANCZOS); M.paste(im,(i%k*w,i//k*h)); d.text((i%k*w+6,i//k*h+4),f'{t:.1f}',font=f,fill='yellow',stroke_width=2,stroke_fill='black')
M.save(sys.argv[2],quality=86)
P
grep -i "gagal\|error\|warn" still_a.log still_b.log | head -5
