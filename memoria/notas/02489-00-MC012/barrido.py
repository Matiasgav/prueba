"""Barrido del impacto sobre cuatro cuñas con el modelo de impacto_wtd. Tarda unos 3 min con 4 núcleos. Escribe barrido.json."""
import sys,json,math,itertools
import os; AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQUI,'../../../impacto_wtd'))
import numpy as np
from dataclasses import replace
from multiprocessing import Pool
from wtd.impact_sim import *
from wtd.wedge import *
from wtd.materials import *
MAG=Material("magnetica",E=14e9,nu=.25,rho=3600.,G=4.5e9)
W={'chica G11 50x23x6':WedgeSpec(50e-3,23e-3,6e-3),
   'media G11 100x26x8':WedgeSpec(100e-3,26e-3,8e-3),
   'grande G11 150x30x12':WedgeSpec(150e-3,30e-3,12e-3),
   'magnetica 100x26x8':WedgeSpec(100e-3,26e-3,8e-3,material=MAG)}
ST={s.label[:2]:s for s in standard_states()}
def run(a):
    w,s,m,R,E=a
    ws=W[w]; sp=ST[s]; sp=replace(sp,preload=sp.preload*ws.footprint/(50e-3*30e-3))
    v=math.sqrt(2*E*1e-3/(m*1e-3))
    c=SimConfig(t_end=5e-3,dt=5e-8,x_strike=ws.span*.42,x_palpator=ws.span*.42+12.5e-3,n_modes=16)
    try: r=simulate(ws,sp,HammerSpec(m*1e-3,R*1e-3),v,c)
    except Exception as ex: return dict(w=w,s=s,m=m,R=R,E=E,err=str(ex)[:60])
    dt=r['dt_rec']; ac=highpass(r['a_palp'],dt,300.); vel=np.gradient(r['w_palp'],dt)
    f,S=spectrum(vel,dt); P=S**2
    b=(f>500)&(f<20000)
    vb=np.fft.irfft(np.where((np.fft.rfftfreq(len(vel),dt)>500)&(np.fft.rfftfreq(len(vel),dt)<20000),np.fft.rfft(vel),0),len(vel))
    return dict(w=w,s=s,m=m,R=R,E=E,v=v,leeb=r['leeb'],tc=r['t_c1_us'],F=r['F_peak_N'],Eabs=r['E_absorbed_mJ'],apk=float(abs(ac).max()/9.81),vrms=float(np.sqrt(np.mean(vb**2))*1e3),n=r['n_contacts'],mw=ws.mass*1e3)
if __name__=='__main__':
    J=[(w,s,2.5,12,E) for w in W for s in('S0','S3','S6') for E in(1,3,5,8,12)]
    J+=[(w,s,m,12,5) for w in W for s in('S0','S3','S6') for m in(1,1.5,4,6,10)]
    J+=[('media G11 100x26x8',s,2.5,R,5) for s in('S0','S3','S6') for R in(3,6,25)]
    with Pool() as p: r=p.map(run,J,chunksize=1)
    json.dump(r,open(os.path.join(AQUI,'barrido.json'),'w'))
    for x in r: print(' '.join(f'{k}={v:.3g}' if isinstance(v,float) else f'{k}={v}' for k,v in x.items()))
