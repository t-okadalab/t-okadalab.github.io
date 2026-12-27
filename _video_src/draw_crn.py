from common import *; import crn
POS=dict(Glucose=(1070,60),PEP=(1053,450),G6P=(1053,138),F6P=(1053,201),F16P=(1053,263),G3P=(1053,325),DHAP=(945,300),**{"3PG":(1053,387),"2KG":(1333,733)},PYR=(1058,520),**{"6PG":(1324,133)},Ru5P=(1333,197),X5P=(1225,215),R5P=(1345,262),E4P=(1160,262),S7P=(1236,310),AcCoA=(1200,513),OAA=(1140,585),CIT=(1270,578),ICT=(1350,648),SUC=(1222,786),FUM=(1117,736),MAL=(1070,660),Glyox=(1226,679),CO2=(960,560),Lactate=(1217,440),Acetate=(1386,490),Ethanol=(1386,555))
P=np.array([(POS[m][1],-POS[m][0]) for m in crn.SP],float); ix=crn.ix; PERT=[4,19]; FOLD=3
v,x0,k0=crn.model(0); TT,dt,t0=60.,.01,6.; NF=300; tg=np.linspace(0,TT,NF); Y=[]
for q in PERT:
    x=x0.copy(); out=[]; nxt=0
    for s in range(int(TT/dt)+1):
        t=s*dt
        while nxt<NF and tg[nxt]<=t+1e-9: out.append(x.copy()); nxt+=1
        k=k0.copy(); k[q-1]*=FOLD if t>=t0 else 1
        f=lambda z: crn.S@crn.rate(k,z)
        a=f(x);b=f(x+dt/2*a);c=f(x+dt/2*b);d=f(x+dt*c); x=x+dt/6*(a+2*b+2*c+d)
    while len(out)<NF: out.append(x.copy())
    Y.append(np.log2(np.array(out)/x0))
    # exact new steady state by Newton, for the count of permanently changed metabolites
    z=x.copy()
    for _ in range(50): z=np.maximum(z-np.linalg.solve(crn.S@(crn.rate(k,z)[:,None]*crn.O/z),f(z)),z*.2)
    ss=np.log2(z/x0); Y[-1]=(Y[-1],np.abs(ss)>1e-6); print("reaction",q,"steady-state responders",[(crn.SP[i],round(ss[i],2)) for i in np.where(abs(ss)>1e-6)[0]],"max transient of others",round(abs(Y[-1][0][:,abs(ss)<=1e-6]).max(initial=0),2),"residual at end",round(abs(Y[-1][0][-1]-ss).max(),3))

