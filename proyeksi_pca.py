"""Proyeksi PCA tiga dimensi untuk lima proyek SBD. Jalankan dari folder proyek."""
from pathlib import Path
import csv
import hashlib
import json
import os
import re
import unicodedata

# Batasi paralelisme BLAS untuk hasil berulang lintas proses.
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE

# Gunakan normalisasi yang sama seperti sel pembentukan matriks MiniLM.
PADAN = {**dict.fromkeys('ga gak ngga nggak gk tdk enggak ngk nda gax ngak g'.split(), 'tidak'),
         'blm':'belum','bgt':'banget','yg':'yang','bgs':'bagus','dgn':'dengan',
         'utk':'untuk','krn':'karena','sdh':'sudah','udh':'sudah','udah':'sudah',
         'tp':'tapi','sm':'sama','sy':'saya','dpt':'dapat','dr':'dari','jg':'juga',
         'bsa':'bisa','klo':'kalau','kalo':'kalau','brg':'barang','hrg':'harga',
         'trs':'terus','gakbisa':'tidak bisa','ok':'oke','antri':'antre','antrian':'antrean'}

def normal(teks):
    s = unicodedata.normalize('NFKC', str(teks)).casefold()
    s = re.sub(r'https?://\S+|www\.\S+|\S+@\S+|@\w+|\[[^]]+\]', ' ', s)
    s = re.sub(r'(.)\1{2,}', r'\1', s)
    token = re.findall('[a-z]+', s)
    return ' '.join(PADAN.get(w,w) for w in token if len(w)>1 or w=='g')


def read_csv(f):
    with f.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def project(folder, index):
    meta = json.loads((folder / "hasil.json").read_text("utf-8-sig"))
    raw = read_csv(folder / "reviews.csv")
    audit = read_csv(folder / "audit.csv")
    n = len(audit)
    row = np.asarray([int(a["baris"]) for a in audit])
    topic = np.asarray([int(a["id_topik"]) for a in audit])
    if n != meta["unik"] or len(raw) != meta["n"] or not np.all(np.diff(row) > 0):
        raise ValueError("Jumlah atau urutan baris audit berbeda dari notebook.")
    if row.min() < 1 or row.max() > len(raw):
        raise ValueError("Nomor ulasan tidak sah.")
    rating = np.asarray([int(raw[x-1]["rating"]) for x in row])
    if not np.all((rating >= 1) & (rating <= 5)):
        raise ValueError("Bintang di luar jangkauan.")
    expected = np.where(rating <= 2, "Negatif", np.where(rating >= 4, "Positif", "Tengah"))
    if not np.array_equal(expected, [a["label"] for a in audit]):
        raise ValueError("Label audit berbeda dari acuan bintang.")

    # Verifikasi urutan seluruh teks dengan kode cache notebook. Teks tidak diekspor.
    norms = (normal(raw[j-1]["text"]) for j in row)
    digest = hashlib.sha256((meta["encoder"] + "\n" + "\n".join(norms)).encode()).hexdigest()
    with np.load(folder / "vektor.npz", allow_pickle=False) as arr:
        if arr["kode"].item() != digest or arr["E"].shape != (n, 384):
            raise ValueError("Urutan vektor MiniLM tidak cocok dengan audit.")
        E = arr["E"].astype(np.float64)
    with np.load(folder / "parameter.npz", allow_pickle=False) as params:
        model_centers = params["pusat"].astype(np.float64)
    ids = sorted(r["id"] for r in meta["topik"])
    if ids != list(range(len(model_centers))):
        raise ValueError("Nomor pusat tidak sejalan dengan ID topik.")
    for r in meta["topik"]:
        if np.count_nonzero(topic == r["id"]) != r["jumlah"]:
            raise ValueError("Jumlah anggota topik tidak cocok dengan hasil.")
    # Suku ||x||² sama untuk semua kandidat pusat pada sebuah baris.
    dist = (model_centers**2).sum(axis=1) - 2*(E @ model_centers.T)
    if not np.array_equal(topic, dist.argmin(axis=1)):
        raise ValueError("Pusat topik terdekat tidak cocok dengan label hasil audit.")

    # PCA pada semua vektor bersih, tanpa bintang, topik atau prediksi sebagai fitur.
    E -= E.mean(axis=0)
    vals, axes = np.linalg.eigh(E.T @ E)
    variance = vals[-3:][::-1] / vals.sum()
    axes = axes[:, -3:][:, ::-1]
    signs = np.sign(axes[np.abs(axes).argmax(axis=0), np.arange(3)])
    coords = E @ (axes * signs)
    # Rata-rata proyeksi seluruh anggota setara proyeksi rata-ratanya.
    centers = np.array([coords[topic == k].mean(axis=0) for k in ids])
    sample = np.random.default_rng(2026 + index).choice(n, min(n, 900), replace=False)
    xyz = np.vstack((coords[sample], centers))
    xyz *= 0.999998 / np.linalg.norm(xyz, axis=1).max()
    xyz = xyz.round(6)
    if not np.isfinite(xyz).all() or np.linalg.norm(xyz, axis=1).max() > 1:
        raise ValueError("Penskalaan koordinat gagal.")
    points = [xyz[k].tolist() + [int(topic[j]), int(rating[j]), int(row[j])]
              for k, j in enumerate(sample)]
    markers = [xyz[len(sample) + k].tolist() + [k] for k in ids]
    out = dict(points=points, centers=markers, variance=variance.round(9).tolist(), n=n)
    (HERE / f"peta{index}.json").write_text(
        json.dumps(out, separators=(",", ":"), allow_nan=False), encoding="utf-8")
    print(index, E.shape, "n sample", len(sample), "counts", np.bincount(topic[sample], minlength=len(ids)),
          "min", xyz.min(axis=0), "max", xyz.max(axis=0), "variance", out["variance"],
          "sum", round(sum(out["variance"]), 6), flush=True)


if __name__ == "__main__":
    project(HERE, 1)
