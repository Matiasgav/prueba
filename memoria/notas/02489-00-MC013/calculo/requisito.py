"""Qué tiene que cumplir el filtro.  Modelo mínimo: la cuña mueve una punta (mt, contacto de acero R 2), la punta empuja a la masa del sensor M a través de un resorte k con pérdida
(tan delta = eta a la frecuencia propia), y F0 aprieta el conjunto. Todo unilateral. Mapa en k y M: ¿se despega?, ¿cuánto cambia la lectura entre 20 % y 80 % de compresión del ondulado?"""
import json,math,sys,numpy as np,numba as nb,verificacion as V,filtro as Q,resorte as S
from dinamica import EST
KC=4/3*EST*math.sqrt(2e-3)
@nb.njit(cache=True)
def _dos(tw,w,vw,h,N,mt,M,k,c,F0,chi,KC,n3):          # n3=1: sin punta aparte, contacto directo de un domo blando (Hertz KC) sobre la masa M, con pérdida viscosa c
    x=v=X=Vv=0.; d0=(F0/KC)**(2/3); n=N//20; a=np.empty(n); fc=np.empty(n); j=0
    for i in range(N):
        t=i*h
        while j<len(tw)-2 and tw[j+1]<t: j+=1
        s=min(max((t-tw[j])/(tw[j+1]-tw[j]),0.),1.); wi=w[j]+s*(w[j+1]-w[j]); vi=vw[j]+s*(vw[j+1]-vw[j])
        if n3: 
            d=d0+wi-X; f=max(KC*d**1.5+c*(vi-Vv),0.) if d>0 else 0.; ac=(f-F0)/M
        else:
            d=d0+wi-x; f=max(KC*d**1.5*(1+chi*(vi-v)),0.) if d>0 else 0.
            q=k*(x-X)+c*(v-Vv); v+=h*(f-F0-q)/mt; x+=h*v; ac=q/M
        Vv+=h*ac; X+=h*Vv
        if i%20==0: a[i//20]=ac; fc[i//20]=f
    return a,fc
def dos(d,H,mt,M,k,eta,F0=None,domo=None):            # mt, M en g; k en N/mm; domo=(E*,R) en Pa y m
    F0=F0 or S.fuerza(H); M*=1e-3; h=5e-8; N=int(d['t'][-1]/h); w,vw=d['w'][:,0],d['vw'][:,0]
    if domo: Es,R=domo; K=4/3*Es*math.sqrt(R); k=1.5*K*(F0/K)**(1/3); return _dos(d['t'],w,vw,h,N,1.,M,0.,eta*math.sqrt(k*M),F0,0.,K,1)+(k/1e3,)
    k*=1e3; return _dos(d['t'],w,vw,h,N,mt*1e-3,M,k,eta*math.sqrt(k*M),F0,.236,KC,0)+(k/1e3,)
def fila(casos,mt,M,k,eta,F0=None,domo=None,b=(1000,3000)):  # casos: {presión:[(onda,H,E)]} -> por presión: aire máx %, Fmin, índice mín y máx, pico
    r={}
    for p,L in casos.items():
        z=[]
        for d,H,E in L:
            a,fc,kk=dos(d,H,mt,M,k,eta,F0,domo); y,pk=Q.leer(a,200,3.2e3); z.append(((fc<=0).mean()*100,fc.min(),10*Q.ind(y,E,b=b),pk))
        z=np.array(z); r[p]=(z[:,0].max(),z[:,1].min(),z[:,2].min(),z[:,2].max(),z[:,3].max())
    return r,kk
