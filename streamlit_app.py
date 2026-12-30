"""Dashboard lokal untuk satu proyek atau kelima studi Statistika Big Data 2026."""
from pathlib import Path
import base64
import html
import json
import os
import re

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

APP = Path(__file__).resolve().parent
FOLDERS = ["01_umkm_sarijadi_sukarasa","02_layanan_publik_bandung","03_tokopedia_fashion",
           "04_kuliner_lokal","05_layanan_digital"]
PALETTES = [
    ("#0e4537","#d9e6c6","#eef5e5"), ("#173674","#b2c2fd","#edf2ff"),
    ("#462662","#dcc8e9","#f5effb"), ("#6e321c","#fdc59f","#fff2e8"),
    ("#6a350b","#fce6ae","#fff7de")]
NEG, NEUTRAL = "#b14b31", "#95a6b5"
PAGES = ["Ringkasan", "Prediksi", "Eksplorasi", "Peta 3D", "Topik", "Model"]
st.set_page_config(page_title="Analisis ulasan · SBD 2026",page_icon=":material/reviews:",layout="wide",
                   initial_sidebar_state="collapsed")
S = st.session_state
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY","1")
os.environ.setdefault("TOKENIZERS_PARALLELISM","false")
os.environ.setdefault("OMP_NUM_THREADS","2")
if (Path.home()/".cache/huggingface/hub/models--sentence-transformers--paraphrase-multilingual-MiniLM-L12-v2/refs/main").is_file():
    os.environ.setdefault("HF_HUB_OFFLINE","1")

def load(p):
    return json.loads(p.read_text(encoding="utf-8-sig"))

@st.cache_data(show_spinner=False)
def picture(p):
    return "data:image/png;base64,"+base64.b64encode(p.read_bytes()).decode("ascii")

@st.cache_data(show_spinner=False)
def reviews(folder):
    raw=pd.read_csv(folder/"reviews.csv",keep_default_na=False)
    raw.index=pd.RangeIndex(1,len(raw)+1,name="baris")
    raw["rating"]=raw["rating"].astype(int)
    raw["kata"]=raw.text.str.split().str.len()
    return raw

@st.cache_data(show_spinner=False)
def audit(folder):
    return pd.read_csv(folder/"audit.csv",keep_default_na=False).set_index("baris")

def esc(t):
    return html.escape(str(t),quote=True)

def num(x,k=0):
    return f"{x:,.{k}f}".translate(str.maketrans(".,",",."))

def pct(x,k=1):
    return num(x*100,k)+"%"

def point(x):
    return ("+" if x>0 else "")+num(x*100,2)

def goto(name):
    S["halaman"]=name

def switch():
    for key in list(S):
        if key not in ("proyek","halaman"):
            del S[key]
    S["halaman"]="Ringkasan"

folders=[APP]
if os.getenv("SBD_KOLEKSI")=="1":
    folders=[APP.parent/k for k in FOLDERS if (APP.parent/k/"hasil.json").is_file()
             and (APP.parent/k/"tema.json").is_file()]
    if not folders:folders=[APP]
choices={f.name:load(f/"tema.json") for f in folders}
index=next((i for i,x in enumerate(folders) if x==APP),0)
project=S.get("proyek",folders[index].name)
if project not in choices:project=folders[index].name
folder=next(f for f in folders if f.name==project)
t=choices[project]
h=load(folder/"hasil.json")
i=t["nomor"]
if i==1:
    PAGES.append("Mutu ISO")
color=t["warna"]
deep,wash,light=PALETTES[i-1]
topics={r["id"]:r for r in h["topik"]}
memo=S.setdefault("hasil_prediksi",None)
st.html("<style>:root{--accent:"+color+";--deep:"+deep+";--wash:"+wash+";--light:"+light+";}\n"+
        (APP/"dashboard.css").read_text(encoding="utf8")+"</style>")

if len(choices)>1:
    st.selectbox("Pilih proyek",list(choices),index=index,key="proyek",on_change=switch,
                 format_func=lambda k:f"{choices[k]['nomor']:02d}   ·   {choices[k]['judul']}",
                 label_visibility="collapsed")

# Semua halaman tetap bisa dicapai langsung. Pilihan membungkus di layar kecil.
page=st.segmented_control("Halaman",PAGES,key="halaman",required=True,default="Ringkasan",
                          wrap=True,width="stretch",label_visibility="collapsed") or "Ringkasan"

def heading(title,desc):
    st.html(f'<div class="heading"><h1>{esc(title)}</h1><p>{esc(desc)}</p></div>')

def sub(title,desc=""):
    st.html(f'<div class="sub">{esc(title)}</div><div class="desc">{esc(desc)}</div>')

def note(title,desc):
    st.html(f'<div class="memo"><b>{esc(title)}</b>{esc(desc)}</div>')

def stats(*items):
    out=f'<div class="stats" style="--n:{len(items)}">'
    for j,(title,value,hint) in enumerate(items):
        out+=f'<div style="--i:{j}"><label>{esc(title)}</label><b>{esc(value)}</b><small>{esc(hint)}</small></div>'
    st.html(out+"</div>")

def compare(rows):
    out=""
    for label,y,c in rows:
        out+=f'<div style="--bar:{c}"><div class="duo"><span>{esc(label)}</span><b>{pct(y,2)}</b></div><div class="mini"><span style="width:{100*y:.5f}%"></span></div></div>'
    st.html(out)

