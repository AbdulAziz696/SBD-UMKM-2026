# Asal data ulasan Sarijadi dan Sukarasa

**Nama data** — Ulasan Google Maps berbintang pada basis lokasi UMKM Capstone Project 2, Kecamatan Sukasari, Kota Bandung. Data berasal dari arsip pengumpulan Capstone Project 2 oleh Abdul Aziz, Farhat Chandra Permana, dan Nadine Assyra. Analisis Statistika Big Data dikerjakan Kelompok 2 bersama Thia Nadela. Ekstrak untuk tugas Statistika Big Data dibuat pada 27 Desember 2026 dari arsip lokal kelompok.

**Sumber publik** — [Google Maps](https://www.google.com/maps/). Kolom `source` menunjuk pencarian nama tempat di sekitar koordinat arsip, sebagaimana pola dalam `src/scraper.py`. Contohnya [Cahaya Tailor](https://www.google.com/maps/search/Cahaya%20Tailor/@-6.883451,107.572633,18z). Hasil pencarian dapat berubah. Tautan mengarah ke lokasi dan tidak menjamin sebuah ulasan individual masih tersedia. Arsip kelompok tidak memiliki URL unduhan publik yang tercatat.

## Dari data asli ke berkas analisis

| Tahap | Baris tersisa | Alasan perubahan |
|---|---:|---|
| Arsip mentah | 42.932 | Setiap entri memiliki ID ulasan sendiri |
| Tempat lolos pemeriksaan lokasi Capstone | 42.162 | 770 baris tidak cocok dengan daftar lokasi yang dipakai |
| Penyaringan waktu | 28.656 | 13.506 baris tersaring menurut log periode Capstone |
| Teks tersedia | 18.755 | 9.901 baris dengan kurang dari tiga karakter setelah pembersihan awal |
| Penyaringan bahasa | 14.983 | 3.772 baris ditandai oleh penyaring bahasa Capstone |
| Korpus bersih Capstone | 14.973 | 10 baris tersisa paling banyak satu karakter setelah pembersihan penuh |
| Ulasan berbintang dan bertanggal | **14.849** | 124 teks tanpa bintang maupun tanggal dikeluarkan |

Tahapan mengikuti `data/full/output/log_preprocessing_bab35.json` dan `src/preprocessing.py`. Jumlah sepuluh baris pada penyaring panjang teks akhir dihitung dari selisih karena semua ID mentah unik. Sebanyak 14.973 ID pada `data/full/clean/umkm_reviews_clean.csv` cocok dengan `data/full/raw/umkm_reviews_raw.csv` beserta tujuh kolom bersama, termasuk teks, tempat, kelurahan, tanggal, dan bintang. Kelurahan pada ekstrak juga cocok dengan `data/full/clean/umkm_lokasi_clean.csv` dan `Revisi_Capstone_2/Analisis/spasial_lokasi.csv`.

Nama dan profil pengulas tidak disertakan. Pola telepon, nomor panjang, akun, surel, dan URL pada teks disamarkan secara otomatis pada 29 baris. Teks bebas masih mungkin menyebut nama atau informasi pribadi. Bagikan hasil agregat dan periksa ulang kutipan sebelum presentasi. Ekstrak berisi 14.283 teks berbeda sebelum normalisasi model. Teks yang sama dapat muncul pada beberapa ID ulasan.

## Cakupan dan batas penafsiran

| Kelurahan | URL lokasi | Bintang 1 | Bintang 2 | Bintang 3 | Bintang 4 | Bintang 5 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Sarijadi | 552 | 975 | 192 | 343 | 844 | 12.412 | 14.766 |
| Sukarasa | 57 | 6 | 1 | 0 | 2 | 74 | 83 |
| Gabungan | 609 | 981 | 193 | 343 | 846 | 12.486 | 14.849 |

- **Tanggal.** Arsip mentah terakhir diperbarui 14 Desember 2026 dan arsip bersih pada 25 Desember 2026. Kolom `date` mengambil `waktu_ulasan` dari arsip. Fungsi `parse_relative_date` mengonversi keterangan waktu relatif dari Google Maps dengan 30 hari per bulan dan 365 hari per tahun. Rentang perkiraan 15 Desember 2022 hingga 14 Desember 2026 mencakup 6.192 baris bertahun 2026. Hindari inferensi perubahan harian atau musiman.
- **Keterwakilan.** Sarijadi menyumbang 99,44% baris. Hasil gabungan terutama menggambarkan Sarijadi. Terlalu sedikit ulasan Sukarasa untuk pemeringkatan komparatif yang andal. Ada 607 nama untuk 609 URL lokasi. Dua nama dipakai oleh lebih dari satu lokasi.
- **Status usaha.** Kerangka lokasi mengikuti Capstone. Terdapat penjahit, penatu, kedai kopi, dan warung makan, serta 863 ulasan berkategori asli `Government hospital` dan 466 berkategori `Pharmacy`. Beberapa lokasi merupakan gerai berjejaring. Klasifikasi sektor, kepemilikan dan skala usaha perlu dikonfirmasi sebelum membuat klaim khusus UMKM atau rekomendasi investasi.
- **Label.** Bintang 1–2, 3 dan 4–5 merupakan proksi sentimen negatif, netral dan positif. Penilaian independen oleh manusia belum tersedia. Menurut `Revisi_Capstone_2/00_Baca_Dulu.md`, penelitian utama memilih IndoBERT berdasarkan validasi. Hasil prediksi Capstone tidak disalin ke ekstrak.

## Kamus kolom dan pemeriksaan

| Kolom | Isi |
|---|---|
| `text` | Teks ulasan setelah penyamaran pola kontak |
| `rating` | Bintang individual antara 1 dan 5 |
| `date` | Perkiraan tanggal asli dalam format tahun-bulan-hari |
| `place` | Nama tempat dalam arsip |
| `region` | Kelurahan lokasi |
| `source` | URL pencarian tempat di Google Maps |

Sidik berkas SHA-256 berikut memungkinkan pemeriksaan salinan data.

| Berkas | SHA-256 |
|---|---|
| `umkm_reviews_raw.csv` | `21C0FD14875358303A4DAECDD857B1034F95AD2E9F2ED0606EA8298753117DAA` |
| `umkm_reviews_clean.csv` | `0C3A0EF6007922F83DB066DF3D14028C3563FF79D251309D7DCE7FCFFC1D6041` |
| Ekstrak 14.849 baris | `C85E42B2B65A98F865D7D7FF22F7D2FD69F19DAA2083D0ED7C3FB74F1D5BF528` |

### Pemeriksaan sumber untuk evaluasi mutu

Lihat [hasil data](hasil_iso.json) dan [matriks evaluasi](matriks_evaluasi.csv) untuk pemeriksaan yang mengacu pada [ISO/IEC 5259-2:2024](https://www.iso.org/standard/81860.html). Seluruh baris memenuhi aturan format. Sukarasa hanya menyumbang 0,56% ulasan. Tanggal dan jenis usaha perlu diperiksa secara terpisah.
