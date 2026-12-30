"""Dos LDC1101 en la misma placa: dos bobinas de 6 capas repartidas en el abanico. L de cada una con el balancín centrado, corrido y con el eje movido. uso: par.py caso(0..4)"""
import sys; from real import *; from tx import L_aire
PASO=.2; R=[(-3,43),(47,143)]
def bob(a,b,nc=6):
    o=[]
    for c in range(nc):
        for k in range(8):
            t=math.degrees(k*PASO/4.2); r0,r1,p,q=2.3+k*PASO,6.2-k*PASO,a+t,b-t
            if k<6 and r1-r0>.3 and (q-p)*4.2*math.pi/180>.5: o.append(sector(r0,r1,p,q,CAP[c],24))
    return o
BB=[bob(*r) for r in R]
if __name__=='__main__':
    p=int(sys.argv[1]); C=Caso(.4,1.,2.0,5.6,(2.05,6.6,-5,149)); La=np.array([L_aire(b) for b in BB])
    dg,dx,dz=[(0,0,0),(.05,0,0),(.15,0,0),(0,.02,0),(0,0,.02)][p]; Q=np.arange(33,-32,-8.); o=[]
    S=C.st; A=np.vstack([b[0] for b in S]); FA=np.array([sum(Blazo(A,l) for l in b)*C.h**2 for b in BB]).T; n0=len(S[0][0]); MA=np.zeros((len(A),)*2); MA[:n0,:n0]=C.L(S[0],S[0]); MA[n0:,n0:]=C.L(S[1],S[1]); Z=cruz(S[0][0],S[1][0],C.h); MA[:n0,n0:]=Z; MA[n0:,:n0]=Z.T
    for q in Q:
        c,s=math.cos(math.radians(q)),math.sin(math.radians(q)); P=C.bl; T=np.c_[c*P[:,0]-s*P[:,2]+dx,-(1+dg)+0*P[:,0],s*P[:,0]+c*P[:,2]+dz]; k=(T[:,2]<11)&(T[:,2]>-7)&(T[:,0]<13); T=T[k]; b=(T,C.i[k],C.j[k])
        X=cruz(T,A,C.h); M=np.block([[C.L(b,b),X],[X.T,MA]]); F=np.vstack([np.array([sum(Blazo(T,l) for l in w)*C.h**2 for w in BB]).T,FA]); o.append(np.r_[La,(F*np.linalg.solve(M,F)).sum(0)])
    o=np.array(o); np.savez(f'fin_{p}.npz',Q=Q,L=o[:,:2]-o[:,2:],n=[len(b) for b in BB])
