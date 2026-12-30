"""LDC1101: resistencia equivalente de la bobina a 70 °C con 2 o 4 capas (12 o 24 vueltas), a 4 y 8 MHz. La hoja pide 1,25 a 90 kohm. uso: ldc1101_carga.py 2|4"""
import sys; from real import *; from tx import L_aire,R_ca
C=Caso(.4,1.,2.0,5.6,(2.05,6.6,-5,149)); nv=6
def bob(nc): return [sector(2.3+k*PASO,6.2-k*PASO,30+math.degrees(k*PASO/4.2),143-math.degrees(k*PASO/4.2),CAP[c],30) for c in range(nc) for k in range(nv)]
def Zm(q,B4,f):
    w=2*math.pi*f; rho,mur=2.5e-7,100; d=math.sqrt(rho/(math.pi*f*mur*4e-7*math.pi)); ZL=(1-1j)*rho/d/w
    c,s=math.cos(math.radians(q)),math.sin(math.radians(q)); P=C.bl; T=np.c_[c*P[:,0]-s*P[:,2],-1+0*P[:,0],s*P[:,0]+c*P[:,2]]; o=(T[:,2]<11)&(T[:,2]>-7)&(T[:,0]<13); b=(T[o],C.i[o],C.j[o]); B=[b]+C.st; e=np.cumsum([0]+[len(x[0]) for x in B]); M=np.zeros((e[-1],)*2,complex)
    for i in range(3):
        for j in range(i,3): Z=C.L(B[i],B[j]) if i==j else cruz(B[i][0],B[j][0],C.h); M[e[i]:e[i+1],e[j]:e[j+1]]=Z; M[e[j]:e[j+1],e[i]:e[i+1]]=Z.T
    dd=abs(b[1][:,None]-b[1][None])+abs(b[2][:,None]-b[2][None]); M[:e[1],:e[1]]+=ZL*(4*(dd==0)-1*(dd==1)); F=sum(Blazo(np.vstack([x[0] for x in B]),l) for l in B4)*C.h**2; return -F@np.linalg.solve(M,F)
nc=int(sys.argv[1]); B=bob(nc); La=L_aire(B); lon=sum(np.linalg.norm(l-np.roll(l,-1,0),axis=1).sum() for l in B)
for f in(4e6,8e6):
    r,_=R_ca(nv,nc,f=f); w=2*math.pi*f; o=[]
    for q in(33,-30): v=Zm(q,B,f); L=La+v.real; R=r*lon*1.195-w*v.imag; o.append((round(L*1e6,2),round(R,1),round((w*L)**2/R)))
    print(nc,'capas',nc*nv,'vueltas',f/1e6,'MHz: (L uH, R ohm, Rp ohm a 70C) reposo y golpe',o)
