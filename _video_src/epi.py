# Synthetic 4-region data: z(t+1)=A z(t)+genetic drift; recover A from allele-frequency time series (constrained least squares)
import numpy as np
A=np.array([[.90,0,.10,0],[.14,.86,0,0],[0,0,.97,.03],[0,.05,.12,.83]]); NE=3000; L=80; T=40
def data(seed=1):
    r=np.random.default_rng(seed); z=np.zeros((T+1,4,L)); z[0]=r.uniform(.05,.6,(4,L))
    for t in range(T): z[t+1]=r.binomial(NE,A@z[t])/NE
    return z
def proj(v):
    u=np.sort(v)[::-1]; c=(np.cumsum(u)-1)/np.arange(1,len(v)+1); k=np.where(u>c)[0][-1]; return np.maximum(v-c[k],0)
def fit(z,t):
    X=np.concatenate(z[:t],1); Y=np.concatenate(z[1:t+1],1); G=X@X.T; B=Y@X.T; l=np.linalg.eigvalsh(G)[-1]; Q=np.full((4,4),.25)
    for _ in range(3000): Q=np.array([proj(q) for q in Q-(Q@G-B)/l])
    return Q
if __name__=="__main__":
    z=data()
    for t in(1,3,10,40): print(t,"max err %.3f"%abs(fit(z,t)-A).max())
    print(fit(z,T).round(3)); print("other seeds max err",[round(abs(fit(data(s),T)-A).max(),3) for s in range(2,6)])
