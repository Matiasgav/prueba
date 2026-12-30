"""Inductancia y pérdidas en el cobre de la emisora real."""
import numpy as np,math; from real import *
def dens(l,p=.05):
    o=[]
    for a,b in zip(l,np.roll(l,-1,0)):
        n=max(1,int(np.linalg.norm(b-a)/p)); t=(np.arange(n)+.5)/n; o+=[np.r_[a+(b-a)*u,(b-a)/n] for u in t]
    return np.array(o)
def neu(a,b,g): d=np.sqrt(((a[:,None,:3]-b[None,:,:3])**2).sum(2)+g*g); return MU/(4*math.pi)*((a[:,3:]@b[:,3:].T)/d).sum()
def L_aire(tx,w=.1,t=.035):
    D=[dens(l) for l in tx]; n=len(D); M=np.zeros((n,n))
    for i in range(n):
        for j in range(i,n): M[i,j]=M[j,i]=neu(D[i],D[j],.2235*(w+t) if i==j else 0)
    return M.sum()
def R_ca(nv,nc,w=.1,t=.035,f=FR,paso=PASO,dy=.16):     # ohm/mm medio por pista, con efecto piel y proximidad (haz 2D, corrientes iguales)
    rho=1.72e-5; nx,ny=12,5; X=[];Y=[];K=[]
    for c in range(nc):
        for k in range(nv):
            for i in range(nx):
                for j in range(ny): X.append(k*paso+(i+.5)/nx*w); Y.append(c*dy+(j+.5)/ny*t); K.append(c*nv+k)
    X,Y,K=map(np.array,(X,Y,K)); a=w*t/nx/ny; r=np.sqrt((X[:,None]-X)**2+(Y[:,None]-Y)**2); np.fill_diagonal(r,.2235*(w/nx+t/ny)); Z=1j*2*math.pi*f*(-MU/(2*math.pi))*np.log(r)+np.diag(np.full(len(X),rho/a))
    n=nv*nc; P=(K[:,None]==np.arange(n)).astype(float); S=np.linalg.solve(Z,P); V=np.linalg.solve(P.T@S,np.ones(n)); I=S@V; return (abs(I)**2).sum()*rho/a/n, rho/(w*t)
if __name__=='__main__':
    for nv in(4,5,6):
        tx=emisora(nv); lon=sum(np.linalg.norm(l-np.roll(l,-1,0),axis=1).sum() for l in tx); L=L_aire(tx); r,r0=R_ca(nv,2)
        print(nv*2,'esp  L aire uH %.2f'%(L*1e6),'largo mm %.0f'%lon,'R cc %.2f R ca %.2f'%(r0*lon,r*lon))
