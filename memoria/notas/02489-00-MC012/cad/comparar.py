"""Compara el balancín original 02489-00-M12202 con el modificado: S-69-38-H, 20 W, fuerza de tabla, transmisión 0,9."""
import os,sys,json,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import mecanismo as M
from scipy.optimize import brentq
p=json.load(open(D+'/propiedades.json')); ME=1.95; YP=1.5; GE=.5; KS=.587; S=['S-69-38-H push']; out={}
def caso(n,k,RH,z0,rt,a,al,q0,tope,eta=1):   # RH brazo, z0 centro de la esfera, rt radio, a palanca, al ángulo de la palanca, tope: d donde topa el émbolo
    m,J=p[k]['masa_g'],p[k]['J_pivote']; Ts=.85 if k=='modificado' else 1.3*9.81e-3*(m*np.hypot(p[k]['xg'],p[k]['zg'])+ME*a)
    y=lambda q:YP+RH*np.sin(q)+z0*np.cos(q)-rt; qd=lambda d:brentq(lambda q:y(q)+d,-.75,q0); X=lambda q:a*np.cos(al+q); r={}
    for d in(3,8):
        qf=qd(min(d,tope)); Q=np.linspace(q0,qf,400); g=GE+X(qd(tope))-X(Q); H=a*np.sin(al+Q)
        E=np.trapezoid(eta*M.F(S,g)*H*.9-Ts-KS*(q0-Q),-Q); H3=H[-1]
        if d>tope or tope==3: E*=J/(J+ME*H3**2)           # el émbolo queda en el tope
        E-=(Ts+KS*(q0-(qf+qd(d))/2))*(qf-qd(d)); q=qd(d); Jt=J+(ME*H3**2 if tope==8 else 0); xc=RH*np.cos(q)-z0*np.sin(q); me=Jt/xc**2
        son=M.sonido(E,me)/(1+.2*(YP+d)/xc); hz=M.hertz_impact(E*1e-3,me*1e-3,rt*1e-3,M.STEEL,M.G11_HERTZ)
        r[d]={k:round(float(v),3) for k,v in dict(E=E,m_ef=me,vib=son,presion=hz.p_max/1e6,gap0=g[0]).items()}
    out[n]=r; print(n,r)
qo=np.arcsin((10.7-YP-3.25)/12.5)
caso('original, unido por perno','original',12.5,0,3.25,6,np.pi/3,qo,8)
caso('original, empujado (sin unir)','original',12.5,0,3.25,6,np.pi/3,qo,3)
caso('modificado','modificado',14,5,12,8,np.radians(90-3.464),np.radians(34.32),3)
caso('modificado, 75 % de fuerza','modificado',14,5,12,8,np.radians(90-3.464),np.radians(34.32),3,.75)
json.dump(out,open(D+'/comparacion.json','w'),indent=1,ensure_ascii=False)
