"""Bandingkan ambang kelas negatif hanya pada bagian latih proyek UMKM.

Jalankan python evaluasi_ambang.py dari folder proyek. Bila skrip berada di
luar folder proyek, berikan lokasi folder proyek sebagai argumen pertama.
Hasil ditulis di sebelah skrip. Tidak mengubah bobot atau ambang aplikasi.
"""
import argparse
import csv
import json
from pathlib import Path

import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score
from sklearn.model_selection import StratifiedGroupKFold
from threadpoolctl import threadpool_limits


SEEDS = (2028, 2029, 2030, 2031, 2032)
AMBANG = (0.50, 0.45, 0.40, 0.35, 0.30)


def data_latih(root):
    """Hanya ambil vektor, target dan identitas lokasi 10.709 ulasan latih."""
    with (root / "audit.csv").open(encoding="utf-8-sig", newline="") as src:
        baris = [(i, int(r["baris"]), r["label"]) for i, r in enumerate(csv.DictReader(src))
                 if r["partisi"] == "Latih"]
    idx, nomor, y = map(np.asarray, zip(*baris))
    pilih = set(nomor)
    with (root / "reviews.csv").open(encoding="utf-8-sig", newline="") as src:
        tempat = {j: r["source"] for j, r in enumerate(csv.DictReader(src), 1) if j in pilih}
    if (len(baris) != 10709 or len(tempat) != len(baris) or len(set(tempat.values())) != 466
            or set(y) != {"Negatif", "Positif"} or (y == "Negatif").sum() != 917):
        raise ValueError("Partisi latih berubah. Periksa ulang rancangan percobaan.")
    lokasi = np.array([tempat[j] for j in nomor])
    with np.load(root / "vektor.npz", allow_pickle=False) as berkas:
        X = berkas["E"][idx].astype(np.float32)
    if X.shape != (len(y), 384) or not np.isfinite(X).all():
        raise ValueError("Vektor latih tidak valid.")
    return X, y, lokasi


def hitung(negatif, skor, ambang):
    pred = skor >= ambang
    tn, fp, fn, tp = confusion_matrix(negatif, pred, labels=[False, True]).ravel().tolist()
    return dict(f1_makro=float(f1_score(negatif, pred, average="macro", zero_division=0)),
                presisi_negatif=float(precision_score(negatif, pred, zero_division=0)),
                recall_negatif=float(recall_score(negatif, pred, zero_division=0)),
                negatif_terdeteksi=tp, negatif_terlewat=fn, salah_alarm=fp, positif_tepat=tn)


def rata(hasil, kolom):
    return {nama: float(np.mean([r[nama] for r in hasil])) for nama in kolom}


def evaluasi(root):
    X, y, lokasi = data_latih(root)
    negatif = y == "Negatif"
    regulasi = {"alpha": 1 / 3} if "alpha" in LogisticRegression().get_params() else {"C": 3}
    fold = {a: [] for a in AMBANG}
    putaran = {a: [] for a in AMBANG}
    with threadpool_limits(limits=2):
        for seed in SEEDS:
            cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
            oof = np.full(len(y), np.nan)
            for fit, val in cv.split(X, y, lokasi):
                if (not set(lokasi[fit]).isdisjoint(lokasi[val]) or np.isfinite(oof[val]).any()
                        or len(set(y[fit])) != 2 or len(set(y[val])) != 2):
                    raise ValueError("Lipatan tidak memenuhi ketentuan validasi.")
                model = LogisticRegression(class_weight=None, max_iter=1200, random_state=2026,
                                           **regulasi).fit(X[fit], y[fit])
                if max(model.n_iter_) >= 1200:
                    raise RuntimeError("Optimasi belum konvergen.")
                k = list(model.classes_).index("Negatif")
                oof[val] = model.predict_proba(X[val])[:, k]
                for a in AMBANG:
                    fold[a].append(hitung(negatif[val], oof[val], a))
            if not np.isfinite(oof).all():
                raise ValueError("Belum semua baris memperoleh prediksi validasi.")
            for a in AMBANG:
                putaran[a].append(hitung(negatif, oof, a))
    metrik = ("f1_makro", "presisi_negatif", "recall_negatif")
    tabel = []
    for a in AMBANG:
        tabel.append(dict(ambang_negatif=a, rerata_25_lipatan=rata(fold[a], metrik),
                          rerata_5_putaran=rata(putaran[a], putaran[a][0]),
                          putaran=[dict(seed=s, **m) for s, m in zip(SEEDS, putaran[a])]))
    return dict(metode="Regresi logistik C=3 tanpa bobot kelas pada vektor MiniLM tetap. "
                       "Prediksi negatif jika skor kelas negatif setidaknya sebesar ambang. "
                       "Setiap putaran memakai lima lipatan terpisah per lokasi dan memberi "
                       "setiap ulasan satu prediksi dari model yang belum melihat lokasinya.",
                baris=len(y), negatif=int(negatif.sum()), lokasi=len(set(lokasi)),
                versi={"scikit-learn": sklearn.__version__, "numpy": np.__version__},
                catatan=[
                    "Rerata 25 lipatan memberi bobot sama ke setiap lipatan, sejalan dengan cek_generalisasi.py.",
                    "Tiap putaran menggabungkan seluruh prediksi validasi 10.709 ulasan sebelum menghitung metrik. "
                    "Salah alarm berarti ulasan berbintang 4–5 yang ditandai negatif.",
                    "Percobaan eksploratif memakai kembali partisi latih untuk C yang telah dipilih. "
                    "Lima putaran memakai kembali data yang sama. Tidak ada skor uji akhir untuk ambang alternatif.",
                    "Ambang aplikasi tetap 0,50. Tentukan biaya salah alarm dan keluhan yang terlewat, "
                    "lalu konfirmasikan keputusan pada data baru berlabel independen."
                ], kandidat=tabel)


if __name__ == "__main__":
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("proyek", type=Path, nargs="?", default=folder)
    hasil = evaluasi(parser.parse_args().proyek)
    (folder / "hasil_ambang.json").write_text(
        json.dumps(hasil, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    for baris in hasil["kandidat"]:
        print(baris["ambang_negatif"], baris["rerata_25_lipatan"], baris["rerata_5_putaran"])
