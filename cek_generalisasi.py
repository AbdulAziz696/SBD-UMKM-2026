"""Periksa generalisasi model UMKM tanpa mengubah model atau partisi uji akhir.

Jalankan python cek_generalisasi.py dari folder UMKM. Gunakan dependensi
requirements.txt dan scikit-learn 1.10.0 untuk mereplikasi angka pengumpulan.
Skrip hanya menulis hasil_generalisasi.json. Semua skor berupa proporsi.
"""
from collections import Counter
from hashlib import sha256
import json

import numpy as np
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, recall_score
from sklearn.model_selection import StratifiedGroupKFold
from threadpoolctl import threadpool_limits

from evaluasi_topik import normal
from periksa_metrik import ROOT, baca, pastikan, periksa

SEEDS = (2028, 2029, 2030, 2031, 2032)
K = 5


def f1(y, pred):
    return float(f1_score(y, pred, average="macro", zero_division=0))


def siapkan():
    """Cocokkan data dengan audit, tanpa mempelajari parameter dari data uji."""
    hasil = json.loads((ROOT / "hasil.json").read_text(encoding="utf-8"))
    pastikan(hasil["cv"] == {"lr__C": 3, "lr__class_weight": None},
             "Konfigurasi model telah berubah. Tinjau kembali rancangan validasi.")
    raw, audit = baca("reviews.csv"), baca("audit.csv")
    nomor = [int(r["baris"]) - 1 for r in audit]
    pastikan(nomor == sorted(set(nomor)) and min(nomor) >= 0 and max(nomor) < len(raw),
             "Urutan baris dalam audit tidak sah.")
    data = [raw[j] for j in nomor]
    teks = [normal(r["text"]) for r in data]
    kode = sha256((hasil["encoder"] + "\n" + "\n".join(teks)).encode()).hexdigest()
    with np.load(ROOT / "vektor.npz", allow_pickle=False) as v:
        pastikan(str(v["kode"]) == kode, "Teks audit dan vektor tidak sejalan.")
        E = v["E"].astype(np.float32)
    pastikan(E.shape == (len(audit), 384) and np.isfinite(E).all(), "Vektor tidak sah.")

    latih = np.flatnonzero([r["partisi"] == "Latih" for r in audit])
    uji = np.flatnonzero([r["partisi"] == "Uji" for r in audit])
    label = np.array([r["label"] for r in audit])
    wilayah = np.array([r["source"] for r in data])
    pastikan(len(latih) == hasil["latih"] and len(uji) == hasil["uji"], "Partisi berubah.")
    for r, a in zip(data, audit):
        bintang = int(r["rating"])
        kelas = "Negatif" if bintang in (1, 2) else "Positif" if bintang in (4, 5) else "Tengah"
        pastikan(1 <= bintang <= 5 and kelas == a["label"], "Label tidak sesuai dengan bintang.")
        partisi = ("Topik saja",) if bintang == 3 else ("Latih", "Uji")
        pastikan(a["partisi"] in partisi, "Partisi salah.")

    def irisan(nilai):
        return len({nilai[j] for j in latih} & {nilai[j] for j in uji})

    cek = dict(lokasi_latih=len(set(wilayah[latih])), lokasi_uji=len(set(wilayah[uji])),
               irisan_lokasi=irisan(wilayah), irisan_teks_asli=irisan([r["text"] for r in data]),
               irisan_teks_normal=irisan(teks), pengulangan_normal=len(teks) - len(set(teks)),
               irisan_nama_tempat=irisan([r["place"] for r in data]),
               irisan_vektor_identik=irisan([baris.tobytes() for baris in E]),
               baris_konflik_sebelum_pemisahan=hasil["terhapus_konflik"])
    pastikan(cek["irisan_lokasi"] == cek["irisan_teks_normal"] == cek["pengulangan_normal"] == 0,
             "Periksa pengulangan lokasi atau ulasan sebelum melanjutkan validasi.")
    skor = periksa()
    with np.load(ROOT / "parameter.npz", allow_pickle=False) as bobot:
        pred = np.where(E[latih] @ bobot["w"] + bobot["b"].item() > 0, "Positif", "Negatif")
    pelatihan = f1(label[latih], pred)
    pastikan(abs(pelatihan - hasil["latih_f1"]) < 1e-9, "F1 latih tidak dapat direproduksi.")
    akhir = dict(f1_latih=pelatihan, f1_uji=skor["skor"]["F1"],
                 celah=pelatihan - skor["skor"]["F1"], recall_negatif=skor["recall_kelas"][0],
                 wilayah_uji=skor["wilayah"])
    # Hanya data latih semula yang diteruskan ke tahap berikutnya.
    return E[latih], label[latih], wilayah[latih], cek, akhir


