# UMKM Sarijadi dan Sukarasa

**Laporan hasil temuan Statistika Big Data 2026**  
S1 Sains Data, Sekolah Teknologi dan Informasi, Universitas Logistik dan Bisnis Internasional, Bandung

Abdul Aziz (184240006), Farhat Chandra Permana (184240007), Nadine Assyra (184240030), dan Thia Nadela (184240031)  
Dosen pembimbing — Fatia Amalia Maresti, S.Si., M.Si.

**Capstone Project 2**  
Sistem Cerdas Rekomendasi Peluang Bisnis dan Evaluasi UMKM Berbasis Clustering dan Analisis Sentimen Ulasan Google Maps di Kelurahan Sarijadi dan Sukarasa, Kota Bandung

Penelitian utama dengan data Capstone Project 2 kelompok.

## Ringkasan

Apakah komentar tentang menunggu lebih sering muncul pada bintang rendah di lokasi penelitian Capstone?

Dari **14.849 ulasan**, penyebutan waktu tunggu muncul pada **12,78%** ulasan bintang 1–2 dan **1,17%** ulasan bintang 4–5. Korpus bersih memuat 13.716 teks. Pada 2.677 teks uji, regresi logistik dengan parameter hasil validasi memperoleh akurasi 96,04% dan F1 makro 0,862. Model mendeteksi 156 dari 228 ulasan negatif. Catat waktu dari pesanan masuk hingga selesai pada jam sibuk. Uji pemberian estimasi kepada pelanggan.

### Cakupan evaluasi mutu

Tim menilai apakah sistem dapat membantu pengelola memilih ulasan untuk dibaca lebih dahulu. Kami menggunakan tiga standar dan dua spesifikasi teknis secara selektif. Indikator dan kriteria pemeriksaan dipilih tim. Evaluasi ini belum membuktikan kesesuaian penuh atau sertifikasi.