from matplotlib.colors import LinearSegmentedColormap
import matplotlib.patheffects as pe
NAVY="#14304f"; REST="#d5dbe3"; EDGE="#e1e6ec"; GOLD="#f2b01e"
CM=LinearSegmentedColormap.from_list("d",[(0,"#1f3fae"),(.2,"#2f7fe6"),(.38,"#7cc4f5"),(.5,REST),(.62,"#ffb48a"),(.8,"#f4603f"),(1,"#c2185b")])
f=lambda q: .5+.5*np.sign(q)*np.clip((np.abs(q)-.012)/1.0,0,1)**.6
YM=max(abs(y).max() for y,_ in Y)*1.1
fig=fig_(); T=["Upstream enzyme: the effect spreads","Inside a buffering structure: stays local"]; A=[]
for i in(0,1):
    l=.075+i*.49; w=.42; y,perm=Y[i]
    fig.text(l+w/2,0.9556,T[i],ha="center",va="center",fontsize=20,color=NAVY,weight="bold")
    a=fig.add_axes([l-.02,0.5528,w+.04,0.3694]); a.axis("off"); a.set_xlim(35,811); a.set_ylim(-1430,-900)
    if i==1:
        q=P[[ix[m] for m in("X5P","E4P","S7P")]]; q=np.vstack([q,q[:1]])
        a.fill(q[:,0],q[:,1],color="#fdeeb8",lw=50,joinstyle="round",zorder=0)
    for j,(s,p) in enumerate(crn.R):
        if j+1==PERT[i]: continue
        for m in s:
            for n in p:
                if "CO2" in(m,n) or j==0 and "PYR" in(m,n) or j==0 and m=="PEP": continue
                a.plot(*zip(P[ix[m]],P[ix[n]]),color=EDGE if i==0 else "#dde3ea",lw=2.6,zorder=1,solid_capstyle="round")
    s,p=crn.R[PERT[i]-1]; en=[]
    if len(s)+len(p)==2: hub=(P[ix[s[0]]]+P[ix[p[0]]])/2
    else: hub=P[[ix[m] for m in s+p]].mean(0)+np.array([14,-4])
    for m in s+p: en+=a.plot(*zip(P[ix[m]],hub),color=EDGE,lw=2.6,zorder=2,solid_capstyle="round")
    star=a.scatter(*hub,s=420,marker="*",c=GOLD,edgecolors="white",linewidths=1.5,zorder=6,visible=False)
    a.text(*(P[ix["CO2"]]+np.array([19,0])),"CO$_2$",fontsize=13,color="#8792a0",va="center")
    halo=a.scatter(P[:,0],P[:,1],s=0,c=[REST]*crn.M,alpha=.22,zorder=3,linewidths=0)
    sc=a.scatter(P[:,0],P[:,1],s=210,c=[REST]*crn.M,zorder=4,edgecolors="white",linewidths=1.8)
    ann=fig.text(l+w/2,0.5222,"",ha="center",va="center",fontsize=18,color=NAVY,weight="bold")
    b=fig.add_axes([l,0.1778,w,0.3111]); clean(b); b.set_xlim(0,TT); b.set_ylim(-YM,YM); b.set_xticks([]); b.set_yticks([0]); b.set_yticklabels(["0"])
    b.axhline(0,color="#e3e6ea",lw=1.2,zorder=0); b.set_xlabel("Time",fontsize=18,color="#333")
    if i==0: b.set_ylabel("Change in concentration",fontsize=18,color="#333")
    b.axvline(t0,color=GOLD,lw=2.4,zorder=1); b.text(t0+1.2,YM*.98,"enzyme activity ×3",fontsize=15,color="#7a5600",va="top",weight="bold")
    b.plot([0,t0],[0,0],color='#b3bcc7',lw=3.2,zorder=4,solid_capstyle='butt')
    # line colour follows the final change; metabolites that return to baseline are grey
    ln=[b.plot([],[],color=CM(f(y[-1,m])) if perm[m] else "#b3bcc7",lw=2.8 if perm[m] else 1.6,zorder=3 if perm[m] else 2)[0] for m in range(crn.M)]
    A.append((sc,halo,en,star,ann,ln))
if True:
    x0_=.5; c=fig.add_axes([.415,0.0722,.17,.022]); c.imshow(np.linspace(0,1,256)[None],aspect="auto",cmap=CM); c.axis("off")
    fig.text(.405,0.0833,"decrease",ha="right",va="center",fontsize=16,color="#1f3fae",weight="bold"); fig.text(.595,0.0833,"increase",ha="left",va="center",fontsize=16,color="#c2185b",weight="bold")
    fig.text(.5,0.0306,"1 dot = 1 metabolite     star = perturbed enzyme     yellow area = buffering structure",ha="center",va="center",fontsize=15.5,color="#555")
def up(n):
    for i,(sc,halo,en,star,ann,ln) in enumerate(A):
        y,perm=Y[i]; q=y[n]; on=tg[n]>=t0; g=np.clip(np.abs(q)-.012,0,1)**.6
        col=CM(f(q)); sc.set_facecolor(col); sc.set_sizes(210+230*g); halo.set_facecolor(col); halo.set_alpha(.2); halo.set_sizes(np.where(g>.08,(210+230*g)*2.6,0))
        for e in en: e.set_color(GOLD if on else EDGE); e.set_linewidth(6 if on else 2.6)
        star.set_visible(bool(on)); ann.set_text(f"{perm.sum()} of {crn.M} metabolites settle at a new level" if n>=NF-1 else "")
        for j,L in enumerate(ln): L.set_data(tg[:n+1],y[:n+1,j])
movie(fig,up,[0]*10+list(range(NF))+[NF-1]*75,"crn.mp4")
