"""¿Se traba? Roce en la punta, en el eje Ø1,5 y del vástago en su guía (acuñamiento), con el mismo coeficiente mu en los tres.
Vástago: fuerza lateral mu*N en el extremo, que sobresale 'a' de una guía de largo b -> roce = mu*mu*N*(1+2a/b)."""
import os,sys,json,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D); import empujado as B
def caso(T,mu,eta=1,A=None,AL=None,b=6.4,ge=.5,rn=1.5,Ts=.85):
    A=A or B.A; AL=AL or B.AL; q=np.linspace(B.q0,B.qd(T),800); x=A*np.cos(AL+q); H=A*np.sin(AL+q); g=ge+x[-1]-x
    xt=x[-1]-rn+ge-10.5+6.4; vol=x-rn-xt; K=1+2*vol/b                         # lo que sobresale el vástago de la rosca
    N=eta*B.M.F(B.S,g)/(1+mu*mu*K); m=N*(H-mu*np.abs(x-rn)-mu*.75); R=Ts+B.KS*(B.q0-q); n=m-R
    W=np.concatenate([[0],np.cumsum((n[1:]+n[:-1])/2*-np.diff(q))]); par=(m/R).min()
    return dict(E=round(float(W[-1]),2) if n.min()>0 else 0.,margen=round(float(par),2),sobresale=round(float(vol.max()),2))
def traba(T,eta=1,**k):
    for mu in np.arange(.05,1.5,.01):
        if caso(T,mu,eta,**k)['margen']<=1: return round(float(mu),2)
if __name__=='__main__':
    out={}
    for T in(3,5,8):
        for mu in(.15,.3,.5): out[f'cuña a {T}, mu {mu}']=caso(T,mu)
        out[f'cuña a {T}, mu 0.5 y 75 % de fuerza']=caso(T,.5,.75); out[f'cuña a {T}: mu al que deja de moverse, fuerza 100 y 75 %']=[traba(T),traba(T,.75)]
    h=B.A*np.sin(B.AL+np.linspace(B.q0,B.qd(8),99)); out['contacto al borde del vástago, mm']=round(float(min(h.min()-3.2,4.8-h.max())),2); out['deslizamiento en la punta, mm']=round(float(np.abs(np.diff(h)).sum()),2)
    json.dump(out,open(D+'/friccion.json','w'),indent=1,ensure_ascii=False); [print(k,v) for k,v in out.items()]
