"""Rekap dua penilaian independen atas 80 ulasan. Tidak menulis berkas.

Masing-masing penilai menyalin lembar_topik.csv menjadi penilai_a.csv atau
penilai_b.csv. Baca kolom text dari reviews.csv menurut nomor rekaman mulai 1
tanpa kepala kolom. Jangan melihat bintang atau hasil penilai lain. Nilai 1
berarti tema menggambarkan isi utama, 0 berarti tidak, dan ragu berarti ambigu.
Isi alasan singkat tanpa identitas pribadi. Simpan CSV UTF-8, lalu jalankan
python rangkum_penilai.py sebelum mendiskusikan perbedaan penilaian.
"""
import csv
from collections import Counter
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KOLOM = ["no", "baris_reviews", "tema_usulan", "sesuai_1_0_ragu", "alasan"]
SKALA = ("1", "0", "ragu")


def _baca(path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        awal = fh.readline()
        fh.seek(0)
        data = csv.DictReader(fh, delimiter=";" if awal.count(";") > awal.count(",") else ",")
        if sorted(data.fieldnames or []) != sorted(KOLOM):
            raise ValueError(f"{path.name} harus memuat kelima kolom asli tanpa duplikasi.")
        hasil = {}
        for row in data:
            if None in row or any(x is None for x in row.values()):
                raise ValueError(f"{path.name} memuat baris dengan jumlah kolom yang keliru.")
            no, rekaman, tema, nilai, alasan = [row[k].strip() for k in KOLOM]
            if not no.isdigit() or no in hasil or not rekaman.isdigit() or not tema:
                raise ValueError(f"{path.name} memuat nomor ganda atau identitas rekaman tidak lengkap.")
            hasil[no] = (rekaman, tema, nilai.casefold(), alasan)
        return hasil


def _stat(pasangan):
    n = len(pasangan)
    kiri, kanan = (Counter(kolom) for kolom in zip(*pasangan))
    sama = sum(a == b for a,b in pasangan)
    pe = sum(kiri[v]*kanan[v] for v in SKALA) / (n*n)

    def proporsi(c):
        jumlah = sum(c.values())
        return {"sesuai":c["1"]/jumlah, "tidak_sesuai":c["0"]/jumlah, "ragu":c["ragu"]/jumlah}

    return {
        "teks":n, "sepakat":sama, "kesepakatan":sama/n,
        "kappa_cohen":(sama/n-pe)/(1-pe) if pe < 1 else None,
        "penilai_a":proporsi(kiri), "penilai_b":proporsi(kanan),
        "gabungan":proporsi(kiri+kanan),
    }


def rangkum(folder=ROOT):
    """Kembalikan ringkasan. Tidak ada skor bila berkas hilang, tidak utuh atau keliru."""
    folder = Path(folder)
    files = [folder / "penilai_a.csv", folder / "penilai_b.csv"]

    def pesan(status, catatan):
        return dict(status=status, catatan=catatan, keseluruhan=None, per_topik=[])

    hilang = [p.name for p in files if not p.is_file()]
    if hilang:
        return pesan("Belum dinilai" if len(hilang) == 2 else "Belum lengkap",
                     "Berkas belum tersedia, " + " dan ".join(hilang) + ".")
    try:
        acuan = _baca(folder / "lembar_topik.csv")
        tema = Counter(r[1] for r in acuan.values())
        if (set(acuan) != {str(i) for i in range(1,81)}
                or len({r[0] for r in acuan.values()}) != 80
                or len(tema) != 8 or set(tema.values()) != {10}):
            raise ValueError("Gunakan templat asli berisi sepuluh ulasan berbeda per topik.")
        if files[0].samefile(files[1]):
            raise ValueError("Kedua penilai perlu memakai salinan berkas yang berbeda.")
        data = [_baca(p) for p in files]
        kosong = []
        for path, rows in zip(files, data):
            if rows.keys() != acuan.keys():
                raise ValueError(f"{path.name} memerlukan 80 nomor seperti pada lembar asli.")
            for no, (rekaman, nama, nilai, alasan) in rows.items():
                if (rekaman, nama) != acuan[no][:2]:
                    raise ValueError(f"{path.name} nomor {no} tidak sesuai rekaman atau tema asli.")
                if nilai and nilai not in SKALA:
                    raise ValueError(f"{path.name} nomor {no} memerlukan nilai 1, 0, atau ragu.")
                if not nilai or not alasan:
                    kosong.append(f"{path.name} nomor {no}")
        if kosong:
            return pesan("Belum lengkap", f"{len(kosong)} baris perlu nilai atau alasan. "
                         f"Periksa {kosong[0]} terlebih dahulu.")
    except (ValueError, csv.Error, OSError) as exc:
        return pesan("Perlu koreksi", str(exc))

    pasang = {no:(data[0][no][2],data[1][no][2]) for no in acuan}
    return dict(
        status="Lengkap",
        catatan="Kesepakatan berarti kedua penilai memilih kategori yang sama, termasuk ragu. "
                "Kappa Cohen tanpa bobot bernilai null jika persetujuan acak bernilai satu. "
                "Proporsi gabungan menghitung dua penilaian per teks. Sepuluh teks per topik "
                "memberi bobot sama kepada tiap topik. Hasil ini tidak mengestimasi prevalensi "
                "dalam korpus. Kemandirian penilai perlu dipastikan oleh tim.",
        keseluruhan=_stat(list(pasang.values())),
        per_topik=[dict(tema=t, **_stat([v for k,v in pasang.items() if acuan[k][1] == t]))
                   for t in sorted(tema)],
        nomor_perlu_diskusi=[int(k) for k,(a,b) in pasang.items() if a != b or a == "ragu"],
    )


if __name__ == "__main__":
    print(json.dumps(rangkum(), ensure_ascii=False, indent=2, allow_nan=False))
