import json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
from sim_pid import *

V=[("V1 (P)",0.05,0,0),("V2 (P)",0.1,0,0),("V3 (P)",0.5,0,0),
   ("V4 (PD)",0.4,0,0.03),("V5 (PI)",0.3,0.5,0),("V6 (PID)",0.4,0.1,0.03)]
VD=0.5
rows={}; curves={}
for sc,dist in [("noload",None),("load",lambda x:VD)]:
    for n,kp,ki,kd in V:
        t,y,u=simulate(kp,ki,kd,dist=dist)
        rows[(sc,n)]=metrics(t,y); curves[(sc,n)]=(t,y,u)
json.dump({f"{k[0]}|{k[1]}":{a:(None if b!=b else float(b)) for a,b in v.items()} for k,v in rows.items()},open("out/hasil_simulasi.json","w"),indent=1)
import csv
with open("out/hasil_simulasi.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["skenario","variasi","Kp","Ki","Kd","Td","Tr","Tp","Ts","Mp_pct","ess_deg"])
    for (sc,n),m in rows.items():
        kp,ki,kd=[(a,b,c) for nn,a,b,c in V if nn==n][0]
        w.writerow([sc,n,kp,ki,kd]+[round(m[k],3) if m[k]==m[k] else "NaN" for k in ["Td","Tr","Tp","Ts","Mp","ess"]])

cols=["#4C78A8","#F58518","#E45756","#54A24B","#B279A2","#222222"]
for sc,title,fn in [("noload","Respons step 90° — kondisi ideal (tanpa beban)","gambar_2_2a_step_ideal.png"),
                    ("load","Respons step 90° — dengan beban konstan setara 0,5 V","gambar_2_2b_step_beban.png")]:
    fig,ax=plt.subplots(figsize=(8,4.6),dpi=160)
    for (n,kp,ki,kd),c in zip(V,cols):
        t,y,u=curves[(sc,n)]
        ax.plot(t,y,color=c,lw=2 if n.startswith("V6") else 1.4,label=f"{n}: Kp={kp}, Ki={ki}, Kd={kd}")
    ax.axhline(R,color="gray",ls="--",lw=1); ax.fill_between([0,TSIM],R*0.98,R*1.02,color="gray",alpha=.15,label="Pita toleransi ±2%")
    ax.set_xlim(0,2.0); ax.set_ylim(0,115); ax.set_xlabel("Waktu (s)"); ax.set_ylabel("Posisi sudut (°)")
    ax.set_title(title); ax.grid(alpha=.3); ax.legend(fontsize=7,loc="lower right"); fig.tight_layout(); fig.savefig("out/"+fn); plt.close(fig)

fig,ax=plt.subplots(figsize=(8,3.6),dpi=160)
for n,c in [("V3 (P)",cols[2]),("V6 (PID)",cols[5])]:
    t,y,u=curves[("noload",n)]; ax.plot(t,u,color=c,label=n)
ax.axhline(12,color="gray",ls=":"); ax.axhline(-12,color="gray",ls=":")
ax.set_xlim(0,1); ax.set_xlabel("Waktu (s)"); ax.set_ylabel("Sinyal kendali u (V)"); ax.set_title("Sinyal kendali dan saturasi driver (±12 V)")
ax.grid(alpha=.3); ax.legend(); fig.tight_layout(); fig.savefig("out/gambar_2_3_sinyal_kendali.png"); plt.close(fig)

# diagram blok
fig,ax=plt.subplots(figsize=(11,4.2),dpi=160); ax.set_xlim(0,22); ax.set_ylim(0,8.4); ax.axis("off")
def box(x,y,w,h,txt,fc="#E8F0FE"):
    ax.add_patch(Rectangle((x,y),w,h,fc=fc,ec="#1f3a6e",lw=1.5)); ax.text(x+w/2,y+h/2,txt,ha="center",va="center",fontsize=8.5)
def arr(x1,y1,x2,y2,txt=None,dy=.3,ha="center"):
    ax.add_patch(FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",mutation_scale=12,color="#222",lw=1.3))
    if txt: ax.text((x1+x2)/2,(y1+y2)/2+dy,txt,ha=ha,fontsize=9)
yc=5
ax.text(0.3,yc+.4,"Setpoint\nR(s)",ha="center",fontsize=9)
arr(0.9,yc,2.6,yc)
ax.add_patch(Circle((3,yc),.4,fc="white",ec="#222",lw=1.5)); ax.text(3,yc,"Σ",ha="center",va="center",fontsize=12)
ax.text(2.55,yc+.5,"+",fontsize=10); ax.text(3.2,yc-1.05,"−",fontsize=12)
arr(3.4,yc,4.6,yc,"E(s)\nError",dy=.35)
box(4.6,yc-.9,3,1.8,"Kontroler PID\nSTM32F103C8T6\nKp + Ki/s + Kd·s","#FFF2CC")
arr(7.6,yc,9,yc,"U(s)",dy=.25)
box(9,yc-.9,2.6,1.8,"Aktuator/Driver\nPWM → BTS7960\n(±12 V)","#E2F0D9")
arr(11.6,yc,13.2,yc,"V (volt)",dy=.25)
ax.add_patch(Circle((13.6,yc),.4,fc="white",ec="#222",lw=1.5)); ax.text(13.6,yc,"Σ",ha="center",va="center",fontsize=12)
ax.text(13.3,yc+.5,"+",fontsize=10); ax.text(13.95,yc+.35,"−",fontsize=11)
ax.text(13.6,7.7,"Gangguan D(s)\n(beban/gesekan)",ha="center",fontsize=9); arr(13.6,7.1,13.6,yc+.4)
arr(14.0,yc,15.2,yc)
box(15.2,yc-.9,3.2,1.8,"Plant Motor DC PG28\nG(s) = K / (s(τs+1))","#FCE4D6")
arr(18.4,yc,21.0,yc,"Posisi θ(s)\n(Output, °)",dy=.35)
ax.plot([19.8,19.8],[yc,1.65],color="#222",lw=1.3); ax.plot([19.8,12.0],[1.65,1.65],color="#222",lw=1.3)
box(8.6,1.0,3.4,1.3,"Sensor: Encoder Hall Effect\nH(s) ≈ 1",fc="#EADCF4")
ax.plot([8.6,3],[1.65,1.65],color="#222",lw=1.3); 
ax.add_patch(FancyArrowPatch((3,1.65),(3,yc-.4),arrowstyle="-|>",mutation_scale=12,color="#222",lw=1.3))
ax.text(5.8,2.0,"Sinyal umpan balik (feedback)",fontsize=9,ha="center")
fig.tight_layout(); fig.savefig("out/gambar_2_1_diagram_blok.png"); plt.close(fig)
for k,v in rows.items(): print(k,{a:(round(float(b),3) if b==b else None) for a,b in v.items()})
