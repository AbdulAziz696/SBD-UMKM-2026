"""Siapkan hanya berkas aplikasi untuk cabang deplo, tanpa membuat commit atau push.

Jalankan dari development. Argumen berupa direktori kosong atau worktree deplo.
CSV sumber dan semua hasil analisis di development tetap utuh.
"""
import argparse
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess

AKAR = Path(__file__).resolve().parent
BERKAS = (
    ".gitignore", ".gitattributes", "streamlit_app.py", "mesin.py", "dashboard.css",
    "rangkum_penilai.py", "parameter.npz", "audit.csv", "lembar_topik.csv",
    "validasi.csv", "matriks_evaluasi.csv", "hasil.json", "hasil_aplikasi.json",
    "hasil_ambang.json", "hasil_generalisasi.json", "hasil_iso.json", "hasil_topik.json",
    "gambar/miniatur.png", "gambar/kuis.png", "ruang/isi.html", "ruang/peta.js",
    "ruang/gaya.css",
)
PANJANG = re.compile(r"\d{7,}")


def siapkan(tujuan: Path) -> None:
    tujuan = tujuan.resolve()
    if tujuan == AKAR or tujuan in AKAR.parents or AKAR in tujuan.parents:
        raise ValueError("Gunakan direktori terpisah di luar sumber.")
    if tujuan.exists() and any(tujuan.iterdir()):
        if not (tujuan/".git").exists():
            raise ValueError("Direktori tujuan harus kosong atau berupa worktree deplo.")
        def git(*args):
            return subprocess.check_output(["git", "-C", str(tujuan), *args], text=True).strip()
        if git("branch", "--show-current") != "deplo" or git("status", "--porcelain"):
            raise ValueError("Gunakan worktree deplo yang bersih.")
        if git("remote", "get-url", "origin") != subprocess.check_output(
                ["git", "-C", str(AKAR), "remote", "get-url", "origin"], text=True).strip():
            raise ValueError("Repositori tujuan berbeda.")
    for nama in BERKAS:
        (tujuan/nama).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(AKAR/nama, tujuan/nama)

    def simpan(nama, teks):
        (tujuan/nama).parent.mkdir(parents=True, exist_ok=True)
        (tujuan/nama).write_text(teks, encoding="utf-8", newline="\n")

    def baca(nama):
        return (AKAR/nama).read_text(encoding="utf-8-sig")

    # Hilangkan kolom URL lokasi yang tidak dibutuhkan tampilan. Pertahankan nomor baris.
    kolom = ["text", "rating", "date", "place", "region"]
    with (AKAR/"reviews.csv").open(encoding="utf-8-sig",newline="") as masuk, \
            (tujuan/"reviews.csv").open("w", encoding="utf-8",newline="") as keluar:
        tulis = csv.DictWriter(keluar, fieldnames=kolom, extrasaction="ignore")
        tulis.writeheader()
        jumlah = 0
        for row in csv.DictReader(masuk):
            row["text"] = PANJANG.sub("[angka]", row["text"])
            tulis.writerow(row)
            jumlah += 1
        if jumlah != json.loads(baca("hasil.json"))["n"]:
            raise ValueError("Jumlah baris tidak cocok dengan hasil analisis.")
    def samarkan(x):
        if isinstance(x,str):
            return PANJANG.sub("[angka]",x)
        if isinstance(x,list):
            return [samarkan(y) for y in x]
        if isinstance(x,dict):
            return {k:samarkan(v) for k,v in x.items()}
        return x
    simpan("ruang/data.json",json.dumps(samarkan(json.loads(baca("ruang/data.json"))),
                                        ensure_ascii=False,separators=(",",":")))
    tema = json.loads(baca("tema.json"))
    tema["kelompok"] = "Kelompok 2 · Statistika Big Data 2026"
    tema["asal"] = tema["asal"].split(" Kolom source")[0] + (
        " Aplikasi menampilkan salinan tanpa URL lokasi. Deretan angka panjang disamarkan.")
    simpan("tema.json", json.dumps(tema, ensure_ascii=False, indent=2)+"\n")
    simpan(".streamlit/config.toml", baca(".streamlit/config.toml").replace('address = "127.0.0.1"\n', ''))
    cpu = """--extra-index-url https://download.pytorch.org/whl/cpu
torch==2.14.1+cpu ; sys_platform == "linux" and platform_machine == "x86_64"
torch==2.14.1 ; sys_platform != "linux" or platform_machine != "x86_64\""""
    deps = baca("requirements_streamlit.txt")
    if deps.count("torch==2.14.1\n") != 1:
        raise ValueError("Periksa kembali versi PyTorch CPU untuk Linux.")
    simpan("requirements.txt", deps.replace("torch==2.14.1\n",cpu+"\n"))
    simpan("README.md", baca("README_deplo.md"))
    print("Aplikasi siap diperiksa di",tujuan)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tujuan",type=Path)
    siapkan(parser.parse_args().tujuan)
