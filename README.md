# Analisis ulasan UMKM Sarijadi dan Sukarasa

**Statistika Big Data 2026 · Kelompok 2 · S1 Sains Data ULBI**

Dari 14.849 ulasan, 12,78% ulasan berbintang 1–2 menyebut waktu tunggu, dibandingkan dengan 1,17% ulasan berbintang 4–5. Pengelola dapat mencoba memberi perkiraan waktu tunggu saat jam ramai dan mencatat durasi layanan sebelum serta sesudahnya. Analisis ini belum menguji hubungan sebab akibat.

![Ringkasan data dan penyebutan waktu tunggu di Streamlit](gambar/streamlit.png)

## Luaran utama

| Berkas | Isi |
|---|---|
| [Notebook yang sudah dijalankan](analisis.ipynb) | EDA, prapemrosesan, fitur, klasifikasi, BERTopic, demo teks baru dan evaluasi |
| [PowerPoint interaktif](presentasi.pptx) | 9 slide utama dan 21 slide pendukung. Diagram alir di slide 2, skenario model di slide 5 dan demo di slide 8. Gunakan PowerPoint desktop untuk Morph 3D |
| [Laporan Word](Laporan_Tugas_Besar_SBD_2026_UMKM.docx) | Hasil dan keterbatasan setiap tahap. Tersedia juga [versi Markdown](README_laporan.md) dan [HTML](laporan.html) |

Cabang **development** memuat paket lengkap. Cabang [deplo](https://github.com/AbdulAziz696/SBD-UMKM-2026/tree/deplo) memuat aplikasi, parameter dan data tampilan untuk server privat. Baca [konfigurasi server](README_deplo.md) dan [petunjuk demonstrasi](PETUNJUK.md).

## Menjalankan Streamlit

Dari akar proyek, buat lingkungan Python 3.13 atau 3.14. Pengujian lokal menggunakan Python 3.14.5 dan Streamlit 1.68.0. Di Windows gunakan PowerShell.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe mulai_streamlit.py
```

Di Linux dan macOS gunakan `.venv/bin/python` sebagai pengganti `.\.venv\Scripts\python.exe`. Untuk aplikasi saja, pasang `requirements_streamlit.txt`. Di Windows, [BUKA_STREAMLIT.cmd](BUKA_STREAMLIT.cmd) membuka dasbor setelah dependensi terpasang. Penggunaan pertama untuk prediksi memerlukan unduhan [MiniLM multibahasa](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2). [Panduan Streamlit](STREAMLIT.md) menjelaskan tujuh halaman dan cara memeriksa filter.

## Seberapa baik model bekerja?

MiniLM menghasilkan vektor 384 dimensi. Regresi logistik memprediksi kelompok bintang 1–2 dan 4–5. Bintang 3 dipakai dalam EDA dan pemodelan topik. Kelompok lokasi menggunakan URL pencarian pada kolom `source`. Semua teks dengan URL yang sama berada di sisi yang sama dalam tiap pemisahan.

| Skenario pada 2.677 teks uji | Akurasi | Presisi makro | Recall makro | F1 makro |
|---|---:|---:|---:|---:|
| Regresi logistik dasar | 96,08% | 90,47% | 82,74% | 86,10% |
| Setelah penyetelan | 96,04% | 89,61% | 83,52% | 86,25% |

**Kinerja cukup untuk membantu peninjauan awal.** C = 3 dipilih dengan aturan satu galat baku dari [14 konfigurasi](validasi.csv). Peningkatan F1 makro dari angka sebelum pembulatan adalah 0,14 poin persentase. Interval bootstrap 95% untuk selisih itu mencakup nol (−1,18 sampai +1,15 poin). Bukti keunggulannya atas model dasar masih terbatas.

- **Generalisasi.** F1 makro latih 86,97% dan uji 86,25%. Rata-rata selisih latih dan validasi dalam [25 lipatan](hasil_generalisasi.json) mencapai 2,43 poin persentase. Dua puluh lima lipatan menggunakan kembali data latih. Konflik label sudah disaring sebelum pembagian sehingga hasil dapat lebih optimistis daripada penerapan pada data mentah.
- **Keluhan yang terlewat.** Model melewatkan 72 dari 228 ulasan berbintang rendah dalam data uji. Pada validasi saja, menurunkan ambang negatif dari 0,50 ke 0,35 menaikkan recall negatif dari 65,04% ke 74,51% dan menurunkan presisi dari 80,03% ke 73,48%. Aplikasi mempertahankan 0,50 sampai ada pengujian pada data baru. Lihat [lima pilihan ambang](hasil_ambang.json).
- **Delapan topik.** K-Means di dalam BERTopic menghasilkan kelompok yang stabil tetapi saling tumpang tindih. Enam kelompok memiliki silhouette lebih tinggi (0,0763 dibanding 0,0684). [Evaluasi topik](hasil_topik.json) masih memerlukan penilaian manusia atas 80 ulasan.
- **Cakupan.** Sukarasa hanya menyumbang 83 ulasan dan 12 teks uji. Hindari pemeringkatan kelurahan. Status UMKM tiap lokasi masih perlu pemeriksaan. Lihat [asal data](sumber.md).

## Memeriksa hasil

Jalankan perintah berikut di lingkungan virtual aktif. Notebook dan skrip evaluasi dapat menulis ulang hasil. Gunakan salinan terpisah untuk eksperimen.

```shell
python -m jupyterlab analisis.ipynb
python periksa_metrik.py
python cek_generalisasi.py
python evaluasi_ambang.py
python evaluasi_iso.py
python evaluasi_topik.py
python uji_aplikasi.py
python matriks_evaluasi.py
```

Jalankan semua sel notebook secara berurutan. Untuk pemeriksaan opsional, pasang `python -m pip install -r requirements-opsional.txt` dan jalankan `python -m playwright install chromium firefox`. Gunakan `python uji_aplikasi.py --peramban` sebagai pengganti pengujian biasa jika ingin menyertakan dua peramban. Gunakan `python evaluasi_topik.py --cek-gensim` untuk memeriksa koherensi. [Matriks evaluasi](matriks_evaluasi.csv) menghubungkan lima acuan ISO/IEC dengan pengukuran yang dilakukan. Cakupannya terbatas dan tidak menyatakan sertifikasi.

## Memperbarui aplikasi privat

Pertahankan repo dan layanan aplikasi sebagai privat. NIM dan teks bebas hanya untuk keperluan kelompok. Teks bebas dapat mengandung informasi pribadi meskipun pola kontak telah disamarkan. Jangan menyimpan kredensial atau berkas penilaian individu di Git.

Untuk memperbarui cabang `deplo` dari `development`, siapkan worktree bersih di luar folder sumber dan tinjau daftar perubahan sebelum commit. Script menyalin berkas yang diperlukan, mengeluarkan NIM dan kolom URL dari salinan tampilan, serta menyamarkan deretan angka panjang. Data analisis tetap utuh di cabang pengembangan.

```shell
git fetch origin
git worktree add ../umkm-deplo deplo
python siapkan_deplo.py ../umkm-deplo
git -C ../umkm-deplo status --short
git -C ../umkm-deplo diff --stat
```

Gunakan worktree yang sudah dibuat pada pembaruan berikutnya. Uji prediksi dan filter sebelum mengirim pembaruan. Hindari menggabungkan seluruh cabang pengembangan ke cabang aplikasi.
