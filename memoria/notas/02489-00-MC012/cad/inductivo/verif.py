"""Recorre las pistas reales de punta a punta (continuidad) e integra el campo encerrado: compara con los lóbulos ideales."""
import numpy as np,math; from layout import *; import trazado as T
def lazo(L):           # une los tramos por sus extremos comunes, empezando en la salida
    L=[list(map(tuple,np.round(l,6))) for l in L]; i=next(k for k,l in enumerate(L) if math.hypot(*l[0])>6.7); p=L.pop(i)
    while L:
        for k,l in enumerate(L):
            if l[0]==p[-1]: p+=l[1:]; L.pop(k); break
            if l[-1]==p[-1]: p+=l[::-1][1:]; L.pop(k); break
        else: raise SystemExit('circuito abierto en %s'%(p[-1],))
    return np.array(p+[p[0]])
Tt,Rr=np.meshgrid(np.radians(TH),RR,indexing='ij'); X=np.c_[(Rr*np.cos(Tt)).ravel(),(Rr*np.sin(Tt)).ravel()]
def giro(p):
    a=0
    for u,v in zip(p[:-1],p[1:]): d,e=u-X,v-X; a=a+np.arctan2(d[:,0]*e[:,1]-d[:,1]*e[:,0],(d*e).sum(1))
    return np.round(a/2/np.pi)
B=z['nom'][:,1:].reshape(len(Q),2,-1)*(Rr*.1*math.radians(1)).ravel(); den=(Lt['nom']-1j*(rca*lon+Rm['nom'])/W2)
for j,(cs,b) in enumerate(zip(((1,2),(3,4)),T.B)):
    p=lazo(sum((T.capas[c] for c in cs),[])); g=giro(p); s=np.real((B[:,j]@g)/den); i=sig(b,j,'nom'); s*=np.sign((s*i).sum()); print('receptora',j+1,'vueltas',sorted(set(g)),'diferencia máx con el ideal: %.1f %% del pico'%(100*abs(s-i).max()/abs(i).max()),'pico %.3f %% / %.3f %%'%(100*abs(s).max(),100*abs(i).max()),np.round(100*s[::7],3),np.round(100*i[::7],3))
