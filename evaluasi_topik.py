"""Evaluasi keluaran BERTopic UMKM dan sensitivitas K-Means.

Jalankan python evaluasi_topik.py di folder proyek. Skrip membaca parameter
dan vektor tersimpan, tanpa mengubah model atau menimpa lembar penilaian.
Flag --cek-gensim opsional memeriksa C_v terhadap Gensim 4.4.0.

Metode C_v mengikuti Röder, Both, dan Hinneburg (2015), DOI 10.1145/2684822.2685324.
Setiap jendela mencakup satu ulasan penuh, termasuk untuk ulasan panjang.
"""
from __future__ import annotations

import argparse
import csv
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
import unicodedata

import numpy as np
import sklearn
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import (
    adjusted_rand_score, calinski_harabasz_score, davies_bouldin_score,
    pairwise_distances_argmin, silhouette_score,
)
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parent
SEEDS = [2026, 2027, 2028]
KANDIDAT = (6, 8, 10)
S_INIT = 10
N_SIL = 2000


def cek(syarat, pesan):
    if not syarat:
        raise ValueError(pesan)


def baca(nama):
    with (ROOT / nama).open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


# Aturan yang sama dengan bagian 2 pada analisis.ipynb. Penghitungan ulang
# kunci vektor di bawah mendeteksi bila aturan atau urutan rekaman berubah.
PADAN = {**dict.fromkeys("ga gak ngga nggak gk tdk enggak ngk nda gax ngak g".split(), "tidak"),
         "blm":"belum", "bgt":"banget", "yg":"yang", "bgs":"bagus", "dgn":"dengan",
         "utk":"untuk", "krn":"karena", "sdh":"sudah", "udh":"sudah", "udah":"sudah",
         "tp":"tapi", "sm":"sama", "sy":"saya", "dpt":"dapat", "dr":"dari", "jg":"juga",
         "bsa":"bisa", "klo":"kalau", "kalo":"kalau", "brg":"barang", "hrg":"harga",
         "trs":"terus", "gakbisa":"tidak bisa", "ok":"oke", "antri":"antre", "antrian":"antrean"}
STOP = sorted(set(("yang dan di ke dari untuk itu ini atau dengan pada saya aku kami saja nya juga "
                   "ada dalam karena sebagai oleh ya sih deh dong banget lah kalau yg sama jadi sudah "
                   "terus aja seorang the is a of for to in and").split()))


def normal(teks):
    s = unicodedata.normalize("NFKC", str(teks)).casefold()
    s = re.sub(r"https?://\S+|www\.\S+|\S+@\S+|@\w+|\[[^]]+\]", " ", s)
    token = re.findall("[a-z]+", re.sub(r"(.)\1{2,}", r"\1", s))
    return " ".join(PADAN.get(w, w) for w in token if len(w) > 1 or w == "g")


def muat():
    ulasan, audit = baca("reviews.csv"), baca("audit.csv")
    hasil = json.loads((ROOT / "hasil.json").read_text(encoding="utf-8"))
    nomor = np.array([int(a["baris"]) for a in audit])
    cek((np.diff(nomor) > 0).all() and min(nomor) >= 1 and max(nomor) <= len(ulasan),
        "Nomor rekaman di audit.csv tidak urut atau di luar rentang.")
    grup = np.array([int(a["id_topik"]) for a in audit])
    teks = [normal(ulasan[i-1]["text"]) for i in nomor]
    kunci = sha256((hasil["encoder"] + "\n" + "\n".join(teks)).encode()).hexdigest()
    with np.load(ROOT / "vektor.npz", allow_pickle=False) as v:
        cek(kunci == str(v["kode"]), "Teks atau urutan data tidak cocok dengan vektor.npz.")
        E = v["E"].astype(np.float32)
    topik = sorted(hasil["topik"], key=lambda t:t["id"])
    cek(len(topik) == 8 and [t["id"] for t in topik] == list(range(8)),
        "Evaluasi ini khusus untuk delapan topik UMKM.")
    cek(E.shape == (len(audit),384) and np.isfinite(E).all(), "Dimensi atau nilai vektor tidak sah.")
    cek(np.bincount(grup).tolist() == [t["jumlah"] for t in topik], "Ukuran kelompok berubah.")
    with np.load(ROOT / "parameter.npz", allow_pickle=False) as v:
        pusat = v["pusat"]
    # Hitung jarak ulang dalam float64 agar penetapan titik di batas klaster teliti.
    ulang = pairwise_distances_argmin(E.astype(np.float64), pusat.astype(np.float64))
    cek(np.array_equal(ulang, grup), "Pusat tersimpan tidak mereproduksi id_topik di audit.csv.")
    return E, grup, nomor, teks, topik, hasil["silhouette"], kunci


