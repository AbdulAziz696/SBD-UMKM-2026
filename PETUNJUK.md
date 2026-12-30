# Panduan UMKM Sarijadi dan Sukarasa

## Dashboard Streamlit

Gunakan menu Model untuk melihat hasil uji overfitting berdasarkan lokasi. Pada Eksplorasi, pilih Atur ulang untuk menghapus semua filter. Di Prediksi, pilih Pesanan lama, Jahitan rapi atau Antrean, lalu tekan Prediksi.

Klik **BUKA_STREAMLIT.cmd** atau jalankan `python mulai_streamlit.py`. Gunakan menu **Peta 3D** untuk memutar 900 titik, **Eksplorasi** untuk mencari ulasan, dan **Prediksi** untuk memasukkan kalimat baru. Baca [panduan Streamlit](STREAMLIT.md) atau buka [peta 3D tanpa Python](peta_3d.html).

## Saat presentasi

1. Buka **presentasi.pptx** di PowerPoint dan tekan **F5**. Tunggu hingga animasi pembuka selesai, lalu klik Mulai dan gunakan Lanjut atau tombol panah kanan. Miniatur warung yang sama berputar 45° setiap kali slide berganti. Dari slide 1 hingga 9, delapan perpindahan menghasilkan satu putaran penuh 360°. Transisi pudar tersedia untuk aplikasi tanpa dukungan [Morph](https://support.microsoft.com/en-us/powerpoint/morph-transition-tips-and-tricks). Gunakan PowerPoint desktop yang mendukung model 3D dan Morph untuk melihat gerakannya. Untuk melihat detail dari sudut lain, klik Model 3D di sampul dan pilih Putar 360°, Dari depan, atau Dari atas. Klik Lihat data untuk membandingkan kelompok bintang. Untuk menjelajahi ulasan, klik Peta 3D pada sampul, lalu klik peta untuk memperbesar atau memperkecilnya. Tombol di layar membuka 21 slide tambahan. Lihat catatan pembicara untuk konteks dan rujukan.
   - Pilih Mutu ISO pada slide 2 untuk membuka slide 28. Lihat evaluasi klasifikasi pada slide 27, perbandingan kelompok pada slide 29 dan uji aplikasi pada slide 30. Klik tahap di diagram alir pada slide 2. Pilih **Alur** untuk kembali.
   - Pada slide 5, pilih Acuan ISO untuk melihat cakupan pengukuran dan keterbatasannya pada slide 27. Pilih Hasil uji untuk kembali atau Kesalahan untuk melihat rincian. Pada slide 5 klik **Periksa kesalahan**. Pada slide 6 pilih nama topik untuk mengganti kutipan dan persentase ulasan bintang rendah.
   - Pada slide 8 pilih contoh ketiga, ajak audiens menebak **Negatif** atau **Positif**, lalu baca hasil prediksi dan alasannya. Gambar aplikasi sudah menampilkan jawaban contoh pertama. Gunakan tombol **Daftar**, **Ulangi** atau **Penutup**.
   - Alternatif luring tersedia di [tayangan interaktif](tayangan.html). Tekan **M** untuk menu, **F** untuk layar penuh dan tombol panah untuk berpindah. Klik batang grafik dan sel matriks untuk melihat detail. Kedua kuis menggunakan hasil model yang sudah dihitung. Gunakan aplikasi untuk teks bebas.
2. Di Windows, klik **BUKA_DEMO.cmd** dari folder yang sudah diekstrak. Tunggu peramban terbuka. Jika perlu, buka alamat `http://127.0.0.1` beserta nomor port yang tercetak. Jendela terminal harus tetap terbuka. Jalankan lebih awal sebelum sesi untuk memuat MiniLM.
3. Coba **Contoh 1** lalu klik **Prediksi**. Bandingkan dengan **Contoh 3** atau masukkan teks lain. Tombol **Bersihkan** mengosongkan masukan. Untuk mengakhiri, tekan Ctrl+C di terminal.
4. Buka **laporan.html** di peramban untuk membaca laporan dan gambar secara luring. Versi **README_laporan.md** disertakan untuk pengumpulan. Lihat bagian akhir laporan untuk latihan tanya jawab.

Peluncur Windows memprioritaskan lingkungan `.venv` dalam folder proyek. Jika belum ada, peluncur memeriksa jalur Python lokal dari SBD_PYTHON atau berkas .sbd-python, lalu Python pada PATH. Model pralatih disimpan terpisah di cache Hugging Face. Aplikasi mengolah teks pada komputer lokal. Hindari memasukkan informasi pribadi.

## Menjalankan pada komputer lain

Gunakan Python 3.12–3.14 dengan versi pustaka yang sesuai. Paket ini diuji dengan Python 3.14.5. Versi analisis tercantum di [hasil.json](hasil.json). Buka PowerShell di folder proyek. Siapkan satu lingkungan dan pasang pustaka sekali dengan perintah berikut.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m jupyterlab analisis.ipynb
```

Untuk menjalankan aplikasi saja setelah pemasangan, gunakan `.\.venv\Scripts\python.exe aplikasi.py`. Pada sistem berbasis Unix gunakan `.venv/bin/python`. Unduhan [MiniLM multibahasa](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2) diperlukan sekali jika cache belum ada. Model berjalan di CPU dan tidak memerlukan kunci API. Untuk bekerja tanpa internet setelah model tersedia, atur `$env:HF_HUB_OFFLINE="1"` di PowerShell sebelum membuka program.

## Evaluasi mutu UMKM

Buka **Mutu ISO** di Streamlit atau **Daftar isi → Mutu ISO** dalam tayangan interaktif. [Laporan Word](Laporan_Tugas_Besar_SBD_2026_UMKM.docx), [notebook](analisis.ipynb) dan [matriks evaluasi](matriks_evaluasi.csv) merujuk pada hasil yang sama. Pengukuran mencakup bagian terpilih dari tiga standar dan dua spesifikasi teknis. Evaluasi ini belum membuktikan kesesuaian penuh atau sertifikasi.

Untuk mengulang evaluasi setelah memasang requirements.txt, jalankan dari folder proyek. Gunakan salinan proyek jika ingin mempertahankan hasil komputer saat pengumpulan.

~~~powershell
python evaluasi_iso.py
python cek_generalisasi.py
python evaluasi_ambang.py
python evaluasi_topik.py
python uji_aplikasi.py
python matriks_evaluasi.py
~~~

1. Pengujian data memeriksa format, kelengkapan, label dan pemisahan lokasi lalu menghitung ulang prediksi klasifikasi. Lihat [hasil data dan klasifikasi](hasil_iso.json).
2. Evaluasi topik memeriksa urutan vektor dan membandingkan 6, 8 dan 10 kelompok. Lihat [hasil topik](hasil_topik.json). Aplikasi tetap memakai delapan topik. Pemeriksaan tambahan C_v dengan opsi --cek-gensim menggunakan Gensim 4.4.0 secara terpisah.
3. Pengujian aplikasi mengukur inferensi, memeriksa masukan dan menelusuri halaman. Waktu bergantung pada perangkat. Untuk uji peramban opsional, gunakan python uji_aplikasi.py --peramban di lingkungan dengan Playwright, Chromium dan Firefox. Lihat [hasil uji perangkat lunak](hasil_aplikasi.json).
4. Skrip terakhir menyusun ulang delapan keputusan dan memeriksa konsistensi bukti. Bila model, data atau aplikasi diganti, ulangi semua pemeriksaan dan tinjau kembali keputusan sebelum menyebarkan hasilnya.

Untuk meninjau sensitivitas hasil, buka [validasi per lokasi](hasil_generalisasi.json) dan [lima ambang negatif](hasil_ambang.json). Eksperimen ambang hanya memakai data latih. Gunakan [panduan repositori](README.md) untuk memasang paket opsional.

### Penilaian manusia

Dua penilai menyalin [lembar_topik.csv](lembar_topik.csv) secara terpisah menjadi penilai_a.csv dan penilai_b.csv. Setiap baris merujuk nomor rekaman di reviews.csv, mulai dari 1 setelah judul kolom. Baca hanya kolom text tanpa melihat bintang. Isi kolom sesuai_1_0_ragu dengan 1 bila tema mewakili isi utama, 0 bila tidak, atau ragu bila ambigu. Tulis alasan singkat. Jangan mengubah urutan atau identitas baris.

Jalankan **python rangkum_penilai.py** untuk menghitung persetujuan awal dan kappa Cohen sebelum membahas perbedaan penilaian. Sampel memuat sepuluh ulasan per tema. Penilaian ini masih menunggu dua pembaca.

## Mengulang analisis

- Buka **analisis.ipynb** dalam folder proyek dan jalankan *Restart Kernel and Run All Cells*. Bagian 6 memuat widget. Beberapa penampil statis hanya menampilkan tabel prediksi. Gunakan JupyterLab atau aplikasi lokal untuk mengetik teks baru.
- Data awal di **reviews.csv** memuat 14.849 ulasan. Periksa [sumber.md](sumber.md) untuk batas data dan tautan. Gunakan salinan CSV asli selama replikasi. Membuka dan menyimpan ulang lewat aplikasi spreadsheet dapat mengubah tanggal dan teks.
- **tema.json** menyimpan contoh uji, skenario dan label hasil peninjauan. **vektor.npz** menyimpan vektor korpus beserta sidik teks. **acuan.npy** mencocokkan nomor topik dengan label yang ditinjau. Periksa ulang label jika mengganti korpus.
- Notebook menulis ulang **parameter.npz**, **audit.csv**, **validasi.csv** dan **hasil.json**. Untuk menjaga hasil versi pengumpulan, jalankan perubahan eksperimen pada salinan proyek.
- **aplikasi.py** dan **mesin.py** membaca parameter yang diekspor. Tiga contoh demonstrasi merupakan teks baru, terpisah dari data analisis. Bintang 3 hanya digunakan untuk EDA dan analisis topik, sehingga prediksi hanya positif atau negatif.
- Laporan dan slide mendokumentasikan eksekusi ini. Perubahan data atau parameter di notebook memerlukan penyesuaian isi laporan dan slide.

**Batas model** — Celah latih dan uji kecil serta F1 melampaui mayoritas. Uji pada periode baru tetap diperlukan. Sarijadi menyumbang 14.766 ulasan, sedangkan Sukarasa hanya 83. Basis 609 tempat juga memuat rumah sakit dan apotek. Status UMKM perlu verifikasi per lokasi. Hindari pemeringkatan kelurahan.
