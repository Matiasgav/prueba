"""Qué pasa si el prototipo sale peor que lo calculado: fuerza, roce y posición del tope del émbolo (S-69-38-H, 20 W)."""
import os,sys,json,numpy as np
from scipy.optimize import brentq
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import mecanismo as M
p=json.load(open(D+'/propiedades.json'))['modificado']; J=p['J_pivote']; ME=1.95; S=['S-69-38-H push']; KS=.587; q0=np.radians(34.32); al=np.radians(86.536); X=lambda q:8*np.cos(al+q)
y=lambda q:1.5+14*np.sin(q)+5*np.cos(q)-12; qd=lambda d:brentq(lambda q:y(q)+d,-.75,q0)
def E(d,tope=3,eta=1,tr=.9,ge=.5,Ts=.85):   # tope: distancia de cuña a la que el émbolo termina su carrera
    qf=qd(min(d,tope)); Q=np.linspace(q0,qf,500); H=8*np.sin(al+Q); g=ge+X(qd(tope))-X(Q)
    net=eta*M.F(S,g)*H*tr-Ts-KS*(q0-Q); W=np.concatenate([[0],np.cumsum((net[1:]+net[:-1])/2*-np.diff(Q))])
    if net[0]<=0 or W[1:].min()<=0: return 0.,net[0]/Ts+1,g[0]
    e=W[-1]*J/(J+ME*H[-1]**2) if d>=tope else W[-1]; q=qd(d); e-=(Ts+KS*(q0-(qf+q)/2))*(qf-q); return e,(net[0]+Ts)/Ts,g[0]
f=lambda **k:[round(float(E(d,**k)[0]),2) for d in(3,5,8)]+[round(float(v),2) for v in E(3,**k)[1:]]
C={f'tope a {t} mm, fuerza {int(e*100)} %':f(tope=t,eta=e) for t in(2,3,4,5,6,8) for e in(1,.75,.5)}
C.update({'entrehierro final 1,0':f(ge=1.),'entrehierro final 1,5':f(ge=1.5),'transmisión 0,7':f(tr=.7),'resorte el doble':f(Ts=1.7),'todo junto: 75 %, transm. 0,8, final 1,0':f(eta=.75,tr=.8,ge=1.)})
json.dump(C,open(D+'/robustez.json','w'),indent=1,ensure_ascii=False); print('caso: E a 3, 5, 8 mm | margen de arranque | entrehierro inicial')
for k,v in C.items(): print(k,v)