def graph(fig,key,height=275,margin=None):
    fig.update_layout(height=height,margin=margin or dict(l=5,r=10,b=10,t=16),
        font=dict(family="Segoe UI, Arial, sans-serif",size=13,color="#334e53"),
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        separators=",.",hoverlabel=dict(bgcolor="#153932",font_size=14,font_color="white"),
        dragmode=False,showlegend=False)
    fig.update_xaxes(fixedrange=True,automargin=True)
    fig.update_yaxes(fixedrange=True,automargin=True)
    alts={"ringkas":"Distribusi bintang pada seluruh ulasan awal.","dist":"Sebaran satu sampai lima bintang setelah filter.","kata":"Jumlah ulasan per kelompok panjang teks.","skenario":"Perbandingan metrik pada model mayoritas, dasar, dan hasil tuning.","matrix":"Label bintang dibandingkan dengan hasil prediksi model terpilih.","topics":"Jumlah atau porsi bintang rendah per topik."}
    st.plotly_chart(fig,width="stretch",theme=None,key=key,alt=alts[key],
        config={"displayModeBar":False,"scrollZoom":False,"responsive":True})

def distribution(counts,key,mode="Persentase"):
    labels=[str(k)+" bintang" for k in range(1,6)]
    counts=[int(counts.get(k,0)) for k in range(1,6)]
    shares=[v/max(1,sum(counts)) for v in counts]
    vals=shares if mode=="Persentase" else counts
    desc=[f"{num(v)} ulasan  ·  {pct(p,2)}" for v,p in zip(counts,shares)]
    fig=go.Figure(go.Bar(y=labels,x=vals,orientation="h",
        marker=dict(color=[NEG,"#d49273",NEUTRAL,color,deep],cornerradius=5),
        text=[pct(v) if mode=="Persentase" else num(v) for v in vals],
        textposition="outside",textfont=dict(size=14,color=deep),cliponaxis=False,
        customdata=desc,hovertemplate="%{y}<br>%{customdata}<extra></extra>"))
    fig.update_layout(bargap=.42)
    fig.update_xaxes(range=[0,(max(vals) or 1)*1.31],visible=False)
    fig.update_yaxes(showgrid=False,ticksuffix="   ",type="category",categoryorder="array",categoryarray=labels)
    graph(fig,key,215 if key=="ringkas" else 226)

def table(rows):
    rows=rows.rename(columns={"rating":"Bintang","text":"Ulasan","place":"Produk" if i==3 else "Tempat","date":"Tanggal","region":"Wilayah","label":"Label","prediksi_uji":"Prediksi"})
    rows=rows.loc[:,[c for c in rows if rows[c].astype(str).str.strip().ne("").any()]]
    st.dataframe(rows,hide_index=True,width="stretch",height=min(358,45+36*len(rows)),alt="Sampel teks ulasan beserta bintang pada data pilihan.",
                 column_config={"Ulasan":st.column_config.TextColumn(width="large")})

def summary():
    dominant=max(("Positif","Negatif"),key=lambda k:h["asli"][k])
    label="4–5" if dominant=="Positif" else "1–2"
    val=h["asli"][dominant]
    st.html(f"""<div class="hero"><article>
    <div class="eyebrow">Analisis ulasan · {"Capstone Project 2" if i==1 else "Studi pembanding"}</div>
    <h1>{esc(t['judul'])}</h1><p><b>{pct(val/h['n'])}</b> dari {num(h['n'])} ulasan memberi {label} bintang.</p></article>
    <img src="{picture(folder/'gambar/miniatur.png')}" alt=""></div>""")
    stats(("Ulasan",num(h["n"]),"data awal"),("Teks unik",num(h["unik"]),f'{num(h["kelas"]["Tengah"])} berbintang 3'),
          ("F1 makro",pct(h["uji_model"]["Tuning"]["F1"],2),f'{num(h["uji"])} teks uji'),("Topik",str(len(topics)),"BERTopic"))
    left,right=st.columns([1,1],gap="small")
    with left,st.container(key="kiri",height="stretch"):
        sub("Sebaran bintang","Persentase dari seluruh ulasan.")
        distribution({int(k):v for k,v in h["rating"].items()},"ringkas")
        st.button("Buka peta 3D",key="putar_peta",icon=":material/360:",on_click=goto,args=("Peta 3D",),width="stretch")
    with right,st.container(key="kanan",height="stretch"):
        a,b=h["indikator"]
        sub(["","Waktu tunggu","Antrean layanan","Ketidaksesuaian produk","Lamanya pelayanan","Kendala masuk akun"][i],
            "Porsi ulasan yang menyebut hal ini di setiap kelompok.")
        compare([("Bintang "+v["bintang"],v["proporsi"],c) for v,c in [(a,NEG),(b,color)]])
        note("Saran untuk pengelola",t["aksi"])
        st.button("Coba prediksi",key="coba",icon=":material/rate_review:",type="primary",on_click=goto,args=("Prediksi",),width="stretch")

def reset_filter():
    for nama in list(S):
        if nama in ("lokasi","cari","bintang","satuan") or nama.startswith("tempat_"):
            del S[nama]

