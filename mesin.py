"""Inferensi lokal dari parameter numerik yang diekspor notebook analisis."""
import json,re,unicodedata,os
from pathlib import Path
import numpy as np
os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
from sentence_transformers import SentenceTransformer
def muat():
    root=Path(__file__).resolve().parent
    info=json.loads((root/'hasil.json').read_text(encoding='utf8'))
    with np.load(root/'parameter.npz',allow_pickle=False) as data:
        p={k:data[k] for k in data.files}
    model=SentenceTransformer(info['encoder'],device='cpu')
    return info,p,model

def prediksi(model,teks):
    info,p,enc=model
    s=normal(teks)
    if not s or not ringkas(s): raise ValueError('Masukkan ulasan dengan kata yang bermakna.')
    E=enc.encode([s],normalize_embeddings=True,show_progress_bar=False)[0].astype('float16').astype('float32')
    z=float(E@p['w']+p['b'].item())
    pos=1/(1+np.exp(-z))
    idx=int(np.argmin(np.linalg.norm(p['pusat']-E,axis=1)))
    t=info['topik'][idx]
    return dict(sentimen='Positif' if pos>0.5 else 'Negatif',skor=float(max(pos,1-pos)),topik=t['tema'],kata=', '.join(t['kata'][:5]))


PADAN = {**dict.fromkeys('ga gak ngga nggak gk tdk enggak ngk nda gax ngak g'.split(), 'tidak'),
         'blm':'belum','bgt':'banget','yg':'yang','bgs':'bagus','dgn':'dengan',
         'utk':'untuk','krn':'karena','sdh':'sudah','udh':'sudah','udah':'sudah',
         'tp':'tapi','sm':'sama','sy':'saya','dpt':'dapat','dr':'dari','jg':'juga',
         'bsa':'bisa','klo':'kalau','kalo':'kalau','brg':'barang','hrg':'harga',
         'trs':'terus','gakbisa':'tidak bisa','ok':'oke','antri':'antre','antrian':'antrean'}
STOP = set('yang dan di ke dari untuk itu ini atau dengan pada saya aku kami saja nya juga ada dalam karena sebagai oleh ya sih deh dong banget lah kalau yg sama jadi sudah terus aja seorang the is a of for to in and'.split())

def normal(teks):
    s = unicodedata.normalize('NFKC', str(teks)).casefold()
    s = re.sub(r'https?://\S+|www\.\S+|\S+@\S+|@\w+|\[[^]]+\]', ' ', s)
    s = re.sub(r'(.)\1{2,}', r'\1', s)
    token = re.findall('[a-z]+', s)
    return ' '.join(PADAN.get(w,w) for w in token if len(w)>1 or w=='g')

def ringkas(s):
    return ' '.join(w for w in s.split() if w not in STOP)

