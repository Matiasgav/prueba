"""LDC1101: inductancia con el balancín centrado y corrido 0,05 mm a cada lado, para el promedio de dos bobinas enfrentadas. uso: dos_lados.py 0|1|2|3"""
import sys; from real import *; from tx import L_aire
FM=[(2.3,6.2,30,143),(2.3,6.2,60,143)]; _=[(2.3,6.2,-3,143),(2.3,6.2,60,143),(2.3,6.2,30,143),(2.3,6.2,-3,60),(2.3,6.2,-3,90),(2.3,6.2,45,120),(3.4,6.2,60,143),(2.3,6.2,90,143)]
def bob(f): r0,r1,a,b=f; return [sector(r0+k*PASO,r1-k*PASO,a+math.degrees(k*PASO/4.2),b-math.degrees(k*PASO/4.2),CAP[c],30) for c in(0,1) for k in range(6)]
C=Caso(.4,1.,2.0,5.6,(2.05,6.6,-5,149)); BB=[bob(f) for f in FM]; La=np.array([L_aire(b) for b in BB])
def ln(q,**k):
    dg=k.get('dg',0);dx=k.get('dx',0);dz=k.get('dz',0); c,s=math.cos(math.radians(q)),math.sin(math.radians(q)); P=C.bl; T=np.c_[c*P[:,0]-s*P[:,2]+dx,-(1+dg)+0*P[:,0],s*P[:,0]+c*P[:,2]+dz]; o=(T[:,2]<11)&(T[:,2]>-7)&(T[:,0]<13); B=[(T[o],C.i[o],C.j[o])]+C.st; n=[len(x[0]) for x in B]; e=np.cumsum([0]+n); M=np.zeros((e[-1],)*2)
    for i in range(3):
        for j in range(i,3): Z=C.L(B[i],B[j]) if i==j else cruz(B[i][0],B[j][0],C.h); M[e[i]:e[i+1],e[j]:e[j+1]]=Z; M[e[j]:e[j+1],e[i]:e[i+1]]=Z.T
    A=np.vstack([b[0] for b in B]); F=np.array([sum(Blazo(A,l) for l in b)*C.h**2 for b in BB]).T; return La-(F*np.linalg.solve(M,F)).sum(0)
cas=[('nom',{}),('g',dict(dg=.05)),('m',dict(dg=-.05)),('x',dict(dx=.02))]; Q=np.arange(33,-32,-8.); p=int(sys.argv[1]); np.savez(f'dos_{p}.npz',Q=Q,L=np.array([ln(q,**cas[p][1]) for q in Q]))
if p==3:      # correr de último: promedio y corrimiento del eje, en grados
    z=[np.load(f'dos_{i}.npz')['L'][:,0] for i in range(4)]; s=np.gradient(z[0],Q); print('una sola',np.round((z[1]-z[0])/s,2)); print('promedio de dos',np.round(((z[1]+z[2])/2-z[0])/s,3)); print('eje 0,02 mm',np.round((z[3]-z[0])/s,2))
