"""Campo que escapa del solenoide (axisimétrico, acero con saturación). Medidas externas del Ledex 195203; las internas, supuestas. uso: sol.py amper_vueltas"""
import sys,numpy as np; from skfem import *; from skfem.helpers import dot,grad
NI=float(sys.argv[1]); g=lambda *s:np.unique(np.concatenate([np.linspace(a,b,n) for a,b,n in s]))
r=g((0,8,33),(8,20,25),(20,70,16)); z=g((-80,-32,13),(-32,-26,13),(-26,2,113),(2,25,47),(25,80,12))    # cara de adelante en z=0
m=MeshTri.init_tensor(r,z); x,y=m.p[:,m.t].mean(1); GAP=float(sys.argv[2]) if len(sys.argv)>2 else 3.
ac=(x<6.6)&(y<0)&(y>-26.7)&((x>5.8)|(y>-3)|(y<-25.2)&(x>3.3)); ac&=~((x<1.1)&(y>-9)); emb=(x<3)&(y<-9-GAP)&(y>-9-GAP-24); polo=(x<3.)&(x>1.1)&(y<-2.9)&(y>-9)
fe=ac|emb|polo; bob=(x>3.4)&(x<5.7)&(y<-3.2)&(y>-25)&~fe
E=ElementTriP1(); b=Basis(m,E); b0=b.with_element(ElementTriP0()); A=abs(np.linalg.det(np.stack([m.p[:,m.t[1]]-m.p[:,m.t[0]],m.p[:,m.t[2]]-m.p[:,m.t[0]]]).transpose(2,0,1)))/2
J=np.where(bob,NI/(A[bob].sum()*1e-6),0); mu0=4e-7*np.pi; mur=np.where(fe,1000.,1.); D=m.boundary_nodes(); D=np.unique(np.r_[D,np.nonzero(m.p[0]<1e-9)[0]])
Hs=lambda B:np.where(B<1.4,B/(mu0*2000),1.4/(mu0*2000)+np.where(B<2.05,(np.exp((np.minimum(B,2.05)-1.4)*8)-1)*350,(np.exp(.65*8)-1)*350+(B-2.05)/mu0))
@BilinearForm
def a(u,v,w): return w['nu']*dot(grad(u),grad(v))/np.maximum(w.x[0],1e-6)
@LinearForm
def l(v,w): return w['J']*v
F=l.assemble(b,J=b0.interpolate(J))*1e-6      # mm
for k in range(60):
    K=a.assemble(b,nu=b0.interpolate(1/(mu0*mur)))*1e3      # u=r*A en m*T*m ; r en mm
    u=solve(*condense(K,F,D=D)); G=np.stack([ (lambda q:q)(np.asarray(b0.project(b.interpolate(u).grad[i]))) for i in(0,1)]); Bm=np.hypot(*G)*1e6/x
    n=np.where(fe,np.maximum(Bm,1e-6)/(mu0*np.maximum(Hs(Bm),1e-9)),1.); n=np.clip(n,1,2000); d=abs(n-mur).max()/2000; mur=np.where(fe,np.exp(.6*np.log(mur)+.4*np.log(n)),1.)
Br,Bz=-G[1]*1e6/x,G[0]*1e6/x; print('NI',NI,'entrehierro',GAP,'B max acero',Bm[fe].max().round(2),'T; en el entrehierro',Bm[(x<2)&(abs(y+9+GAP/2)<.5)].mean().round(2))
for zz in(12,14.5,17):
    s=(abs(x-6.3)<.5)&(abs(y-zz)<.5); print('  a',zz,'mm adelante, r 6,3: B %.2f mT (radial %.2f, axial %.2f)'%(Bm[s].mean()*1e3,Br[s].mean()*1e3,Bz[s].mean()*1e3))
