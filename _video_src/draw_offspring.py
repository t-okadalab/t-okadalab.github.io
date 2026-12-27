import sys, subprocess, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
N, T, ALPHA = 400, 60, 1.5
def sim(seed, fat):
    """Neutral 2-allele population, constant size N. Each generation every parent gets a weight
    (equal: Wright-Fisher; Pareto(alpha): fat-tailed) and N offspring are drawn multinomially."""
    r = np.random.default_rng(seed); nA = N//2; f=[nA/N]; fam=[(0,True)]
    for _ in range(T):
        w = (r.pareto(ALPHA, N)+1) if fat else np.ones(N)
        k = r.multinomial(N, w/w.sum()); i = int(k.argmax())
        fam.append((int(k[i]), i < nA)); nA = int(k[:nA].sum()); f.append(nA/N)
    return np.array(f), fam
def pick(fat):
    # highlighted runs: legible examples that keep both alleles; faint runs are seeds 0-5, unselected
    # Wright-Fisher run: no single-generation change beyond 2.5 sigma, end point about 1 sd (0.19) from 0.5
    def typical(f):
        p=f[:-1]; return np.abs(np.diff(f)/np.sqrt(p*(1-p)/N)).max()<2.5 and .15<abs(f[-1]-.5)<.22
    seed = 256 if fat else next(s for s in range(100,9999) if typical(sim(s,False)[0]))
    return (seed, *sim(seed, fat))
