"""Une los componentes entre sí y con las bobinas: búsqueda en grilla de 0,1 mm y 6 capas; reglas IPC-2221: pista 0,1, separación 0,1 (0,13 a los pads), agujero 0,2 con corona 0,45, 0,2 al borde. Pads en las dos caras y ancho de pista por red. Capa 5 = plano de masa; capa 2 = 28 V en la franja de arriba y en la zona de potencia. Escribe placa/rutas_N.json."""
import os,heapq,json,math,numpy as np,itertools,sys
from dos_bobinas import B,pol,LineString,SAL,RV,RL; from placa_datos import P,ANCHO
from shapely.geometry import box,Point,Polygon; from shapely.ops import unary_union; import shapely
H=.1; X0,Z0=-5.2,-.2; NX,NZ=328,117; SEP=.1; an=lambda q:ANCHO.get(q,.1)/2
gx,gz=np.meshgrid(X0+H*np.arange(NX),Z0+H*np.arange(NZ),indexing='ij'); PT=shapely.points(gx,gz)
def tramo(t,a,m,b,n=24):       # recta, o arco por tres puntos
    if t=='LINE': return [a,b]
    (x1,y1),(x2,y2),(x3,y3)=a,m,b; g=2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2)); s1,s2,s3=x1*x1+y1*y1,x2*x2+y2*y2,x3*x3+y3*y3; cx=(s1*(y2-y3)+s2*(y3-y1)+s3*(y1-y2))/g; cy=(s1*(x3-x2)+s2*(x1-x3)+s3*(x2-x1))/g; r=math.hypot(x1-cx,y1-cy)
    A=[math.atan2(y-cy,x-cx) for x,y in(a,m,b)]; u=np.unwrap(A); return [(cx+r*math.cos(k),cy+r*math.sin(k)) for k in np.linspace(u[0],u[2],n)]
J=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/placa/borde.json')); BORDE=Polygon([p for e in J['borde'] for p in tramo(*e)[:-1]]).buffer(0)
TORN=unary_union([Point(p).buffer(.65) for p in J['tornillos']]); BORDE=BORDE.difference(TORN); ZC=unary_union([box(7.0,-.1,27.6,11.4),box(-4.4,7.5,8,11.4)]).intersection(BORDE.buffer(-.3)); ZV=unary_union([box(-1.1,9.4,21,11.4),box(-1.1,7.8,.2,10),box(19.4,2.4,27.6,11.4)]).intersection(BORDE.buffer(-.3)); PL={'GND':(5,ZC),'VM':(2,ZV)}      # zona del plano de masa
cobre=[]              # (capas, red, forma)
for i in B:
    pis,vs=B[i]
    for l,p in pis.items(): cobre.append(((l,),f'A{i}',LineString(p).buffer(.05)))
    for v in vs: cobre.append((range(1,7),f'A{i}',Point(v).buffer(.225)))
fin={}
for i,s in SAL.items():
    e=pol(RV,s); q=lambda k:pol(RV+k,s); d=q(.33); fin[i]=(e,d,s,q(.30)); cobre.append(((6,),f'B{i}',LineString([q(.2),q(.4)]).buffer(.05)))      # la punta de la capa 6 es la otra pata: unión de redes
term={}; PADS=[]
for n,(v,x,z,a,b,h,pads,ca) in P.items():
    for k,px,pz,w,hh,r in pads: f=box(px-w/2,pz-hh/2,px+w/2,pz+hh/2); cobre.append(((ca,),r,f.buffer(.03,join_style=2))); term.setdefault(r,[]).append((ca,f)); PADS.append((r,f))
for i in(1,2): term[f'A{i}'].insert(0,(1,Point(fin[i][0]).buffer(.05))); term[f'B{i}'].insert(0,(6,Point(fin[i][1]).buffer(.06)))
dentro=shapely.contains(BORDE.buffer(-.25),PT); dvia=shapely.contains(BORDE.buffer(-.425),PT); lejos=~shapely.contains(Point(0,0).buffer(RL+.2),PT)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
def dist0():           # distancia de cada punto al cobre de cada red, por capa
    d={}
    for l in range(1,7):
        for r in {r for c,r,f in cobre if l in c}: d[l,r]=shapely.distance(unary_union([f for c,q,f in cobre if l in c and q==r]),PT)
    return d
