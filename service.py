"""Independent API service: delegates computation to the original backend."""
from functools import lru_cache
from utils.preprocessing import load_bps, make_input
from utils.benchmark import benchmark

@lru_cache(maxsize=1)
def dataset():
    return load_bps()

def dataset_info():
    names, M, missing = dataset()
    return {'names': names, 'matrix': M, 'total': sum(map(sum,M)), 'missing': missing}

def run(payload):
    if not isinstance(payload, dict): raise ValueError('Input harus berupa objek JSON.')
    n=payload.get('n'); repeats=payload.get('repeats',5); cutoff=payload.get('cutoff',1); method=payload.get('method','both')
    if type(n) is not int or not 2<=n<=512: raise ValueError('Ukuran input harus 2–512.')
    if type(repeats) is not int or not 1<=repeats<=10: raise ValueError('Pengulangan harus 1–10.')
    if type(cutoff) is not int or cutoff not in (1,4,8,16,32): raise ValueError('Cutoff tidak valid.')
    if method not in ('both','iterative','strassen'): raise ValueError('Algoritma tidak valid.')
    if method!='iterative' and cutoff==1 and n>128: raise ValueError('Strassen murni pada website dibatasi n ≤ 128. Gunakan CLI untuk pengujian lebih besar.')
    names,M,_=dataset()
    labels,A,B,source=make_input(n,names,M)
    row,results,samples=benchmark(A,B,repeats,cutoff,method)
    row['sumber']=source
    raw=[{'n':n,'algoritma':key,'ulangan':i,'ms':t} for key,values in samples.items() for i,t in enumerate(values,1)]
    return {'row':row,'labels':labels,'A':A,'B':B,'results':results,'raw':raw,'source':source}
