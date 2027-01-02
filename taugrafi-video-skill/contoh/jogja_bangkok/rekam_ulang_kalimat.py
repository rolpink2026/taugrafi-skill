import sys,os,json; A='/home/user/taugrafi-skill/taugrafi-video-skill/alat'; sys.path.insert(0,A); sys.argv=['x']; import tts as T
F=json.load(open(A+'/suara_profil.json'))['profil']['citra_cerita_teman']['final']; os.environ['CARTESIA_SPEED']='1.0'
t='Mulai Januari, dua ribu dua puluh tujuh, dari Johor nggak ada lagi kereta langsung ke perbatasan Thailand.'
T.cartesia_profil(os.environ['CARTESIA_API_KEY_LIMA'],F,t,'vo/8_malaysia_s1_raw.wav'); T.potong('vo/8_malaysia_s1_raw.wav','vo/8_malaysia_s1.wav',44100); print('durasi',round(T.dur('vo/8_malaysia_s1.wav'),2))
