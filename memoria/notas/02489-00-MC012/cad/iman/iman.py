"""Imán en el costado del balancín y sensor de dirección de campo (TMAG6180). Acero = permeabilidad infinita (equipotencial, carga magnética neta fija).
El imán apoya en el fondo del alojamiento: su cara de abajo queda anulada por el acero, y el acero lleva esa carga."""
import numpy as np,math,sys
def solido(x,y,z):          # balancín a 0 grados, ranura central de 4 mm; recortado en x=10
    r=np.hypot(x,z); al=math.radians(87); s=x*math.cos(al)+z*math.sin(al); o=-x*math.sin(al)+z*math.cos(al)
    lev=(s>0)&(s<5.8)&(o>-1.5)&(o<1.144)&(np.hypot(s-2.9,o-3.431)>3)
    f=(r<1.5)|lev|(np.hypot(x-.3036,z-5.792)<1.5)|((x>0)&(x<10)&(abs(z)<1.5))|((r<5.6)&(x>.05*z)&(z>0))
    return f&(abs(y)<4)&~((abs(y)<2)&(x<5.8))
class Iman:
    def __init__(s,xm,zm,a,t,rec=.1,Br=1.1,h=.25,ho=.05):
        s.y1=4-rec; s.m=(xm,zm); g=lambda a0,b0:np.arange(a0+h/2,b0,h); X,Y,Z=np.meshgrid(g(-3,11),g(-.5,4.5) if h<.2 else g(-4.5,4.5),g(-2,8),indexing='ij')
        f=lambda x,y,z:solido(x,y,z)&~((np.hypot(x-xm,z-zm)<a+ho)&(y>s.y1-t))
        V=f(X,Y,Z); P=[]
        for ax in range(3):
            D=np.diff(V.astype(int),axis=ax); I=np.array(np.nonzero(D)).T; c=np.c_[X[0:1,0,0][0]+I[:,0]*h,Y[0,0,0]+I[:,1]*h,Z[0,0,0]+I[:,2]*h]; c[:,ax]+=h/2; P.append(c)
        s.P=np.vstack(P); n=len(s.P); r=np.sqrt(((s.P[:,None]-s.P[None])**2).sum(-1)); np.fill_diagonal(r,1/(3.5255/h)); A=np.zeros((n+1,)*2); A[:n,:n]=1/r; A[:n,n]=-1; A[n,:n]=1
        q=np.array([(i,j) for i in np.linspace(-a,a,25) for j in np.linspace(-a,a,25) if math.hypot(i,j)<=a]); s.M=np.c_[xm+q[:,0],np.full(len(q),s.y1),zm+q[:,1]]; Q=Br*math.pi*a*a; s.qm=np.full(len(q),Q/len(q))
        b=np.zeros(n+1); b[:n]=-(s.qm/np.sqrt(((s.P[:,None]-s.M[None])**2).sum(-1))).sum(1); b[n]=-Q; s.q=np.linalg.solve(A,b)[:n]
        s.C=np.vstack([s.P,s.M]); s.Q=np.r_[s.q,s.qm]
    def B(s,p):             # T, en el marco del balancín; p: n x 3
        d=p[:,None]-s.C[None]; r=(d**2).sum(-1)**1.5; return (d*(s.Q/r)[...,None]).sum(1)/(4*math.pi)
    def lee(s,q,xs,zs,ys=4.64,dy=0,dx=0,dz=0,ext=(0,0),el=.6,n=5):      # campo en el marco del chasis, promediado como el sensor (cos2, sen2) en un cuadrado de lado el
        e=(np.arange(n)+.5)/n*el-el/2; U,W=[k.ravel() for k in np.meshgrid(e,e)]; c,k=math.cos(math.radians(q)),math.sin(math.radians(q)); x=xs+U-dx; z=zs+W-dz
        b=s.B(np.c_[c*x+k*z,np.full(len(x),ys-dy),-k*x+c*z]); bx=c*b[:,0]-k*b[:,2]+ext[0]; bz=k*b[:,0]+c*b[:,2]+ext[1]; m=np.hypot(bx,bz); f=np.arctan2(bz,bx)
        return .5*math.degrees(math.atan2(np.sin(2*f).mean(),np.cos(2*f).mean())),m.min()*1e3,m.mean()*1e3
