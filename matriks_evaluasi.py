"""Rangkum lima acuan dan keputusan proyek dari tiga berkas hasil pengujian.

Jalankan setelah evaluasi_iso.py, evaluasi_topik.py dan uji_aplikasi.py.
Gunakan salinan folder bila akan mengubah data, label, model atau kode aplikasi.
"""
import json
import csv
from pathlib import Path
from evaluasi_iso import sidik

ROOT=Path(__file__).resolve().parent

def baca(nama):
    return json.loads((ROOT/nama).read_text(encoding="utf8"))

def angka(x,n=4):
    return f"{x:.{n}f}".replace(".",",")

def susun():
    iso=baca("hasil_iso.json")
    top=baca("hasil_topik.json")
    app=baca("hasil_aplikasi.json")
    for f,kode in iso["masukan"].items():
        if sidik(f)!=kode:
            raise ValueError(f"{f} telah berubah. Jalankan lagi pemeriksaan.")
    d,m,t,u,b=iso["data"],iso["klasifikasi"],top["utama"],app["uji"],app["kinerja"]
    if top["n"]!=d["unik"] or len(app["karakteristik"])!=9 or not u:
        raise ValueError("Data pengujian belum lengkap. Periksa jumlah teks atau keluaran uji aplikasi.")
    if not all(x["sesuai"] for x in iso["pemeriksaan"]):
        raise ValueError("Ada penyimpangan pada rekonsiliasi label atau data. Tinjau dahulu.")
    tn=m["matriks_aktual_prediksi"][0]
    k6=next(x for x in top["kandidat"] if x["k"]==6)
    k10=next(x for x in top["kandidat"] if x["k"]==10)
    aplikasi_ok = u["halaman"]==7 and u["ditolak"]==4 and u["contoh"]==3 and b["konsisten"]==b["n"]
    if not aplikasi_ok:
        raise ValueError("Uji aplikasi tidak lengkap atau prediksi berubah. Periksa uji_aplikasi.py.")
    rows=[]
    def baris(i,objek,kriteria,metode,hasil,keputusan,berkas):
        ref=iso["acuan"][i]
        rows.append({"Acuan":ref["id"],"Objek":objek,"Kriteria proyek":kriteria,"Metode":metode,
                     "Hasil":hasil,"Keputusan":keputusan,"Bukti":berkas,"Rujukan":ref["url"]})
    baris(0,"Struktur data","Enam kolom terisi dan format baris sah. Label harus konsisten.",
          "Periksa nilai kosong, tanggal, rating, wilayah, tautan serta pemetaan label dan partisi.",
          f'{d["valid"]}/{d["total"]} valid secara struktur. {d["label_sesuai"]}/{d["unik"]} label cocok. {d["duplikat"]} pengulangan persis.',
          "Gunakan hasil pembersihan. Verifikasi tanggal dan jenis usaha sebelum analisis lapangan.","hasil_iso.json")
    baris(0,"Cakupan kelurahan","Periksa ketersediaan kedua kelas dan kecukupan bukti per wilayah.",
          "Tabulasi wilayah dan kelas bintang pada data uji.",
          f'Sukarasa memiliki {d["wilayah"]["Sukarasa"]} ulasan, {sum(m["wilayah"]["Sukarasa"])} teks uji dan {m["wilayah"]["Sukarasa"][0]} negatif.',
          "Tunda pemeringkatan kelurahan dan tambah sampel Sukarasa.","hasil_iso.json")
    baris(1,"Deteksi keluhan","Reproduksi seluruh prediksi, tanpa lokasi bersama. Periksa keluhan yang terlewat.",
          "Hitung ulang skor dari bobot dan vektor pada ambang 0,5. Gunakan bintang 1–2 sebagai kelas sasaran.",
          f'{m["prediksi_diperiksa"]} prediksi cocok. Irisan {m["irisan_lokasi"]} lokasi. {tn[1]}/{sum(tn)} negatif terlewat.',
          "Tinjau juga sebagian prediksi positif agar keluhan yang terlewat dapat ditemukan.","hasil_iso.json")
    baris(2,"Pemisahan dan kestabilan topik","Bandingkan silhouette, CH dan ARI yang lebih tinggi serta DB yang lebih rendah.",
          "K-Means pada vektor yang sama untuk 6, 8 dan 10 kelompok. Hitung kesepakatan tiga pasang seed.",
          f'ARI k=8 sebesar {angka(t["ari"])}. Silhouette k=6 sebesar {angka(k6["silhouette"])}. DB k=10 sebesar {angka(k10["davies_bouldin"])}.',
          "Delapan topik dipakai untuk eksplorasi. Bandingkan nama dan isi enam kelompok sebelum mengubah model.","hasil_topik.json")
    baris(2,"Kebermaknaan topik","Konfirmasi nama topik secara independen sebelum penggunaan operasional.",
          "Hitung C_v dan proporsi istilah unik. Siapkan sepuluh ulasan per topik untuk dua penilai.",
          f'C_v {angka(t["c_v"])}. Istilah unik {t["istilah_unik"]}/{t["total_istilah"]}. Sampel {top["manual"]["sampel"]} teks belum dinilai.',
          "Tunda klaim bahwa label mewakili pengalaman pelanggan.","hasil_topik.json dan lembar_topik.csv")
    baris(3,"Keputusan penggunaan","Setiap simpulan memiliki bukti dan batas. Cegah rekomendasi otomatis tanpa validasi.",
          "Tinjau rantai data, prediksi, topik, aplikasi dan konsekuensi salah klasifikasi.",
          f'{tn[1]} keluhan terlewat. Penilaian manusia dan pengukuran dampak usaha belum tersedia.',
          "Gunakan sebagai alat bantu membaca ulasan. Pengelola memeriksa teks sumber sebelum bertindak.","matriks_evaluasi.csv")
    baris(4,"Fungsi dan keandalan","Buka tujuh halaman, cocokkan tiga contoh, tolak empat masukan tidak bermakna dan ulangi prediksi.",
          "AppTest, pengujian input dan pengulangan inferensi pada CPU lokal.",
          f'{u["halaman"]} halaman. {u["contoh"]} contoh cocok. {u["ditolak"]} masukan ditolak. {b["konsisten"]}/{b["n"]} hasil konsisten.',
          "Gunakan untuk demonstrasi lokal. Periksa sembilan karakteristik sebelum perluasan.","hasil_aplikasi.json")
    baris(4,"Efisiensi","Catat distribusi waktu pada perangkat uji. Belum ada target layanan produksi.",
          "Tiga teks, sepuluh putaran setelah pemanasan. Di luar waktu muat model dan tampilan.",
          f'Median {angka(b["median_ms"],3)} ms, P95 {angka(b["p95_ms"],3)} ms. RSS akhir {angka(b["rss_mib"],1)} MiB.',
          "Ulangi pada perangkat sasaran dan dengan beban serentak sebelum peluncuran.","hasil_aplikasi.json")
    with (ROOT/"matriks_evaluasi.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows

if __name__=="__main__":
    hasil=susun()
    print(f"{len(hasil)} keputusan untuk {len(set(r['Acuan'] for r in hasil))} acuan. Lihat matriks_evaluasi.csv.")
