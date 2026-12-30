"""Pistas reales de las dos bobinas del sensor con LDC1101: 6 capas, 5 vueltas por capa la 1 y 6 la 2, pista de 0,1 y paso 0,2 mm. Coordenadas x, z del conjunto; capa 1 = la que mira al balancín.
Solo arcos concéntricos con el eje y rectas paralelas a la radial que limita cada bobina, sin escalones. Control de separaciones y de continuidad."""
import math,numpy as np,itertools
from shapely.geometry import LineString,Point
W=.1; P=.2; DR,CO=.2,.45; D=math.degrees
pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
R1,R0,RL,RV=6.25,2.35,6.45,6.83          # arco de afuera, arco de adentro, arco de las salidas, agujeros de afuera
RA=(4.86,4.3,3.74); UV=(.25,.82)      # radio de los agujeros de adentro y corrimiento de los de afuera desde el lado
def bobina(a,b,sal,NV,DA):
    """a: radial del lado por donde entra y sale; b: radial del otro lado; sal: ángulo de las dos salidas a los chips; NV: vueltas por capa; DA: ángulo de cada agujero de adentro respecto de la bisectriz. Solo arcos concéntricos con el eje y rectas paralelas a la radial de cada lado."""
    c=[(a+b)/2+x for x in DA]; la=lambda r,d:a+D(math.asin(d/r)); lb=lambda r,d:b-D(math.asin(d/r))          # punto a distancia d del lado, sobre el radio r
    def arco(r,t,u): n=max(1,math.ceil(abs(u-t)/1.)); return [pol(r,x) for x in np.linspace(t,u,n+1)]
    def impar(ini,v):      # de afuera hacia adentro, primero el arco grande
        p=list(ini)
        for k in range(NV):
            o=k*P; p+=arco(R1-o,la(R1-o,max(0,o-P)) if k else UV0,lb(R1-o,o))+arco(R0+o,lb(R0+o,o),la(R0+o,o)); 
            if k<NV-1: p.append(pol(R1-o-P,la(R1-o-P,o)))
        return p+arco(RA[v],la(RA[v],o),c[v])
    def par(fin,v):        # la otra capa: primero el lado; se recorre de adentro hacia afuera
        p=list(fin)
        for k in range(NV):
            o=k*P; p+=arco(R0+o,la(R0+o,o),lb(R0+o,o))+arco(R1-o,lb(R1-o,o),la(R1-o,o+P))
        return (p+arco(RA[v],la(RA[v],o+P),c[v]))[::-1]
    lim=lambda p:[q for k,q in enumerate(p) if not k or math.dist(q,p[k-1])>1e-9]; pis={}
    UV0=la(R1,0); s=arco(RL,sal,la(RL,0)); pis[1]=lim(impar([pol(RV,sal)]+s,0)); pis[6]=lim(par([pol(RV,sal)]+s,2))
    for l,u,v in((2,0,0),(4,1,1)): pis[l]=lim(par([pol(RV,la(RV,UV[u]))]+arco(RL,la(RL,UV[u]),la(RL,0)),v))
    for l,u,v in((3,0,1),(5,1,2)): UV0=la(R1,UV[u]); pis[l]=lim(impar([pol(RV,la(RV,UV[u]))],v))
    return pis,[pol(r,x) for r,x in zip(RA,c)]+[pol(RV,la(RV,u)) for u in UV]
SAL={1:15.,2:45.2}
B={1:bobina(0,43,SAL[1],5,(1,1,1)),2:bobina(48,143,SAL[2],6,(-3,0,3))}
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
                e=[x for x,p in((0,l[0]),(s.length,l[-1])) if math.dist(v,p)<1e-6]; qq=q[abs(u-e[0])>.5] if e else q; dv=min(dv,np.hypot(*(qq-v).T).min()-CO/2-W/2)
        print('capa',c,'pista-pista %.3f  corona-pista %.3f'%(d,dv)); ok&=d>.0995 and dv>.0995
    V=[v for i in B for v in B[i][1]]; g=min(math.dist(a,b) for a,b in itertools.combinations(V,2))-CO; print('corona-corona %.3f'%g)
    for i in B:                    # continuidad y vueltas alrededor de un punto de adentro
        p=[]; P0=B[i][0]
        for c in range(1,7): assert not p or math.dist(p[-1],P0[c][0])<1e-9,('abierta',i,c); p+=P0[c]
        o=np.array(pol(4.1,(21.5,95)[i-1])); q=np.array(p+[p[0]])-o; t=np.unwrap(np.arctan2(q[:,1],q[:,0])); print('bobina',i,'vueltas %.1f'%((t[-1]-t[0])/2/math.pi),'largo %.0f mm'%LineString(p).length)
    return ok and g>.0995
if __name__=='__main__': print('cumple' if control() else 'NO CUMPLE')
