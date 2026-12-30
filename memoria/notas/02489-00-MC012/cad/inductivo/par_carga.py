"""Dos LDC1101 en una placa (bobinas -3..43 y 47..143 grados, 6 capas): resistencia equivalente, Q, acoplamiento y efecto de 20 a 70 °C. uso: carga2.py f1_MHz f2_MHz"""
import sys; from real import *; from tx import L_aire,R_ca; from par import bob
B=[bob(-3,43),bob(47,143)]; La=[L_aire(b) for b in B]; Mu=(L_aire(B[0]+B[1])-sum(La))/2; lon=[sum(np.linalg.norm(l-np.roll(l,-1,0),axis=1).sum() for l in b) for b in B]
C=Caso(.4,1.,2.0,5.6,(2.05,6.6,-5,149)); cc,LQ=[],{}
def Z(q,w):
    rho,mur=2.5e-7,100; f=w/2/math.pi; d=math.sqrt(rho/(math.pi*f*mur*4e-7*math.pi)); ZL=(1-1j)*rho/d/w
    c,s=math.cos(math.radians(q)),math.sin(math.radians(q)); P=C.bl; T=np.c_[c*P[:,0]-s*P[:,2],-1+0*P[:,0],s*P[:,0]+c*P[:,2]]; o=(T[:,2]<11)&(T[:,2]>-7)&(T[:,0]<13); b=(T[o],C.i[o],C.j[o]); S=[b]+C.st; e=np.cumsum([0]+[len(x[0]) for x in S]); M=np.zeros((e[-1],)*2,complex)
    for i in range(3):
        for j in range(i,3): z=C.L(S[i],S[j]) if i==j else cruz(S[i][0],S[j][0],C.h); M[e[i]:e[i+1],e[j]:e[j+1]]=z; M[e[j]:e[j+1],e[i]:e[i+1]]=z.T
    dd=abs(b[1][:,None]-b[1][None])+abs(b[2][:,None]-b[2][None]); M[:e[1],:e[1]]+=ZL*(4*(dd==0)-1*(dd==1)); A=np.vstack([x[0] for x in S]); F=np.array([sum(Blazo(A,l) for l in b_)*C.h**2 for b_ in B]).T; return -F.T@np.linalg.solve(M,F)
fs=[float(x)*1e6 for x in sys.argv[1:3]]
for q in(33,-30):
    for i in(0,1):
        w=2*math.pi*fs[i]; v=Z(q,w); L=La[i]+v[i,i].real; Rc,_=R_ca(6,6,f=fs[i]); r=[]
        for T in(20,70): R=Rc*lon[i]*(1+.0039*(T-20)*.6)-w*v[i,i].imag; r.append((R,(w*L)**2/R,w*L/R))
        k=(Mu+v[0,1].real)/math.sqrt((La[0]+v[0,0].real)*(La[1]+v[1,1].real)); dL=(1/r[1][2]**2-1/r[0][2]**2)*100
        print('q',q,'bobina',i+1,'%.1f MHz L %.2f uH C %.0f pF | Rp 20: %.0f 70: %.0f ohm, Q %.0f | acople %.3f | L aparente cambia %.2f %% de 20 a 70'%(fs[i]/1e6,L*1e6,1e12/(w*w*L),r[0][1],r[1][1],r[1][2],k,dL))
