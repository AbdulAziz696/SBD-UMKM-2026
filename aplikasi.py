"""Antarmuka lokal. Jalankan python aplikasi.py dari folder proyek."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
from pathlib import Path
import re
import threading
import webbrowser


AKAR = Path(__file__).resolve().parent
BATAS = 1500

HALAMAN = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Analisis ulasan · SBD 2026</title>
<style>
*{box-sizing:border-box}
:root{--accent:#16634f;--dark:#183030;--ink:#162a2e;--soft:#647177;--border:#d5dfdf;
 --paper:color-mix(in srgb,var(--accent) 5%,#fbfcfc);
 --tint:color-mix(in srgb,var(--accent) 11%,white)}
body{font:16px/1.4 "Segoe UI",Arial,sans-serif;margin:0;background:var(--paper);color:var(--ink)}
button,textarea{font:inherit;color:inherit}
button{cursor:pointer;transition:background .15s,box-shadow .15s}
button:disabled{cursor:wait;opacity:.7}
:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
main{width:min(1010px,92vw);margin:0 auto;padding:32px 0 24px}
.line{display:flex;align-items:center;gap:12px}
header{justify-content:space-between;font-size:15px;font-weight:600}
.logo{display:grid;place-items:center;height:38px;width:38px;border-radius:12px;
 background:var(--dark);color:#fff}
.logo svg{width:25px;height:25px}
.appname{font-size:19px;font-weight:700;letter-spacing:-.45px}
.tag{border-left:1px solid var(--border);color:var(--soft);margin-left:4px;padding-left:16px}
.local{color:var(--dark);font-size:14px;display:flex;gap:9px;align-items:center}
.dot{width:9px;height:9px;border-radius:100%;background:var(--accent);box-shadow:0 0 0 5px var(--tint)}
h1{font-size:clamp(26px,3.3vw,37px);letter-spacing:-1.15px;line-height:1.15;
 margin:23px 0 24px;font-weight:700;overflow-wrap:anywhere;text-wrap:balance}
h1.long{font-size:27px;margin:17px 0 18px;letter-spacing:-.7px}
.columns{display:grid;grid-template-columns:1.12fr 1fr;align-items:stretch;gap:20px}
.card{border-radius:21px;padding:27px 29px;min-width:0;min-height:392px;
 display:flex;flex-direction:column;border:1px solid var(--border)}
form{background:white;box-shadow:0 7px 18px #10273105}
.row{display:flex;align-items:center;justify-content:space-between;gap:9px}
.fieldname{font-weight:700;font-size:21px;letter-spacing:-.45px}
#count{color:var(--soft);font-variant-numeric:tabular-nums;font-size:14px}
textarea{border:1.4px solid #cbd6d9;border-radius:12px;resize:vertical;width:100%;min-height:120px;
 background:#fcfdfd;display:block;padding:14px 16px;font-size:19px;line-height:1.42;
 margin:13px 0 19px;height:151px;outline:none}
textarea:focus{border-color:var(--accent);outline-offset:1px;outline:2px solid var(--tint)}
textarea::placeholder{color:#758188}
.examples{display:flex;align-items:center;gap:9px;flex-wrap:wrap}
.examples button{border:1px solid var(--border);font-size:14px;font-weight:600;
 background:white;padding:7px 13px;border-radius:9px}
.examples button[aria-pressed=true],.examples button:hover{
 background:var(--tint);border-color:var(--tint);color:var(--dark)}
.actions{margin-top:auto;padding-top:22px;justify-content:space-between}
.actions button{border:none;padding:12px 0;background:transparent;font-weight:600}
#clear{color:#4a5e64;display:flex;align-items:center;gap:7px}
#clear:hover{color:var(--dark);text-decoration:underline}
#go{background:var(--dark);color:white;border-radius:11px;padding:13px 24px;display:flex;
 align-items:center;justify-content:center;gap:18px;font-size:17px}
#go:hover{box-shadow:0 0 0 4px var(--tint)}
.result{background:var(--dark);color:white;border-color:transparent}
.result .row{min-height:24px}
.cap{font-weight:600;font-size:16px;color:#ffffffcf;margin:0 0 4px}
#sentiment{font-size:37px;font-weight:700;letter-spacing:-.85px;line-height:1.13}
.meter{height:7px;border-radius:9px;background:#ffffff38;position:relative;margin:14px 0 8px}
#bar{width:0;background:#fff;position:absolute;inset:0;border-radius:inherit}
.scoretext{font-size:15px;color:#ffffffe0}
#score{font-weight:700;font-size:18px;color:white;font-variant-numeric:tabular-nums}
.topic{margin-top:19px;padding-top:18px;border-top:1px solid #ffffff40}
#topic{font-size:25px;line-height:1.2;font-weight:650;letter-spacing:-.45px;
 overflow-wrap:anywhere;text-wrap:balance}
#topic.long{font-size:21px}
#words{margin-top:14px;display:flex;flex-wrap:wrap;gap:6px}
#words span{background:#ffffff23;padding:4px 10px 5px;border-radius:8px;
 font-size:15px;overflow-wrap:anywhere;max-width:100%}
#explain{color:#ffffffd6;font-size:13px;margin:auto 0 0;padding-top:14px}
#result{display:flex;flex-direction:column;flex:1}
#idle{margin:auto 0;text-wrap:balance}
#idle h2{font-size:27px;letter-spacing:-.55px;margin:13px 0 8px}
#idle p{font-size:17px;color:#ffffffe0;line-height:1.5;margin:0;overflow-wrap:anywhere}
[hidden]{display:none!important}
footer{margin:16px 2px 0;color:#576a6f;font-size:14px;display:flex;justify-content:space-between;gap:7px;flex-wrap:wrap}
details{margin:18px 0 0;border-top:1px solid var(--border);padding-top:12px}
summary{font-weight:650;cursor:pointer;color:var(--dark)}
details p{max-width:82ch;line-height:1.55;margin:12px 0}
details a{color:var(--dark);text-underline-offset:3px}
details li{margin-bottom:.6em}
@media(min-width:850px) and (min-height:740px){main{padding-top:clamp(40px,9vh,106px)}}
@media(max-width:849px){
 main{width:min(640px,92vw);padding-top:20px}
 .columns{grid-template-columns:1fr;gap:16px}
 .card{padding:22px;min-height:330px}
 .local{font-size:13px}
 .tag{display:none}
 h1,h1.long{font-size:27px;margin:19px 0}
 .result{min-height:240px}
 #words span{font-size:14px}
 footer{font-size:13px}
}
@media(max-width:450px){
 .card{padding:18px}
 .examples{gap:6px}
 .examples button{padding:7px 9px;font-size:13px}
 #go{padding:12px 18px;gap:10px}
 #count{font-size:12px}
 .appname{font-size:17px}
 .local{font-size:12px}
 textarea{font-size:17px}
}
</style>
</head>
<body>
<main>
 <header class="line">
  <div class="line">
   <span class="logo" aria-hidden="true"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3h12a3 3 0 0 1 3 3v9a3 3 0 0 1-3 3h-8l-5 3v-3a3 3 0 0 1-2-3V6a3 3 0 0 1 3-3Z"/><path d="M8 13v-3m4 3V7m4 6V9"/></svg></span>
   <span class="appname">Analisis ulasan</span><span class="tag" id="tag"></span>
  </div>
  <div class="local"><span class="dot"></span>Model lokal</div>
 </header>
 <h1 id="title"></h1>
 <div class="columns">
  <form class="card" id="form">
   <div class="row">
    <label class="fieldname" for="text">Ulasan baru</label><span id="count"></span>
   </div>
   <textarea id="text" required placeholder="Tulis pengalaman Anda atau pilih contoh di bawah." maxlength="1500"></textarea>
   <div class="examples" id="examples" role="group" aria-label="Pilih contoh ulasan"></div>
   <div class="line actions">
    <button type="button" id="clear"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M3 4v6h6M3 10a9 9 0 1 1 2 8"/></svg>Bersihkan</button>
    <button id="go" type="submit"><span id="goLabel">Prediksi</span><svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h16m-7-7 7 7-7 7"/></svg></button>
   </div>
  </form>
  <section class="card result" aria-label="Hasil prediksi" aria-live="polite" aria-atomic="true">
   <div id="idle">
    <svg aria-hidden="true" width="43" height="43" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M3 20h18M6 16v-4m6 4V7m6 9V3"/></svg>
    <h2 id="message">Sentimen dan topik</h2>
    <p id="help">Pilih contoh atau tulis ulasan. Tekan Prediksi untuk melihat hasil dan kata kunci topiknya.</p>
   </div>
   <div id="result" hidden>
    <div class="cap">Sentimen</div>
    <div id="sentiment"></div>
    <div class="meter" aria-hidden="true"><div id="bar"></div></div>
    <div class="row scoretext">Skor model<span id="score"></span></div>
    <div class="topic">
     <div class="cap">Topik BERTopic</div>
     <div id="topic"></div>
     <div id="words" aria-label="Kata kunci dominan"></div>
    </div>
    <p id="explain">Skor belum dikalibrasi. Hasil perlu ditinjau bersama teks.</p>
   </div>
  </section>
 </div>
 <details id="mutu" hidden>
   <summary>Lima acuan ISO/IEC dan batas penggunaan</summary>
   <p id="catatan"></p><ul id="rujukan"></ul>
   <p>Periksa kembali isi ulasan sebelum mengambil keputusan usaha. Buka menu Mutu ISO di Streamlit untuk menelaah pengujian. Evaluasi internal ini belum membuktikan kesesuaian penuh atau sertifikasi.</p>
 </details>
 <footer><span>Statistika Big Data 2026 · ULBI · Kelompok 2</span><span>Regresi logistik dan BERTopic</span></footer>
</main>
<script>
const config=__KONFIGURASI__;
const el=id=>document.getElementById(id);
document.documentElement.style.setProperty('--accent',config.warna);
document.documentElement.style.setProperty('--dark',config.gelap);
el('title').textContent=config.judul;
el('title').classList.toggle('long',config.judul.length>51);
el('tag').textContent='Tema '+String(config.nomor).padStart(2,'0');
if(config.acuan){
 el('mutu').hidden=false;
 el('catatan').textContent=config.catatan;
 for(const ref of config.acuan){
    const li=document.createElement('li'), link=document.createElement('a');
    link.href=ref.url;link.textContent=ref.id;link.target='_blank';link.rel='noopener noreferrer';
    li.append(link,document.createTextNode(' · '+ref.fokus+'. '+ref.batas));
    el('rujukan').append(li);
 }
}
document.title=config.judul+' · SBD 2026';
let urutan=0;
function pesan(judul,isi){
 el('result').hidden=true;
 el('idle').hidden=false;
 el('message').textContent=judul;
 el('help').textContent=isi;
}
function tombol(sibuk){
 el('go').disabled=sibuk;
 el('goLabel').textContent=sibuk?'Memproses…':'Prediksi';
}
function berubah(){
 urutan+=1;
 tombol(false);
 const isi=el('text').value;
 el('count').textContent=isi.length.toLocaleString('id-ID')+' / 1.500';
 [...el('examples').children].forEach((b,i)=>b.setAttribute('aria-pressed',String(isi===config.contoh[i])));
 pesan('Sentimen dan topik',isi.trim()?'Tekan Prediksi untuk membaca sentimen dan topik ulasan ini.':'Pilih contoh atau tulis ulasan. Tekan Prediksi untuk melihat hasil dan kata kunci topiknya.');
}
config.contoh.slice(0,3).forEach((teks,i)=>{
 const btn=document.createElement('button');
 btn.type='button';
 btn.textContent='Contoh '+(i+1);
 btn.title=teks;
 btn.onclick=()=>{el('text').value=teks;berubah()};
 el('examples').appendChild(btn);
});
el('text').oninput=berubah;
el('text').onkeydown=e=>{if((e.ctrlKey||e.metaKey)&&e.key==='Enter'&&!el('go').disabled)el('form').requestSubmit()};
el('clear').onclick=()=>{el('text').value='';berubah();el('text').focus()};
el('form').onsubmit=async e=>{
 e.preventDefault();
 const teks=el('text').value.trim();
 if(!teks){pesan('Ulasan masih kosong','Tulis beberapa kata yang menggambarkan pengalaman Anda.');return}
 const id=++urutan;
 tombol(true);
 pesan('Membaca ulasan','Model sedang menghitung sentimen dan mencari topik terdekat.');
 try{
  const respons=await fetch('/prediksi',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({teks})});
  const h=await respons.json();
  if(id!==urutan)return;
  if(!respons.ok){pesan('Prediksi belum tersedia',h.pesan);return}
  el('sentiment').textContent=h.sentimen;
  el('score').textContent=h.skor.toLocaleString('id-ID',{style:'percent',minimumFractionDigits:1,maximumFractionDigits:1});
  el('bar').style.width=h.skor*100+'%';
  el('topic').textContent=h.topik;
  el('topic').classList.toggle('long',h.topik.length>32);
  el('words').replaceChildren();
  h.kata.split(/[,;]+/).map(k=>k.trim()).filter(Boolean).slice(0,5).forEach(k=>{
   const s=document.createElement('span');s.textContent=k;el('words').appendChild(s);
  });
  el('idle').hidden=true;
  el('result').hidden=false;
  if(window.innerWidth<850)el('result').scrollIntoView({block:'nearest'});
 }catch(err){
  if(id===urutan)pesan('Server lokal tidak merespons','Pastikan aplikasi.py masih berjalan lalu ulangi prediksi.');
 }finally{if(id===urutan)tombol(false)}
};
berubah();
</script>
</body></html>"""


