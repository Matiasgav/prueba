"""Pistas reales de las dos bobinas del sensor con LDC1101: 6 capas, 6 vueltas por capa, pista de 0,1 y paso 0,2 mm. Coordenadas x, z del conjunto; capa 1 = la que mira al balancín.
Cada capa par es el espejo de la impar, para que la corriente gire siempre igual. Control de separaciones y de continuidad."""
import math,numpy as np,itertools
from shapely.geometry import LineString,Point
W=.1; P=.2; NV=6; DR,CO=.15,.3; D=math.degrees
pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
def arco(r,a,b): n=max(1,int(abs(b-a)/2.5)); return [pol(r,t) for t in np.linspace(a,b,n+1)]
def ang(p): return math.degrees(math.atan2(p[1],p[0]))
def espiral(a,b,c,j):          # de afuera hacia adentro; c: ángulo del cambio de vuelta, j: medio ancho
    p=[]
    for k in range(NV):
        r1,r0=6.2-k*P,2.4+k*P; i=lambda r:D(k*P/r)
        p+=arco(r1,c+j,b-i(r1))+arco(r0,b-i(r0),a+i(r0))+arco(r1,a+i(r1),c-j)
    return p
def bobina(a,b,j,sal):         # sal: ángulo por donde salen los dos extremos hacia los chips, sobre r=6,55
    c=(a+b)/2; esp=lambda l:[pol(math.hypot(*q),2*c-ang(q)) for q in l]; S=espiral(a,b,c,j); T=esp(S)
    adentro=[pol(4.55,c+D(x/4.55)) for x in(-.42,0,.42)]; afuera=[pol(6.55,c+j+D(x/6.55)) for x in(.35,.77)]; R=6.55
    A=[ang(v) for v in afuera]; I=[ang(v) for v in adentro]; ri=4.92; RB=6.85
    def fin(k,s):          # tramo del último anillo al agujero de adentro k, por arriba de los otros agujeros; s: lado donde termina el anillo
        return arco(ri,c+s*(j-1),I[k])+[adentro[k]]
    n0=lambda x:next(i for i,q in enumerate(S) if ang(q)>x+.5); corta=lambda x:[pol(6.2,x)]+S[n0(x):]        # el anillo arranca justo debajo de su agujero
    pis={1:[pol(R,sal)]+arco(R,sal,c+j-D(.35/6.2))+S+fin(0,-1)}
    pis[2]=fin(0,1)[::-1]+T[::-1]+arco(R,c-j+D(.35/6.2),A[0])
    pis[3]=[afuera[0]]+corta(A[0])+fin(1,-1)
    pis[4]=fin(1,1)[::-1]+T[::-1]+arco(RB,c-j+D(.65/6.2),A[1])+[afuera[1]]
    pis[5]=[afuera[1]]+corta(A[1])+fin(2,-1)
    pis[6]=fin(2,1)[::-1]+T[::-1]+arco(R,c-j-D(.35/6.2),sal)
    return pis,adentro+afuera
B={1:bobina(-3,42,5.5,8.),2:bobina(47,143,5.,44.)}
def control():
    ok=True
    for c in range(1,7):
        L=[B[i][0][c] for i in B]; V=[v for i in B for v in B[i][1]]; d=9; dv=9
        d=min(d,LineString(L[0]).distance(LineString(L[1]))-W)
        for l in L:
            s=LineString(l); 
            if not s.is_simple: print('capa',c,'se cruza'); ok=False
            u=np.arange(0,s.length,.04); q=np.array([s.interpolate(x).coords[0] for x in u]); dd=np.hypot(*(q[:,None]-q[None]).transpose(2,0,1)); far=abs(u[:,None]-u[None])>.5; d=min(d,dd[far].min()-W)
            for v in V:
                e=[x for x,p in((0,l[0]),(s.length,l[-1])) if math.dist(v,p)<1e-6]; qq=q[abs(u-e[0])>.35] if e else q; dv=min(dv,np.hypot(*(qq-v).T).min()-CO/2-W/2)
        print('capa',c,'pista-pista %.3f  corona-pista %.3f'%(d,dv)); ok&=d>.088 and dv>.088
    V=[v for i in B for v in B[i][1]]; g=min(math.dist(a,b) for a,b in itertools.combinations(V,2))-CO; print('corona-corona %.3f'%g)
    for i in B:                    # continuidad y vueltas alrededor de un punto de adentro
        p=[]; P0=B[i][0]
        for c in range(1,7): assert not p or math.dist(p[-1],P0[c][0])<1e-9,('abierta',i,c); p+=P0[c]
        o=np.array(pol(4.0,(20,95)[i-1])); q=np.array(p+[p[0]])-o; t=np.unwrap(np.arctan2(q[:,1],q[:,0])); print('bobina',i,'vueltas %.1f'%((t[-1]-t[0])/2/math.pi),'largo %.0f mm'%LineString(p).length)
    return ok and g>.09
if __name__=='__main__': print('cumple' if control() else 'NO CUMPLE')