if __name__ == "__main__":
    lang, out = sys.argv[1], sys.argv[2]
    TX = dict(
      ja=dict(t=["どの個体も少しずつ子を残す集団","ごく一部の個体が大量に子を残す集団"], d="子の数", ft="裾が重い", y="遺伝子Aの頻度", x="世代",
              a="1個体の子孫が集団の{}%に", g="1点 = 1個体　色つき：遺伝子A　灰色：遺伝子B"),
      en=dict(t=["Every parent leaves a few offspring","A few parents leave a huge number"], d="Number of offspring", ft="Fat-tailed", y="Frequency of allele A", x="Generations",
              a="One parent’s offspring: {}% of the population", g="1 dot = 1 individual   colored: allele A   grey: allele B"))[lang]
    plt.rcParams["font.family"] = ["Hiragino Sans"] if lang=="ja" else ["Helvetica Neue"]
    plt.rcParams["axes.unicode_minus"] = False
    COL=["#d9912b","#3f7fe0"]; DARK=["#8a5208","#123f8c"]; GREY="#cfd3d8"; GDK="#5d6670"
    runs=[pick(False), pick(True)]
    bg=[[sim(s,fat)[0] for s in range(6)] for fat in (False,True)]
    for r in runs: print("seed",r[0],"range",r[1].min(),r[1].max(),"biggest family",max(k for k,_ in r[2])/N, "fixed bg", [sum(b[-1] in (0,1) for b in B) for B in bg])
    BIG=.20
    ev=[t for t in range(1,T+1) if runs[1][2][t][0]/N>=BIG]
    print("events",[(t,runs[1][2][t][0]/N, runs[1][1][t]-runs[1][1][t-1]) for t in ev])
    FPS=30; sched=[0]*20
    for t in range(1,T+1): sched += [t]*(36 if t in ev else 4)
    sched += [T]*50
    fig=plt.figure(figsize=(12.8,7.2),dpi=100,facecolor="white")
    C,R=50,8; gx,gy=np.meshgrid(np.arange(C),np.arange(R),indexing="ij"); gx,gy=gx.ravel(),gy.ravel()
    P=[]
    for i in (0,1):
        x0=.085+i*.485; w=.415
        fig.text(x0+w/2,0.9556,TX["t"][i],ha="center",va="center",fontsize=20 if lang=="ja" else 22,color=DARK[i],weight="bold")
        # schematic offspring-number distributions with the same mean (3): narrow vs Pareto(alpha=1.5, minimum 1)
        d=fig.add_axes([x0,0.7917,.2,0.1167]); u=np.linspace(0,12,600)
        bell=np.exp(-(u-3)**2/(2*.75**2))/(.75*np.sqrt(2*np.pi)); par=np.where(u>=1,ALPHA/np.maximum(u,1)**(ALPHA+1),np.nan)
        for j,cv in enumerate((bell,par)):
            own=j==i; cv=np.where(cv>.62,np.nan,cv)
            d.plot(u,cv,color=COL[j] if own else "#c9cdd2",lw=3.4 if own else 1.8,zorder=3 if own else 1)
            if own: d.fill_between(u,0,np.nan_to_num(cv),where=~np.isnan(cv),color=COL[j],alpha=.16,lw=0)
        d.set_xlim(0,12); d.set_ylim(0,.62); d.set_xticks([]); d.set_yticks([])
        for q in ("top","right"): d.spines[q].set_visible(False)
        for q in ("left","bottom"): d.spines[q].set_color("#999")
        d.set_xlabel(TX["d"],fontsize=16,color="#333",labelpad=4)
        if i==1: d.text(7.6,.17,TX["ft"],fontsize=17,color=DARK[1],weight="bold",ha="center")
        rgb=[int(COL[i][q:q+2],16)/255 for q in (1,3,5)]; ids=((2,1,3),(6,5,4))[i]; sc_=.62; gap=.01
        cx=x0+w-sum(np.load(f"icon{n}.npy").shape[1]*sc_/1280 for n in ids)-2*gap
        for n in ids:
            al=np.load(f"icon{n}.npy"); h,wd=al.shape
            e=fig.add_axes([cx,0.8444-h*sc_/720/2,wd*sc_/1280,h*sc_/720]); e.axis("off")
            e.imshow(np.dstack([np.full((h,wd),c) for c in rgb]+[al]),interpolation="antialiased",aspect="auto"); cx+=wd*sc_/1280+gap
        a=fig.add_axes([x0,0.5972,w,0.1306]); a.set_xlim(-.8,C-.2); a.set_ylim(R-.2,-.8); a.axis("off")
        sc=a.scatter(gx,gy,s=52,c=GREY,linewidths=0)
        ann=fig.text(x0+w/2,0.5667,"",ha="center",va="center",fontsize=18,color=DARK[i],weight="bold")
        b=fig.add_axes([x0,0.1500,w,0.3861]); b.set_xlim(0,T); b.set_ylim(0,1); b.set_yticks([0,.5,1]); b.set_xticks([0,20,40,60])
        b.tick_params(labelsize=17,colors="#444",length=0,pad=7)
        for s in ("top","right"): b.spines[s].set_visible(False)
        for s in ("left","bottom"): b.spines[s].set_color("#999")
        b.axhline(.5,color="#e3e3e3",lw=1.2,zorder=0); b.set_xlabel(TX["x"],fontsize=18,color="#333")
        if i==0: b.set_ylabel(TX["y"],fontsize=18,color="#333")
        faint=[b.plot([],[],color=COL[i],lw=1.4,alpha=.28)[0] for _ in bg[i]]
        ln,=b.plot([],[],color=COL[i],lw=3.6,solid_joinstyle="round"); dot,=b.plot([],[],"o",ms=12,color=DARK[i],clip_on=False,zorder=5)
        P.append((sc,ann,faint,ln,dot))
    fig.text(.5,0.0278,TX["g"],ha="center",va="center",fontsize=16,color="#555")
    ff=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s","1280x720","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","slow","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
    last=None; buf=None
    for t in sched:
        if t!=last:
            for i,(sc,ann,faint,ln,dot) in enumerate(P):
                f,fam=runs[i][1],runs[i][2]; nA=round(f[t]*N); c=np.array([COL[i]]*nA+[GREY]*(N-nA),dtype=object)
                k,isA=fam[t]; big = i==1 and t in ev
                if big:
                    if isA: c[nA-k:nA]=DARK[i]
                    else: c[nA:nA+k]=GDK
                    ann.set_text(TX["a"].format(round(100*k/N))); ann.set_color(DARK[i] if isA else GDK)
                elif i==1 and not any(0<t-e<=4 and t<T for e in ev): ann.set_text("")
                sc.set_color(list(c))
                x=np.arange(t+1); ln.set_data(x,f[:t+1]); dot.set_data([t],[f[t]])
                for l,g in zip(faint,bg[i]): l.set_data(x,g[:t+1])
            fig.canvas.draw(); buf=bytes(fig.canvas.buffer_rgba()); last=t
        ff.stdin.write(buf)
    ff.stdin.close(); assert ff.wait()==0; print(len(sched)/FPS,"s")
