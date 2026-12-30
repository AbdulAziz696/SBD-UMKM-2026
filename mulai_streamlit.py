"""Jalankan Streamlit hanya di komputer ini. Tekan Ctrl+C untuk berhenti."""
from pathlib import Path
from importlib.util import find_spec
import argparse
import http.client
import os
import socket
import subprocess
import sys
import time
import webbrowser

AKAR = Path(__file__).resolve().parent
HOST = "127.0.0.1"
MODUL = ("streamlit", "numpy", "pandas", "plotly", "sentence_transformers", "torch")


def pilih_python():
    """Gunakan Python yang aktif jika lengkap, lalu coba lingkungan proyek."""
    kurang = [m for m in MODUL if find_spec(m) is None]
    if not kurang:
        return sys.executable
    relatif = "Scripts/python.exe" if os.name == "nt" else "bin/python"
    kandidat = [p / relatif for p in (AKAR/".venv", AKAR/"venv", AKAR.parent/".venv")]
    lokal = AKAR / ".sbd-python"
    pilihan = os.getenv("SBD_PYTHON") or (lokal.read_text("utf-8").strip() if lokal.is_file() else "")
    if pilihan:
        kandidat.append(Path(pilihan))
    cek = ("import sys, importlib.util as u; "
           "sys.exit(not all(u.find_spec(m) for m in sys.argv[1:]))")
    for exe in kandidat:
        if not exe.is_file() or exe == Path(sys.executable):
            continue
        try:
            hasil = subprocess.run([str(exe), "-B", "-c", cek, *MODUL], timeout=15)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if hasil.returncode == 0:
            return str(exe)
    sys.exit(f"Modul belum tersedia: {', '.join(kurang)}.\n"
             f'Jalankan python -m pip install -r "{AKAR / "requirements_streamlit.txt"}".')


def cari_port(awal):
    for port in [*range(awal, min(awal + 100, 65536)), 0]:
        with socket.socket() as soket:
            try:
                soket.bind((HOST, port))
                return soket.getsockname()[1]
            except OSError:
                continue
    raise OSError("Tidak ada port lokal yang tersedia.")


def siap(port):
    koneksi = http.client.HTTPConnection(HOST, port, timeout=1)
    try:
        koneksi.request("GET", "/_stcore/health")
        jawaban = koneksi.getresponse()
        return jawaban.status == 200 and jawaban.read(16).strip().lower() == b"ok"
    except (OSError, http.client.HTTPException):
        return False
    finally:
        koneksi.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8501, help="Port awal. Jika sibuk, pilih port berikutnya.")
    parser.add_argument("--tanpa-browser", action="store_true", help="Tampilkan URL tanpa membuka peramban.")
    parser.add_argument("--cek", action="store_true", help="Uji server lokal tanpa membuka peramban lalu berhenti.")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("Gunakan port 1 sampai 65535.")
    if not (AKAR / "streamlit_app.py").is_file():
        sys.exit("streamlit_app.py tidak ditemukan. Ekstrak seluruh folder proyek terlebih dahulu.")
    python = pilih_python()
    env = os.environ.copy()
    env.update(STREAMLIT_BROWSER_GATHER_USAGE_STATS="false", HF_HUB_DISABLE_TELEMETRY="1",
               PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1", TOKENIZERS_PARALLELISM="false",
               OMP_NUM_THREADS="2")
    hf = Path(env.get("HF_HOME", Path.home() / ".cache/huggingface"))
    hub = Path(env.get("HF_HUB_CACHE", env.get("HUGGINGFACE_HUB_CACHE", hf / "hub")))
    cache = hub / "models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2"
    if (cache / "refs/main").is_file():
        env["HF_HUB_OFFLINE"] = "1"
    port = cari_port(args.port)
    url = f"http://{HOST}:{port}/"
    perintah = [python, "-m", "streamlit", "run", "streamlit_app.py",
                f"--server.address={HOST}", f"--server.port={port}", "--server.headless=true",
                f"--browser.serverAddress={HOST}", f"--browser.serverPort={port}",
                "--browser.gatherUsageStats=false", "--server.fileWatcherType=none"]
    print(f"Python: {python}", flush=True)
    print("Menyiapkan Streamlit. Tekan Ctrl+C untuk berhenti.", flush=True)
    proses = subprocess.Popen(perintah, cwd=AKAR, env=env)
    try:
        batas = time.monotonic() + 90
        while proses.poll() is None:
            if siap(port):
                print(f"Streamlit siap di {url}", flush=True)
                if args.cek:
                    return 0
                if not args.tanpa_browser:
                    try:
                        webbrowser.open(url)
                    except (OSError, webbrowser.Error):
                        print("Buka alamat di atas secara manual.", flush=True)
                return proses.wait()
            if time.monotonic() > batas:
                sys.exit("Server belum siap. Periksa pemasangan dari requirements_streamlit.txt.")
            time.sleep(0.3)
        sys.exit("Streamlit berhenti saat dimulai. Periksa pesan di atas dan requirements_streamlit.txt.")
    except KeyboardInterrupt:
        return 0
    finally:
        if proses.poll() is None:
            proses.terminate()
            proses.wait()


if __name__ == "__main__":
    raise SystemExit(main())
