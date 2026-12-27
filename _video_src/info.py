# Stochastic Boolean networks: input X -> output Y with per-node noise; transfer entropy by long simulation
import numpy as np
EPS=.12; FLIP=.12
def run(kind,T,seed):
    r=np.random.default_rng(seed); X=np.logical_xor.accumulate(r.random(T)<FLIP)
    nz=lambda:r.random(T)<EPS
    d=lambda a:np.concatenate([[False],a[:-1]])
    n={"X":X}; paths=1 if kind=="single" else 3; e=[]
    for p in range(paths):
        n[f"a{p}"]=d(X)^nz(); n[f"b{p}"]=d(n[f"a{p}"])^nz(); e.append(d(n[f"b{p}"]))
    n["Y"]=(np.sum(e,0)*2>paths)^nz(); return n
def TE(n,kx=6,ky=4):
    X,Y=n["X"].astype(int),n["Y"].astype(int); T=len(X); t=np.arange(12,T)
    cy=sum(Y[t-1-i]<<i for i in range(ky)); cx=sum(X[t-1-i]<<i for i in range(kx))
    def H(c,m):
        N=np.bincount(c*2+Y[t],minlength=2*m).reshape(-1,2).astype(float); s=N.sum(1); q=s>0; p=N[q]/s[q][:,None]
        with np.errstate(divide='ignore',invalid='ignore'): h=-np.nansum(p*np.log2(p),1)
        return (h*s[q]).sum()/s.sum()
    return H(cy,2**ky)-H(cy*2**kx+cx,2**(ky+kx))
if __name__=="__main__":
    for kind in("single","multi"):
        print(kind,"TE",[round(TE(run(kind,2_000_000,s)),4) for s in(1,2)],"longer history",round(TE(run(kind,2_000_000,3),8,6),4))