def explore():
    heading("Cari ulasan","Saring data berdasarkan kata, tempat, atau jumlah bintang.")
    raw=reviews(folder)
    with st.container(key="filter"):
        unit="region" if i==1 else "place"
        with st.container(horizontal=True,vertical_alignment="bottom",gap="small"):
            keyword=st.text_input("Kata atau frasa",max_chars=120,placeholder="Misalnya, menunggu pesanan" if i==1 else "Cari dalam teks ulasan",key="cari")
            st.button("Atur ulang", icon=":material/restart_alt:",key="reset_filter",on_click=reset_filter)
        kolom=st.columns([1,1.5,1.05] if i==1 else [1,1.25],vertical_alignment="center")
        with kolom[0]:
            options=sorted(raw[unit].dropna().unique().tolist())
            if len(options)>1:
                name="Wilayah" if i==1 else "Produk" if i==3 else "Gerai"
                site=st.selectbox(name,["Semua"]+options,key="lokasi")
            else:
                site="Semua"
                st.selectbox("Sumber",options,disabled=True)
        if i==1:
            places=raw if site=="Semua" else raw[raw.region.eq(site)]
            place=kolom[1].selectbox("Tempat",["Semua"]+sorted(places.place.unique().tolist()),key="tempat_"+site)
        stars=kolom[-1].slider("Rentang bintang",1,5,(1,5),key="bintang")
        valid=raw.rating.between(*stars)
        if keyword.strip():valid &= raw.text.str.contains(keyword.strip(),case=False,regex=False,na=False)
        if site!="Semua":valid &= raw[unit].eq(site)
        if i==1 and place!="Semua":valid &= raw.place.eq(place)
        result=raw[valid]
    if not len(result):
        st.info("Tidak ada ulasan yang cocok. Ubah kata pencarian atau pilih Atur ulang.")
        return
    stats(("Ulasan terpilih",num(len(result)),pct(len(result)/len(raw))+" dari data awal"),
          ("Rata-rata bintang",num(result.rating.mean(),2),"skala 1 sampai 5"),
          ("Bintang 1–2",pct((result.rating<=2).mean()),num((result.rating<=2).sum())+" ulasan"),
          ("Median panjang",num(result.kata.median(),1),"kata per ulasan"))
    with st.container(key="boks"):
        sub("Ulasan yang cocok","Maksimal 300 ulasan. Buka sel teks untuk membaca ulasan lengkap.")
        table(result[["rating","text","place","region","date"]].head(300))
        grouped=result.groupby("rating").size().reindex(range(1,6),fill_value=0).rename("jumlah_ulasan")
        st.download_button("Unduh rekap bintang",grouped.to_csv(index_label="bintang").encode("utf-8-sig"),
                          file_name=f"distribusi_{i:02d}.csv",mime="text/csv",icon=":material/download:")
    l,r=st.columns(2)
    with l,st.container(key="kiri"):
        sub("Bintang pada hasil filter")
        mode=st.segmented_control("Satuan",["Persentase","Jumlah"],default="Persentase",required=True,key="satuan",label_visibility="collapsed")
        distribution(result.rating.value_counts().to_dict(),"dist",mode)
    with r,st.container(key="kanan"):
        sub("Panjang ulasan","Jumlah kata berdasarkan spasi sebelum normalisasi.")
        bins=[0,4,9,19,39,79,np.inf]
        labels=["0–4","5–9","10–19","20–39","40–79","80+"]
        vals=pd.cut(result.kata,bins,right=True,include_lowest=True,labels=labels).value_counts(sort=False)
        g=go.Figure(go.Bar(x=labels,y=vals.values,marker=dict(color=color,cornerradius=5),customdata=[num(int(y)) for y in vals.values],
                          hovertemplate="%{x} kata<br>%{customdata} ulasan<extra></extra>"))
        g.update_yaxes(gridcolor="#e1ece9",rangemode="tozero",tickformat=",.0f",nticks=5)
        g.update_xaxes(type="category")
        graph(g,"kata",277)
    with st.expander("Asal data dan cara kerja filter"):
        st.write(t["asal"])
        st.caption("Filter hanya mengubah tampilan. Hasil pelatihan dan pengujian tetap sama.")

