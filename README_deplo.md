# Ulasan UMKM Sarijadi dan Sukarasa

Aplikasi Streamlit Kelompok 2, Statistika Big Data 2026. Cabang `deplo` memuat tujuh halaman aplikasi beserta berkas yang diperlukan untuk inferensi. Lihat [development](https://github.com/AbdulAziz696/SBD-UMKM-2026/tree/development) untuk notebook, laporan, presentasi, data analisis dan pengujian.

## Menjalankan secara lokal

Gunakan Python 3.13 atau 3.14 pada lingkungan virtual yang sudah diaktifkan.

```shell
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py --server.address=127.0.0.1
```

## Konfigurasi server privat

- Pilih cabang `deplo`, berkas utama `streamlit_app.py`, Python 3.13 dan `requirements.txt` di akar repo.
- Batasi akses pengunjung pada tim. Repo privat saja belum membatasi pengunjung aplikasi. Teks bebas mungkin masih memuat nama dan informasi pribadi. URL lokasi serta NIM telah dikeluarkan dari salinan tampilan, dan angka berurutan sepanjang tujuh digit atau lebih disamarkan. Jangan bagikan teks mentah ke publik.
- Inferensi memakai CPU. Prediksi pertama mengunduh [MiniLM multibahasa](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) bila model belum tersimpan. Sediakan akses keluar ke Hugging Face dan ruang untuk cache. Pada pengujian lokal Windows, memori proses setelah inferensi mencapai sekitar 1,46 GiB. Ukur ulang di server tujuan.
- Uji halaman Ringkasan, Prediksi, Eksplorasi, Peta 3D, Topik, Model dan Mutu ISO sesudah pemasangan. Periksa juga satu contoh prediksi setelah model selesai diunduh.
- Data pengukuran berasal dari eksperimen di cabang pengembangan. Versi untuk tampilan mempertahankan urutan 14.849 baris. Replikasi dan penghitungan ulang hanya dilakukan dari cabang pengembangan.

## Membaca hasil

Model menandai ulasan berbintang 1–2 atau 4–5 dengan ambang negatif 0,50. Bintang 3 ikut dalam analisis topik. F1 makro pada 2.677 teks uji mencapai 86,25%, tetapi model melewatkan 72 dari 228 ulasan berbintang rendah. Tinjau juga sebagian prediksi positif. Perbandingan lima ambang dapat dibaca di **Model → Lihat validasi di 25 pembagian data**.

Aplikasi hanya membantu memilih ulasan untuk ditinjau. Lima acuan ISO/IEC digunakan untuk evaluasi internal terbatas. Belum ada sertifikasi. Gunakan [panduan pengembangan](https://github.com/AbdulAziz696/SBD-UMKM-2026/blob/development/PETUNJUK.md) untuk mengulangi evaluasi.