def koherensi(teks, topik, cek_gensim=False):
    """C_v dengan segmentasi satu terhadap himpunan, NPMI, gamma=1 dan kosinus."""
    daftar = [t["kata"] for t in topik]
    cek(all(len(set(kw)) == len(kw) == 6 for kw in daftar), "Perlu enam istilah berbeda per topik.")
    kosakata = sorted({kata for kw in daftar for kata in kw})
    indeks = {k:i for i,k in enumerate(kosakata)}
    # Seperti vektorizer BERTopic, hilangkan stopword, lalu bangun uni/bigram.
    # Hitung sekali per dokumen dan jangan membentuk bigram lintas dokumen.
    cv = CountVectorizer(stop_words=STOP, ngram_range=(1,2), vocabulary=indeks,
                         binary=True, dtype=np.float64)
    X = cv.transform(teks)
    peluang = (X.T @ X).toarray() / len(teks)
    p = np.diag(peluang)
    cek((p > 0).all() and (p < 1).all(), "Ada istilah tanpa variasi di seluruh korpus.")
    bersama = peluang + 1e-12
    npmi = np.log(bersama / np.outer(p, p)) / -np.log(bersama)
    skor = []
    for kw in daftar:
        i = [indeks[kata] for kata in kw]
        A = npmi[np.ix_(i, i)]
        g = A.sum(axis=0)
        pembagi = np.linalg.norm(A, axis=1) * np.linalg.norm(g)
        cek((pembagi > 0).all(), "Konteks istilah memiliki norma nol.")
        skor.append(float(np.mean(A @ g / pembagi)))
    if cek_gensim:
        from gensim.corpora import Dictionary
        from gensim.models.coherencemodel import CoherenceModel
        analisis = cv.build_analyzer()
        unit = [analisis(t) for t in teks]
        model = CoherenceModel(topics=daftar, texts=unit, dictionary=Dictionary(unit),
                               coherence="c_v", window_size=max(map(len, unit)),
                               topn=6, processes=1)
        np.testing.assert_allclose(skor, model.get_coherence_per_topic(), rtol=0, atol=1e-9)
        print("C_v delapan topik cocok dengan Gensim pada toleransi 1e-9.")
    return skor, len(kosakata)


def banding(E, grup):
    """Untuk k=8, gunakan partisi asli sebagai realisasi seed 2026."""
    hasil = []
    for k in KANDIDAT:
        labels = []
        for seed in SEEDS:
            if k == 8 and seed == SEEDS[0]:
                labels.append(grup)
            else:
                model = KMeans(n_clusters=k, random_state=seed, n_init=S_INIT)
                labels.append(model.fit_predict(E))
        y = labels[0]
        nilai = [float(adjusted_rand_score(a,b)) for a,b in combinations(labels, 2)]
        hasil.append(dict(
            k=k,
            silhouette=float(silhouette_score(E, y, sample_size=N_SIL, random_state=SEEDS[0])),
            davies_bouldin=float(davies_bouldin_score(E,y)),
            calinski_harabasz=float(calinski_harabasz_score(E,y)),
            ari=float(np.mean(nilai)),
            ari_per_pasangan=nilai,
        ))
    return hasil