def evaluate():
    heading("Kinerja model",f'Regresi logistik dan MiniLM · Data dipisah berdasarkan {h["unit"]}.')
    U=h["uji_model"]
    stats(("Data latih",num(h["latih"]),"validasi silang 4 lipatan"),("Data uji",num(h["uji"]),"dua kelas sentimen"),
          ("F1 makro",pct(U["Tuning"]["F1"],2),"data uji"),("Perubahan F1",point(h["delta"]),"poin dari model dasar"))
    if i==1 and (folder/"hasil_generalisasi.json").is_file():
        gen=load(folder/"hasil_generalisasi.json")
        akhir=gen["akhir"]
        missed=h["matriks"]["Tuning"][0]
        note("Apakah ada overfitting?",
             f'F1 makro latih {pct(akhir["f1_latih"],2)} dan uji {pct(akhir["f1_uji"],2)}. '
             f'Selisih {num(akhir["celah"]*100,2)} poin dari skor sebelum pembulatan belum menunjukkan overfitting berat. '
             f'Model masih melewatkan {missed[1]} dari {sum(missed)} ulasan berbintang rendah.')
        with st.expander("Lihat validasi di 25 pembagian data"):
            st.write(gen["metode"])
            st.write(f'Rata-rata F1 makro latih {pct(gen["f1_latih"],2)} dan validasi {pct(gen["f1_validasi"],2)}. '
                     f'Selisih rata-rata {num(gen["celah"]*100,2)} poin. F1 validasi berkisar antara '
                     f'{pct(gen["min_f1"],2)} dan {pct(gen["maks_f1"],2)}.')
            st.write(f'Pada {gen["di_atas_5_poin"]} dari {gen["jumlah_lipatan"]} lipatan, selisih melebihi 5 poin. '
                     'Lima poin dipakai sebagai penanda untuk ditinjau. Lipatan memakai data yang sama secara berulang.')
            st.caption("Parameter sudah dipilih menggunakan data latih ini. Penyaringan konflik label sebelum pemisahan bisa membuat skor lebih optimistis. Kinerja pada periode baru belum diketahui.")
            st.download_button("Unduh hasil validasi ulang",(folder/"hasil_generalisasi.json").read_bytes(),
                               "hasil_generalisasi.json","application/json",on_click="ignore")
            if (folder/"hasil_ambang.json").is_file():
                ambang=load(folder/"hasil_ambang.json")
                sub("Jika ambang negatif diturunkan")
                tabel=[]
                for kandidat in ambang["kandidat"]:
                    nilai=kandidat["rerata_25_lipatan"]
                    tabel.append({"Ambang":num(kandidat["ambang_negatif"],2),
                                  "F1 makro":pct(nilai["f1_makro"],2),
                                  "Recall negatif":pct(nilai["recall_negatif"],2),
                                  "Presisi negatif":pct(nilai["presisi_negatif"],2)})
                st.dataframe(pd.DataFrame(tabel),hide_index=True,width="stretch",
                             alt="Pada validasi, ambang 0,35 menangkap lebih banyak ulasan negatif daripada 0,50 dengan presisi lebih rendah.")
                st.caption("Hasil eksplorasi pada 10.709 ulasan latih. Ambang 0,35 menghasilkan F1 tertinggi dari lima pilihan, tetapi lebih banyak ulasan positif ikut ditandai. Aplikasi tetap memakai 0,50 sampai ada pengujian pada data baru.")
    a,b=st.columns([1,1])
    with a,st.container(key="plot"):
        sub("Perbandingan model","Presisi, recall dan F1 memakai rata-rata makro.")
        metric=st.segmented_control("Metrik",["F1","Akurasi","Presisi","Recall"],key="metrik",default="F1",
                                    required=True,wrap=True,label_visibility="collapsed") or "F1"
        values=[v[metric] for v in U.values()]
        fig=go.Figure(go.Bar(x=list(U),y=values,marker=dict(color=[NEUTRAL,"#557485",color],cornerradius=5),
            text=[pct(x,2) for x in values],textposition="outside",textfont=dict(size=14),
            hovertemplate="%{x}<br>"+metric+"  %{text}<extra></extra>"))
        fig.update_yaxes(range=[0,1.14],tickformat=".0%",gridcolor="#e0e8e6",dtick=.25)
        graph(fig,"skenario",274)
        st.caption("Mayoritas selalu memilih kelas terbesar pada data latih. Tuning memilih parameter melalui validasi silang.")
    with b,st.container(key="matriks"):
        sub("Matriks klasifikasi","Baris menunjukkan kelas bintang. Kolom menunjukkan prediksi.")
        which=st.segmented_control("Model matriks",list(U),default="Tuning",required=True,wrap=True,
                                   key="skenario_pilih",label_visibility="collapsed") or "Tuning"
        cm=np.array(h["matriks"][which])
        rel=cm/cm.sum(axis=1,keepdims=True).clip(min=1)
        categories=["Negatif","Positif"]
        chart=go.Figure(go.Heatmap(z=rel,x=categories,y=categories,colorscale=[[0,light],[.5,wash],[1,deep]],zmin=0,zmax=1,
            xgap=5,ygap=5,showscale=False,customdata=[[f"{num(v)} ulasan" for v in row] for row in cm],
            hovertemplate="Acuan %{y}<br>Prediksi %{x}<br>%{customdata}<extra></extra>"))
        for y in range(2):
            for x in range(2):
                chart.add_annotation(x=categories[x],y=categories[y],showarrow=False,
                   text=f"<b>{num(cm[y,x])}</b><br>{pct(rel[y,x])}",font=dict(size=16,color="white" if rel[y,x]>.72 else "#152e32"))
        chart.update_xaxes(side="top",showgrid=False)
        chart.update_yaxes(autorange="reversed",showgrid=False)
        graph(chart,"matrix",274)
        st.caption(f'{num(cm[0,1])} dari {num(cm[0].sum())} ulasan negatif diprediksi positif. Persentase dihitung per baris.')
    lo,hi=h["interval"][0][1],h["interval"][1][1]
    with st.expander("Bandingkan fitur, parameter, dan pengaruh tuning"):
        st.write(f"Perubahan F1 setelah tuning memiliki interval bootstrap 95% dari {point(lo)} hingga {point(hi)} poin.")
        st.caption(("Rentang mencakup nol. Bukti perbedaan masih lemah. " if lo<=0<=hi else "Rentang berlaku untuk sampel uji ini. ")+h["diagnosis"])
        data=pd.DataFrame.from_dict(h["ciri"],orient="index")[["Latih","CV","SD","Celah"]]
        data.columns=["F1 latih","F1 validasi","Simpangan baku","Celah"]
        data.index.name="Metode"
        st.dataframe(data.map(lambda v:num(v,4)),width="stretch",alt="Perbandingan F1 latih dan validasi silang untuk setiap metode.")
        st.write("Nilai C terbaik",h["cv"]["lr__C"])
        st.caption("Bobot kelas "+("seimbang." if h["cv"]["lr__class_weight"] else "seragam.")+
                   " Rentang di atas mengukur selisih F1 pada uji akhir, sedangkan tabel ini menunjukkan validasi pada data latih.")
        st.download_button("Unduh validasi 14 kombinasi",(folder/"validasi.csv").read_bytes(),"validasi.csv","text/csv")
    opened=st.expander("Baca contoh kesalahan model setelah tuning",on_change="rerun")
    if opened.open:
      with opened:
        au=audit(folder)
        test=au[(au.partisi=="Uji")&(au.prediksi_uji!=au.label)]
        if len(test):
            table(reviews(folder).join(test,how="inner")[["text","rating","label","prediksi_uji"]].head(100))
            st.caption("Maksimal 100 contoh. Bintang 1–2 menjadi acuan negatif, sedangkan bintang 4–5 menjadi acuan positif.")
        else:st.write("Semua prediksi sesuai label acuan.")