def evaluasi():
    with threadpool_limits(limits=2):
        X, y, lokasi, cek, akhir = siapkan()
        hasil, putaran = [], []
        # Pada versi yang mendukung alpha, alpha=1/C menggantikan parameter C.
        regulasi = {"alpha": 1/3} if "alpha" in LogisticRegression().get_params() else {"C": 3}
        for seed in SEEDS:
            skema = StratifiedGroupKFold(n_splits=K, shuffle=True, random_state=seed)
            oof = np.empty_like(y)
            cakupan = np.zeros(len(y), dtype=int)
            for no, (a, b) in enumerate(skema.split(X, y, lokasi), 1):
                pastikan(set(lokasi[a]).isdisjoint(lokasi[b]), "Lokasi berulang dalam satu lipatan.")
                pastikan(len(set(y[a])) == len(set(y[b])) == 2, "Lipatan kehilangan satu kelas.")
                model = LogisticRegression(class_weight=None, max_iter=1200, random_state=2026, **regulasi)
                model.fit(X[a], y[a])
                pastikan(max(model.n_iter_) < 1200, "Optimasi belum konvergen.")
                oof[b] = model.predict(X[b])
                cakupan[b] += 1
                tr, va = f1(y[a], model.predict(X[a])), f1(y[b], oof[b])
                hasil.append(dict(seed=seed, lipatan=no, n_validasi=len(b),
                                  n_negatif=int((y[b] == "Negatif").sum()),
                                  lokasi_validasi=len(set(lokasi[b])),
                                  f1_latih=tr, f1_validasi=va, celah=tr-va,
                                  recall_negatif=float(recall_score(y[b],oof[b],pos_label="Negatif"))))
            pastikan((cakupan == 1).all(), "Setiap baris harus divalidasi satu kali per putaran.")
            putaran.append(dict(seed=seed, f1_gabungan=f1(y, oof),
                                recall_negatif=float(recall_score(y,oof,pos_label="Negatif"))))
    def deret(k):
        return np.array([r[k] for r in hasil])

    rata = {k:float(deret(k).mean()) for k in ("f1_latih", "f1_validasi", "celah", "recall_negatif")}
    return dict(**rata, min_f1=float(deret("f1_validasi").min()),
                maks_f1=float(deret("f1_validasi").max()), sd_f1=float(deret("f1_validasi").std()),
                min_celah=float(deret("celah").min()), maks_celah=float(deret("celah").max()),
                di_atas_5_poin=int((deret("celah") > .05).sum()), jumlah_lipatan=len(hasil),
                n_latih=len(y), n_negatif=Counter(y)["Negatif"], cek=cek, akhir=akhir,
                metode="MiniLM tetap dan regresi logistik C=3 tanpa bobot kelas. Validasi hanya pada "
                       "partisi latih, lima pengulangan dengan lima lipatan menurut URL lokasi di kolom source.",
                batas=[
                    "F1 makro dan recall dirata-ratakan tanpa bobot antarlipatan. Simpangan baku deskriptif memakai ddof=0.",
                    "Lipatan berulang memakai kembali data. Hasilnya bukan 25 eksperimen independen.",
                    "Lima poin adalah penanda diagnostik dari notebook, bukan ambang baku.",
                    "C dipilih sebelumnya pada data latih yang sama. Evaluasi ini memeriksa sensitivitas pembagian, bukan validasi tersarang.",
                    "Konflik label disaring sebelum pemisahan. Hasil berlaku untuk teks bersih dan dapat terlalu optimistis pada ulasan mentah.",
                    "Lokasi diperkirakan dari URL pencarian. Parafrasa atau beberapa URL untuk usaha yang sama masih mungkin muncul.",
                    "Label mewakili bintang. Kinerja periode baru dan keterwakilan Sukarasa belum teruji memadai."
                ],
                versi={"scikit-learn":sklearn.__version__, "numpy":np.__version__},
                putaran=putaran, lipatan=hasil)


if __name__ == "__main__":
    hasil = evaluasi()
    (ROOT/"hasil_generalisasi.json").write_text(
        json.dumps(hasil, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf8")
    print(json.dumps({k:v for k,v in hasil.items() if k not in {"lipatan","batas"}},indent=2,ensure_ascii=False))
