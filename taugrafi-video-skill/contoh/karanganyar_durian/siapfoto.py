"""Potong foto kiriman user untuk video Karanganyar. Nomor telepon dan akun pribadi ditutup (cv2.inpaint). Jalankan: python3 -I siapfoto.py"""
import cv2, numpy as np, os
B = '/tmp/claude-0/s/929158380875/scratchpad/'; D = B + 'kiriman_karanganyar/Karanganyar Durian/'; K = B + 'karanganyar/'; O = B + 'karanganyar1/foto/'
f = lambda t, n: f'{D}{t}/{t} - Foto {n:02d}.jpg'
IM, BR, DU, PP, SM, TR, JV, ND, TM, YT, AN, NR, SY = 'Rumah Durian Mbah Imam', 'Barokah Durian', 'DURI DURIAN KARANGANYAR', 'DUREN Pak Parno Jumantono mbak Tari', 'Durian sampleng', 'Durian mb tarni', 'Javenir Rumah Durian', 'Ndeso Buah Durian Plantation', 'OMAH DURIAN TAMANSARI', 'Pengepul Durian MAS YANTO', 'Gudang Durian Mas Andri', 'Durian Pak Narto', 'Sayogya86 Durian (mbak tri)'
#      nama          berkas          potong                  tutup (piksel berkas asli)                         gamma jenuh
A = [('imamrak', f(IM, 3), (850, 0, 1663, 1446), [], .80, 1.12), ('imamdaging', f(IM, 4), (720, 520, 1440, 1800), [], 1, 1.08), ('imamkotak', f(IM, 6), (60, 740, 1020, 1460), [], 1, 1.08),
     ('barteras', f(BR, 1), (760, 85, 1620, 730), [], .95, 1.08), ('barkartu', f(BR, 1), (780, 85, 1425, 730), [], .95, 1.08), ('barrak', f(BR, 3), (230, 0, 1040, 1440), [], .95, 1.08), ('bardaging', f(BR, 4), (60, 0, 1140, 1920), [], 1, 1.15),
     ('durigudang', f(DU, 4), (495, 169, 1210, 1440), [], .58, 1.12), ('parnodaging', f(PP, 5), (185, 0, 1265, 1920), [], 1, 1.06), ('parnotumpuk', f(PP, 4), (480, 510, 1273, 1920), [], .95, 1.08),
     ('samdaging', f(SM, 3), (130, 90, 1080, 1779), [], 1, 1.06), ('sayotangan', f(SY, 2), (0, 1110, 1080, 1920), [], .95, 1.08), ('sayotumpuk', f(SY, 4), (330, 480, 1140, 1920), [], .82, 1.1),
     ('tarnikotak', f(TR, 3), (240, 280, 1162, 1919), [], .95, 1.18), ('tarniteras', f(TR, 1), (310, 160, 1262, 1852), [(596, 836, 746, 876), (764, 842, 930, 880)], .95, 1.08),
     ('javpapan', f(JV, 1), (265, 0, 1345, 1920), [], .95, 1.08), ('javgelas', f(JV, 5), (90, 0, 1170, 1920), [], 1, 1.06), ('ndesodahan', f(ND, 1), (230, 0, 1310, 1920), [], .95, 1.08), ('ndesokebun', f(ND, 4), (60, 0, 1140, 1920), [], .92, 1.1),
     ('tamtunggul', f(TM, 2), (200, 200, 1010, 1640), [], .92, 1.1), ('tamlogo', f(TM, 1), (290, 170, 1030, 910), [], 1, 1.06), ('yantotumpuk', f(YT, 2), (120, 430, 958, 1920), [], 1, 1.06), ('yantodaging', f(YT, 4), (215, 130, 1149, 1790), [], 1, 1.12),
     ('andrimalam', f(AN, 1), (400, 480, 1600, 1380), [(1344, 694, 1482, 744), (1094, 752, 1140, 788)], .72, 1.12), ('nartobesar', f(NR, 1), (240, 0, 1320, 1920), [], .95, 1.08), ('nartodahan', f(NR, 3), (362, 690, 1002, 1170), [], .95, 1.08),
     ('losotumpuk', K + 'kurasi_b/frame/loso_v01_t0.95.png', (0, 60, 360, 600), [], .92, 1.12), ('darpapan', K + 'kurasi_a/darsono_v03_t1.6.png', (60, 0, 540, 360), [], .95, 1.1), ('darkotak', K + 'kurasi_a/darsono_v02_t0.2.png', (0, 60, 360, 540), [], .95, 1.1)]
for n, p, (x0, y0, x1, y1), T, g, j in A:
    im = cv2.imread(p, cv2.IMREAD_COLOR)      # imread sudah menerapkan arah EXIF
    if im is None: print('TIDAK ADA', p); continue
    if T:
        m = np.zeros(im.shape[:2], 'uint8')
        for a, b, c, d in T: m[b:d, a:c] = 255
        im = cv2.inpaint(im, m, 7, cv2.INPAINT_TELEA)
    q = im[y0:y1, x0:x1]; h, w = q.shape[:2]
    if g != 1: q = (255 * (q / 255.) ** g).astype('uint8')
    if j != 1: v = cv2.cvtColor(q, cv2.COLOR_BGR2HSV).astype('float32'); v[..., 1] = np.clip(v[..., 1] * j, 0, 255); q = cv2.cvtColor(v.astype('uint8'), cv2.COLOR_HSV2BGR)
    s = 1.0 if min(w, h) >= 600 else 1.9
    if s != 1: q = cv2.resize(q, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4); q = cv2.addWeighted(q, 1.45, cv2.GaussianBlur(q, (0, 0), 1.8), -.45, 0)
    cv2.imwrite(f'{O}{n}.jpg', q, [cv2.IMWRITE_JPEG_QUALITY, 93]); 
F = sorted(os.listdir(O)); S = np.zeros((3 * 330, 10 * 236, 3), 'uint8'); i = 0
for x in F:
    if not x.endswith('.jpg'): continue
    q = cv2.imread(O + x); k = min(232 / q.shape[1], 300 / q.shape[0]); q = cv2.resize(q, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); r, c = divmod(i, 10); S[r * 330 + 24:r * 330 + 24 + q.shape[0], c * 236:c * 236 + q.shape[1]] = q; cv2.putText(S, x[:-4], (c * 236 + 2, r * 330 + 17), 0, .5, (255, 255, 255), 1); i += 1
cv2.imwrite(B + 'karanganyar1/lihat.jpg', S, [cv2.IMWRITE_JPEG_QUALITY, 88]); print(i, 'foto')
