"""Foto selayar penuh, foto berbingkai untuk hook, dan bulatan bulan panen. Jalankan sesudah siap_foto.py: ALAT=<folder alat> python3 foto_penuh.py (di folder proyek)
asli/ berisi foto unduhan (daftarnya di sumber_foto.md), sr/ hasil tajam.py"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
buka = lambda f: Image.open(f).convert('RGB')
def penuh(src, fx, out):      # potongan tegak 9:16 setinggi foto; di bawah 600 px pakai tajam.py dulu
    im = buka(src); W, H = im.size; cw = min(W, H * 9 / 16); x = min(max(0, fx * W - cw / 2), W - cw); im.crop((round(x), 0, round(x + cw), H)).resize((1296, 2304), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5, 60, 2)).save('foto/' + out, quality=95); print(out, round(cw), 'px')
penuh('asli/besar_dua_cianjur_2_3.img', .62, 'h_leuwikoja.jpg'); penuh('asli/komp.img', .62, 'h_bunihayu.jpg'); penuh('asli/bogor_1_12.img', .4, 'h_cengal.jpg'); penuh('asli/polos_pang_b_0.img', .24, 'h_fosil.jpg'); penuh('asli/dua/sukabumi_0_0.img', .74, 'h_cikakak.jpg')
for n in ('fosil', 'cikakak'): a = buka(f'foto/h_{n}.jpg'); Image.blend(a, buka(f'sr/{n}.png').resize(a.size, Image.LANCZOS), .8).save(f'foto/h_{n}.jpg', quality=95)      # tajam 80%, asli 20%: tidak seperti lukisan
p = buka('sr/perwira.png').resize((1296, 2304), Image.LANCZOS); ImageEnhance.Color(ImageEnhance.Brightness(p).enhance(1.28)).enhance(1.12).save('foto/h_perwira.jpg', quality=95)
def bingkai(im, out, w, h, fx=.5, fy=.5, b=18, S=3):
    W, H = im.size; r = w / h; cw = min(W, H * r); ch = cw / r; x = min(max(0, fx * W - cw / 2), W - cw); y = min(max(0, fy * H - ch / 2), H - ch); im = im.crop((round(x), round(y), round(x + cw), round(y + ch))).resize((w, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    bulat = lambda u, v, q: (lambda m: (ImageDraw.Draw(m).rounded_rectangle((0, 0, u * S - 1, v * S - 1), q * S, fill=255), m.resize((u, v), Image.LANCZOS))[1])(Image.new('L', (u * S, v * S), 0))
    k = Image.new('RGBA', (w + 2 * b, h + 2 * b), (255, 253, 247, 255)); k.putalpha(bulat(w + 2 * b, h + 2 * b, 34)); k.paste(im, (b, b), bulat(w, h, 20)); k.save('foto/' + out)
bingkai(buka('asli/polos2_tasik_0.img'), 'kebun_stiker.png', 1000, 617, .5, 0); bingkai(ImageEnhance.Brightness(buka('asli/tasik_1_0.img')).enhance(1.12), 't_layung.png', 560, 500, .62, .45); bingkai(buka('asli/tasik_0_0.img').crop((60, 2, 560, 411)), 't_salopa.png', 560, 500)
N = 840; du = Image.open('foto/satu_stiker.png').convert('RGBA'); h = lambda x: tuple(int(x[i:i + 2], 16) for i in (1, 3, 5)); g = Image.new('L', (N, N)); d = ImageDraw.Draw(g)      # bulatan bulan panen untuk tempat yang belum punya foto
for i in range(60, 0, -1): r = N * .75 * i / 60; d.ellipse((N / 2 - r, N * .4 - r, N / 2 + r, N * .4 + r), fill=round(255 * (1 - i / 60)))
g = g.filter(ImageFilter.GaussianBlur(12)); F = os.environ['ALAT'] + '/sangar/fonts_pilihan/LilitaOne.ttf'
for k, (a, b, t) in dict(rumpin=('#e0353a', '#7d0f14', 'DES–FEB'), jonggol=('#e0353a', '#7d0f14', 'NOV–DES'), buahdua=('#2478e0', '#0b2f6b', 'DES–FEB'), kuyambut=('#8b46e0', '#3b1372', 'JAN–MAR'), benteng=('#f0781e', '#8a3506', 'JAN–FEB'), karyamukti=('#22a04a', '#0a4d1f', 'DES–FEB')).items():
    im = Image.composite(Image.new('RGB', (N, N), h(a)), Image.new('RGB', (N, N), h(b)), g); q = du.copy(); q.thumbnail((int(N * .46),) * 2); im.paste(q, ((N - q.width) // 2, int(N * .09)), q); d = ImageDraw.Draw(im); f = ImageFont.truetype(F, 200); f = ImageFont.truetype(F, int(200 * N * .74 / d.textlength(t, font=f))); d.text((N / 2, N * .68), t, font=f, fill='#fff6c8', anchor='mm', stroke_width=15, stroke_fill='#3a0a0a'); im.resize((420, 420), Image.LANCZOS).save(f'foto/x_{k}.jpg', quality=94)
