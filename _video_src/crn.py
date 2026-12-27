# E. coli central metabolism, reactions as numbered in the lab's figure (ecoli.jpg)
import numpy as np
R="""Glucose+PEP>G6P+PYR;G6P>F6P;F6P>G6P;F6P>F16P;F16P>G3P+DHAP;DHAP>G3P;G3P>3PG;3PG>PEP;PEP>3PG;PEP>PYR;PYR>PEP;PYR>AcCoA+CO2;G6P>6PG;6PG>Ru5P+CO2;Ru5P>X5P;Ru5P>R5P;X5P+R5P>G3P+S7P;G3P+S7P>X5P+R5P;G3P+S7P>F6P+E4P;F6P+E4P>G3P+S7P;X5P+E4P>F6P+G3P;F6P+G3P>X5P+E4P;AcCoA+OAA>CIT;CIT>ICT;ICT>2KG+CO2;2KG>SUC+CO2;SUC>FUM;FUM>MAL;MAL>OAA;OAA>MAL;PEP+CO2>OAA;OAA>PEP+CO2;MAL>PYR+CO2;ICT>SUC+Glyox;Glyox+AcCoA>MAL;6PG>G3P+PYR;AcCoA>Acetate;PYR>Lactate;AcCoA>Ethanol;R5P>;OAA>;CO2>;>Glucose;Acetate>;Lactate>;Ethanol>"""
R=[tuple([a for a in s.split('+') if a] for s in r.split('>')) for r in R.split(';')]
SP=sorted({m for a,b in R for m in a+b}); ix={m:i for i,m in enumerate(SP)}
M,E=len(SP),len(R); S=np.zeros((M,E)); O=np.zeros((E,M))
for j,(a,b) in enumerate(R):
    for m in a: S[ix[m],j]-=1; O[j,ix[m]]=1
    for m in b: S[ix[m],j]+=1
from numpy.linalg import svd
def ker(S): u,s,vt=svd(S); return vt[(s>1e-9).sum():].T
K=ker(S)
def model(seed):
    r=np.random.default_rng(seed); v=np.full(E,1.)
    for _ in range(20000):   # alternate projections: positive steady flux
        v=K@(K.T@v); 
        if v.min()>.15: break
        v=np.maximum(v,.2+.0*v)
    v=np.maximum(v,1e-9); x=np.exp(r.normal(0,.3,M)); k=v/np.exp(O@np.log(x)); return v,x,k
def rate(k,x): return k*np.exp(O@np.log(x))
def jac(k,x): return S@(rate(k,x)[:,None]*O/x)
if __name__=="__main__":
    print(M,"species",E,"reactions rank",np.linalg.matrix_rank(S))
    r=np.random.default_rng(0); D=O*r.uniform(.5,2,O.shape); A=np.hstack([D,-K]); print("A square",A.shape,"cond %.1e"%np.linalg.cond(A))
    resp=np.abs(np.linalg.inv(A)[:M])>1e-8      # species x perturbed reaction
    box={"top":("G6P F6P 6PG Ru5P","2 3 4 13 14 15 16 36 43"),"g3p":("G3P","7"),"r5p":("R5P","40"),"f16":("F16P","5"),"dhap":("DHAP","6"),"blue":("PEP PYR AcCoA OAA ICT MAL CO2","10 11 12 23 25 29 30 31 32 33 34 37 38 39 41 42"),"yel":("X5P S7P E4P","17 18 19 20 21 22"),
     "glc":("Glucose","1"),"3pg":("3PG","8 9"),"cit":("CIT","24"),"2kg":("2KG","26"),"suc":("SUC","27"),"fum":("FUM","28"),"gly":("Glyox","35"),"ace":("Acetate","44"),"lac":("Lactate","45"),"eth":("Ethanol","46")}
    leaf="glc 3pg cit 2kg suc fum gly ace lac eth".split(); ch={"top":["g3p","r5p","f16","dhap","blue"],"g3p":["yel"],"r5p":["yel"],"blue":leaf}
    def down(b): return {b}|set().union(*[down(c) for c in ch.get(b,[])]) if ch.get(b) else {b}
    bad=0
    for b,(ms,rs) in box.items():
        exp={m for d in down(b) for m in box[d][0].split()}
        for q in rs.split():
            got={SP[i] for i in np.where(resp[:,int(q)-1])[0]}
            if got!=exp: bad+=1; print("mismatch r",q,"extra",got-exp,"missing",exp-got)
    print("mismatches with figure hierarchy:",bad,"of 46")
    for s in range(3):
        v,x,k=model(s); print("seed",s,"min flux %.3f"%v.min(),"SS resid %.1e"%abs(S@v).max(),"max Re eig %.3f"%np.linalg.eigvals(jac(k,x)).real.max())
