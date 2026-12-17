import argparse,csv,json,platform,sys
from pathlib import Path
from utils.preprocessing import load_bps,make_input
from utils.benchmark import benchmark

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--sizes',nargs='+',type=int,default=[2,4,8,16,32,34,64,128,256])
    p.add_argument('--repeats',type=int,default=5)
    p.add_argument('--cutoff',type=int,default=16)
    p.add_argument('--output',default='results')
    a=p.parse_args(); out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
    names,M,missing=load_bps(); print(len(names),missing,sum(map(sum,M)),flush=True)
    rows=[]; raw=[]
    for n in sorted(set(a.sizes)):
        _,A,B,source=make_input(n,names,M)
        row,_,samples=benchmark(A,B,a.repeats,a.cutoff); row['sumber']=source; rows.append(row)
        for k,values in samples.items():
            for i,t in enumerate(values,1): raw.append({'n':n,'algoritma':k,'ulangan':i,'ms':t})
        print(n,round(row['iterative_ms'],5),round(row['strassen_ms'],5),row['lebih_cepat'],row['valid'],flush=True)
    for name,data in [('benchmark.csv',rows),('benchmark_raw.csv',raw)]:
        with (out/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    (out/'environment.json').write_text(json.dumps({'python':sys.version,'platform':platform.platform(),'processor':platform.processor(),'cutoff':a.cutoff,'repeats':a.repeats,'seed':42,'unit':'ms','timing':'warm-up, preprocessing and validation excluded; padding included'},indent=2))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(9,5))
    for key,label in [('iterative_ms','Standar iteratif'),('strassen_ms',f'Strassen (cutoff={a.cutoff})')]:
        ax.plot([r['n'] for r in rows],[r[key] for r in rows],marker='o',label=label)
    ax.set(xlabel='Dimensi matriks (n)',ylabel='Rata-rata running time (ms)',title='Perbandingan running time perkalian matriks')
    ax.legend(); ax.grid(alpha=.25); fig.tight_layout(); fig.savefig(out/'running_time.png',dpi=160); plt.close(fig)
if __name__=='__main__': main()
