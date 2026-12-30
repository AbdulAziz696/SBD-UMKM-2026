"""Uji lokal UMKM. Jalankan dengan python uji_aplikasi.py dari folder proyek.

Gunakan --peramban bila Playwright beserta Chromium dan Firefox sudah tersedia.
Tanpa opsi ini, kompatibilitas antarmesin peramban ditandai belum diuji.
Kode tidak mengirim ulasan ke layanan inferensi eksternal.
"""
from pathlib import Path
from importlib.metadata import version
import argparse
import csv
import gc
import json
import os
import platform
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
PAGES = ("Ringkasan", "Peta 3D", "Eksplorasi", "Model", "Topik", "Mutu ISO", "Prediksi")
os.environ.update(SBD_KOLEKSI="0", OMP_NUM_THREADS="2", TOKENIZERS_PARALLELISM="false",
                  STREAMLIT_BROWSER_GATHER_USAGE_STATS="false", HF_HUB_DISABLE_TELEMETRY="1")
if (Path.home()/".cache/huggingface/hub/models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2/refs/main").is_file():
    os.environ.setdefault("HF_HUB_OFFLINE", "1")


def cek(kondisi, pesan):
    if not kondisi:
        raise AssertionError(pesan)


def sama(aktual, target):
    return (all(aktual[k] == target[k] for k in ("sentimen", "topik", "kata"))
            and abs(aktual["skor"] - target["skor"]) < 1e-4)


def tolok_ukur():
    """Waktu fungsi inferensi lokal, di luar UI, pengunduhan dan pemuatan model."""
    import numpy as np
    import psutil
    import mesin
    model = mesin.muat()
    contoh = model[0]["demo"]
    cek(len(contoh) == 3, "Tiga contoh diperlukan untuk mengulangi tolok ukur.")
    awal = [mesin.prediksi(model, r["teks"]) for r in contoh]
    proses = psutil.Process()
    latensi = []
    cocok = 0
    mulai_cpu = time.process_time()
    for i in range(30):
        j = i % len(contoh)
        t = time.perf_counter_ns()
        y = mesin.prediksi(model, contoh[j]["teks"])
        latensi.append((time.perf_counter_ns()-t)/1e6)
        cocok += int(sama(y, awal[j]))
    cpu = time.process_time() - mulai_cpu
    rss = proses.memory_info().rss / (1024**2)
    cek(cocok == len(latensi), "Inferensi berulang tidak konsisten.")
    return dict(n=len(latensi), median_ms=round(float(np.median(latensi)), 3),
                p95_ms=round(float(np.percentile(latensi, 95)), 3), rss_mib=round(rss, 1),
                cpu_s=round(cpu, 3), konsisten=cocok, latensi_ms=[round(t, 6) for t in latensi],
                metode="CPU, tiga contoh bergiliran, 10 putaran setelah satu pemanasan per contoh. "
                       "RSS proses di akhir pengukuran. Waktu CPU kumulatif. P95 dengan interpolasi linear.")


