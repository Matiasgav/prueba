"""Bobinas reales (las pistas de dos_bobinas.py, capa por capa): inductancia con el balancín centrado, corrido y con el eje movido, y resistencia equivalente. uso: reales.py caso(0..6) [f1 f2 MHz]"""
import sys,os; from real import *; from tx import R_ca,neu,dens; import dos_bobinas as G
pl=[]
for i in(1,2):
    p=[]
    for c in range(1,7): p+=[(x,CAP[c-1],z) for x,z in G.B[i][0][c]]
    pl.append(np.array(p))
def abierto(P,l): return sum(Bseg(P,l[k],l[k+1]) for k in range(len(l)-1) if np.linalg.norm(l[k+1]-l[k])>1e-6)
def Laire(l,g=.2235*.135):
    s=[(a,b) for a,b in zip(l[:-1],l[1:]) if np.linalg.norm(b-a)>1e-6]; D=[]
    for a,b in s: n=max(1,int(np.linalg.norm(b-a)/.06)); D+=[np.r_[a+(b-a)*(k+.5)/n,(b-a)/n] for k in range(n)]
    D=np.array(D); t=0
    for k in range(0,len(D),1500): t+=neu(D[k:k+1500],D,g)
    return t
TRIM=95.; PR=1.5          # escalón del balancín: borde radial y profundidad, en grados y mm
if __name__=='__main__':
    caso=int(sys.argv[1]); C=Caso(.4,1.,2.0,6.2,(2.05,6.7,-4,147)); S=C.st; A=np.vstack([b[0] for b in S]); FA=np.array([abierto(A,l)*C.h**2 for l in pl]).T; n0=len(S[0][0]); MA=np.zeros((len(A),)*2); MA[:n0,:n0]=C.L(S[0],S[0]); MA[n0:,n0:]=C.L(S[1],S[1]); Z=cruz(S[0][0],S[1][0],C.h); MA[:n0,n0:]=Z; MA[n0:,:n0]=Z.T
    def L(q,dg=0,dx=0,dz=0,f=None):
        c,s=math.cos(math.radians(q)),math.sin(math.radians(q)); P=C.bl; T=np.c_[c*P[:,0]-s*P[:,2]+dx,-(1+dg)+0*P[:,0],s*P[:,0]+c*P[:,2]+dz]; k=(T[:,2]<11)&(T[:,2]>-7)&(T[:,0]<13); an=np.degrees(np.arctan2(P[:,2],P[:,0])); ra=np.hypot(P[:,0],P[:,2]); esc=(ra>1.5)&(((an>TRIM)&(P[:,2]>0))|((ra>6.2)&(an>60)))
        B=[(T[m]-np.array([0,PR,0])*z,C.i[m],C.j[m]) for z,m in((0,k&~esc),(1,k&esc)) if m.any()]; B2=[]
        for b in B:
            K=C.L(b,b).astype(complex)
            if f: rho,mur=2.5e-7,100; d=math.sqrt(rho/(math.pi*f*mur*4e-7*math.pi)); dd=abs(b[1][:,None]-b[1][None])+abs(b[2][:,None]-b[2][None]); K+=(1-1j)*rho/d/(2*math.pi*f)*(4*(dd==0)-1*(dd==1))
            B2.append(K)
        if len(B)>1: X12=cruz(B[0][0],B[1][0],C.h); K=np.block([[B2[0],X12],[X12.T,B2[1]]])
        T=np.vstack([b[0] for b in B]); X=cruz(T,A,C.h)
        M=np.block([[K,X],[X.T,MA]]); F=np.vstack([np.array([abierto(T,l)*C.h**2 for l in pl]).T,FA]); return -F.T@np.linalg.solve(M,F)
    if caso<5:
        Q=np.arange(33,-32,-8.); d=[(0,0,0),(.05,0,0),(.15,0,0),(0,.02,0),(0,0,.02)][caso]; La=np.array([Laire(l) for l in pl]) if caso==0 else 0
        np.savez(f'rea_{caso}.npz',Q=Q,La=La,L=np.array([np.diag(L(q,*d)).real for q in Q]),n=[30,36])
    else:
        La=np.array([Laire(l) for l in pl]); i=caso-5; f=float(sys.argv[2])*1e6; w=2*math.pi*f; lon=np.linalg.norm(np.diff(pl[i],axis=0),axis=1).sum(); Rc,_=R_ca(6,6,f=f)
        for q in(33,9,-30):
            v=L(q,f=f); l=La[i]+v[i,i].real; o=[]
            for T in(-20,20,50,70): R=Rc*lon*(1+.0039*(T-20)*.6)-w*v[i,i].imag; o.append((w*l)**2/R)
            print('dL -20 a 20: %.3f %%, 20 a 70: %.3f %%'%tuple(100*(1/(a/(w*l))**2-1/(b/(w*l))**2) for a,b in((o[1],o[0]),(o[3],o[1]))),'bobina',i+1,'f %.1f MHz q %d L %.2f uH C %.0f pF Rp -20: %.0f 20: %.0f 50: %.0f 70: %.0f Q %.0f acople con aire L12 metal %.3f uH'%(f/1e6,q,l*1e6,1e12/(w*w*l),*o,w*l/R,v[0,1].real*1e6))
