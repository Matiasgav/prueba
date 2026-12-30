"""Mapa del campo de la emisora real (N espiras en las capas 5 y 6) en los planos de cada receptora, con todos los metales.
uso: real.py parte   (0..3, en paralelo). Sale campo_<parte>.npz. y=0: medio de la placa, a 1,0 mm del balancín; cara de la placa en y=-0,3."""
import sys,numpy as np,math
from sim import *
CAP=[-.3,-.14,.02,.18,.34,.5]; PASO=.2; FR=4.5e6; NV=6            # capas; paso entre pistas; Hz; espiras por capa
def emisora(nv=NV,capas=(4,5)): return [sector(2.3+k*PASO,6.2-k*PASO,-3+math.degrees(k*PASO/4.2),143-math.degrees(k*PASO/4.2),CAP[c],40) for c in capas for k in range(nv)]
TH=np.arange(-2,142.1,1.); RR=np.arange(2.35,6.16,.1); T_,R_=np.meshgrid(np.radians(TH),RR,indexing='ij')
def pts(y): return np.c_[(R_*np.cos(T_)).ravel(),np.full(R_.size,y),(R_*np.sin(T_)).ravel()]
if __name__=='__main__':
    parte=int(sys.argv[1]); mur=float(sys.argv[2]) if len(sys.argv)>2 else 100.; tag=sys.argv[3] if len(sys.argv)>3 else 'campo'
    g=1.0; C=Caso(.35,g,2.0,5.6,(2.05,6.6,-5,149)); tx=emisora(); h2=C.h**2
    B=C.st; n0=len(B[0][0]); A=np.vstack([b[0] for b in B]); M=np.zeros((len(A),)*2); M[:n0,:n0]=C.L(B[0],B[0]); M[n0:,n0:]=C.L(B[1],B[1]); Z=cruz(B[0][0],B[1][0],C.h); M[:n0,n0:]=Z; M[n0:,:n0]=Z.T
    F=sum(Blazo(A,l) for l in tx)*h2; f=lu_factor(M); IF=lu_solve(f,F); Mi=lu_solve(f,np.eye(len(A)))
    Y=[(CAP[0]+CAP[1])/2,(CAP[2]+CAP[3])/2]; PP=np.vstack([pts(y) for y in Y]); dire=sum(Blazo(PP,l) for l in tx)
    KA=np.vstack([cruz(PP[i:i+2000],A,C.h)/h2 for i in range(0,len(PP),2000)])
    rho=2.5e-7; d=math.sqrt(rho/(math.pi*FR*mur*4e-7*math.pi)); ZL=(1-1j)*rho/d/(2*math.pi*FR)
    def resp(q,dg=0,dx=0,dz=0,tilt=0):
        c,k=math.cos(math.radians(q)),math.sin(math.radians(q)); P=C.bl; T=np.c_[c*P[:,0]-k*P[:,2]+dx,-(g+dg)+0*P[:,0],k*P[:,0]+c*P[:,2]+dz]; o=(T[:,2]<11)&(T[:,2]>-7)&(T[:,0]<13); T=T[o]; T[:,1]+=math.tan(math.radians(tilt))*T[:,0]
        b=(T,C.i[o],C.j[o]); di=abs(b[1][:,None]-b[1][None]);dj=abs(b[2][:,None]-b[2][None]); L=C.L(b,b)+ZL*(4*((di+dj)==0)-1*((di+dj)==1))
        X=cruz(T,A,C.h); Ft=sum(Blazo(T,l) for l in tx)*h2; G=Ft-X@IF; Ib=-np.linalg.solve(L-X@Mi@X.T,G); Ia=-IF-Mi@(X.T@Ib)
        KB=cruz(PP,T,C.h)/h2
        return np.r_[Ft@Ib+F@Ia,(dire+KA@Ia+KB@Ib)]
    Q=np.arange(34.5,-33,-3.); pp=[('nom',{}),('g+',dict(dg=.3)),('g-',dict(dg=-.3)),('m+',dict(dg=.15)),('m-',dict(dg=-.15)),('x',dict(dx=.02)),('z',dict(dz=.02)),('tilt',dict(tilt=.2))]
    if tag!='campo': pp=pp[:3]+[('g0',dict(dg=0))]
    np.savez(f'{tag}_{parte}.npz',Q=Q,**{n:np.array([resp(q,**k) for q in Q]).astype(np.complex64) for n,k in pp[parte::4]})
