"""Versión sin vuelo: el émbolo empuja hasta la cuña en todo el rango 3 a 8 mm. Busca el largo del brazo de empuje.
Brazo casi vertical al final (83°), así el botón no toca el brazo por debajo de la punta."""
import os,sys,json,numpy as np
from scipy.optimize import brentq
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import mecanismo as M
J=714.; S=['S-69-38-H push']; q0=np.radians(34.32)
y=lambda q:1.5+14*np.sin(q)+5*np.cos(q)-12; qd=lambda d:brentq(lambda q:y(q)+d,-.75,q0); q8=qd(8); al=np.radians(83)-q8
def E(d,a,n,eta=1,tr=.9,ge=.5,Ts=.85,KS=.587):      # n solenoides en fila; ge: entrehierro que queda a 8 mm
    ME=.15+1.8*n; q=qd(d); Q=np.linspace(q0,q,600); H=a*np.sin(al+Q); x=a*np.cos(al+Q); g=ge+a*np.cos(al+q8)-x
    net=n*eta*M.F(S,g)*H*tr-Ts-KS*(q0-Q); W=np.cumsum((net[1:]+net[:-1])/2*-np.diff(Q)); arr=(net[0]+Ts)/Ts
    if net.min()<=0: return 0,0,0,arr,g[0]
    Jt=J+ME*H[-1]**2; xc=14*np.cos(q)-5*np.sin(q); me=Jt/xc**2; e=W[-1]
    return e,M.sonido(e,me)/(1+.2*(1.5+d)/xc),M.hertz_impact(e*1e-3,me*1e-3,.012,M.STEEL,M.G11_HERTZ).p_max/1e6,arr,g[0]
C={'como se calculó':{},'75 % de fuerza':dict(eta=.75),'50 % de fuerza':dict(eta=.5),'tope 0,5 mm mal':dict(ge=1.),'todo junto mal':dict(eta=.75,tr=.8,ge=1.)}
if __name__=='__main__':
    out={}
    for n in(1,2):
        for a in(2.5,3,3.5,4,4.5,5,6,8):
            print(n,a,*[f"{k}: {E(3,a,n,**c)[0]:.2f}/{E(8,a,n,**c)[0]:.2f}" for k,c in C.items()],f"arranque x{E(3,a,n)[3]:.1f} g0 {E(3,a,n)[4]:.2f}",sep=' | ')
    for n in(1,2):
        for k,c in C.items(): out[f'{n} solenoide(s), brazo 4, {k}']={d:[round(float(v),2) for v in E(d,4,n,**c)] for d in(3,5,8)}; print(n,k,out[f'{n} solenoide(s), brazo 4, {k}'])
    json.dump(out,open(D+'/empujado.json','w'),indent=1,ensure_ascii=False)
