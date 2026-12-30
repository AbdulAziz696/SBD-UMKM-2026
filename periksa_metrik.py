"""Ulangi perhitungan metrik klasifikasi dua kelas dari artefak lokal, tanpa melatih ulang.

Jalankan python periksa_metrik.py. Skrip ini tidak mengubah berkas.
Acuan definisi metrik adalah ISO/IEC TS 4213:2022, bagian 3.2.6–3.2.10.
https://www.iso.org/standard/79799.html
Pemeriksaan ini tidak menentukan kesesuaian seluruh sistem atau status sertifikasi.
"""
import csv
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent

def baca(nama):
    with (ROOT / nama).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def pastikan(benar, pesan):
    if not benar:
        raise ValueError(pesan)

def periksa():
    ulasan, audit = baca("reviews.csv"), baca("audit.csv")
    hasil = json.loads((ROOT / "hasil.json").read_text(encoding="utf8"))
    nomor = [int(r["baris"]) - 1 for r in audit]
    pastikan(len(set(nomor)) == len(audit) and min(nomor) >= 0 and max(nomor) < len(ulasan),
             "Nomor baris pada audit tidak valid.")
    data = [ulasan[i] for i in nomor]
    uji = [i for i, r in enumerate(audit) if r["partisi"] == "Uji"]
    latih = [i for i, r in enumerate(audit) if r["partisi"] == "Latih"]
    lokasi_latih = {data[i]["source"] for i in latih}
    lokasi_uji = {data[i]["source"] for i in uji}
    pastikan(lokasi_latih.isdisjoint(lokasi_uji), "Ada ID lokasi yang sama pada data latih dan uji.")
    pastikan(len(uji) == hasil["uji"] and len(latih) == hasil["latih"], "Jumlah baris berubah.")
    with np.load(ROOT / "vektor.npz", allow_pickle=False) as v, np.load(ROOT / "parameter.npz", allow_pickle=False) as p:
        pastikan(v["E"].shape[0] == len(audit), "Jumlah vektor tidak cocok dengan audit.")
        skor = v["E"][uji].astype(np.float32) @ p["w"] + p["b"].item()
    # Skor logit positif setara dengan probabilitas sigmoid di atas 0,5.
    prediksi = (skor > 0).astype(int)
    kelas = ("Negatif", "Positif")
    matriks = np.zeros((2, 2), dtype=int)
    wilayah = {}
    for i, y in zip(uji, prediksi):
        bintang = int(data[i]["rating"])
        pastikan(bintang in (1, 2, 4, 5), "Bintang di luar dua kelas.")
        asli = int(bintang >= 4)
        pastikan(kelas[asli] == audit[i]["label"], "Label tidak sesuai dengan bintang.")
        pastikan(kelas[y] == audit[i]["prediksi_uji"], "Prediksi berbeda pada baris " + str(nomor[i]+1))
        matriks[asli, y] += 1
        wilayah.setdefault(data[i]["region"], [0, 0])[asli] += 1
    pastikan(matriks.tolist() == hasil["matriks"]["Tuning"], "Matriks berbeda dari hasil notebook.")
    benar = np.diag(matriks)
    aktual, tebakan = matriks.sum(axis=1), matriks.sum(axis=0)
    pastikan((aktual > 0).all() and (tebakan > 0).all(), "Ada penyebut nol pada metrik kelas.")
    prs, rcl = benar / tebakan, benar / aktual
    f1 = 2 * benar / (aktual + tebakan)
    ukur = dict(Akurasi=float(benar.sum()/len(uji)), Presisi=float(prs.mean()),
                Recall=float(rcl.mean()), F1=float(f1.mean()))
    for nama, nilai in ukur.items():
        pastikan(abs(nilai - hasil["uji_model"]["Tuning"][nama]) < 1e-9, "Skor berbeda untuk " + nama)
    return dict(lokasi_latih=len(lokasi_latih), lokasi_uji=len(lokasi_uji),
                irisan_lokasi=len(lokasi_latih & lokasi_uji), urutan_kelas=kelas,
                prediksi_diperiksa=len(uji), benar=int(benar.sum()), wilayah=wilayah,
                matriks_aktual_prediksi=matriks.tolist(), skor=ukur, presisi_kelas=prs.tolist(),
                recall_kelas=rcl.tolist(), f1_kelas=f1.tolist())

if __name__ == "__main__":
    print(json.dumps(periksa(), ensure_ascii=False, indent=2))