| Acuan | Fokus | Pemeriksaan |
|---|---|---|
| [ISO/IEC 5259-2:2024](https://www.iso.org/standard/81860.html) | Mutu data | Ukur kelengkapan enam kolom, format, pengulangan, kecocokan label, dan cakupan wilayah. |
| [ISO/IEC TS 4213:2022](https://www.iso.org/standard/79799.html) | Klasifikasi sentimen | Hitung ulang prediksi dan matriks dua kelas, akurasi, presisi, recall dan F1. |
| [ISO/IEC 25059:2023](https://www.iso.org/standard/80655.html) | Mutu sistem AI | Bandingkan pemisahan, konsistensi topik, koherensi dan keragaman. Periksa kesalahan sentimen. |
| [ISO/IEC TS 25058:2024](https://www.iso.org/standard/82570.html) | Proses evaluasi AI | Hubungkan tujuan, data uji, metode, kriteria proyek, hasil dan keputusan dalam matriks evaluasi. |
| [ISO/IEC 25010:2023](https://www.iso.org/standard/25010) | Mutu aplikasi | Petakan fungsi, waktu respons, ketahanan dan batas pengujian aplikasi ke sembilan karakteristik. |

[Unduh matriks delapan keputusan](matriks_evaluasi.csv) atau [buka laporan Word](Laporan_Tugas_Besar_SBD_2026_UMKM.docx).

## 1. Sumber dan eksplorasi

Data kajian **UMKM Sarijadi dan Sukarasa** berasal dari [Google Maps dan arsip Capstone 2](https://www.google.com/maps/). Cakupan waktu — 15 Des 2022 hingga 14 Des 2026 (perkiraan). Kelompok mencocokkan ulasan dengan data mentah dan daftar lokasi Capstone. Dari 42.932 catatan awal, 14.973 teks lolos filter proyek. Sebanyak 14.849 memiliki bintang dan tanggal. Kolom source mengarah ke pencarian tiap lokasi di Google Maps. Tanggal berasal dari konversi waktu relatif.

[Dokumentasi dan tautan sumber asli](sumber.md) memuat aturan seleksi. [Data ulasan](reviews.csv) memiliki enam kolom, yakni teks, bintang, tanggal, objek, wilayah, dan sumber. Teks bebas dapat mengandung informasi pribadi. Nama akun tidak dipakai sebagai fitur. Untuk penyajian publik, gunakan hasil agregat dan batasi penyebaran kutipan.

| Bintang | Ulasan | Persentase |
| --- | ---: | ---: |
| 1 | 981 | 6,61% |
| 2 | 193 | 1,30% |
| 3 | 343 | 2,31% |
| 4 | 846 | 5,70% |
| 5 | 12.486 | 84,09% |

Median panjang teks mencapai 10 kata dan persentil ke-90 sebesar 34 kata. Tidak ada teks kosong. Sebanyak 566 baris mengulang teks yang sama persis setelah kemunculan pertama. Angka ini berlaku pada salinan yang sudah melewati seleksi awal sumber.

![Distribusi bintang dan panjang ulasan](gambar/eda.png)

### Penyebutan waktu tunggu

| Bintang | Penyebutan | Ulasan | Persentase |
| --- | ---: | ---: | ---: |
| 1–2 | 150 | 1.174 | 12,78% |
| 4–5 | 156 | 13.332 | 1,17% |

Kata “menunggu”, “nunggu” dan “tunggu” beserta bentuk berakhiran “nya” mengindikasikan pengalaman menanti. Jumlah absolut pada bintang tinggi hampir sama dengan bintang rendah. Perbedaannya terlihat setelah membagi dengan ukuran masing-masing kelompok. Penjual dapat memakai temuan ini untuk menentukan jam observasi dan mencatat waktu penyelesaian pesanan.

Analisis menghitung satu kecocokan maksimum per baris awal. Pemeriksaan dilakukan secara eksploratif tanpa pengujian kausal. Rumus pencarian tersedia pada bagian 1 notebook. Label bintang 3 tidak masuk perbandingan kedua kelompok ini.

**Cakupan.** Sarijadi menyumbang 14.766 ulasan, sedangkan Sukarasa hanya 83. Basis 609 tempat juga memuat rumah sakit dan apotek. Status UMKM perlu verifikasi per lokasi. Hindari pemeringkatan kelurahan.

### Kelengkapan dan keterwakilan data

Seluruh 14.849 baris memiliki enam kolom terisi serta format tanggal, bintang, wilayah, dan awalan tautan yang sesuai. Terdapat 566 pengulangan teks persis sebelum pembersihan. Pada 13.716 baris bersih, seluruh label dan partisi cocok dengan aturan bintang. Hanya 83 ulasan awal (0,56%) berasal dari Sukarasa. Pemeriksaan format tidak memverifikasi tanggal kunjungan, isi ulasan atau status UMKM. [Rincian pemeriksaan](hasil_iso.json).

## 2. Prapemrosesan dan label

Bintang 1–2 menjadi proksi negatif, 4–5 positif. Bintang 3 tetap tersedia untuk pemetaan topik. Ketiga kategori menggambarkan penilaian pengguna yang bisa berbeda dari makna tiap kalimat. Belum ada anotasi sentimen independen.

Skenario A menyamakan huruf, membersihkan tautan serta token kontak, memadatkan pengulangan huruf dan menormalkan singkatan. Skenario B menghapus kata fungsi dan mengembalikan kata ke bentuk dasar dengan Sastrawi. Negasi seperti “tidak” dan “belum” tetap dipertahankan. Penghapusan angka atau emoji dapat menghilangkan konteks.

Kelompok dengan bentuk dasar sama tetapi label bertentangan menyumbang 231 baris. Seluruh kelompok konflik dikeluarkan. Penghapusan duplikat dengan label yang sama menyisihkan 902 baris. Korpus bersih mencakup 1.145 negatif, 330 tengah dan 12.241 positif. Penyaringan ini mengurangi keterwakilan teks pendek yang ambigu dan dapat membuat pengujian lebih mudah.

## 3. Fitur dan rancangan eksperimen

Unit pemisahan adalah **lokasi Google Maps**. Setiap lokasi diwakili oleh URL pencarian pada kolom source. Beberapa URL dapat merujuk pada usaha yang sama. Kelompok yang sama tidak muncul bersamaan di latih dan uji, termasuk di tiap lipatan validasi. Sebanyak **10.709** teks masuk bagian latih dan **2.677** teks masuk bagian uji. Model hanya menerima teks. Nilai bintang menentukan target dan tidak masuk sebagai prediktor. [Jejak setiap partisi](audit.csv) mencantumkan nomor rekaman mulai 1 tanpa baris judul.

BoW menghitung kemunculan kata, sedangkan TF-IDF memberi bobot lebih rendah pada kata umum. Keduanya membangun kosakata dalam lipatan latih. TF-IDF pada seluruh bagian latih memiliki 6.159 fitur sebelum penyaringan lanjutan dan 4.981 sesudahnya. MiniLM multibahasa membentuk 384 fitur per kalimat. Bobot pralatih tetap dan tidak dilatih menggunakan label korpus ini. Teks panjang dapat terpotong sesuai batas encoder.

## 4. Regresi logistik dan evaluasi

Karena Capstone memakai IndoBERT, kelompok menggunakan regresi logistik sesuai bagian 4 pedoman. Skor berasal dari fungsi sigmoid atas penjumlahan fitur berbobot dengan ambang keputusan 0,5. Pembandingan utama mempertahankan representasi MiniLM yang sama untuk mengisolasi perubahan parameter regresi. BoW dan TF-IDF berperan sebagai pembanding leksikal.

### Validasi silang pada data latih

| Skenario | F1 latih | F1 validasi | Simpangan | Celah |
| --- | ---: | ---: | ---: | ---: |
| Mayoritas | 0,478 | 0,478 | 0,000 | -0,000 |
| BoW | 0,965 | 0,855 | 0,016 | 0,110 |
| TF-IDF | 0,853 | 0,798 | 0,014 | 0,056 |
| TF-IDF + akar | 0,856 | 0,795 | 0,016 | 0,061 |
| MiniLM dasar | 0,854 | 0,837 | 0,009 | 0,018 |
| MiniLM tuning | 0,872 | 0,851 | 0,010 | 0,021 |

Simpangan mengukur variasi F1 makro pada empat lipatan. Celah adalah skor latih rata-rata dikurangi skor validasi. Nilai validasi tertinggi berasal dari **BoW**. Perubahan stopword dan stemming menggeser F1 validasi TF-IDF sebesar -0,23 poin. Kedua perubahan berlangsung bersama sehingga pengaruh masing-masing belum terpisah.

Model dasar memakai C = 1 dan bobot seragam. Pipeline GridSearchCV menguji tujuh nilai C dari 0,1 hingga 100 dengan dua skema bobot kelas. Nilai C lebih kecil memperkuat regularisasi. Di antara kandidat yang berada dalam satu galat baku dari nilai validasi maksimum, aturan seleksi mengutamakan celah nonnegatif kecil lalu C terkecil. Hasilnya **C = 3 dan bobot seragam**. Lihat [14 konfigurasi validasi](validasi.csv).

### Hasil pada partisi uji

| Skenario | Akurasi | Presisi makro | Recall makro | F1 makro |
| --- | ---: | ---: | ---: | ---: |
| Mayoritas | 91,48% | 45,74% | 50,00% | 47,78% |
| Dasar | 96,08% | 90,47% | 82,74% | 86,10% |
| Tuning | 96,04% | 89,61% | 83,52% | 86,25% |

Makro berarti setiap kelas mempunyai bobot sama dalam perataan. Akurasi mengukur bagian prediksi yang benar. Presisi mengukur seberapa sering prediksi suatu kelas benar. Recall mengukur bagian kelas aktual yang terdeteksi. F1 merangkum presisi dan recall melalui rerata harmonik per kelas.

| Kelas aktual | Jumlah | Presisi | Recall | F1 |
| --- | ---: | ---: | ---: | ---: |
| Negatif | 228 | 82,11% | 68,42% | 74,64% |
| Positif | 2.449 | 97,10% | 98,61% | 97,85% |

### Matriks kebingungan model hasil penyetelan

| Kelas aktual | Prediksi negatif | Prediksi positif |
| --- | ---: | ---: |
| Negatif | 156 | 72 |
| Positif | 34 | 2.415 |

![Perbandingan prediksi model mayoritas, dasar, dan tuning](gambar/matriks.png)

Jumlah ulasan negatif yang luput turun dari 76 menjadi 72, sementara ulasan positif yang salah ditandai naik dari 29 menjadi 34. Kenaikan F1 makro sangat kecil dan akurasi sedikit turun. Untuk peninjauan keluhan, empat kasus tambahan perlu ditimbang terhadap lima peringatan tambahan.

F1 makro berubah **+0,14 poin**. Bootstrap berpasangan 1.200 kali pada unit lokasi Google Maps menghasilkan interval persentil 95% untuk perubahan dari -1,18 hingga 1,15 poin. Rentang ini mencakup nol, sehingga bukti keunggulan salah satu konfigurasi masih lemah. Interval F1 model tuning sebesar 0,827 hingga 0,881 hanya mencerminkan variasi sampel uji dengan model tetap.

F1 latih penuh sebesar 0,870 dan F1 uji 0,862 menghasilkan celah +0,73 poin. Celah latih dan uji kecil serta F1 melampaui mayoritas. Uji pada periode baru tetap diperlukan. Ambang lima poin adalah tanda untuk pemeriksaan, tanpa jaminan bebas overfitting atau underfitting.



### Acuan ISO untuk pengukuran kinerja klasifikasi

Kami meninjau hasil regresi logistik dengan merujuk pada definisi akurasi, matriks kebingungan, F1, presisi dan recall dalam ISO/IEC TS 4213:2022, bagian 3.2.6–3.2.10. Pemeriksaan ini terbatas pada metrik klasifikasi sentimen. Kesesuaian penuh belum dinilai dan tidak ada bukti sertifikasi ISO. Hasil ini juga tidak menilai mutu pengelompokan topik atau rekomendasi usaha.

Dengan bobot model dan vektor teks tersimpan, kami menghitung ulang 2.677 prediksi pada ambang 0,5. Seluruh prediksi cocok dengan catatan audit. Sebanyak 2.571 prediksi sesuai dengan kelas bintang (96,04%). Model mengenali 156 dari 228 ulasan berbintang 1–2 (recall 68,42%) dan melewatkan 72 ulasan. Akurasi keseluruhan yang tinggi perlu dibaca bersama recall karena 2.449 teks uji berbintang 4–5.

Tidak ada URL lokasi yang sama di antara 466 lokasi latih dan 119 lokasi uji berdasarkan kolom source. Hanya 12 teks uji berasal dari Sukarasa dan satu di antaranya berbintang 1–2. Tambah sampel Sukarasa dan minta penilai independen menandai sentimen dari isi teks sebelum membandingkan kinerja antarwilayah. Langkah ini merupakan rekomendasi proyek.

Untuk mengulang pemeriksaan, jalankan `python periksa_metrik.py` dari folder proyek. Skrip memeriksa label, lokasi dan metrik dari reviews.csv, audit.csv, vektor.npz, parameter.npz dan hasil.json. Skrip memakai vektor yang tersimpan tanpa menjalankan ulang encoder atau melatih model.

Rujukan [ISO/IEC TS 4213:2022](https://www.iso.org/standard/79799.html) dan [pratinjau definisi metrik](https://cdn.standards.iteh.ai/samples/79799/8516635b3195413a8035d42b90157014/ISO-IEC-TS-4213-2022.pdf#page=8).

### Pengaruh ambang keputusan terhadap deteksi ulasan negatif

Untuk mengukur pengaruh pembagian data, kami mengulangi validasi lima lipatan sebanyak lima kali pada 10.709 ulasan latih. Setiap putaran memisahkan lokasi berdasarkan URL. Dengan C = 3 dan ambang 0,50, rerata F1 makro latih mencapai 87,08% dan validasi 84,65%. Selisih rata-rata 2,43 poin persentase belum menunjukkan overfitting berat yang konsisten. Empat dari 25 lipatan memiliki selisih di atas lima poin. Batas ini hanya penanda untuk pemeriksaan.

Pada setiap lipatan, kami menggunakan skor kelas negatif dari model yang belum melihat lokasi validasi. Ambang yang lebih rendah membuat lebih banyak ulasan masuk ke daftar yang harus diperiksa. Setiap lipatan mendapat bobot yang sama dalam perhitungan rata-rata.

| Ambang negatif | F1 makro | Recall negatif | Presisi negatif |
| ---: | ---: | ---: | ---: |
| 0,50 | 84,65% | 65,04% | 80,03% |
| 0,45 | 85,29% | 68,44% | 78,21% |
| 0,40 | 85,66% | 71,42% | 76,27% |
| 0,35 | 85,74% | 74,51% | 73,48% |
| 0,30 | 85,26% | 77,05% | 69,81% |

Dari lima ambang, 0,35 memberi F1 makro validasi tertinggi. Dibandingkan dengan 0,50, recall negatif naik 9,48 poin persentase dan presisi turun 6,55 poin berdasarkan angka sebelum pembulatan. Artinya, lebih banyak keluhan ditemukan dan lebih banyak ulasan positif ikut ditandai. Aplikasi tetap menggunakan 0,50. Sebelum mengubahnya, ukur beban pemeriksaan tambahan dan uji pada ulasan baru yang dinilai secara independen.

Parameter C telah dipilih pada bagian latih yang sama dan kelima putaran memakai kembali ulasan yang sama. Hasil ini bersifat eksploratif. Hanya ambang 0,50 yang dievaluasi pada data uji akhir.

[Rincian per lipatan](hasil_generalisasi.json) dan [hasil lima ambang](hasil_ambang.json) dapat direproduksi melalui bagian 6.5 notebook.

## 5. Topik ulasan

BERTopic menggunakan vektor MiniLM ternormalisasi dan K-Means tanpa reduksi dimensi. Jumlah 8 kelompok ditetapkan untuk memudahkan peninjauan. Setiap ulasan memperoleh topik terdekat. Kata khas berasal dari c-TF-IDF pada gabungan teks di setiap kelompok. Label mengikuti tinjauan kata dominan dan contoh dekat pusat. Tahap deskriptif ini memakai seluruh korpus bersih sesudah evaluasi dan tidak memasok fitur bagi regresi.

**Waktu tunggu dan kendala layanan** memuat 794 ulasan berbintang rendah dari 1.649 teks (48,15%). Kata “dokter” dan “perawat” pada satu topik menunjukkan bahwa basis lokasi juga memuat layanan kesehatan. Hasil lintas sektor dapat tercampur. Temuan tentang waktu tunggu sebaiknya diperiksa kembali per jenis usaha sebelum dipakai sebagai dasar rekomendasi lokasi.

Silhouette 0,068 pada 2.000 teks menunjukkan kelompok bertumpang tindih. Jumlah topik merupakan keputusan eksploratif. Topik membantu mencari contoh untuk dibaca dan tidak menetapkan penyebab keluhan.

![Komposisi tiap topik menurut label bintang](gambar/topik.png)

### T0 — Rasa dan menu utama

**2.412 teks** dengan 201 negatif, 92 tengah dan 2.119 positif. Kata kunci dominan meliputi *enak, ayam, nasi, tidak, makan, tapi*.

> “Citra rasa Sunda banget, smua menu enak, mantab”  
> Rekaman 12.951 dalam data ulasan.

### T1 — Makanan dan suasana

**1.927 teks** dengan 15 negatif, 26 tengah dan 1.886 positif. Kata kunci dominan meliputi *makanan, enak, makanannya, makanannya enak, makanan enak, makan*.

> “Makanan enak..pelayanan oke..tempat nyaman..”  
> Rekaman 6.812 dalam data ulasan.

### T2 — Pujian singkat lintas jasa

**1.865 teks** dengan 57 negatif, 41 tengah dan 1.767 positif. Kata kunci dominan meliputi *mantap, ngetour, enak, seru, trip, lagi*.

> “Enak banget sambelnya nampol”  
> Rekaman 13.103 dalam data ulasan.

### T3 — Interaksi dengan tenaga kesehatan

**1.819 teks** dengan 13 negatif, 3 tengah dan 1.803 positif. Kata kunci dominan meliputi *dokter, dokternya, baik, ramah, gigi, sangat*.

> “Dokter yang sangat rekomen.. baik dan sabar. kemudian tempat praktek nya nyaman dan bersih.. thanks Dok...”  
> Rekaman 3.796 dalam data ulasan.

### T4 — Waktu tunggu dan kendala layanan

**1.649 teks** dengan 794 negatif, 130 tengah dan 725 positif. Kata kunci dominan meliputi *tidak, lama, jam, tapi, mau, nunggu*.

> “sorry banget tapi uda pesen lama bangetttttt ternyata sama kasirnya ga di acc pesenannya, mana uang nya ga balik, kalo balik si mening cabut cari makanan lain:(”  
> Rekaman 8.459 dalam data ulasan.

### T5 — Keramahan petugas

**1.529 teks** dengan 20 negatif, 7 tengah dan 1.502 positif. Kata kunci dominan meliputi *pelayanan, pelayanannya, ramah, bagus, sangat, cepat*.

> “Bagus,,,,,pelayanan ramah,,,cepat dan memuaskan”  
> Rekaman 1.205 dalam data ulasan.

### T6 — Kenyamanan tempat

**1.260 teks** dengan 1 negatif, 8 tengah dan 1.251 positif. Kata kunci dominan meliputi *nyaman, tempatnya, tempat, buat, bersih, cozy*.

> “tempatnya bersih nyaman buat nunggu juga recomend bgttt🤍 …”  
> Rekaman 1.858 dalam data ulasan.

### T7 — Harga dan kebersihan

**1.255 teks** dengan 44 negatif, 23 tengah dan 1.188 positif. Kata kunci dominan meliputi *laundry, murah, harga, wangi, bersih, harganya*.

> “Rasanya enak, kemasan rapi & harga terjangkau.”  
> Rekaman 8.273 dalam data ulasan.

### Stabilitas, koherensi dan pemisahan kelompok

Dengan mengacu pada ISO/IEC 25059:2023, kami membandingkan tiga konfigurasi K-Means pada vektor MiniLM yang sama. Silhouette memakai sampel tetap 2.000 ulasan. Indeks lain menggunakan seluruh 13.716 teks. Adjusted Rand Index (ARI) merata-ratakan kesepakatan tiga pasang hasil dari seed 2026, 2027, dan 2028. Nilai 1 berarti pembagian teks identik.

| Kelompok | Silhouette | Davies–Bouldin | Calinski–Harabasz | ARI rata-rata |
|---|---:|---:|---:|---:|
| 6 | 0,0763 | 2,8854 | 826,97 | 0,9990 |
| 8 | 0,0684 | 3,0010 | 686,49 | 0,9875 |
| 10 | 0,0698 | 2,7834 | 590,36 | 0,8431 |

Enam kelompok memberi nilai silhouette, Calinski–Harabasz dan ARI tertinggi. Sepuluh kelompok memperoleh Davies–Bouldin terendah. Silhouette mendekati nol pada ketiga percobaan, sehingga batas kelompok masih tumpang tindih. Kami mempertahankan delapan topik di aplikasi untuk eksplorasi. Kandidat lain baru diuji pada tahap pengelompokan, tanpa memberi nama pada topik baru.

Pada delapan topik, koherensi C_v rata-rata mencapai **0,6700**. Kami memeriksa enam istilah teratas setiap topik dan memperlakukan satu ulasan sebagai satu jendela konteks. Keragaman sebesar **83,33%** berasal dari 40 istilah unik dalam 48 posisi. Hasil terendah terdapat pada pujian singkat lintas jasa (0,5568). Dua pembaca independen masih perlu menilai kecocokan label pada [80 ulasan sampel](lembar_topik.csv).

[Metode C_v](https://doi.org/10.1145/2684822.2685324), [ukuran pengelompokan](https://scikit-learn.org/stable/modules/clustering.html#clustering-performance-evaluation) dan [hasil setiap topik](hasil_topik.json) menjelaskan cara membaca indikator.

## 6. Antarmuka dan pengujian di luar korpus

Ketiga contoh berikut disusun untuk demonstrasi. Notebook memeriksa bahwa bentuk normal dan bentuk dasarnya tidak muncul pada korpus, termasuk data latih dan data uji. Aplikasi memakai koefisien regresi dan pusat K-Means dari notebook. Skor kelas belum dikalibrasi, sehingga nilainya tidak dapat dibaca sebagai jaminan kebenaran.

![Tangkapan layar prediksi aplikasi lokal](gambar/aplikasi.png)

**Contoh 1** — “Pesanan saya lama sekali, kasir tidak memberi kabar padahal sudah menunggu hampir satu jam.”  
Prediksi **negatif**, skor 97,74%. Topik *Waktu tunggu dan kendala layanan*.

**Contoh 2** — “Hasil jahitan rapi sekali dan petugasnya ramah saat membantu memilih kain.”  
Prediksi **positif**, skor 98,18%. Topik *Harga dan kebersihan*.

**Contoh 3** — “Tempatnya nyaman untuk makan siang, tetapi antrean kasir cukup lama.”  
Prediksi **positif**, skor 98,98%. Topik *Makanan dan suasana*.

Contoh kedua memuji jahitan, tetapi model memilih “Harga dan kebersihan”. Dalam contoh ketiga, pujian pada tempat makan menutupi keluhan antrean. Keduanya menunjukkan risiko memaksa satu topik dan satu polaritas pada ulasan dengan beberapa aspek.

### Mutu aplikasi Streamlit

Pada CPU lokal, median inferensi sebesar **9,457 ms** dan persentil ke-95 sebesar **11,634 ms**. Kami mengulang tiga contoh masing-masing sepuluh kali setelah pemanasan. Hasil 30 pengulangan konsisten. Waktu CPU kumulatif mencapai 0,578 detik dan memori proses pada akhir pengukuran sebesar 1464,9 MiB. Angka ini tidak mencakup waktu membuka halaman dan memuat model.

| Karakteristik | Cakupan | Bukti | Batas |
|---|---|---|---|
| Kesesuaian fungsional | Diuji sebagian | 7 halaman terbuka. Sentimen, topik, kata kunci dan skor 3 contoh sesuai dengan ekspor notebook dengan toleransi skor 0,0001. | Kecocokan memeriksa integrasi. Ketepatan label memerlukan penilaian terpisah. |
| Efisiensi kinerja | Diuji sebagian | 30 inferensi CPU setelah pemanasan. Waktu, penggunaan CPU dan memori proses tercatat. | Waktu respons browser, beban serentak dan puncak memori belum diukur. |
| Kompatibilitas | Diuji sebagian | 4 kombinasi mesin peramban dan ukuran layar membuka Mutu ISO, mengubah jumlah kelompok dan membuka bagian Aplikasi. | Belum ada pengujian di perangkat fisik lain atau pengujian koeksistensi dengan sistem eksternal. |
| Kemampuan interaksi | Diuji sebagian | Tombol Bersihkan menghapus masukan dan prediksi pada 3 percobaan. Kelima bagian evaluasi dapat dipilih. | Kemudahan pakai dan aksesibilitas perlu ditinjau oleh pengguna yang beragam. |
| Keandalan | Diuji sebagian | 30 dari 30 prediksi berulang konsisten dan masukan tanpa isi menerima peringatan. | Ketahanan jangka panjang, ketersediaan layanan dan pemulihan dari gangguan belum diuji. |
| Keamanan | Diuji sebagian | 4 masukan tanpa isi yang dapat dianalisis ditolak. Email, nama akun dan tautan sintetis dihapus saat normalisasi. | Cakupan hanya validasi masukan. Teks asli tetap ada di sesi. Hindari data pribadi. Belum ada audit keamanan. |
| Kemudahan pemeliharaan | Bukti pendukung | Skrip terpisah menjalankan ulang pengujian dan membandingkan keluaran aplikasi dengan arsip notebook. | Kemudahan perubahan kode dan waktu perbaikan belum diukur. |
| Fleksibilitas | Bukti pendukung | Aplikasi menerima satu teks di luar korpus dan menghasilkan label dan skor konsisten pada variasi kapital dan spasi. | Uji ini belum menilai migrasi sistem, pergantian model, atau penggunaan korpus lain. |
| Keselamatan | Diuji sebagian | Peringatan agar pengguna memeriksa konteks sebelum membuat keputusan usaha muncul pada ketiga prediksi. | Efektivitas pencegahan salah tafsir dan dampak rekomendasi belum diuji di lapangan. |

### Keputusan penggunaan

Kami menelusuri tujuan, kriteria, metode, hasil dan tindak lanjut dengan mengacu pada ISO/IEC TS 25058:2024. [Matriks evaluasi](matriks_evaluasi.csv) menghubungkan delapan keputusan dengan berkas buktinya. Gunakan sistem untuk membantu memilih ulasan yang perlu dibaca. Periksa juga sebagian prediksi positif karena 72 dari 228 ulasan berbintang rendah terlewat. Pengelola perlu memvalidasi pengalaman di lapangan sebelum menilai gerai atau mengusulkan lokasi usaha.

[Bukti aplikasi](hasil_aplikasi.json) memuat rincian pengujian. Pilih **Mutu ISO** di Streamlit untuk membandingkan konfigurasi kelompok dan meninjau bukti tiap karakteristik.

## 7. Kesimpulan dan rekomendasi

Selisih proporsi penyebutan waktu tunggu pada ulasan bintang rendah dibandingkan bintang tinggi mencapai **+11,61 poin**. Hasil ini memberi prioritas untuk verifikasi lapangan. Catat waktu dari pesanan masuk hingga selesai pada jam sibuk. Uji pemberian estimasi kepada pelanggan.

Pilih usaha sejenis yang sudah terverifikasi di kedua kelurahan. Bandingkan median waktu tunggu per jam sebelum dan sesudah uji coba. Tambah sampel Sukarasa sebelum menilai peluang usaha.

Periksa juga sebagian prediksi positif agar keluhan yang terlewat tetap terdeteksi. Gunakan dua anotator untuk kalimat ambigu, selesaikan perbedaan melalui diskusi dan evaluasi kembali model pada periode yang lebih baru.

### Persiapan tanya jawab

**Zona mana yang paling menjanjikan?**  
Analisis ini hanya mengukur isi ulasan. Informasi kapasitas, pesaing dan kebutuhan konsumen harus diuji dengan data spasial Capstone serta survei. Sampel Sukarasa perlu ditambah sebelum membandingkan kedua kelurahan.

**Mengapa membandingkan dengan tebakan mayoritas?**  
Tebakan konstan pada data ini sudah benar pada 91,48% teks uji, tetapi mengabaikan satu kelas. F1 makronya 0,478. Inilah alasan untuk melaporkan recall kedua kelas.

**Mengapa contoh baru bisa salah topik?**  
K-Means selalu memilih kelompok terdekat, termasuk saat semua pusat kurang cocok. Teks dengan lebih dari satu maksud atau kosakata yang jarang muncul tetap membutuhkan pembacaan manusia.

### Rujukan dan replikasi

- Ahmad Mugiar Sujan. *Tugas Besar Statistika Big Data*, S1 Sains Data ULBI, 2026, bagian 3–8.
- [Sumber dataset dan metode pemilihan baris](sumber.md). [Berkas data](reviews.csv).
- [MiniLM multibahasa](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) untuk embedding kalimat.
- [Algoritma BERTopic](https://maartengr.github.io/BERTopic/algorithm/algorithm.html) dan [pengelompokan K-Means](https://maartengr.github.io/BERTopic/getting_started/clustering/clustering.html).
- [Notebook dan keluaran lengkap](analisis.ipynb), [ringkasan numerik dan versi pustaka](hasil.json), [petunjuk menjalankan aplikasi](PETUNJUK.md).
