from common import *; import epi
from matplotlib.patches import FancyArrowPatch
epi.L=10; epi.NE=800; z=epi.data(3); T=epi.T; C=["#3f7fe0","#d9912b","#2f9e77","#a8479a"]
F=[None]+[epi.fit(z,t) for t in range(1,T+1)]; off=~np.eye(4,dtype=bool); print("max err by week",[(t,round(abs(F[t]-epi.A)[off].max(),3)) for t in(1,5,10,20,40)])
SUB=6; fig=fig_(); show=np.argsort(-z.std(1).max(0))[:3]
fig.text(.215,0.9556,"Observed: allele frequencies",ha="center",va="center",fontsize=22,color="#333",weight="bold"); fig.text(.585,0.9556,"Inferred: who infected whom",ha="center",va="center",fontsize=22,color="#333",weight="bold")
ax=[]
for r,al in enumerate(show):
    b=fig.add_axes([.075,.695-r*.265,.29,.215]); clean(b,15); b.set_xlim(0,T); b.set_ylim(0,.84); b.set_yticks([0,.5]); b.set_xticks([0,20,40]); b.set_xticklabels([0,20,40] if r==2 else [])
    b.text(.98,.97,f"Allele {r+1}",transform=b.transAxes,ha="right",va="top",fontsize=16,color="#555")
    if r==2: b.set_xlabel("Weeks",fontsize=17,color="#333")
    if r==1: b.set_ylabel("Frequency",fontsize=17,color="#333")
    ax.append((al,[b.plot([],[],color=c,lw=2.8)[0] for c in C]))
n=fig.add_axes([.40,.15,.37,.75]); n.axis("off"); n.set_aspect("equal"); n.set_xlim(-1.55,1.55); n.set_ylim(-1.25,1.25)
P=np.array([(-1,.8),(1,.8),(1,-.8),(-1,-.8)]); n.scatter(P[:,0],P[:,1],s=2600,c=C,zorder=5,linewidths=0)
for i,p in enumerate(P): n.text(*p,f"{i+1}",ha="center",va="center",fontsize=24,color="white",weight="bold",zorder=6)
AR={}
for i in range(4):
    for j in range(4):
        if i!=j: AR[i,j]=n.add_patch(FancyArrowPatch(P[j],P[i],connectionstyle="arc3,rad=.16",arrowstyle="simple",mutation_scale=1,shrinkA=32,shrinkB=32,color=C[j],lw=0,visible=False,zorder=3))
hm=[]
for q,(x,t) in enumerate(((.555,"Inferred rate"),(.165,"True rate"))):
    h=fig.add_axes([.825,x,.145,.258]); im=h.imshow(np.zeros((4,4)),cmap="Greys",vmin=0,vmax=.2); h.set_title(t,fontsize=17,color="#333",pad=8); h.set_xticks(range(4),[1,2,3,4]); h.set_yticks(range(4),[1,2,3,4]); h.tick_params(length=0,labelsize=15,colors="#444")
    for s in h.spines.values(): s.set_color("#999")
    h.set_xlabel("from",fontsize=15,color="#555") if q==1 else None
    h.set_ylabel("to",fontsize=15,color="#555")
    hm.append(im)
hm[1].set_data(np.where(off,epi.A,0))
fig.text(.5,0.0306,"Synthetic data from a simplified model   circle = region   arrow width = importation rate",ha="center",va="center",fontsize=16,color="#555")
def up(f):
    t=min(f/SUB,T); k=int(t); u=t-k
    for al,ls in ax:
        for r,l in enumerate(ls):
            y=z[:k+1,r,al]; x=np.arange(k+1.)
            if u>0: x=np.append(x,t); y=np.append(y,y[-1]*(1-u)+z[k+1,r,al]*u)
            l.set_data(x,y)
    if k>=1:
        Q=F[k]*(1-u)+(F[k+1] if u>0 else F[k])*u; hm[0].set_data(np.where(off,Q,0))
        for (i,j),a in AR.items(): a.set_visible(Q[i,j]>.01); a.set_mutation_scale(max(8,430*Q[i,j]))
movie(fig,up,[0]*8+list(range(T*SUB+1))+[T*SUB]*75,"epi.mp4")