def halaman(tema):
    """Buat warna dasar cukup gelap untuk teks putih dan hindari injeksi HTML."""
    aksen = tema["warna"]
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", aksen):
        raise ValueError("Warna pada tema.json harus berupa #RRGGBB.")
    rgb = [int(aksen[i:i+2], 16) for i in (1, 3, 5)]
    dasar = [round(c * .75 + awal * .25) for c, awal in zip(rgb, [9, 23, 36])]
    def luminansi(nilai):
        linear = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055)**2.4
                  for x in (kanal / 255 for kanal in nilai)]
        return sum(l * bobot for l, bobot in zip(linear, (.2126, .7152, .0722)))
    while luminansi(dasar) > .087:
        dasar = [round(c * .94) for c in dasar]
    gelap = "#{:02x}{:02x}{:02x}".format(*dasar)
    konfigurasi = {k: tema[k] for k in ("nomor", "judul", "warna", "contoh")}
    konfigurasi["gelap"] = gelap
    if (AKAR/"hasil_iso.json").is_file() and (AKAR/"hasil_topik.json").is_file():
        uji = json.loads((AKAR/"hasil_iso.json").read_text(encoding="utf8"))
        topik = json.loads((AKAR/"hasil_topik.json").read_text(encoding="utf8"))["utama"]
        cm = uji["klasifikasi"]["matriks_aktual_prediksi"][0]
        sil = format(topik["silhouette"], ".4f").replace(".", ",")
        konfigurasi["acuan"] = uji["acuan"]
        konfigurasi["catatan"] = (f"Dari {sum(cm)} teks uji berbintang rendah, model melewatkan {cm[1]}. "
                                  f"Nilai silhouette {sil} pada {topik['k']} topik menunjukkan bahwa kelompok masih tumpang tindih.")
    data = json.dumps(konfigurasi, ensure_ascii=True).replace("<", "\\u003c")
    return HALAMAN.replace("__KONFIGURASI__", data).encode("utf-8")


