"""Resorte ondulado (ripple spring) Krempel TRS: fuerza calculada desde su geometría, comparada con la curva del fabricante.  -> ondulado.json
Tira de h mm, onda de 30 mm, recorrido 1,8 mm, entre dos planos rígidos. Media onda como viga de pequeñas pendientes con contacto unilateral (al aplastarse, la cresta apoya en una franja).
E: regla de mezclas con 70 % de vidrio en peso y urdimbre 15:1 (hoja de PAR). Tolerancias: espesor de la hoja de PAR."""
import json,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); LAM=30.; A=1.8
VF=.70*1.80/2.55; EM=VF*15/16*73e3+(1-VF*15/16)*3.3e3        # MPa
# curva típica de Krempel (Chichkin, IRMC 2022, lámina 14), digitalizada: mm, MPa
KR={'0.8':([0,.2,.4,.5,.6,.8,.9,1.1,1.2,1.3,1.4,1.5,1.6,1.733,1.763],[0,.08,.15,.19,.235,.32,.355,.44,.485,.54,.64,.735,.88,1.5,3.]),
    '0.9':([0,.1,.2,.3,.4,.5,.6,.7,.8,1.,1.1,1.2,1.3,1.4,1.5,1.6,1.7,1.727],[0,.075,.145,.215,.285,.355,.44,.515,.585,.725,.795,.87,.975,1.125,1.33,1.66,2.26,3.])}
def krempel(e,d): return np.interp(d,*KR[e])
def comprension(e,p): return np.interp(p,KR[e][1],KR[e][0])
def tangente(e,p):
    d=comprension(e,p); return float((krempel(e,d+.05)-krempel(e,max(d-.05,0)))/(min(d,.05)+.05))      # MPa/mm = 1e9 N/m3
def curva(h,E=EM,a=A,n=40,ds=np.arange(.02,1.761,.02)):
    """presión media (MPa) para cada compresión ds: media onda, de cresta a valle, con los dos extremos guiados"""
    N=n+1; le=LAM/2/n; x=np.arange(N)*le; y0=a/2*np.cos(2*np.pi*x/LAM); EI=E*h**3/12; kp=2e3
    k=EI/le**3*np.array([[12,6*le,-12,6*le],[6*le,4*le**2,-6*le,2*le**2],[-12,-6*le,12,-6*le],[6*le,2*le**2,-6*le,4*le**2]]); K=np.zeros((2*N,2*N))
    for i in range(n): K[2*i:2*i+4,2*i:2*i+4]+=k
    lib=np.setdiff1d(np.arange(2*N),[1,2*N-1]); u=np.zeros(2*N); P=[]
    for d in ds:
        ht=a/2-d/2; t=np.arange(N)==0; b=np.arange(N)==n          # simétrico: cada plano baja d/2
        for it in range(300):
            c=np.where(t,ht-y0,0)+np.where(b,-ht-y0,0); Kt=K.copy(); q=np.arange(0,2*N,2); Kt[q,q]+=kp*(t|b); f=np.zeros(2*N); f[q]=kp*c
            u=np.zeros(2*N); u[lib]=np.linalg.solve(Kt[np.ix_(lib,lib)],f[lib]); y=y0+u[::2]; tn,bn=y>ht,y<-ht
            if (tn==t).all() and (bn==b).all(): break
            t,b=tn,bn
        else: raise RuntimeError(f'sin converger en {d}')
        P.append(kp*np.where(t,y-ht,0).sum()/(LAM/2))
    return ds,np.array(P)
if __name__=='__main__':
    J=dict(E_GPa=EM/1e3); print('E urdimbre %.1f GPa'%(EM/1e3)); V=(.05,.2,.5,.65,.7,.8)
    for e,(lo,hi) in(('0.8',(.05,.20)),('0.9',(.05,.25))):
        h=float(e); ds,p=curva(h); q=lambda v:float(np.interp(v*A,ds,p)); hm=h*(krempel(e,.36)/q(.2))**(1/3)
        J[e]=dict(ds=ds.tolist(),modelo=p.tolist(),h_ajuste=hm,niveles={}); print(e,'mm; espesor que iguala la parte recta %.2f mm'%hm)
        for v in V:
            k=float(krempel(e,v*A)); a,b=k*((h-lo)/hm)**3,k*((h+hi)/hm)**3; J[e]['niveles'][str(v)]=[k,q(v),a,b]
            print('  %2d%%  Krempel %.3f  modelo %.3f MPa  por tolerancia de espesor %.3f a %.3f  | rigidez %.2f MPa/mm | fuerza en cuña de 35x200: %.0f N'%(v*100,k,q(v),a,b,tangente(e,k),k*7000))
    json.dump(J,open(D+'/ondulado.json','w'))
