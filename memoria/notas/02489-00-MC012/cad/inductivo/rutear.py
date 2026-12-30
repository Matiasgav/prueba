"""Une los componentes entre sí y con las bobinas: búsqueda en grilla de 0,1 mm y 6 capas; pista 0,1, separación 0,09, agujero 0,15 con corona 0,3. Capa 5 = plano de masa en la zona de componentes. Escribe rutas.json."""
import os,heapq,json,math,numpy as np,itertools,sys
from dos_bobinas import B,pol,LineString; from placa_datos import P
from shapely.geometry import box,Point,Polygon; from shapely.ops import unary_union; import shapely
H=.1; X0,Z0=4.,-1.; NX,NZ=128,109; SEP=.092; ZC=box(7.0,1.5,16.4,9.5)
gx,gz=np.meshgrid(X0+H*np.arange(NX),Z0+H*np.arange(NZ),indexing='ij'); PT=shapely.points(gx,gz)
fan=Polygon([pol(7.1,x) for x in range(-10,151,2)]+[pol(2.15,x) for x in range(150,-11,-2)]).buffer(0).intersection(box(-9,-.6,9,9)); BORDE=fan.union(box(5,1.3,16.6,9.7))
cobre=[]              # (capas, red, forma)
for i in B:
    pis,vs=B[i]
    for l,p in pis.items(): cobre.append(((l,),f'A{i}',LineString(p).buffer(.05)))
    for v in vs: cobre.append((range(1,7),f'A{i}',Point(v).buffer(.15)))
fin={}
for i,s in((1,8.),(2,44.)):
    e=pol(6.55,s); t=(math.sin(math.radians(s)),-math.cos(math.radians(s))); q=lambda k:(e[0]+k*t[0],e[1]+k*t[1]); d=q(.33); fin[i]=(e,d,s,q(.30)); cobre.append(((6,),f'B{i}',LineString([q(.2),q(.4)]).buffer(.05)))      # la punta de la capa 6 es la otra pata: unión de redes
term={}
for n,(v,x,z,a,b,h,pads) in P.items():
    for k,px,pz,w,hh,r in pads: f=box(px-w/2,pz-hh/2,px+w/2,pz+hh/2); cobre.append(((6,),r,f)); term.setdefault(r,[]).append((6,f))
for i in(1,2): term[f'A{i}'].insert(0,(1,Point(fin[i][0]).buffer(.05))); term[f'B{i}'].insert(0,(6,Point(fin[i][1]).buffer(.06)))
dentro=shapely.contains(BORDE.buffer(-.25),PT); lejos=~shapely.contains(Point(0,0).buffer(6.42),PT)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
def dist0():           # distancia de cada punto al cobre de cada red, por capa
    d={}
    for l in range(1,7):
        for r in {r for c,r,f in cobre if l in c}: d[l,r]=shapely.distance(unary_union([f for c,q,f in cobre if l in c and q==r]),PT)
    return d
FIJOS=[(0,v) for i in B for v in B[i][1]]; ACT=[]
D0=dist0(); PAD=unary_union([f for c,r,f in cobre if len(c)==1 and c[0]==6 and .05<f.area<3 and r not in()]); DPAD=shapely.distance(PAD,PT)
zc5=shapely.contains(ZC.buffer(.15),PT); BASE=dentro&lejos
def suma(d,capas,red,f):
    x0,z0,x1,z1=f.bounds; m=1.2; i0,i1=max(0,int((x0-m-X0)/H)),int((x1+m-X0)/H)+2; j0,j1=max(0,int((z0-m-Z0)/H)),int((z1+m-Z0)/H)+2; q=shapely.distance(f,PT[i0:i1,j0:j1])
    for l in capas:
        k=(l,red); e=d.get(k); e=np.full(PT.shape,9.) if e is None else e.copy(); e[i0:i1,j0:j1]=np.minimum(e[i0:i1,j0:j1],q); d[k]=e
AG=[]
def mapas(red,d):
    AG=[*FIJOS,*ACT]
    L=np.zeros((7,NX,NZ),bool); V=BASE&(DPAD>=.1)
    for l in range(1,7):
        o=[v for (c,r),v in d.items() if c==l and r!=red]; m=np.min(o,0) if o else np.full(PT.shape,9.); L[l]=BASE&(m>=.05+SEP-1e-6); V&=m>=.15+SEP-1e-6
        if l==5 and red!='GND': L[l]&=~zc5
    for r_,v in AG: e=np.hypot(gx-v[0],gz-v[1]); V&=(e>=.36)|(e<1e-6)
    return L,V
idx=np.arange(7*NX*NZ).reshape(7,NX,NZ); E1=[]
for a_,b_,w in((1,0,1.),(0,1,1.),(1,1,1.42),(1,-1,1.42)):
    u=idx[1:,:NX-a_,(1 if b_<0 else 0):(NZ-b_ if b_>0 else NZ)]; v=u+a_*NZ+b_; E1.append((u.ravel(),v.ravel(),np.full(u.size,w)))
