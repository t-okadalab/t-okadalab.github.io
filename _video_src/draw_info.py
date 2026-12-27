from common import *; import info
N,LAG,SUB=36,3,9
def err(n,a,b): t=np.arange(a,b); return (n["Y"][t]!=n["X"][t-LAG]).mean()
big=[info.run(k,400000,9) for k in("single","multi")]; ex=[err(b,10,400000) for b in big]; print("long-run error",np.round(ex,3))
for s in range(500):
    D=[info.run(k,60,s) for k in("single","multi")]; o=10
    if all(abs(err(d,o+LAG,o+N+LAG)-e)<.02 for d,e in zip(D,ex)) and 5<=np.diff(D[0]["X"][o:o+N].astype(int)).astype(bool).sum()<=9 and all(5<=np.diff(d["X"][o:o+N].astype(int)).astype(bool).sum()<=9 for d in D): break
print("seed",s,"shown error",[round(err(d,o+LAG,o+N+LAG),3) for d in D],"same input:",(D[0]["X"]==D[1]["X"]).all())
te=[info.TE(info.run(k,2_000_000,3),8,6) for k in("single","multi")]; print("TE",np.round(te,4))
fig=fig_(); A=[]; T=["One path: less information arrives","Parallel paths: more arrives"]
for i,d in enumerate(D):
    l=.085+i*.485; w=.415; np_=1 if i==0 else 3
    fig.text(l+w/2,0.9556,T[i],ha="center",va="center",fontsize=20,color=DARK[i],weight="bold")
    a=fig.add_axes([l,0.6222,w,0.2972]); a.axis("off"); a.set_xlim(-.35,3.35); a.set_ylim(-1.5,1.5)
    pos={"X":(0,0),"Y":(3,0)}; ed=[]
    for p in range(np_):
        y=0 if np_==1 else 1-p; pos[f"a{p}"]=(1,y); pos[f"b{p}"]=(2,y); ed+=[("X",f"a{p}"),(f"a{p}",f"b{p}"),(f"b{p}","Y")]
    for u,v in ed: a.plot(*zip(pos[u],pos[v]),color="#dfe2e6",lw=3,zorder=1)
    pu=a.scatter([0]*len(ed),[0]*len(ed),s=90,c=[COL[i]]*len(ed),zorder=2,linewidths=0); nm=list(pos)
    sc=a.scatter(*zip(*[pos[n] for n in nm]),s=[1200 if n in "XY" else 750 for n in nm],c=GREY,zorder=3,linewidths=0)
    a.text(0,-.8,"Input",ha="center",fontsize=17,color="#333"); a.text(3,-.8,"Output",ha="center",fontsize=17,color="#333")
    b=fig.add_axes([l,0.3056,w,0.2778]); clean(b,16); b.set_xlim(0,N); b.set_ylim(-.35,3.1); b.set_xticks([]); b.set_yticks([.5,2.2]); b.set_yticklabels(["Output","Input"]) if i==0 else b.set_yticklabels([])
    b.spines["left"].set_visible(False); b.set_xlabel("Time",fontsize=17,color="#333")
    li,=b.plot([],[],color="#5d6670",lw=3); lo,=b.plot([],[],color=COL[i],lw=3); er=[b.axvspan(q,q+1,ymin=0,ymax=.45,color="#e9b8b8",lw=0,visible=False,zorder=0) for q in range(N)]
    c=fig.add_axes([l,0.1361,w,0.0444]); c.set_xlim(0,.25); c.axis("off"); c.barh(0,.25,color="#eef0f2",height=1); br=c.barh(0,0,color=COL[i],height=1)[0]
    fig.text(l,0.2083,"Transfer entropy",fontsize=16,color="#333",va="center"); tx=fig.text(l+w,0.2083,"",fontsize=17,color=DARK[i],weight="bold",ha="right",va="center")
    A.append((d,pos,ed,pu,sc,nm,li,lo,er,br,tx))
fig.text(.5,0.0417,"Every node flips its state at random 12% of the time   pink: output is wrong   output shown without its delay",ha="center",va="center",fontsize=15,color="#555")
def up(f):
    fin=f>=N*SUB; t=min(f//SUB,N-1); u=1 if fin else (f%SUB)/SUB
    for i,(d,pos,ed,pu,sc,nm,li,lo,er,br,tx) in enumerate(A):
        q=o+t; sc.set_color([COL[i] if d[n][q] else GREY for n in nm])
        pu.set_offsets([np.array(pos[a])+(np.array(pos[b])-pos[a])*u for a,b in ed]); pu.set_color([(*matplotlib.colors.to_rgb(COL[i]),1. if d[a][q] and not fin else 0.) for a,b in ed])
        xs=np.arange(t+2); X=d["X"][o:o+t+1].astype(float); li.set_data(np.repeat(xs,2)[1:-1],np.repeat(X,2)+1.7)
        m=t+1-LAG if not fin else N   # output known up to now, plotted at the input time it reports
        if m>0:
            Yv=d["Y"][o+LAG:o+LAG+m]; lo.set_data(np.repeat(np.arange(m+1),2)[1:-1],np.repeat(Yv.astype(float),2)); bad=Yv!=d["X"][o:o+m]
            for j in range(m): er[j].set_visible(bool(bad[j]))
        else: lo.set_data([],[]); [e.set_visible(False) for e in er]
        g=np.clip((f-N*SUB)/20,0,1); br.set_width(te[i]*g); tx.set_text(f"{te[i]:.2f} bits/step" if g>=1 else "")
movie(fig,up,list(range(N*SUB+21))+[N*SUB+20]*75,"info.mp4")
