"""Ukur mutu data dan klasifikasi UMKM. Jalankan python evaluasi_iso.py.

Lima rujukan dipakai secara selektif. Aturan pemeriksaan dan keputusan
operasional di sini adalah pilihan proyek, bukan kriteria sertifikasi ISO.
"""
from pathlib import Path
from collections import Counter
from datetime import date
import csv
import json
import hashlib
import re
from periksa_metrik import baca, periksa, pastikan, ROOT

ACUAN = [
    ("ISO/IEC 5259-2:2024", "81860.html", "Mutu data",
     "Ukur kelengkapan enam kolom, format, pengulangan, kecocokan label, dan cakupan wilayah.",
     "Tanggal berasal dari waktu relatif. Identitas UMKM dan kebenaran isi ulasan perlu diverifikasi."),
    ("ISO/IEC TS 4213:2022", "79799.html", "Klasifikasi sentimen",
     "Hitung ulang prediksi dan matriks dua kelas, akurasi, presisi, recall dan F1.",
     "Bintang menjadi proksi sentimen. Pengelompokan topik berada di luar uji klasifikasi."),
    ("ISO/IEC 25059:2023", "80655.html", "Mutu sistem AI",
     "Bandingkan pemisahan, konsistensi topik, koherensi dan keragaman. Periksa kesalahan sentimen.",
     "Kemiripan geometris tidak memastikan bahwa pembaca akan menyetujui setiap nama topik."),
    ("ISO/IEC TS 25058:2024", "82570.html", "Proses evaluasi AI",
     "Hubungkan tujuan, data uji, metode, kriteria proyek, hasil dan keputusan dalam matriks evaluasi.",
     "Evaluasi internal pada data yang tersedia. Kinerja periode baru dan manfaat di lapangan belum diuji."),
    ("ISO/IEC 25010:2023", "25010", "Mutu aplikasi",
     "Petakan fungsi, waktu respons, ketahanan dan batas pengujian aplikasi ke sembilan karakteristik.",
     "Pengujian lokal belum membuktikan kesiapan produksi atau kemudahan pakai lintas pengguna.")
]
KOLOM = ("text", "rating", "date", "place", "region", "source")

def tanggal(s):
    try:
        return date.fromisoformat(s).isoformat() == s
    except ValueError:
        return False

def data():
    raw, audit = baca("reviews.csv"), baca("audit.csv")
    ringkas = json.loads((ROOT/"hasil.json").read_text(encoding="utf-8"))
    pastikan(raw and audit and set(KOLOM) <= raw[0].keys(), "Kolom atau data tidak lengkap.")
    kosong = {k:sum(not str(r[k] or "").strip() for r in raw) for k in KOLOM}
    def lengkap(r):
        return all(str(r[k] or "").strip() for k in KOLOM)
    def sah(r):
        return (lengkap(r) and r["rating"] in {"1","2","3","4","5"} and tanggal(r["date"])
                and r["source"].startswith("https://www.google.com/maps/")
                and r["region"] in {"Sarijadi","Sukarasa"})
    no = [int(a["baris"]) - 1 for a in audit]
    pastikan(no == sorted(set(no)) and 0 <= min(no) <= max(no) < len(raw),
             "Periksa ID baris dan urutan audit sebelum menautkan vektor.")
    cocok = 0
    for i,a in zip(no,audit):
        label = {"1":"Negatif","2":"Negatif","3":"Tengah","4":"Positif","5":"Positif"}.get(raw[i]["rating"])
        partisi = ("Topik saja",) if label == "Tengah" else ("Latih","Uji")
        cocok += int(label == a["label"] and a["partisi"] in partisi)
    duplikat = len(raw) - len({r["text"] for r in raw})
    pastikan((len(raw),len(audit),duplikat)==(ringkas["n"],ringkas["unik"],ringkas["duplikat"]),
             "Jumlah atau duplikat berbeda dari keluaran notebook. Jalankan ulang analisis.")
    return dict(total=len(raw), lengkap=sum(map(lengkap,raw)), kosong=kosong,
                valid=sum(map(sah,raw)), unik=len(audit), duplikat=duplikat,
                label_sesuai=cocok, wilayah=dict(Counter(r["region"] for r in raw)),
                lokasi=len({r["source"] for r in raw}), konflik=ringkas["terhapus_konflik"],
                catatan="Konflik adalah jumlah baris yang tersisih setelah stemming, diambil dari hasil.json. Duplikat persis dihitung sebelum pemrosesan.",
                proporsi_wilayah={k:v/len(raw) for k,v in Counter(r["region"] for r in raw).items()})

def sidik(nama):
    return hashlib.sha256((ROOT/nama).read_bytes()).hexdigest()

def evaluasi(simpan=True):
    d = data()
    m = periksa()
    refs = [dict(id=a,url="https://www.iso.org/standard/"+b,fokus=c,bukti=e,batas=f) for a,b,c,e,f in ACUAN]
    pemeriksaan=[
        ("Kelengkapan", "Semua enam kolom terisi", d["lengkap"], d["total"]),
        ("Validitas struktur", "Rating, tanggal, wilayah dan awalan tautan sesuai format", d["valid"], d["total"]),
        ("Konsistensi label", "Label mengikuti bintang dan partisi sesuai", d["label_sesuai"], d["unik"]),
        ("Pemisahan lokasi", "Tidak ada ID bersama", m["irisan_lokasi"], 0),
        ("Reproduksi prediksi", "Semua prediksi cocok dengan audit", m["prediksi_diperiksa"], m["prediksi_diperiksa"])]
    uji=[dict(nama=n,aturan=b,aktual=x,target=t,sesuai=x==t) for n,b,x,t in pemeriksaan]
    hasil=dict(acuan=refs, data=d, klasifikasi=m, pemeriksaan=uji,
               lingkup="Evaluasi internal selektif. Kriteria ditetapkan untuk proyek, tanpa klaim kesesuaian penuh atau sertifikasi.",
               masukan={f:sidik(f) for f in ("reviews.csv","audit.csv","vektor.npz","parameter.npz","hasil.json")})
    if simpan:
        (ROOT/"hasil_iso.json").write_text(json.dumps(hasil,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    return hasil

if __name__ == "__main__":
    hasil=evaluasi()
    print(json.dumps(hasil["pemeriksaan"],ensure_ascii=False,indent=2))
    if not all(u["sesuai"] for u in hasil["pemeriksaan"]):
        raise SystemExit("Ada penyimpangan. Periksa hasil_iso.json.")