def uji_antarmuka():
    import mesin
    from streamlit.testing.v1 import AppTest
    acuan = json.loads((ROOT/"hasil.json").read_text("utf8"))
    app = AppTest.from_file(str(ROOT/"streamlit_app.py"), default_timeout=210)

    def run(nama):
        app.run()
        cek(not app.exception and not app.error,
            f"{nama} gagal. {[x.message for x in app.exception]} {[x.value for x in app.error]}")

    def click(kunci):
        app.button(key=kunci).click()
        run(kunci)

    run("Mulai")
    cek(app.segmented_control(key="halaman").value == PAGES[0], "Halaman awal tidak sesuai.")
    for nama in PAGES[1:]:
        app.segmented_control(key="halaman").set_value(nama)
        run(nama)
        cek(app.segmented_control(key="halaman").value == nama, f"Gagal membuka {nama}")
        if nama == "Eksplorasi":
            app.selectbox(key="lokasi").select("Sukarasa")
            run("Sukarasa")
            cek(len(app.dataframe[0].value) == acuan_sukarasa(), "Filter wilayah berbeda dari CSV.")
        if nama == "Mutu ISO":
            for bagian in ("Data", "Sentimen", "BERTopic", "Aplikasi", "Prosedur"):
                app.segmented_control(key="iso_bagian").set_value(bagian)
                run(bagian)
                cek(app.segmented_control(key="iso_bagian").value == bagian, "Kendali mutu gagal.")
                cek(any("ISO/IEC" in x.value for x in app.subheader), "Acuan tidak muncul.")
    for i, target in enumerate(acuan["demo"]):
        click(f"contoh_{i}")
        cek(app.text_area(key="teks").value == target["teks"], "Contoh tidak sesuai dengan arsip.")
        click("proses")
        cek(sama(app.session_state["hasil_prediksi"], target), "Prediksi berbeda dari ekspor notebook.")
        cek(any("keputusan usaha" in s.value for s in app.caption), "Batas keputusan tidak muncul.")
        click("hapus")
        cek(app.text_area(key="teks").value == "" and app.session_state["hasil_prediksi"] is None,
            "Masih ada isi atau prediksi setelah tombol Bersihkan.")
    ditolak = ("", "213 !!!", "di dan yang", "https://contoh.invalid/produk")
    for x in ditolak:
        app.text_area(key="teks").set_value(x)
        click("proses")
        cek(app.warning and app.session_state["hasil_prediksi"] is None, "Masukan tanpa isi lolos.")
    teks = "Pesanan seragam tiba rapi dan tepat waktu saat kami membutuhkannya."
    with (ROOT/"reviews.csv").open(encoding="utf-8-sig", newline="") as f:
        cek(all(mesin.normal(r["text"]) != mesin.normal(teks) for r in csv.DictReader(f)),
            "Contoh tambahan sudah muncul dalam korpus.")
    app.text_area(key="teks").set_value(teks)
    click("proses")
    hasil = app.session_state["hasil_prediksi"]
    cek(hasil["sentimen"] in ("Positif", "Negatif") and 0.5 <= hasil["skor"] <= 1 and
        hasil["topik"] in {x["tema"] for x in acuan["topik"]}, "Hasil teks baru tidak valid.")
    app.text_area(key="teks").set_value("  " + teks.upper() + "  ")
    click("proses")
    cek(sama(app.session_state["hasil_prediksi"], hasil), "Perubahan kapital atau spasi mengubah prediksi.")
    cek(mesin.normal("ramah contoh@contoh.invalid @contoh https://contoh.invalid")=="ramah",
        "Kontak sintetis tersisa pada normalisasi.")
    return dict(halaman=len(PAGES), contoh=len(acuan["demo"]), ditolak=len(ditolak),
                reset=len(acuan["demo"]), bagian_iso=5, teks_baru=1, varian_teks=1,
                validasi_kontak="Email, nama akun dan tautan sintetis dihapus saat normalisasi.",
                toleransi_skor=0.0001, skor_dinilai="Sentimen, topik, kata kunci dan selisih absolut skor.")


def acuan_sukarasa():
    with (ROOT/"reviews.csv").open(encoding="utf-8-sig", newline="") as f:
        return sum(r["region"] == "Sukarasa" for r in csv.DictReader(f))


def lintas_peramban(url, tangkapan=None):
    """Buka halaman Mutu ISO memakai dua mesin dan dua lebar layar."""
    from playwright.sync_api import sync_playwright
    if os.name == "nt":
        lokal = Path.home()/"AppData/Local/ms-playwright"
        if lokal.is_dir():
            os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", str(lokal))
    rekam = []
    topik = json.loads((ROOT/"hasil_topik.json").read_text("utf8"))
    sil = {v["k"]:f'{v["silhouette"]:.4f}'.replace(".",",") for v in topik["kandidat"]}
    with sync_playwright() as pw:
        for engine in (pw.chromium, pw.firefox):
            browser = engine.launch(headless=True)
            try:
                for w, h in ((1366, 900), (390, 844)):
                    page = browser.new_page(viewport={"width":w, "height":h})
                    page.set_default_timeout(30000)
                    page.goto(url)
                    page.get_by_text("Mutu ISO", exact=True).first.click()
                    page.get_by_text("Bandingkan jumlah kelompok", exact=True).wait_for()
                    page.get_by_text("6", exact=True).first.click()
                    page.get_by_text("Silhouette", exact=False).filter(has_text=sil[6]).first.wait_for()
                    page.get_by_text("8", exact=True).last.click()
                    page.get_by_text("Silhouette", exact=False).filter(has_text=sil[8]).first.wait_for()
                    if tangkapan and engine.name == "chromium":
                        page.wait_for_timeout(600)
                        page.screenshot(path=str(tangkapan/f"mutu{w}.png"), full_page=True)
                    page.get_by_text("Aplikasi", exact=True).first.click()
                    page.get_by_text("Mutu aplikasi · ISO/IEC 25010:2023", exact=False).first.wait_for()
                    cek(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth+1"),
                        f"Lebar dokumen melebihi layar {engine.name} {w}.")
                    rekam.append(dict(mesin=engine.name, versi=browser.version, lebar=w, tinggi=h))
                    page.close()
            finally:
                browser.close()
    return rekam


