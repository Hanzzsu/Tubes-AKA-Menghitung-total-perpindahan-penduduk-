"""Pembaca OOXML untuk format Excel BPS yang disertakan."""
import re,random
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
DATA=Path(__file__).resolve().parents[1]/'data'/'migrasi_bps_2022.xlsx'
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}

def col(i):
    s=''
    while i:
        i,r=divmod(i-1,26); s=chr(65+r)+s
    return s

def load_bps(path=DATA):
    with ZipFile(path) as z:
        shared=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            shared=[''.join(t.text or '' for t in si.findall('.//m:t',NS)) for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS)]
        cells={}
        for c in ET.fromstring(z.read('xl/worksheets/sheet1.xml')).findall('.//m:c',NS):
            v=c.find('m:v',NS)
            value=v.text if v is not None else ''.join(t.text or '' for t in c.findall('.//m:t',NS))
            cells[c.get('r')]=shared[int(value)] if c.get('t')=='s' else (value or '')
    names=[cells[col(j)+'4'].strip().upper() for j in range(3,37)]
    rn=[re.sub(r'^\d+\.\s*','',cells[f'A{i}']).strip().upper() for i in range(5,39)]
    if names!=rn or len(set(names))!=34: raise ValueError('Format provinsi tidak sesuai')
    raw=[]; missing=0
    for i in range(5,39):
        row=[]
        for j in range(3,37):
            v=cells.get(col(j)+str(i),'').strip()
            if v in ('','-','–'): missing+=1; v='0'
            x=float(v)
            if x<0 or not x.is_integer(): raise ValueError('Data migrasi tidak valid')
            row.append(int(x))
        raw.append(row)
    # BPS: baris tujuan, kolom asal. Balik agar baris asal.
    M=[[0 if i==j else raw[j][i] for j in range(34)] for i in range(34)]
    return names,M,missing

def normalize(M):
    P=[]
    for row in M:
        s=sum(row); P.append([x/s for x in row] if s else [0.0]*len(row))
    return P

def make_input(n,names,M,seed=42):
    if not 2<=n<=512: raise ValueError('Ukuran harus 2–512')
    if n<=len(names):
        labels=names[:n]; A=[r[:n] for r in M[:n]]
        source='BPS (subset)' if n<len(names) else 'BPS (seluruh provinsi)'
    else:
        pool=[M[i][j] for i in range(len(M)) for j in range(len(M)) if i!=j]
        rng=random.Random(seed+n)
        A=[[0 if i==j else rng.choice(pool) for j in range(n)] for i in range(n)]
        labels=[f'Wilayah sintetis {i+1}' for i in range(n)]; source='Sintetis (sampling BPS)'
    return labels,A,normalize(A),source
