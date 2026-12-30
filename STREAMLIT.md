# Streamlit dan peta 3D

Ekstrak seluruh paket ke satu folder. Klik dua kali **BUKA_STREAMLIT.cmd** di Windows atau jalankan baris berikut dari terminal di folder yang sama.

~~~powershell
python mulai_streamlit.py
~~~

Peluncur ini membuka studi UMKM Sarijadi dan Sukarasa. Untuk berganti tema, gunakan peluncur di folder induk paket lengkap. Server hanya menerima koneksi dari komputer ini. Jika port 8501 sedang digunakan, peluncur mencari port lokal lain dan mencetak alamat yang dipilih. Biarkan terminal terbuka selama demo. Tekan Ctrl+C setelah selesai.

## Tujuh menu

| Menu | Kegunaan |
|---|---|
| **Ringkasan** | Lihat jumlah ulasan, bintang, dan penyebutan waktu tunggu. Buka **Tentang proyek dan sumber data** untuk rincian. |
| **Prediksi** | Pilih **Pesanan lama**, **Jahitan rapi**, atau **Antrean**. Sunting teks lalu tekan **Prediksi**. **Bersihkan** menghapus masukan dan hasilnya. |
| **Eksplorasi** | Cari kata, wilayah, tempat atau rentang bintang. Baca maksimal 300 hasil, unduh rekap bintang, dan bandingkan grafik di bawah tabel. **Atur ulang** mengembalikan semua filter. |
| **Peta 3D** | Gunakan **Putar 360°** atau **Jeda**, seret tampilan, dan pilih titik untuk membaca ulasan. Ubah susunan menjadi **Kemiripan teks**, **Bintang**, atau **Topik**. |
| **Topik** | Pilih tema untuk melihat kata kunci, contoh dan distribusi bintang. Bandingkan jumlah teks atau porsi bintang rendah. Buka sampel untuk membaca lebih banyak. |
| **Model** | Pilih metrik dan skenario matriks. Buka rincian untuk memeriksa validasi 25 pembagian, membandingkan fitur, mengunduh data validasi, atau melihat prediksi yang salah. |
| **Mutu ISO** | Bandingkan kinerja pengelompokan, sentimen, mutu data dan aplikasi, lalu telusuri keputusan evaluasi. |

### Pemeriksaan overfitting

F1 makro model akhir sebesar 86,97% pada data latih dan 86,25% pada data uji. Selisih dari skor sebelum pembulatan adalah 0,73 poin persentase. Tidak ada URL lokasi, teks ternormalisasi, atau vektor identik yang sama di kedua partisi.

Untuk melihat pengaruh pembagian lokasi, kami membagi ulang 10.709 teks latih menggunakan lima pengulangan dengan lima lipatan per pengulangan. Rata-rata F1 makro latih 87,08% dan validasi 84,65%. Empat dari 25 lipatan menghasilkan selisih lebih dari lima poin. Angka lima poin digunakan sebagai penanda internal. Lipatan memakai data yang sama secara berulang dan parameter sudah dipilih pada data latih ini.

Tidak ada tanda overfitting berat yang konsisten. Namun, 72 dari 228 ulasan uji bintang 1–2 terlewat. Sebelum pemisahan data, pembersihan mengeluarkan 231 baris dengan label bertentangan. Kinerja pada ulasan mentah dan periode baru masih perlu diperiksa.

Gunakan [hasil validasi ulang](hasil_generalisasi.json) untuk meninjau setiap lipatan. Untuk menghitung ulang dengan dependensi analisis lengkap, jalankan `python cek_generalisasi.py`. Skrip memakai bobot dan vektor yang sudah tersimpan dan tidak mengganti model aplikasi.

Di menu **Model → Lihat validasi di 25 pembagian data**, bandingkan lima ambang negatif. Pada validasi, ambang 0,35 meningkatkan recall negatif dari 65,04% menjadi 74,51%, tetapi menurunkan presisi dari 80,03% menjadi 73,48%. Aplikasi mempertahankan ambang 0,50. Untuk mengulang eksperimen pada data latih, jalankan `python evaluasi_ambang.py`. Hasil ada di [hasil_ambang.json](hasil_ambang.json).

## Menelusuri mutu proyek

Pilih salah satu dari lima bagian. Setiap bagian menyediakan tautan ke katalog ISO dan unduhan JSON dengan hasil pengukuran. Tim menetapkan kriteria untuk proyek kuliah. Evaluasi ini bersifat parsial dan tidak menyatakan sertifikasi.