# puesto a mano: los dos cables del solenoide van uno arriba del otro (capas 3 y 4), entre los planos, para que su campo se cancele; agujeros bajo los pads grandes
_u=P['U3']; _o=[q for q in _u[6] if q[5] in('OUT1','OUT2')]; _m=(sum(q[1] for q in _o)/2,sum(q[2] for q in _o)/2); _d=math.dist(_m,_u[1:3]); _f=tuple(round(_m[k]+.95*(_m[k]-_u[1+k])/_d,1) for k in(0,1))      # terminan justo afuera de las patas OUT del U3
FIJA=[(q,l,.8,[(a,8.35),(a,b),(c,10.5)]+([(round(_f[0]-.8,1),10.5),(_f[0],9.7),_f] if _f[1]<9.4 else [_f])) for q,l,a,b,c in(('OUT1',3,-3.3,9.6,-2.4),('OUT2',4,-1.85,9.9,-1.25))]
AGF=[(q,(x+d,8.35)) for q,x in(('OUT1',-3.3),('OUT2',-1.85)) for d in(-.3,.3)]+[(q,(x,8.35+d)) for q,x in(('VM',-.55),('GND',.65)) for d in(-.25,.25)]
_u=P['U3'];                  # calor del DRV8876: hasta 5 agujeros bajo su pad central, donde no molestan a la otra cara
for a,b in itertools.product((-.6,0,.6,-.3,.3),repeat=2):
    p=(round(_u[1]+a,1),round(_u[2]+b,1))
    if sum(q=='GND' and math.dist(p,v)<1.2 for q,v in AGF)<5 and all(math.dist(p,v)>=.57 for q,v in AGF) and all(q=='GND' or f.distance(Point(p))>=.33 for q,f in PADS) and all(LineString(t).distance(Point(p))>=.8/2+.225+.1 for _,_,_,t in FIJA): AGF.append(('GND',p))
_q=[p for p in P['U5'][6] if p[0]=='9'][0]      # y hasta 2 bajo el pad de masa del LMR36503
for e in(-.3,.3,0):
    p=(round(_q[1]+(e if _q[3]>_q[4] else 0),1),round(_q[2]+(e if _q[4]>_q[3] else 0),1))
    if all(math.dist(p,v)>=.57 for q,v in AGF) and all(q=='GND' or f.distance(Point(p))>=.33 for q,f in PADS) and all(LineString(t).distance(Point(p))>=.8/2+.225+.1 for _,_,_,t in FIJA): AGF.append(('GND',p))
for q,l,w,t in FIJA: cobre.append(((l,),q,LineString(t).buffer(w/2))); term[q].append((l,Point(t[-1]).buffer(.35)))
for q,p in AGF: cobre.append((range(1,7),q,Point(p).buffer(.225)))
for q,p in AGF: assert all(q==r or f.distance(Point(p))>=.225+.1 for r,f in PADS),(q,p)
FIJOS=[(0,v) for i in B for v in B[i][1]]+AGF; ACT=[]
D0=dist0(); PAD=unary_union([f for r,f in PADS]); DPAD=shapely.distance(PAD,PT)
zc={5:shapely.contains(ZC.buffer(.15),PT),2:shapely.contains(ZV.buffer(.15),PT)}; dan={w:shapely.contains(BORDE.buffer(-.2-w),PT) for w in {an(q) for q in term}|{.05}}; BASE=dentro&lejos; CAB=shapely.distance(TORN,PT)>=.65      # la cabeza del tornillo no pisa pistas
CW=sorted({an(q) for q in term}|{.05}); RVIA=.225          # clases de ancho; para cada una se cuenta cuántas redes ajenas pasan demasiado cerca de cada punto
def duro(red):                 # lo que no se mueve: pads, bobinas, planos, borde y lo puesto a mano
    L=np.zeros((7,NX,NZ),bool); w=an(red); V=BASE&dvia&(DPAD>=.25)
    for l in range(1,7):
        o=[v for (c,r),v in D0.items() if c==l and r!=red]; m=np.min(o,0) if o else np.full(PT.shape,9.); L[l]=dan[w]&lejos&(m>=w+SEP-1e-6)&(CAB if l==6 else True); V&=m>=RVIA+SEP-1e-6
        if l in zc and PL.get(red,(0,))[0]!=l: L[l]&=~zc[l]
    for r_,v in FIJOS: e=np.hypot(gx-v[0],gz-v[1]); V&=(e>=.56)|((e<1e-6)&(r_==red))
    for l,f in term[red]: L[l]|=shapely.contains(f.buffer(.02),PT)
    return L,V
