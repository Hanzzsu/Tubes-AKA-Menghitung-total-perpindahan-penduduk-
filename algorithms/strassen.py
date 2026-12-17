from algorithms.iterative import multiply_iterative

def add(A,B):
    return [[x+y for x,y in zip(a,b)] for a,b in zip(A,B)]

def sub(A,B):
    return [[x-y for x,y in zip(a,b)] for a,b in zip(A,B)]

def split(A):
    h=len(A)//2
    return ([r[:h] for r in A[:h]], [r[h:] for r in A[:h]],
            [r[:h] for r in A[h:]], [r[h:] for r in A[h:]])

def _strassen(A,B,cutoff):
    n=len(A)
    if n==1:
        return [[A[0][0]*B[0][0]]]
    if n<=cutoff:
        return multiply_iterative(A,B)
    a,b,c,d=split(A)
    e,f,g,h=split(B)
    m1=_strassen(add(a,d),add(e,h),cutoff)
    m2=_strassen(add(c,d),e,cutoff)
    m3=_strassen(a,sub(f,h),cutoff)
    m4=_strassen(d,sub(g,e),cutoff)
    m5=_strassen(add(a,b),h,cutoff)
    m6=_strassen(sub(c,a),add(e,f),cutoff)
    m7=_strassen(sub(b,d),add(g,h),cutoff)
    c11=add(sub(add(m1,m4),m5),m7)
    c12=add(m3,m5)
    c21=add(m2,m4)
    c22=add(add(sub(m1,m2),m3),m6)
    return [x+y for x,y in zip(c11,c12)]+[x+y for x,y in zip(c21,c22)]

def padded_size(n):
    return 1 << (n-1).bit_length()

def multiply_strassen(A,B,cutoff=1):
    n=len(A)
    if n<1 or cutoff<1: raise ValueError('Dimensi dan cutoff harus positif')
    p=padded_size(n)
    if n==p: return _strassen(A,B,cutoff)
    def pad(X):
        return [r[:]+[0.0]*(p-n) for r in X]+[[0.0]*p for _ in range(p-n)]
    C=_strassen(pad(A),pad(B),cutoff)
    return [r[:n] for r in C[:n]]
