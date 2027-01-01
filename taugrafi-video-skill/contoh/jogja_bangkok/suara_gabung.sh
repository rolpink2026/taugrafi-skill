cd /tmp/claude-0/s/929158380875/scratchpad/bangkok; export M=/home/user/taugrafi-skill/taugrafi-video-skill/alat TMPDIR=/dev/shm/tmp
python3 $M/sangar/audio3d.py . | tail -1 | cut -c1-120
python3 - <<'P'
import json      # kartu gambar dan video dihitung sebagai daerah terlarang untuk tanda air
from PIL import Image
D=json.load(open('proyek3d.json'))
for a in D['adegan']:
    for p in list(a.get('popup') or []):
        if p['jenis']=='poster' and p.get('sinar') is False:
            for q in p['gambar_isi']: i=Image.open(q['gambar']).size; a['popup'].append(dict(jenis='susun',t=round(p['t']-.2,2),durasi=round(p['durasi']+.2,2),isi=[dict(t=round(p['t']-.2,2),x=540+q['x'],y=p['y']+q['y'],w=q['lebar'],h=q['lebar']*i[1]/i[0])]))
json.dump(D,open('proyek_ta.json','w'))
P
python3 $M/tanda_air.py --saring --proyek proyek_ta.json > ta.txt; wc -c ta.txt
ffmpeg -v error -y -i utama.mp4 -i audio3d.wav -map 0:v -map 1:a -vf "$(cat ta.txt)" -c:v libx264 -preset fast -crf 20 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart draf.mp4 && echo jadi
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames -of csv=p=0 draf.mp4; ls -la draf.mp4
ffmpeg -hide_banner -i draf.mp4 -vf blackdetect=d=0.08:pix_th=0.06,freezedetect=n=-60dB:d=0.7 -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|freeze_start|I: |Peak:" | tail -8
ffmpeg -v error -y -i draf.mp4 -vf "fps=1/2,scale=200:-1,tile=13x4" -frames:v 1 semua.jpg; echo selesai
