import sys,numpy as np,math,itertools
from sim import *
g,b,RS,tag=float(sys.argv[1]),float(sys.argv[2]) or None,float(sys.argv[3]),sys.argv[4]
R1,R2=2.3,float(sys.argv[5]) if len(sys.argv)>5 else 6.2; W=(2.,R2+.4,-8,148)
C=Caso(.35,g,b,RS,W); tx=sector(R1,R2,-3,143); ab=np.arange(0,140,10); sl=[sector(R1+.15,R2-.15,a+.5,a+9.5,.0) for a in ab]
def directo(l1,s):      # flujo del lazo 1 en un sector, capas a 0,2 mm
    a0,b0,n=s; r=np.linspace(R1+.15,R2-.15,n+1);r=(r[1:]+r[:-1])/2; t=np.radians(np.linspace(a0,b0,n+1));t=(t[1:]+t[:-1])/2; Rr,Tt=np.meshgrid(r,t); P=np.c_[(Rr*np.cos(Tt)).ravel(),0*Rr.ravel()+.2,(Rr*np.sin(Tt)).ravel()]
    return (Blazo(P,l1)*Rr.ravel()).sum()*(r[1]-r[0])*(t[1]-t[0])
D=np.array([directo(tx,(a+.5,a+9.5,24)) for a in ab])
# autoinductancia de una espira de cinta de 0,1 mm
L0=abs(sum(np.array([directo(tx,(-2.8,142.8,160))])))  # aproximada
Q=np.arange(33.4,-32,-3.4)
out={}
for nom,k in(('nom',{}),('g+',dict(dg=.3)),('g-',dict(dg=-.3)),('x',dict(dx=.05)),('z',dict(dz=.05)),('tilt',dict(tilt=1))):
    out[nom]=np.array([C.respuesta(q,[tx]+sl,**k)[0] for q in Q])
np.savez(tag+'.npz',Q=Q,D=D,L0=L0,ab=ab,**out); n=out['nom']
print(tag,'Ltx aire nH',L0*1e9,'Ltx con metal',(L0+n[:,0])[[0,10,-1]]*1e9); print('directo pH',np.round(D*1e12)); 
for i in(0,5,10,15,19): print(round(Q[i],1),np.round((n[i,1:]+abs(D))*1e12).astype(int))