def by_topic():
    heading("Topik ulasan",f'BERTopic mengelompokkan {num(h["unik"])} teks bersih, termasuk bintang 3, ke dalam {len(topics)} topik.')
    right,left=st.columns([1,1.15])
    with right,st.container(key="rincian"):
        sub("Pilih topik")
        selected=st.selectbox("Pilih topik",list(topics),index=list(topics).index(h["fokus"]),
                     format_func=lambda k:topics[k]["tema"],label_visibility="collapsed",key="pilih_topik")
        tp=topics[selected]
        st.html(f'<div class="desc">Kata kunci dominan</div><div style="font-size:18px;font-weight:650;color:var(--deep)">{esc(", ".join(tp["kata"][:5]))}</div>')
        compare([("Bintang 1–2",tp["negatif"]/tp["jumlah"],NEG),("Bintang 3",tp["tengah"]/tp["jumlah"],NEUTRAL),("Bintang 4–5",tp["positif"]/tp["jumlah"],color)])
        st.html(f'<blockquote class="review">“{esc(tp["contoh"])}”</blockquote><div class="desc">Ulasan nomor {num(tp["baris"])} dari data awal</div>')
    with left,st.container(key="kiri"):
        sub("Bandingkan topik")
        choice=st.segmented_control("Ukuran",["Jumlah teks","Porsi bintang 1–2"],default="Jumlah teks",required=True,label_visibility="collapsed")
        is_size=choice=="Jumlah teks"
        calc=lambda r:r["jumlah"] if is_size else r["negatif"]/r["jumlah"]
        rows=sorted(topics.values(),key=calc)
        def wrap(s):
            import textwrap
            return "<br>".join(textwrap.wrap(s,width=22,break_long_words=False))
        vals=[calc(r) for r in rows]
        fig=go.Figure(go.Bar(x=vals,y=[wrap(r["tema"])+(" ◀" if r["id"]==selected else "") for r in rows],orientation="h",
           marker=dict(color=[deep if r["id"]==selected else wash for r in rows],cornerradius=4),
           text=[num(v) if is_size else pct(v) for v in vals],textposition="outside",cliponaxis=False,
           textfont=dict(size=13,color=deep),hovertemplate="%{y}<br>"+choice+"  %{text}<extra></extra>"))
        fig.update_xaxes(visible=False,range=[0,max(vals)*1.40 or 1])
        fig.update_yaxes(type="category",showgrid=False,ticksuffix="  ",tickfont=dict(size=12))
        fig.update_layout(bargap=.45)
        graph(fig,"topics",max(345,len(rows)*55))
        st.caption("◀ menandai topik pilihan. Persentase dihitung per topik.")
    opened=st.expander(f'Baca sampel dari {num(tp["jumlah"])} teks tentang {tp["tema"].lower()}',on_change="rerun")
    if opened.open:
      with opened:
        au=audit(folder)
        ids=au[au.id_topik==selected].index
        table(reviews(folder).loc[ids[:100],["rating","text","place","date"]])
        st.caption("Maksimal 100 teks dari topik pilihan.")
    note("Cara membaca topik",f'Skor silhouette {num(h["silhouette"],3)}. K-Means memilih satu kelompok per teks. Ulasan yang memuat beberapa pengalaman perlu dibaca kembali.')

@st.cache_resource(show_spinner=False)
def encoder(name):
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(name,device="cpu")

@st.cache_resource(show_spinner=False)
def model(project_path):
    info=load(project_path/"hasil.json")
    with np.load(project_path/"parameter.npz",allow_pickle=False) as z:
        param={k:z[k] for k in z.files}
    return info,param,encoder(info["encoder"])

def fill_text(value=""):
    S["teks"]=value
    S["hasil_prediksi"]=None