EU,EV,EW=(np.concatenate(k) for k in zip(*E1)); VU=np.concatenate([idx[m].ravel() for m in range(1,7) for k in range(m+1,7)]); VV=np.concatenate([idx[k].ravel() for m in range(1,7) for k in range(m+1,7)])
def buscar(red,ori,des,L,V):
    if not ori or not des: return None,None
    F=L.ravel(); m=F[EU]&F[EV]; vv=np.broadcast_to(V,(7,NX,NZ)).ravel(); n=vv[VU]&F[VU]&F[VV]; N=F.size
    r=np.concatenate([EU[m],VU[n]]); c=np.concatenate([EV[m],VV[n]]); w=np.concatenate([EW[m],np.full(n.sum(),6.)]); G=coo_matrix((w,(r,c)),shape=(N,N)).tocsr()
    O=np.array([idx[k] for k in ori]); T=np.array([idx[k] for k in des]); D,P_,_=dijkstra(G,directed=False,indices=O,min_only=True,return_predecessors=True)
    t=T[np.argmin(D[T])]
    if not np.isfinite(D[t]): return None,None
    p=[t]
    while P_[p[-1]]>=0: p.append(P_[p[-1]])
    return [tuple(int(k) for k in np.unravel_index(q,(7,NX,NZ))) for q in p[::-1]],D[t]
cel=lambda f,l,L:[(m,int(x),int(z)) for m in(range(1,7) if l==0 else(l,)) for x,z in np.argwhere(shapely.contains(f.buffer(.02),PT)&L[m])]
def correr(orden):
    d=dict(D0); pistas=[]; ag=[]; mal=[]; ACT[:]=[]; TT={r:list(t) for r,t in term.items()}
    for u in('U1','U2'):       # salida de las patas digitales: pista corta y agujero, escalonados
        for i,(k,px,pz,_,_,r) in enumerate(P[u][6][:5]):
            v=((12.9,13.4)[i%2],pz); f=Point(v).buffer(.15); pistas.append((r,6,[(px,pz),v])); ag.append((r,v)); ACT.append((r,v)); suma(d,range(1,7),r,f); suma(d,(6,),r,LineString([(px,pz),v]).buffer(.05)); q=next(t for t in TT[r] if t[1].contains(Point(px,pz))); TT[r][TT[r].index(q)]=(0,Point(v).buffer(.06))
    for red in orden:
        T=list(TT[red]); L,V=mapas(red,d)
        for l,f in T: L[l if l else slice(1,7)]|=shapely.contains(f.buffer(.02),PT)
        if red=='GND': grupos=[(t,'plano') for t in T]
        else: grupos=[(t,'arbol') for t in T[1:]]; arb=cel(*T[0][::-1],L); vis=[T[0]]
        pend=[g[0] for g in grupos]
        while pend:
            if red=='GND':
                l,f=pend.pop(0); plano=[(5,int(x),int(z)) for x,z in np.argwhere(L[5]&shapely.contains(ZC.buffer(-.1),PT))]; p,g=buscar(red,cel(f,l,L),plano,L,V)
            else:
                pend.sort(key=lambda t:min(math.dist((X0+H*a[1],Z0+H*a[2]),t[1].centroid.coords[0]) for a in arb)); l,f=pend.pop(0); p,g=buscar(red,arb,cel(f,l,L),L,V)
            if p is None: mal.append((red,tuple(np.round(f.centroid.coords[0],2)))); continue
            if red!='GND': arb+=p+cel(f,l,L)
            q=[(a,X0+H*b,Z0+H*c) for a,b,c in p]; tr=[q[0]]
            for u,v in zip(q[:-1],q[1:]):
                if u[0]!=v[0]:
                    if len(tr)>1: pistas.append((red,tr[0][0],[t[1:] for t in tr]))
                    ag.append((red,u[1:])); ACT.append((red,u[1:])); e=np.hypot(gx-u[1],gz-u[2]); V&=(e>=.36)|(e<1e-6); suma(d,range(1,7),red,Point(u[1:]).buffer(.15)); tr=[v]
                else: tr.append(v)
            if len(tr)>1: pistas.append((red,tr[0][0],[t[1:] for t in tr]))
            for r,l_,t in pistas[-6:]:
                if r==red: suma(d,(l_,),red,LineString(t).buffer(.05))
    return mal,pistas,ag
if __name__=='__main__':
    import random; semilla=int(sys.argv[1]) if len(sys.argv)>1 else 0; R=random.Random(semilla); best=None
    import time; t0=time.time(); orden=['B1','A1','B2','A2','LDO1','LDO2','CLK','CKO','SCLK','SDI','SDO','CS1','CS2','VDD','GND']; k=0
    if semilla: x=orden[6:]; R.shuffle(x); orden=orden[:6]+x
    while time.time()-t0<float(sys.argv[2] if len(sys.argv)>2 else 80):
        r=correr(orden); k+=1
        if best is None or (len(r[0]),len(r[2]))<(len(best[0]),len(best[2])): best=r; print(semilla,k,round(time.time()-t0),'sin unir',[(n,float(a),float(b)) for n,(a,b) in r[0]],'agujeros',len(r[2]),flush=True)
        if not r[0]: break
        for n in {m[0] for m in r[0]}:      # la red que falló pasa adelante
            i=orden.index(n); orden.pop(i); orden.insert(max(0,i-R.randint(2,8)),n)
    json.dump(dict(mal=len(best[0]),pistas=best[1],agujeros=best[2],fin={k:v for k,v in fin.items()}),open(os.path.dirname(os.path.abspath(__file__))+f'/placa/rutas_{semilla}.json','w'))
