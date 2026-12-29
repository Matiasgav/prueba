"""Balancín final, sin vuelo: el S-69-38-H empuja hasta la cuña. El solenoide se regula por su rosca para que a la
distancia T queden 0,5 mm de entrehierro. Fuerza de tabla a 20 W, transmisión 0,9. Escribe empujado.json."""
import os,sys,json,numpy as np
from scipy.optimize import brentq
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import mecanismo as M
J=json.load(open(D+'/propiedades.json'))['modificado']['J_pivote']; ME=1.8; S=['S-69-38-H push']; q0=np.arcsin(4.9/14); AL=np.radians(85.8); A=4.2; KS=json.load(open(D+'/../resorte.json'))['k_Nmm_rad']
y=lambda q:1.5+14*np.sin(q)-4.3; qd=lambda d:brentq(lambda q:y(q)+d,-.75,q0); X=lambda q:A*np.cos(AL+q)
def E(d,T,eta=1,tr=.9,ge=.5,Ts=.85):
    q=qd(d); Q=np.linspace(q0,q,800); H=A*np.sin(AL+Q); g=ge+X(qd(T))-X(Q)
    net=eta*M.F(S,g)*H*tr-Ts-KS*(q0-Q); W=np.concatenate([[0],np.cumsum((net[1:]+net[:-1])/2*-np.diff(Q))])
    Jt=J+ME*H**2; w=np.sqrt(2e6*np.maximum(W,1e-9)/Jt); t=np.sum(2*-np.diff(Q)/(w[1:]+w[:-1]))*1e3; xc=14*np.cos(q); me=Jt[-1]/xc**2; e=W[-1]
    hz=M.hertz_impact(e*1e-3,me*1e-3,.0043,M.STEEL,M.G11_HERTZ); al=hz.F*xc/Jt[-1]*1e6
    r=dict(E=e,vib=M.sonido(e,me)/(1+.2*(1.5+d)/xc),MPa=hz.p_max/1e6,arranque=(net[0]+Ts)/Ts,minimo_neto=net.min(),gap0=g[0],ms=t,F_cuna=hz.F,F_vastago=ME*1e-6*al*H[-1],v_embolo=w[-1]*H[-1]*1e-3)
    return {k:round(float(v),2) for k,v in r.items()}
C={'como se calculó':{},'75 % de fuerza':dict(eta=.75),'50 % de fuerza':dict(eta=.5),'tope corrido 0,5 mm':dict(ge=1.),'todo junto mal':dict(eta=.75,tr=.8,ge=1.)}
if __name__=='__main__':
    pr=json.load(open(D+'/propiedades.json'))['modificado']; print('giros',np.degrees([q0,qd(3),qd(8)]),'par del peso',9.81e-3*(pr['masa_g']*np.hypot(pr['xg'],pr['zg'])+ME*A))
    out={}
    for T in(3,4,5,6,7,8):
        for k,c in C.items():
            out[f'regulado a {T} mm, {k}']=E(T,T,**c)
    for d in(3,5,8): out[f'fijo a 8 mm, cuña a {d}']=E(d,8)
    out['ajuste_mm']=round(float(X(qd(8))-X(qd(3))),2); out['vueltas']=round(out['ajuste_mm']/(25.4/32),2)
    json.dump(out,open(D+'/empujado.json','w'),indent=1,ensure_ascii=False); [print(k,v) for k,v in out.items() if 'regulado a 3' in k or 'regulado a 8' in k or 'regulado a 5 mm, como' in k or 'fijo' in k or not isinstance(v,dict)]
