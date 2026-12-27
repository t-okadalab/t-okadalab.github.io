import subprocess, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Helvetica Neue"]; plt.rcParams["axes.unicode_minus"]=False
COL=["#d9912b","#3f7fe0"]; DARK=["#8a5208","#123f8c"]; GREY="#cfd3d8"; FPS=30; W,H=1280,720; HO=688  # HO: output height; the empty strip at the bottom is cropped
def fig_(): return plt.figure(figsize=(W/100,H/100),dpi=100,facecolor="white")
def clean(a,fs=17):
    for s in("top","right"): a.spines[s].set_visible(False)
    for s in("left","bottom"): a.spines[s].set_color("#999")
    a.tick_params(labelsize=fs,colors="#444",length=0,pad=7)
def blend(c,f):
    a=np.array(matplotlib.colors.to_rgb(GREY)); b=np.array(matplotlib.colors.to_rgb(c)); return a+(b-a)*np.clip(f,0,1)
def movie(fig,update,sched,out):
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgba","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-vf",f"crop={W}:{HO}:0:0","-c:v","libx264","-preset","slow","-crf","21","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
    last=buf=None
    for t in sched:
        if t!=last: update(t); fig.canvas.draw(); buf=bytes(fig.canvas.buffer_rgba()); last=t
        p.stdin.write(buf)
    p.stdin.close(); assert p.wait()==0; print(out,len(sched)/FPS,"s")
