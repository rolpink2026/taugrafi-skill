"""fakta.json Madiun: tiap tulisan berangka/bertanggal di layar -> sumbernya (dari riset + cek silang 25 Des 2026)"""
import json
IDN='https://jatim.idntimes.com/travel/destination/6-tempat-berburu-durian-di-madiun-lagi-rame-banget-c1c2-00-8z7t4-7s9k6f (14 Feb 2026)'; ANT='https://www.antaranews.com/berita/5916655/durian-kawuk-raja-komoditas-andalan-kabupaten-madiun (12 Des 2026)'; JTV='https://jtvmadiun.com/?p=18508 (16 Des 2026)'; DJ='https://dgip.go.id/index.php/berita-resmi/2737/download (Berita Resmi IG, 4 Mei 2026)'
JP='https://www.jawapos.com/wisata-dan-kuliner/2001210093/belanja-durian-di-pasar-pagotan-madiun-borongan-lebih-miring (21 Jan 2020)'; TIM='https://timesindonesia.co.id/kuliner/255034/festival-durian-kabupaten-madiun-benu-buloe-terkesan-durian-rasa-mint (Mar 2020)'
R='riset web 25-12-2026, lihat layar'
def t(nama,la,lo,layar): return dict(nama=nama,koordinat=[la,lo],rating=None,ulasan=None,jam={},perkiraan=True,sumber=R,layar=layar)
T=[t('Durian Kenzie',-7.6301819,111.5182271,{'Utuh & kupas':IDN}),
 t('Pasar durian Pagotan',-7.7048837,111.5371775,{'KEC. GEGER · 10 KM DARI ALUN-ALUN':'OSRM/OpenStreetMap: Alun-alun Madiun ke Pasar Pagotan 10,3 km','KE SELATAN 10 KILO':'OSRM/OpenStreetMap 10,3 km','LAPORAN TERAKHIR: FEB 2024':'Antara Foto 4 Feb 2024 (cuplikan pencarian); tidak ketemu berita tiga musim terakhir','DEKAT REL LORI TEBU!':JP,'SUBUH PALING PAS!':JP}),
 t('Petani Kawuk Raja, Segulung',-7.7403508,111.6001006,{'SERTIFIKAT DISERAHKAN 7 DES 2026':ANT,'HARGA DES 2026 · KATA JTV MADIUN':JTV,'RP65–85 RIBU PER KILO':JTV,'DI KAMUS: BIAWAK BESAR?!':'https://kbbi.web.id/kawuk (KBBI)','CEK TIGA INI':DJ}),
 t('Pak Win & Kebun Organik',-7.745604,111.605246,{'NGGAK ENAK? BOLEH TUKAR!':IDN}),
 t('Desa Tileng',-7.77121,111.61248,{'LOMBA DURIAN TILENG · MARET 2020':TIM}),
 t('Pak Parmin & Mbah Kliwon, Suluk',-7.7832875,111.588703,{'SEJAK 1985!':'Jawa Pos 2020; VIVA Jan 2016','DULU: BURUH PANJAT DURIAN':'Jawa Pos 2020; VIVA Jan 2016'}),
 t('Kebun warga Bodag',-7.7296331,111.6382857,{'CERITA TAHUN 2020 · JAWA POS':'Jawa Pos, 16 Feb 2020: penjual tidak pasang plang karena takut digeruduk, stok sudah menipis'}),
 t('Kebun Kembang Kuning, Bolo',-7.7216258,111.6457857,{'Senin–Sabtu 09.30':IDN,'BUKA 09.30':IDN+' (Minggu 09.45)'})]
T[-1]['jam']={'Senin–Sabtu':'09.30–17.00','Minggu':'09.45–18.00'}
json.dump(dict(dibaca='25 Desember 2026',tempat=T),open('fakta.json','w'),ensure_ascii=False,indent=1); print(len(T))