def predict():
    heading("Prediksi sentimen","Masukkan ulasan atau pilih contoh. Hindari data pribadi.")
    a,b=st.columns([1.12,1])
    with a,st.container(key="tanya"):
        sub("Teks ulasan")
        contoh=["Pesanan lama","Jahitan rapi","Antrean"] if i==1 else ["Contoh 1","Contoh 2","Contoh 3"]
        with st.container(horizontal=True,gap="xsmall"):
            for j,judul in enumerate(contoh):
                st.button(judul,key=f"contoh_{j}",on_click=fill_text,args=(h["demo"][j]["teks"],))
        text=st.text_area("Ulasan",key="teks",max_chars=1500,height=144,label_visibility="collapsed",
                          placeholder="Tulis pengalaman Anda di sini…") or ""
        if S["hasil_prediksi"] and S["hasil_prediksi"]["teks"]!=text.strip():S["hasil_prediksi"]=None
        with st.container(horizontal=True):
            run=st.button("Prediksi",key="proses",type="primary",icon=":material/arrow_forward:")
            st.button("Bersihkan",key="hapus",on_click=fill_text)
        if run:
            S["hasil_prediksi"]=None
            if len(text)>1500:
                st.warning("Batasi masukan hingga 1.500 karakter.")
            elif not re.search("[a-zA-Z]",text):
                st.warning("Masukkan ulasan yang berisi kata bermakna.")
            else:
                try:
                    with st.spinner("Menyiapkan MiniLM dan membaca ulasan…"):
                        import mesin
                        normalized=mesin.normal(text)
                        if not mesin.ringkas(normalized):
                            st.warning("Tambahkan kata yang menjelaskan pengalaman Anda.")
                        else:
                            res=mesin.prediksi(model(folder),text.strip())
                            S["hasil_prediksi"]=dict(teks=text.strip(),**res)
                except (OSError,RuntimeError,ImportError,ValueError,KeyError) as error:
                    st.error("Model belum dapat dimuat. Periksa paket Python, parameter proyek, dan ketersediaan MiniLM. Periksa panduan di README.md.")
                    with st.expander("Rincian kesalahan"):
                        st.text(str(error))

    with b,st.container(key="hasil"):
        out=S["hasil_prediksi"]
        if not out:
            st.html(f'<div class="result"><div><div class="eyebrow">Hasil prediksi</div><div class="sub">Siap membaca ulasan</div></div><img src="{picture(folder/"gambar/kuis.png")}" alt=""></div>')
            st.write("Pilih **Prediksi** untuk melihat sentimen, skor, dan topik.")
        else:
            c=color if out["sentimen"]=="Positif" else NEG
            score=out["skor"]
            st.html(f"""<div style="--bar:{c}"><div class="eyebrow">Prediksi sentimen</div>
            <div class="pick">{esc(out["sentimen"])}</div><div class="duo">Skor model<b>{pct(score,2)}</b></div>
            <div class="mini"><span style="width:{100*score:.5f}%"></span></div></div>""")
            sub(out["topik"],"Topik terdekat berdasarkan vektor kalimat")
            note("Kata kunci topik",out["kata"])
            st.caption("Skor model belum dikalibrasi sebagai peluang kebenaran.")
            if i==1:
                st.caption("Baca kembali ulasan sebelum membuat keputusan usaha. Keluhan bisa terlewat.")
            with st.expander("Periksa teks setelah normalisasi"):
                import mesin
                st.text(mesin.normal(out["teks"]))
    with st.expander("Cara kerja prediksi"):
        st.write("MiniLM dimuat saat pertama dipakai. Jika belum tersimpan, model perlu diunduh sekali. Prediksi diproses di komputer yang menjalankan Streamlit. Hindari data pribadi.")
        st.write("Model hanya memiliki dua kelas. Ulasan netral atau campuran tetap memperoleh satu label. Untuk melihat pengaruh konteks, ubah bagian pujian atau keluhan pada contoh ketiga lalu jalankan lagi.")

def spatial():
    heading("Peta ulasan 3D","Seret untuk memutar. Pilih satu titik untuk membaca ulasannya.")
    scene=st.components.v2.component("peta_ulasan_3d",
        html=(APP/"ruang/isi.html").read_text("utf8"),
        css=(APP/"ruang/gaya.css").read_text("utf8"),
        js=(APP/"ruang/peta.js").read_text("utf8"))
    payload=load(folder/"ruang/data.json")
    scene(data=payload,key="orbital_"+str(i))
    st.caption(f'Sampel acak tanpa pengembalian dari {num(h["unik"])} teks bersih. Untuk hitungan lengkap, buka halaman Topik.')