def jalankan(port=0, buka=True):
    os.chdir(AKAR)
    from mesin import muat, prediksi

    tema = json.loads((AKAR / "tema.json").read_text(encoding="utf-8-sig"))
    dokumen = halaman(tema)
    model = muat()
    kunci = threading.Lock()

    class Layanan(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def kirim(self, kode, isi, jenis="application/json"):
            if not isinstance(isi, bytes):
                isi = json.dumps(isi, ensure_ascii=False, allow_nan=False).encode("utf-8")
            self.send_response(kode)
            self.send_header("Content-Type", jenis + "; charset=utf-8")
            self.send_header("Content-Length", str(len(isi)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(isi)

        def lokal(self):
            sah = {f"{n}:{self.server.server_port}" for n in ("127.0.0.1", "localhost")}
            return self.headers.get("Host") in sah and self.headers.get("Origin") in {None, *("http://" + s for s in sah)}

        def do_GET(self):
            if not self.lokal():
                return self.kirim(403, {"pesan": "Hanya tersedia secara lokal."})
            if self.path == "/":
                return self.kirim(200, dokumen, "text/html")
            if self.path == "/favicon.ico":
                return self.kirim(204, b"")
            self.kirim(404, {"pesan": "Halaman tidak ditemukan."})

        def do_POST(self):
            if not self.lokal():
                return self.kirim(403, {"pesan": "Hanya tersedia secara lokal."})
            if self.path != "/prediksi":
                return self.kirim(404, {"pesan": "Alamat tidak ditemukan."})
            try:
                n = int(self.headers.get("Content-Length", "0"))
                if not 0 < n <= 20000 or self.headers.get_content_type() != "application/json":
                    raise ValueError
                isi = json.loads(self.rfile.read(n).decode("utf-8"))
                teks = isi.get("teks") if isinstance(isi, dict) else None
                if not isinstance(teks, str) or not 0 < len(teks.strip()) <= BATAS:
                    raise ValueError
            except (TypeError, ValueError, RecursionError):
                return self.kirim(400, {"pesan": "Masukkan satu ulasan sepanjang 1–1.500 karakter."})
            try:
                with kunci:
                    hasil = prediksi(model, teks.strip())
            except ValueError:
                return self.kirim(422, {"pesan": "Belum ada cukup kata yang dikenali. Tambahkan detail pengalaman Anda."})
            except Exception:
                return self.kirim(500, {"pesan": "Model gagal memproses teks. Periksa berkas model dan jalankan ulang aplikasi."})
            kata = hasil["kata"]
            skor = float(hasil["skor"])
            if not math.isfinite(skor) or not 0 <= skor <= 1:
                return self.kirim(500, {"pesan": "Skor model di luar rentang yang diharapkan."})
            self.kirim(200, {
                "sentimen": str(hasil["sentimen"]), "topik": str(hasil["topik"]),
                "kata": ", ".join(map(str, kata)) if isinstance(kata, (tuple, list)) else str(kata),
                "skor": skor,
            })

    with ThreadingHTTPServer(("127.0.0.1", port), Layanan) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print("Aplikasi lokal siap. Tekan Ctrl+C untuk berhenti.", flush=True)
        print(url, flush=True)
        if buka:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=0, help="Gunakan 0 untuk memilih port yang tersedia.")
    parser.add_argument("--tanpa-browser", action="store_true", help="Cetak alamat tanpa membuka peramban.")
    args = parser.parse_args()
    jalankan(args.port, not args.tanpa_browser)