def lembar(nomor, grup, topik):
    """Lembar untuk disalin masing-masing penilai, tanpa nama atau bintang."""
    rng = np.random.default_rng(SEEDS[0])
    indeks = np.concatenate([rng.choice(np.flatnonzero(grup==k), 10, replace=False)
                             for k in range(len(topik))])
    rng.shuffle(indeks)
    rows = [[str(i), str(nomor[idx]), topik[grup[idx]]["tema"], "", ""]
            for i,idx in enumerate(indeks, 1)]
    file = ROOT / "lembar_topik.csv"
    if not file.exists():
        with file.open("x", encoding="utf-8-sig", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["no", "baris_reviews", "tema_usulan", "sesuai_1_0_ragu", "alasan"])
            w.writerows(rows)
    else:
        old = baca(file.name)
        cek([r[:3] for r in rows] == [[r["no"], r["baris_reviews"], r["tema_usulan"]]
             for r in old], "Lembar sampel berbeda. Arsipkan lembar lama sebelum membuat lembar baru.")
    return dict(sampel=len(rows), status="Belum dinilai", berkas=file.name,
        petunjuk="Dua penilai memakai salinan terpisah. Baca hanya text di reviews.csv pada nomor "
        "rekaman mulai 1, tanpa judul kolom. Isi 1 jika tema mewakili isi utama, 0 jika tidak, "
        "atau ragu jika ambigu, disertai alasan singkat. Bandingkan kesepakatan awal, laporkan "
        "proporsi sesuai dan ragu per topik, lalu bahas perbedaan. Sepuluh teks acak per topik "
        "tidak mewakili proporsi alami setiap topik. Lembar ini tidak dinilai otomatis.")


def evaluasi(cek_gensim=False):
    with threadpool_limits(limits=2):
        E, grup, nomor, teks, topik, target, kunci = muat()
        skor, unik = koherensi(teks, topik, cek_gensim)
        kandidat = banding(E, grup)
    utama = next(t.copy() for t in kandidat if t["k"] == 8)
    cek(abs(utama["silhouette"]-target) < 1e-5, "Silhouette berbeda dari hasil notebook.")
    utama.update(c_v=float(np.mean(skor)), diversity=unik/(6*len(topik)), istilah_unik=unik,
                total_istilah=6*len(topik))
    per_topik = [dict(id=t["id"], tema=t["tema"], jumlah=t["jumlah"], c_v=s, kata=t["kata"])
                 for t,s in zip(topik,skor)]
    result = dict(utama=utama, kandidat=kandidat, per_topik=per_topik, sampel_silhouette=N_SIL,
        n=len(teks), seed=SEEDS, n_init=S_INIT, manual=lembar(nomor, grup, topik),
        versi={"scikit-learn":sklearn.__version__, "numpy":np.__version__},
        verifikasi={"kode_vektor":kunci, "topik_cocok_dengan_pusat":len(grup)},
        metode={
            "ruang":"Vektor MiniLM 384 dimensi milik 13.716 ulasan bersih, termasuk bintang 3.",
            "kandidat":"Seed 2026 untuk geometri. Pada k=8 digunakan label BERTopic tersimpan. "
                        "Kandidat lain hanya mengulang tahap K-Means pada vektor yang sama.",
            "silhouette":"Sampel acak identik untuk tiap k, jarak Euclidean. Lebih tinggi lebih baik.",
            "davies_bouldin":"Seluruh korpus. Lebih rendah lebih baik.",
            "calinski_harabasz":"Seluruh korpus. Lebih tinggi lebih baik pada data yang sama.",
            "ari":"Rata-rata Adjusted Rand Index dari tiga pasang seed dalam urutan "
                  "2026–2027, 2026–2028, 2027–2028. Nilai 1 berarti partisi identik.",
            "c_v":"Enam istilah teratas untuk setiap topik. Satu jendela per ulasan. "
                  "Rata-rata kosinus vektor NPMI tiap istilah terhadap vektor gabungan topik, "
                  "kemudian rata-rata antartopik tanpa bobot. Bigram dihitung sebagai satu istilah.",
            "diversity":"Banyaknya istilah berbeda dibagi 48 posisi dalam delapan daftar.",
            "batas":"Ukuran dipilih tim untuk evaluasi yang merujuk ISO/IEC 25059:2023 dan "
                    "ISO/IEC TS 25058:2024. Tidak ada ambang kelulusan ISO yang digunakan. "
                    "Kesesuaian nama topik memerlukan pembacaan independen."
        })
    temp = ROOT / "hasil_topik.json.tmp"
    temp.write_text(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2) + "\n",
                    encoding="utf-8")
    temp.replace(ROOT / "hasil_topik.json")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cek-gensim", action="store_true", help="Uji C_v dengan Gensim 4.4.0")
    r = evaluasi(parser.parse_args().cek_gensim)
    print(json.dumps({k:r[k] for k in ["utama","kandidat","versi"]}, indent=2))