GR={}
def grafo(nx,nz):
    if (nx,nz) not in GR:
        idx=np.arange(7*nx*nz).reshape(7,nx,nz); E=[]
        for a_,b_,w in((1,0,1.),(0,1,1.),(1,1,1.42),(1,-1,1.42)): u=idx[1:,:nx-a_,(1 if b_<0 else 0):(nz-b_ if b_>0 else nz)]; E.append((u.ravel(),(u+a_*nz+b_).ravel(),np.full(u.size,w)))
        k=[(m,q) for m in range(1,7) for q in range(m+1,7)]
        if len(GR)>24: GR.pop(next(iter(GR)))
        GR[nx,nz]=(idx,*(np.concatenate(t) for t in zip(*E)),np.concatenate([idx[m].ravel() for m,q in k]),np.concatenate([idx[q].ravel() for m,q in k]))
    return GR[nx,nz]
def buscar(ori,des,L,V,CP,CV):          # camino más barato; CP: costo de cada punto por pista; CV: por agujero
    if not ori or not des: return None
    A,Z=np.array(ori),np.array(des)
    if len(Z)>3000: c=A.mean(0); Z=Z[np.argsort(np.hypot(Z[:,1]-c[1],Z[:,2]-c[2]))[:1500]]
    d=np.hypot(A[:,1]-np.median(Z[:,1]),A[:,2]-np.median(Z[:,2])); z=Z[np.argmin(np.hypot(Z[:,1]-A[np.argmin(d),1],Z[:,2]-A[np.argmin(d),2]))]; Q=np.vstack([A[np.argmin(d)],z])
    for m in(25,400):
        x0,x1=max(0,(Q[:,1].min()-m)//20*20),min(NX,(Q[:,1].max()+m)//20*20+20); z0,z1=(max(0,(Q[:,2].min()-m)//20*20),min(NZ,(Q[:,2].max()+m)//20*20+20)); g=lambda W:[(a,b-x0,c-z0) for a,b,c in map(tuple,W) if x0<=b<x1 and z0<=c<z1]; r=buscar1(g(A),g(Z),L[:,x0:x1,z0:z1],V[x0:x1,z0:z1],CP[:,x0:x1,z0:z1],CV[x0:x1,z0:z1])
        if r: return [(a,int(b+x0),int(c+z0)) for a,b,c in r]
def buscar1(ori,des,L,V,CP,CV):
    if not ori or not des: return None
    n_=L.shape; idx,EU,EV,EW,VU,VV=grafo(*n_[1:]); F=L.ravel(); C=CP.ravel(); m=F[EU]&F[EV]; n=np.broadcast_to(V,n_).ravel()[VU]&F[VU]&F[VV]; cv=np.broadcast_to(CV,n_).ravel(); N=F.size
    EU,EV,VU,VV=EU[m],EV[m],VU[n],VV[n]; G=coo_matrix((np.concatenate([EW[m]*(1+(C[EU]+C[EV])/2),6.+cv[VU]]),(np.concatenate([EU,VU]),np.concatenate([EV,VV]))),shape=(N,N)).tocsr()
    O=np.array([idx[k] for k in ori]); T=np.array([idx[k] for k in des]); D,P_,_=dijkstra(G,directed=False,indices=O,min_only=True,return_predecessors=True); t=T[np.argmin(D[T])]
    if not np.isfinite(D[t]): return None
    p=[t]
    while P_[p[-1]]>=0: p.append(P_[p[-1]])
    return [tuple(int(k) for k in np.unravel_index(q,n_)) for q in p[::-1]]
cel=lambda f,l,L:[(l,int(x),int(z)) for x,z in np.argwhere(shapely.contains(f.buffer(.02),PT)&L[l])]
def disco(r): n=int(r/H)+1; a,b=np.mgrid[-n:n+1,-n:n+1]; k=np.hypot(a,b)*H<r-1e-6; return np.stack([a[k],b[k]],1)
DIS={}
def pinta(m,p,r):
    r=round(r,4); o=DIS.setdefault(r,disco(r)); q=(np.array(p)[:,None,:]+o[None]).reshape(-1,2); q=q[(q[:,0]>=0)&(q[:,0]<NX)&(q[:,1]>=0)&(q[:,1]<NZ)]; m[q[:,0],q[:,1]]=True
def huella(red,cam):           # puntos donde esta red molesta a pistas de cada clase, y a agujeros
    M=np.zeros((len(CW)+1,7,NX,NZ),bool); tr={}; vi=set()
    for p in cam:
        for u,v in zip(p[:-1],p[1:]):
            if u[0]!=v[0]: vi.add(u[1:])
            else: tr.setdefault(u[0],set()).update((u[1:],v[1:]))
    for c,w in enumerate(CW+[RVIA]):
        for l,q in tr.items(): pinta(M[c,l],list(q),an(red)+SEP+w)
        if vi:
            b=np.zeros((NX,NZ),bool); pinta(b,list(vi),RVIA+SEP+w); M[c,1:]|=b
    return M,vi
def une(red,DU,CNT,HIS,pres):  # todas las conexiones de una red
    L,V=DU[red]; c=CW.index(an(red)); CP=pres*CNT[c]+HIS*(CNT[c]>0); CV=2*pres*CNT[-1][1:].max(0); T=sorted(term[red],key=lambda t:-t[1].area) if not(red[0] in 'AB' and len(red)==2) else list(term[red]); cam=[]; mal=[]; V=V.copy()
    if red in PL:
        T=[t for t in T if not any(q==red and t[1].contains(Point(p)) for q,p in AGF)]; m=L[PL[red][0]]&shapely.contains(PL[red][1].buffer(-.1),PT); arb=[(PL[red][0],int(x),int(z)) for x,z in np.argwhere(m)]; pend=T
    else: arb=cel(T[0][1],T[0][0],L); pend=T[1:]
    while pend:
        if red not in PL and arb: pend.sort(key=lambda t:min(math.dist((X0+H*a[1],Z0+H*a[2]),t[1].centroid.coords[0]) for a in arb))
        l,f=pend.pop(0); p=buscar(cel(f,l,L),arb,L,V,CP,CV) if red in PL else buscar(arb,cel(f,l,L),L,V,CP,CV)
        if p is None: mal.append((red,*(round(float(k),2) for k in f.centroid.coords[0]),l)); continue
        cam.append(p); arb=arb+p+([] if red in PL else cel(f,l,L))
        for u,v in zip(p[:-1],p[1:]):
            if u[0]!=v[0]: e=np.hypot(gx-X0-H*u[1],gz-Z0-H*u[2]); V&=(e>=.56)|(e<1e-6)
    return cam,mal
def escribe(R,choq,semilla):
    pistas=[]; ag=list(AGF)
    for red,(cam,_) in R.items():
        for p in cam:
            tr=[p[0]]
            for u,v in list(zip(p[:-1],p[1:]))+[(p[-1],None)]:
                if v is None or u[0]!=v[0]:
                    if len(tr)>1: pistas.append((red,tr[0][0],[(X0+H*b,Z0+H*c) for _,b,c in tr]))
                    if v is not None: ag.append((red,(X0+H*u[1],Z0+H*u[2]))); tr=[v]
                else: tr.append(v)
    json.dump(dict(mal=choq,pistas=pistas,agujeros=ag,fijas=FIJA,fin=fin),open(os.path.dirname(os.path.abspath(__file__))+f'/placa/rutas_{semilla}.json','w'))
def correr(semilla,seg):       # negociación: todas las redes se trazan aunque se crucen, y cruzarse cuesta cada vez más
    import random,time; A=random.Random(semilla); t0=time.time(); DU={q:duro(q) for q in term}; CNT=np.zeros((len(CW)+1,7,NX,NZ),np.int16); HIS=np.zeros((7,NX,NZ),np.float32); R={}; HU={}; best=None; it=0; pres=.4; redes=[q for q in term]; A.shuffle(redes); toca=set(redes)
    while time.time()-t0<seg:
        it+=1
        for q in [q for q in redes if q in toca]:
            if q in HU: CNT-=HU[q][0]
            R[q]=une(q,DU,CNT,HIS,pres); HU[q]=huella(q,R[q][0]); CNT+=HU[q][0]
        mal=[m for q in redes for m in R[q][1]]; toca=set(); n=0
        for q in redes:
            c=CW.index(an(q)); X=CNT[c]-HU[q][0][c]; Y=(CNT[-1]-HU[q][0][-1])[1:].max(0); k=0
            for p in R[q][0]:
                for u,v in zip(p[:-1],p[1:]):
                    if u[0]==v[0]:
                        for w in(u,v):
                            if X[w]>0: k+=1; HIS[w]+=.6
                    elif Y[u[1:]]>0: k+=3; HIS[:,u[1],u[2]]+=.6
            if k: toca.add(q); n+=k
        t=len(mal)*1000+n
        if best is None or t<best: best=t; escribe(R,t,semilla); print(semilla,it,round(time.time()-t0),'sin unir',mal[:9],'redes que se cruzan',len(toca),'puntos',n,sorted(toca),flush=True)
        if t==0: break
        pres=min(pres*1.25,60); toca|={q for q in redes if A.random()<.08}; A.shuffle(redes)
if __name__=='__main__':
    json.dump({n:[list(p.exterior.coords) for p in (g.geoms if hasattr(g,'geoms') else [g])] for n,g in(('ZC',ZC),('ZV',ZV))},open(os.path.dirname(os.path.abspath(__file__))+'/placa/planos.json','w'))
    correr(int(sys.argv[1]) if len(sys.argv)>1 else 0,float(sys.argv[2]) if len(sys.argv)>2 else 80)
