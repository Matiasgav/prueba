"""Une los componentes de la placa de potencia: igual que rutear.py, con pads en las dos caras y ancho de pista por red. Capa 5 = plano de masa, capa 2 = plano de 28 V. Escribe potencia/rutas_N.json."""
import json,math,os,random,sys,time,numpy as np,shapely
from shapely.geometry import box,Point,LineString; from shapely.ops import unary_union
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra; from potencia_datos import P,RP,AG,ANCHO,FIJA
H=.1; N=115; X0=-5.7; SEP=.1; PL={'GND':5,'VM':2}
gx,gz=np.meshgrid(X0+H*np.arange(N),X0+H*np.arange(N),indexing='ij'); PT=shapely.points(gx,gz); RR=np.hypot(gx,gz); an=lambda r:ANCHO.get(r,.1)/2
cobre=[]; term={}
for n,(*_,pads,l) in P.items():
    for k,x,z,w,h,r in pads: f=box(x-w/2,z-h/2,x+w/2,z+h/2); cobre.append(((l,),r,f.buffer(.03,join_style=2))); term.setdefault(r,[]).append((l,f))
PAD=[(r,f) for _,r,f in cobre]; DPAD=shapely.distance(unary_union([f for _,f in PAD]),PT)
for r,p in AG: cobre.append((range(1,7),r,Point(p).buffer(.225)))
for r,l,t in FIJA: cobre.append(((l,),r,LineString(t).buffer(an(r))))
D0={(l,r):shapely.distance(unary_union([f for c,q,f in cobre if l in c and q==r]),PT) for l in range(1,7) for r in {r for c,r,f in cobre if l in c}}
def suma(d,capas,red,f):
    q=shapely.distance(f,PT)
    for l in capas: k=(l,red); d[k]=np.minimum(d[k],q) if k in d else q
def mapas(red,d,ag):
    L=np.zeros((7,N,N),bool); a=an(red); V=(RR<=RP-.425)&(DPAD>=.25)
    for l in range(1,7):
        o=[v for (c,r),v in d.items() if c==l and r!=red]; m=np.min(o,0) if o else np.full(RR.shape,9.); V&=m>=.225+SEP-1e-6
        if l not in(2,5): L[l]=(RR<=RP-.2-a)&(m>=a+SEP-1e-6)
        elif PL.get(red)==l: L[l]=(RR<=RP-.4)&(m>=.2)
    for r_,v in ag: e=np.hypot(gx-v[0],gz-v[1]); V&=(e>=.56)|(e<1e-6)
    return L,V
idx=np.arange(7*N*N).reshape(7,N,N); E1=[]
for a_,b_,w in((1,0,1.),(0,1,1.),(1,1,1.42),(1,-1,1.42)):
    u=idx[1:,:N-a_,(1 if b_<0 else 0):(N-b_ if b_>0 else N)]; E1.append((u.ravel(),(u+a_*N+b_).ravel(),np.full(u.size,w)))
EU,EV,EW=(np.concatenate(k) for k in zip(*E1)); VU=np.concatenate([idx[m].ravel() for m in range(1,7) for k in range(m+1,7)]); VV=np.concatenate([idx[k].ravel() for m in range(1,7) for k in range(m+1,7)])
def buscar(ori,des,L,V):
    if not ori or not des: return None
    F=L.ravel(); m=F[EU]&F[EV]; n=np.broadcast_to(V,(7,N,N)).ravel()[VU]&F[VU]&F[VV]; G=coo_matrix((np.concatenate([EW[m],np.full(n.sum(),6.)]),(np.concatenate([EU[m],VU[n]]),np.concatenate([EV[m],VV[n]]))),shape=(F.size,)*2).tocsr()
    T=np.array([idx[k] for k in des]); D,R,_=dijkstra(G,directed=False,indices=np.array([idx[k] for k in ori]),min_only=True,return_predecessors=True); t=T[np.argmin(D[T])]
    if not np.isfinite(D[t]): return None
    p=[t]
    while R[p[-1]]>=0: p.append(R[p[-1]])
    return [tuple(int(k) for k in np.unravel_index(q,(7,N,N))) for q in p[::-1]]
cel=lambda f,l,L:[(l,int(x),int(z)) for x,z in np.argwhere(shapely.contains(f.buffer(.02),PT)&L[l])]
def correr(orden):
    d=dict(D0); pistas=list(FIJA); ag=list(AG); mal=[]
    for red in orden:
        T=sorted(term[red],key=lambda t:-t[1].area); L,V=mapas(red,d,ag)
        for l,f in T: L[l]|=shapely.contains(f.buffer(.02),PT)
        for q_,l_,t_ in FIJA:
            if q_==red: T=[t for t in T if not t[1].contains(Point(t_[0]))]+[(m,Point(t_[-1]).buffer(.06)) for m in(3,)]
        for l,f in T: L[l]|=shapely.contains(f.buffer(.02),PT)
        pl=PL.get(red); pend=T if pl else T[1:]; arb=[] if pl else cel(T[0][1],T[0][0],L)
        if pl: pend=[(l,f) for l,f in pend if not any(r==red and f.contains(Point(p)) for r,p in AG)]; plano=[(pl,int(x),int(z)) for x,z in np.argwhere(L[pl])]
        while pend:
            if not pl: pend.sort(key=lambda t:min(math.dist((X0+H*a[1],X0+H*a[2]),t[1].centroid.coords[0]) for a in arb) if arb else 0)
            l,f=pend.pop(0); p=buscar(cel(f,l,L),plano,L,V) if pl else buscar(arb,cel(f,l,L),L,V)
            if p is None: mal.append((red,tuple(float(round(k,2)) for k in f.centroid.coords[0]),l)); continue
            if not pl: arb+=p+cel(f,l,L)
            q=[(a,X0+H*b,X0+H*c) for a,b,c in p]; tr=[q[0]]; nv=[]
            for u,v in zip(q[:-1],q[1:]):
                if u[0]!=v[0]:
                    if len(tr)>1: nv.append((red,tr[0][0],[t[1:] for t in tr]))
                    ag.append((red,u[1:])); e=np.hypot(gx-u[1],gz-u[2]); V&=(e>=.56)|(e<1e-6); suma(d,range(1,7),red,Point(u[1:]).buffer(.225)); tr=[v]
                else: tr.append(v)
            if len(tr)>1: nv.append((red,tr[0][0],[t[1:] for t in tr]))
            for r,l_,t in nv: suma(d,(l_,),red,LineString(t).buffer(an(red)))
            pistas+=nv
    return mal,pistas,ag
if __name__=='__main__':
    s=int(sys.argv[1]); R=random.Random(s); best=None; t0=time.time(); k=0; orden=['IN1','OUT1','OUT2','SW','BOOT','FB','CPH','CPL','VCP','VCC','VM','GND','TM','EN','IS','IREF','CANH','CANL','CTX','CRX','VDD']
    if s: x=orden[5:]; R.shuffle(x); orden=orden[:5]+x
    while time.time()-t0<float(sys.argv[2]):
        r=correr(orden); k+=1
        if best is None or (len(r[0]),len(r[2]))<(len(best[0]),len(best[2])): best=r; print(s,k,round(time.time()-t0),'sin unir',r[0],'agujeros',len(r[2]),flush=True)
        if not r[0]: break
        for n in {m[0] for m in r[0]}: i=orden.index(n); orden.pop(i); orden.insert(max(1,i-R.randint(2,8)),n)
    json.dump(dict(mal=len(best[0]),pistas=best[1],agujeros=best[2]),open(os.path.dirname(os.path.abspath(__file__))+f'/potencia/rutas_{s}.json','w'))