def quality():
    heading("Mutu ISO","Lima acuan ISO/IEC untuk evaluasi internal. Cakupan pengujian terbatas dan belum ada sertifikasi.")
    if not (folder/"hasil_iso.json").is_file():
        st.info("Hasil evaluasi belum tersedia. Jalankan evaluasi_iso.py dari paket lengkap.")
        return
    iso=load(folder/"hasil_iso.json")
    data,kl=iso["data"],iso["klasifikasi"]
    cfg={"BERTopic":"25059", "Sentimen":"4213", "Data":"5259-2", "Aplikasi":"25010", "Prosedur":"25058"}
    bagian=st.segmented_control("Pilih bagian evaluasi",list(cfg),default="BERTopic",required=True,
                                 key="iso_bagian",width="stretch",wrap=True,label_visibility="collapsed") or "BERTopic"
    ref=next(v for v in iso["acuan"] if cfg[bagian] in v["id"])
    st.subheader(f'{ref["fokus"]} · {ref["id"]}',anchor=False)

    topik=load(folder/"hasil_topik.json") if (folder/"hasil_topik.json").is_file() else {}
    ap=load(folder/"hasil_aplikasi.json") if (folder/"hasil_aplikasi.json").is_file() else {}
    manual=None
    if (folder/"rangkum_penilai.py").is_file():
        from rangkum_penilai import rangkum
        manual=rangkum(folder)
    if bagian=="BERTopic":
        if topik:
            utama=topik["utama"]
            stats(("Topik model",num(utama["k"]),f'{num(topik["n"])} ulasan bersih'),
                  ("Koherensi Cᵥ",num(utama["c_v"],4),"rata-rata antartopik"),
                  ("Keragaman",pct(utama["diversity"],2),f'{utama["istilah_unik"]} dari {utama["total_istilah"]} istilah unik'),
                  ("Sampel penilaian",num(topik["manual"]["sampel"]),(manual or topik["manual"])["status"].lower()))
            left,right=st.columns([1.04,1],border=True)
            with left:
                sub("Bandingkan jumlah kelompok","Pilihan ini hanya mengubah angka pembanding K-Means.")
                opsi={str(x["k"]):x for x in topik["kandidat"]}
                nilai=st.segmented_control("Jumlah kelompok",list(opsi),default=str(utama["k"]),required=True,
                                           key="iso_k",label_visibility="collapsed")
                r=opsi[nilai or str(utama["k"])]
                for label,key in (("Silhouette","silhouette"),("Davies–Bouldin","davies_bouldin"),
                                  ("Calinski–Harabasz","calinski_harabasz"),("Stabilitas ARI","ari")):
                    st.text(f'{label}    {num(r[key],4)}')
                with st.expander("Cara membaca skor"):
                    st.write("Nilai Davies–Bouldin yang lebih rendah lebih baik. Untuk tiga ukuran lain, nilai yang lebih tinggi lebih baik.")
                    st.write("Silhouette memakai sampel 2.000 teks yang sama. ARI membandingkan tiga pasang hasil pengelompokan.")
            with right:
                sub("Periksa topik","Koherensi mengukur kemunculan bersama enam istilah.")
                by_name={r["tema"]:r for r in topik["per_topik"]}
                nama=st.selectbox("Topik model",list(by_name),key="iso_tema",label_visibility="collapsed")
                tp=by_name[nama]
                st.metric("Koherensi topik terpilih",num(tp["c_v"],4))
                st.text(", ".join(tp["kata"]))
                st.caption(f'{num(tp["jumlah"])} ulasan. Satu ulasan per jendela penghitungan.')
                with st.expander("Penilaian oleh dua pembaca"):
                    if (folder/"lembar_topik.csv").is_file():
                        st.download_button("Unduh lembar dua penilai",(folder/"lembar_topik.csv").read_bytes(),
                                           "lembar_topik.csv","text/csv",icon=":material/download:",on_click="ignore")
                    st.caption("Setiap penilai mengisi salinan sendiri dengan mengacu pada nomor baris di reviews.csv.")
                    if manual:
                        st.caption(manual["catatan"])
                        if manual["keseluruhan"]:
                            ag=manual["keseluruhan"]
                            kap=num(ag["kappa_cohen"],3) if ag["kappa_cohen"] is not None else "tidak terdefinisi"
                            st.text(f'Kesepakatan {pct(ag["kesepakatan"],2)} · Kappa Cohen {kap}')
            note("Delapan topik tetap dipakai untuk eksplorasi",
                 "Enam kelompok unggul pada silhouette, Calinski–Harabasz dan stabilitas. Sepuluh kelompok menghasilkan Davies–Bouldin terendah. Nilai silhouette yang dekat nol menunjukkan kelompok masih bertumpang tindih.")
        else:
            st.info("Jalankan evaluasi_topik.py untuk melihat hasil BERTopic.")
    elif bagian=="Data":
        total=data["total"]
        stats(("Baris lengkap",num(data["lengkap"]),f'dari {num(total)} baris'),
              ("Format valid",num(data["valid"]),"rating, tanggal, wilayah, tautan"),
              ("Teks berulang",num(data["duplikat"]),"sama persis sejak awal"),
              ("Label sesuai",num(data["label_sesuai"]),f'dari {num(data["unik"])} teks bersih'))
        with st.container(border=True):
            sub("Keterwakilan dua wilayah","Bandingkan porsi ulasan awal untuk setiap wilayah.")
            compare([(nama,n/total,c) for (nama,n),c in zip(data["wilayah"].items(),(color,NEG))])
            st.caption(" · ".join(f'{k} {num(v)} ulasan' for k,v in data["wilayah"].items()))
            st.text(f'{num(data["konflik"])} baris dikeluarkan karena konflik label. Porsi Sukarasa terlalu kecil untuk pemeringkatan wilayah.')
    elif bagian=="Sentimen":
        s=kl["skor"]
        stats(("Akurasi",pct(s["Akurasi"],2),f'{num(kl["benar"])} benar'),
              ("Presisi makro",pct(s["Presisi"],2),"dua kelas"),("Recall makro",pct(s["Recall"],2),"dua kelas"),
              ("F1 makro",pct(s["F1"],2),f'{num(kl["prediksi_diperiksa"])} teks uji'))
        target=st.segmented_control("Kelas sasaran",kl["urutan_kelas"],default="Negatif",required=True,key="iso_kelas")
        j=kl["urutan_kelas"].index(target or "Negatif")
        row=kl["matriks_aktual_prediksi"][j]
        compare([(label,kl[key][j],color) for label,key in (("Presisi","presisi_kelas"),("Recall","recall_kelas"),("F1","f1_kelas"))])
        note("Kesalahan pada kelas pilihan",f'{num(row[1-j])} dari {num(sum(row))} ulasan berlabel {kl["urutan_kelas"][j].lower()} diprediksi sebagai kelas lain. Hanya {num(sum(kl["wilayah"]["Sukarasa"]))} teks uji berasal dari Sukarasa.')
    elif bagian=="Aplikasi":
        if ap.get("karakteristik"):
            k,u=ap["kinerja"],ap["uji"]
            stats(("Halaman diuji",num(u["halaman"]),"Streamlit AppTest"),
                  ("Median inferensi",num(k["median_ms"],2)+" ms","model siap di CPU"),
                  ("Persentil 95",num(k["p95_ms"],2)+" ms",f'{num(k["n"])} pengulangan'),
                  ("Konsisten",f'{k["konsisten"]}/{k["n"]}',"tiga teks yang sama"))
            st.caption(f'Waktu inferensi tidak mencakup pemuatan model dan tampilan halaman. CPU kumulatif {num(k["cpu_s"],3)} detik. Memori proses setelah pengujian {num(k["rss_mib"],1)} MiB.')
            bukti={v["nama"]:v for v in ap["karakteristik"]}
            with st.container(border=True):
                nama=st.selectbox("Karakteristik mutu produk",list(bukti),key="iso_produk")
                v=bukti[nama]
                sub(v["status"],v["bukti"])
                st.text(v["batas"])
        else:
            st.info("Jalankan uji_aplikasi.py untuk mengukur kinerja dan fungsi aplikasi.")
    else:
        daftar={r["nama"]:r for r in iso["pemeriksaan"]}
        with st.container(border=True):
            nama=st.selectbox("Kriteria internal yang diperiksa",list(daftar),key="iso_aturan")
            r=daftar[nama]
            st.text(r["aturan"])
            with st.container(horizontal=True):
                st.metric("Hasil terukur",num(r["aktual"]))
                st.metric("Target proyek",num(r["target"]))
                st.metric("Status", "Tercapai" if r["sesuai"] else "Perlu diperiksa")
            st.caption("Tim menetapkan kriteria di atas untuk memeriksa berkas analisis. Kriteria ini tidak menetapkan kelulusan ISO.")
        path=folder/"matriks_evaluasi.csv"
        if path.is_file():
            keputusan=pd.read_csv(path,encoding="utf-8-sig",keep_default_na=False).to_dict("records")
            with st.container(border=True):
                sub("Matriks keputusan",f"{len(keputusan)} keputusan menghubungkan kriteria, hasil, dan batas penggunaan.")
                butir=st.selectbox("Objek evaluasi",[r["Objek"] for r in keputusan],key="iso_objek")
                r=next(x for x in keputusan if x["Objek"]==butir)
                st.caption(r["Acuan"]+" · "+r["Bukti"])
                st.text(r["Kriteria proyek"]+" "+r["Metode"])
                note(r["Hasil"],r["Keputusan"])
                st.download_button("Unduh matriks keputusan",path.read_bytes(),path.name,"text/csv",
                                   icon=":material/download:",on_click="ignore")
        else:
            note("Keputusan penggunaan","Gunakan hasil untuk menyaring ulasan yang perlu dibaca. Tinjau keluhan secara manual dan verifikasi lokasi sebelum membuat keputusan usaha.")
        with st.expander("Cara mengulang pengujian"):
            st.code("python evaluasi_iso.py\npython evaluasi_topik.py\npython uji_aplikasi.py\npython matriks_evaluasi.py",language="shell")
    with st.expander("Cakupan dan batas pengujian"):
        st.write(ref["bukti"])
        st.write(ref["batas"])
    with st.container(horizontal=True):
        st.link_button("Baca "+ref["id"],ref["url"],icon=":material/open_in_new:")
        st.download_button("Unduh bukti evaluasi",json.dumps({"iso":iso,"topik":topik,"aplikasi":ap,"penilaian":manual},
                           ensure_ascii=False,indent=2).encode(),"evaluasi_umkm.json","application/json",
                           icon=":material/download:",on_click="ignore")

{"Ringkasan":summary,"Peta 3D":spatial,"Eksplorasi":explore,"Model":evaluate,"Topik":by_topic,
 "Prediksi":predict,"Mutu ISO":quality}[page]()
with st.expander("Tentang proyek dan sumber data"):
    if page=="Ringkasan":
        st.write(t["batas"])
        if i==1:
            st.button("Periksa lima acuan ISO/IEC",key="buka_iso",icon=":material/fact_check:",on_click=goto,args=("Mutu ISO",))
    if i==1:
        st.write("Kelompok 2 · S1 Sains Data, ULBI")
    st.write(t["kelompok"])
    st.write("Dosen pembimbing · "+t["dosen"])
    st.caption(t["sumber"]+" · "+t["waktu"])
