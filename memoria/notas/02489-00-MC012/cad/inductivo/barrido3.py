# uso: tag separacion material parte ; material: cobre | acero. Complemento de Schur sobre los metales fijos.
import sys,numpy as np,math
from sim import *
tag,g,mat,parte=sys.argv[1],float(sys.argv[2]),sys.argv[3],int(sys.argv[4])
R1,R2=2.3,6.2; C=Caso(.35,g,2.0,5.6,(2.05,6.6,-5,149)); ab=np.arange(0,140,10); lz=[sector(R1,R2,-3,143)]+[sector(R1+.15,R2-.15,a+.5,a+9.5) for a in ab]
B=C.st; n0=len(B[0][0]); A=np.vstack([b[0] for b in B]); M=np.zeros((len(A),)*2); M[:n0,:n0]=C.L(B[0],B[0]); M[n0:,n0:]=C.L(B[1],B[1]); Z=cruz(B[0][0],B[1][0],C.h); M[:n0,n0:]=Z; M[n0:,:n0]=Z.T
F=np.array([Blazo(A,l)*C.h**2 for l in lz]).T; f=lu_factor(M); MF=lu_solve(f,F); Mi=lu_solve(f,np.eye(len(A))); S0=-F.T@MF
ZL=0
if mat=='acero': rho,mur,fr=2.5e-7,100,5e6; d=math.sqrt(rho/(math.pi*fr*mur*4e-7*math.pi)); ZL=(1-1j)*rho/d/(2*math.pi*fr)   # impedancia de superficie / jw
def resp(q,dg=0,dx=0,dz=0,tilt=0):
    c,k=math.cos(math.radians(q)),math.sin(math.radians(q)); P=C.bl; T=np.c_[c*P[:,0]-k*P[:,2]+dx,-(g+dg)+0*P[:,0],k*P[:,0]+c*P[:,2]+dz]; o=(T[:,2]<11)&(T[:,2]>-7)&(T[:,0]<13); T=T[o]; T[:,1]+=math.tan(math.radians(tilt))*T[:,0]
    b=(T,C.i[o],C.j[o]); L=C.L(b,b).astype(complex if ZL else float)
    if ZL:
        di=abs(b[1][:,None]-b[1][None]);dj=abs(b[2][:,None]-b[2][None]); L=L+ZL*(4*((di+dj)==0)-1*((di+dj)==1))
    X=cruz(T,A,C.h); G=np.array([Blazo(T,l)*C.h**2 for l in lz]).T-X@MF
    return S0-G.T@np.linalg.solve(L-X@Mi@X.T,G)
Q=np.arange(34.5,-33,-3.); pp=[('nom',{}),('g+',dict(dg=.3)),('g-',dict(dg=-.3)),('m+',dict(dg=.15)),('m-',dict(dg=-.15)),('x',dict(dx=.02)),('z',dict(dz=.02)),('tilt',dict(tilt=.2))]
np.savez(f'{tag}_{parte}.npz',Q=Q,**{n:np.array([resp(q,**k)[0] for q in Q]) for n,k in pp[parte::4]})
