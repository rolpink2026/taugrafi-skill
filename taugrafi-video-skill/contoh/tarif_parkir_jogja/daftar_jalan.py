"""Daftar jalan dari tulisan user (sama dengan detikJogja 31-12-2026, mengutip Dishub Kota Jogja), dengan nama yang dipakai di peta."""
K = {
'tugu': "Pangeran Diponegoro|Jendral Sudirman|Kyai Mojo|Magelang|Pakuningratan|Kranggan|Poncowinatan|Asemgede|AM Sangaji|Tentara Rakyat Mataram|Tentara Pelajar|Bumijo|Dr. Sardjito|Dr. Wahidin|Gejayan|Laksda Adisucipto|C. Simanjuntak|Kahar Muzakir",
'kotabaru': "Abu Bakar Ali|Cik Ditiro|Yos Sudarso|FM Noto|Johar Nurhadi|Juadi|Ahmad Jazuli|Sunaryo|Lawu|Munggur",
'titiknol': "KH Ahmad Dahlan|Dagen|RE Martadinata|Wakhid Hasyim|Mayjend Sutoyo|MT Haryono|HOS Cokroaminoto|Kapten Tendean|Bhayangkara|DI Panjaitan|Suryowijayan|Bugisan|Bantul|Ngasem|Ibu Ruswo|Kemetiran|Namburan|Wiratama|Limaran|Mataram|Gajahmada|Hayam Wuruk|Lempuyangan|M. Suryotomo|Mas Suharto|Remujung|Sandiloto|Mojar|Tilarso",
'mandala': "Dr. Sutomo|Kusumanegara|Sultan Agung|Gedong Kuning|Cendana|Melati Wetan|M. Supeno|Kenari|Babaran|Ipda Tut Harsono|Veteran|Gambiran",
'beteng': "Brigjen Katamso|Parangtritis|Kolonel Sugiyono|Tamansiswa",
'tiga': "Atmosukarto|Sabirin|I Dewa Nyoman Oka|Krasak|Kusbini|Serma Taruna Ramli|Amri Yahya|S. Parman|Letjen Suprapto|Wijilan|Sugeng Jeroni|Patangpuluhan|Jagalan|Tukangan|Juminahan|Danurejan|Masjid Pakualaman|Kemasan|Ngeksigondo|Karanglo|Nyi Pembayun|Pandeyan|Pramuka|Imogiri Timur|Bintaran|Argo Lobang|Andong|Kapas|Balerejo|Glagahsari|Batikan|Tunjung|Lowanu"}
K = {k: v.split('|') for k, v in K.items()}
if __name__ == '__main__': print({k: len(v) for k, v in K.items()}, sum(map(len, K.values())))
