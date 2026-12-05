"""Simulasi PID diskrit - posisi motor DC PG28 12V 100RPM (Kelompok 05).
Plant: G(s)=K/(s(tau s+1)), input u [V], output theta [derajat].
ASUMSI (ganti dengan hasil identifikasi di Tahap 2):
  K   = (100 RPM*360/60)/12 V = 50 deg/s per V  (dari spesifikasi no-load, datasheet)
  tau = 0.10 s (ASUMSI tipikal motor+gearbox kelas ini, belum diukur)
"""
import numpy as np, csv, json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

K=50.0; TAU=0.10; VMAX=12.0; TA=0.010; DT=0.0005
R=90.0; TSIM=3.0; BAND=0.02

def simulate(kp,ki,kd,tsim=TSIM,sat=True,dist=None):
    n=int(tsim/DT); steps_per=int(round(TA/DT))
    th=0.0; w=0.0; integ=0.0; e_prev=R; u=0.0
    t=np.zeros(n); y=np.zeros(n); uu=np.zeros(n)
    for i in range(n):
        ti=i*DT
        if i%steps_per==0:
            e=R-th
            integ_new=integ+ki*TA*e
            d=kd*(e-e_prev)/TA if i>0 else 0.0
            u_raw=kp*e+integ_new+d
            u=min(max(u_raw,-VMAX),VMAX) if sat else u_raw
            # anti-windup: conditional integration (clamping)
            if (not sat) or abs(u_raw)<=VMAX or np.sign(e)!=np.sign(u_raw):
                integ=integ_new
            e_prev=e
        td = dist(ti) if dist else 0.0
        # plant: tau*dw/dt = K*(u - Vd) - w ; dth/dt = w ; Vd = beban konstan setara tegangan (gesekan/gravitasi)
        w += DT*(K*(u-td)-w)/TAU
        th += DT*w
        t[i]=ti; y[i]=th; uu[i]=u
    return t,y,uu

def metrics(t,y):
    yss=R
    def first(cond):
        idx=np.argmax(cond); return t[idx] if cond[idx] else np.nan
    Td=first(y>=0.5*yss)
    t10=first(y>=0.1*yss); t90=first(y>=0.9*yss)
    Tr=t90-t10 if not np.isnan(t90) else np.nan
    ip=np.argmax(y); Tp=t[ip]
    Mp=max(0.0,(y[ip]-yss)/yss*100)
    out=np.where(np.abs(y-yss)>BAND*yss)[0]
    Ts=t[out[-1]+1] if len(out) and out[-1]+1<len(t) else (0 if not len(out) else np.nan)
    ess=abs(yss-np.mean(y[t>=t[-1]-0.5]))
    return dict(Td=Td,Tr=Tr,Tp=Tp,Ts=Ts,Mp=Mp,ess=ess,ess_pct=ess/yss*100)

if __name__=="__main__":
    import sys
    variants=json.load(open(sys.argv[1])) if len(sys.argv)>1 else []
    for v in variants:
        t,y,u=simulate(v["kp"],v["ki"],v["kd"])
        m=metrics(t,y); print(v["name"],v["kp"],v["ki"],v["kd"],{k:round(x,3) for k,x in m.items()},"umax",round(u.max(),2))
