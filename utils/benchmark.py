from time import perf_counter
from statistics import mean,median
from math import isclose
from algorithms.iterative import multiply_iterative
from algorithms.strassen import multiply_strassen,padded_size

def equal(A,B):
    return len(A)==len(B) and all(len(a)==len(b) and all(isclose(x,y,rel_tol=1e-9,abs_tol=1e-7) for x,y in zip(a,b)) for a,b in zip(A,B))

def benchmark(A,B,repeats=5,cutoff=1,method='both'):
    fns={'iterative':lambda:multiply_iterative(A,B),'strassen':lambda:multiply_strassen(A,B,cutoff)}
    keys=list(fns) if method=='both' else [method]
    results={}; samples={k:[] for k in keys}
    for k in keys: results[k]=fns[k]() # warm-up, di luar timer
    for r in range(repeats):
        for k in (keys if r%2==0 else keys[::-1]):
            start=perf_counter(); result=fns[k](); elapsed=(perf_counter()-start)*1000
            results[k]=result; samples[k].append(elapsed)
    row={'n':len(A),'padding_strassen':padded_size(len(A)),'cutoff':cutoff,'pengulangan':repeats}
    for k in keys:
        row[k+'_ms']=mean(samples[k]); row[k+'_median_ms']=median(samples[k])
    if method=='both':
        row['valid']=equal(results['iterative'],results['strassen'])
        row['max_error']=max(abs(x-y) for a,b in zip(results['iterative'],results['strassen']) for x,y in zip(a,b))
        row['speedup']=row['iterative_ms']/row['strassen_ms']
        row['lebih_cepat']='Iteratif' if row['speedup']<1 else ('Strassen' if row['speedup']>1 else 'Sama')
        if not row['valid']: raise ArithmeticError('Hasil berbeda di luar toleransi')
    return row,results,samples