| Bagian | Acuan | Langkah pemeriksaan |
|---|---|---|
| BERTopic | [ISO/IEC 25059:2023](https://www.iso.org/standard/80655.html) | Bandingkan 6, 8, dan 10 kelompok K-Means. Pilih salah satu dari delapan topik model untuk melihat koherensi dan kata kunci. Mengubah banyaknya kelompok hanya menampilkan pembanding. |
| Sentimen | [ISO/IEC TS 4213:2022](https://www.iso.org/standard/79799.html) | Ganti kelas sasaran untuk melihat jumlah ulasan yang terlewat dan perubahan recall. |
| Data | [ISO/IEC 5259-2:2024](https://www.iso.org/standard/81860.html) | Periksa kelengkapan, format, pelabelan, pengulangan, dan keterwakilan dua wilayah. |
| Aplikasi | [ISO/IEC 25010:2023](https://www.iso.org/standard/25010) | Pilih salah satu dari sembilan karakteristik untuk membaca bukti dan aspek yang masih perlu diuji. |
| Prosedur | [ISO/IEC TS 25058:2024](https://www.iso.org/standard/82570.html) | Cocokkan hasil dengan sasaran internal. Pilih satu dari delapan objek evaluasi untuk menelusuri bukti dan keputusan. Pilih **Unduh matriks keputusan** untuk menyimpan [matriks lengkap](matriks_evaluasi.csv). |

Untuk uji manual, dua penilai membuka **Penilaian oleh dua pembaca** di bagian BERTopic dan mengunduh lembar kosong lalu menyimpan masing-masing sebagai `penilai_a.csv` dan `penilai_b.csv` di folder proyek. Setiap penilai membaca kolom `text` di `reviews.csv` menurut nomor rekaman, mulai dari 1 tanpa menghitung judul kolom. Baca tanpa melihat bintang atau jawaban penilai lain. Isi 1 jika tema mewakili isi utama, 0 jika tidak, atau `ragu` untuk teks ambigu. Isi alasan singkat tanpa identitas pribadi. Simpan dengan format CSV UTF-8 dan pertahankan nama kolom. Buka ulang halaman Mutu ISO untuk melihat kesepakatan dan kappa Cohen setelah kedua lembar lengkap.

## Mengulang uji aplikasi

Gunakan Python yang sudah memasang dependensi aplikasi dan `psutil`. Jalankan dari folder UMKM. Uji memerlukan model MiniLM dan berkas hasil evaluasi dari paket ini. Simpan salinan `hasil_aplikasi.json` terlebih dahulu jika ingin membandingkan hasil lama.

~~~powershell
python uji_aplikasi.py
~~~

Streamlit AppTest memeriksa navigasi, filter Sukarasa, lima bagian evaluasi, tiga contoh, tombol Bersihkan, masukan yang harus ditolak, serta satu teks baru dan variasi penulisannya. Kecocokan contoh berarti sentimen, topik, dan kata kunci sama dengan ekspor notebook serta selisih skor absolut kurang dari 0,0001.

Waktu inferensi mencakup normalisasi, pembentukan vektor, klasifikasi, dan pemilihan topik pada CPU lokal. Tiga contoh bergantian selama sepuluh putaran setelah satu putaran pemanasan. Median dan persentil ke-95 dihitung dari 30 panggilan. RSS menunjukkan penggunaan memori proses pada akhir pengukuran. Waktu CPU adalah total waktu pemrosesan selama putaran uji. Hasil bergantung pada perangkat dan beban lokal, serta tidak mencakup pengunduhan, pemuatan model, atau waktu tampilan browser.

Untuk uji dua mesin peramban, gunakan `python uji_aplikasi.py --peramban` dengan Playwright, Chromium, dan Firefox yang telah tersedia. Uji membuka server sementara di komputer sendiri dan memeriksa halaman Mutu ISO pada dua ukuran layar simulasi. Tanpa opsi itu, hasil terbaru menandai pengujian peramban belum dilakukan. Pengujian otomatis tidak mengukur pengalaman pengguna nyata.

### Penyegaran seluruh bukti

Dari folder proyek lengkap dengan dependensi `requirements.txt`, jalankan urutan berikut. Ganti perintah ketiga dengan varian `--peramban` jika kedua mesin peramban sudah disiapkan. Perintah terakhir menyusun ulang delapan keputusan dari hasil pemeriksaan terbaru. Buka kembali **Mutu ISO → Prosedur** untuk memeriksa atau mengunduh hasilnya.

~~~powershell
python evaluasi_iso.py
python evaluasi_topik.py
python uji_aplikasi.py
python matriks_evaluasi.py
~~~

## Pemasangan pada komputer baru

Gunakan Python 3.12 hingga 3.14 dengan pustaka yang kompatibel. Aplikasi diuji dengan Python 3.14.5 dan Streamlit 1.68.0. Dari folder tempat berkas panduan ini berada, buat lingkungan dan pasang dependensi satu kali.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements_streamlit.txt
.\.venv\Scripts\python.exe mulai_streamlit.py
~~~

Di Linux atau macOS, ganti jalur Python menjadi `.venv/bin/python`. Untuk menjalankan satu proyek secara langsung, masuk ke subfolder proyek dan gunakan `python -m streamlit run streamlit_app.py --server.address=127.0.0.1` di lingkungan yang sudah siap. Opsi `python mulai_streamlit.py --cek` menguji server lalu menutupnya.

Prediksi bebas memerlukan model `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`. Jika belum ada di cache komputer, penggunaan pertama memerlukan internet. Data dasbor dan peta tersedia secara lokal. Jangan memasukkan data pribadi. Gunakan ulasan sesuai cakupan sumber dan ketentuan perkuliahan.

## Membaca dan memeriksa proyeksi

Peta memakai sampel acak 900 teks dari 13.716 baris yang lolos pembersihan. Tiga komponen utama mempertahankan 27,55% variasi vektor. Jarak dalam peta hanya perkiraan. Model melakukan klasifikasi pada vektor lengkap, bukan pada tiga sumbu tampilan.

Buka [peta luring](peta_3d.html) atau [tayangan interaktif](tayangan.html) di peramban. Di PowerPoint, tekan F5 lalu pilih Peta 3D pada sampul. Putaran PowerPoint memakai animasi yang sudah dirender. Klik peta untuk mengganti ukuran dengan Morph.

Dalam paket lengkap, jalankan `python proyeksi_pca.py` untuk menghitung kembali koordinat dari `vektor.npz`. Hasil pembanding tersimpan di `peta1.json`. Aplikasi membaca koordinat, kode topik dan teks dari `ruang/data.json`. Urutan sampel dapat diperiksa melalui nomor baris pada `audit.csv` dan `reviews.csv`.