def uji_web():
    from mulai_streamlit import cari_port, siap
    port = cari_port(8765)
    server = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
                               "--server.headless=true", "--server.address=127.0.0.1",
                               f"--server.port={port}", "--server.fileWatcherType=none"], cwd=ROOT,
                              creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    try:
        akhir = time.monotonic()+90
        while not siap(port):
            cek(time.monotonic()<akhir and server.poll() is None, "Server Streamlit tidak siap.")
            time.sleep(0.35)
        return lintas_peramban(f"http://127.0.0.1:{port}/")
    finally:
        if server.poll() is None:
            server.terminate()
            server.wait()


def karakteristik(u, k, web):
    hasil = []

    def tambah(nama, bukti, batas, status="Diuji sebagian"):
        hasil.append(dict(nama=nama, status=status, bukti=bukti, batas=batas))

    tambah("Kesesuaian fungsional",
           f'{u["halaman"]} halaman terbuka. Sentimen, topik, kata kunci dan skor {u["contoh"]} contoh sesuai dengan ekspor notebook dengan toleransi skor 0,0001.',
           "Kecocokan memeriksa integrasi. Ketepatan label memerlukan penilaian terpisah.")
    tambah("Efisiensi kinerja",
           f'{k["n"]} inferensi CPU setelah pemanasan. Waktu, penggunaan CPU dan memori proses tercatat.',
           "Waktu respons browser, beban serentak dan puncak memori belum diukur.")
    tambah("Kompatibilitas",
           f'{len(web)} kombinasi mesin peramban dan ukuran layar membuka Mutu ISO, mengubah jumlah kelompok dan membuka bagian Aplikasi.' if web else
           "Uji peramban tidak dijalankan pada pengukuran ini.",
           "Belum ada pengujian di perangkat fisik lain atau pengujian koeksistensi dengan sistem eksternal.",
           "Diuji sebagian" if web else "Belum diuji")
    tambah("Kemampuan interaksi",
           f'Tombol Bersihkan menghapus masukan dan prediksi pada {u["reset"]} percobaan. Kelima bagian evaluasi dapat dipilih.',
           "Kemudahan pakai dan aksesibilitas perlu ditinjau oleh pengguna yang beragam.")
    tambah("Keandalan",
           f'{k["konsisten"]} dari {k["n"]} prediksi berulang konsisten dan masukan tanpa isi menerima peringatan.',
           "Ketahanan jangka panjang, ketersediaan layanan dan pemulihan dari gangguan belum diuji.")
    tambah("Keamanan",
           f'{u["ditolak"]} masukan tanpa isi yang dapat dianalisis ditolak. {u["validasi_kontak"]}',
           "Cakupan hanya validasi masukan. Teks asli tetap ada di sesi. Hindari data pribadi. Belum ada audit keamanan.")
    tambah("Kemudahan pemeliharaan",
           "Skrip terpisah menjalankan ulang pengujian dan membandingkan keluaran aplikasi dengan arsip notebook.",
           "Kemudahan perubahan kode dan waktu perbaikan belum diukur.", "Bukti pendukung")
    tambah("Fleksibilitas",
           "Aplikasi menerima satu teks di luar korpus dan menghasilkan label dan skor konsisten pada variasi kapital dan spasi.",
           "Uji ini belum menilai migrasi sistem, pergantian model, atau penggunaan korpus lain.", "Bukti pendukung")
    tambah("Keselamatan",
           "Peringatan agar pengguna memeriksa konteks sebelum membuat keputusan usaha muncul pada ketiga prediksi.",
           "Efektivitas pencegahan salah tafsir dan dampak rekomendasi belum diuji di lapangan.")
    return hasil


def simpan(k, u, web):
    hasil = dict(acuan="ISO/IEC 25010:2023", sumber="https://www.iso.org/standard/25010",
                 lingkup="Pemetaan terbatas oleh tim proyek. Tidak ada skor kepatuhan atau sertifikasi.",
                 lingkungan={"python":platform.python_version(), "sistem":platform.system(),
                             "streamlit":version("streamlit"), "torch":version("torch"), "omp_threads":2},
                 kinerja=k, uji=u, peramban=web, karakteristik=karakteristik(u,k,web))
    berkas = ROOT/"hasil_aplikasi.json"
    berkas.write_text(json.dumps(hasil, indent=2, ensure_ascii=False)+"\n", encoding="utf8")
    print(berkas.name, k["n"], "inferensi,", u["halaman"], "halaman,", len(web), "konfigurasi peramban.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--peramban", action="store_true", help="Uji dengan Playwright di Chromium dan Firefox.")
    args = parser.parse_args()
    os.chdir(ROOT)
    web = uji_web() if args.peramban else []
    k = tolok_ukur()
    gc.collect()
    u = uji_antarmuka()
    simpan(k, u, web)


if __name__ == "__main__":
    main()
