"""Pistas reales de las tres bobinas (6 capas, pista y separación de 0,1 mm, agujeros de 0,15 con corona de 0,3), control de separaciones y lugar de los componentes. Escribe la figura y bobinas.dxf, con una capa por cada capa de la placa."""
import math,numpy as np,itertools,sys,os; from shapely.geometry import LineString,Point,box,Polygon; from shapely.ops import unary_union
B=[[1,30,60,100,140],[0,20,48,80,120,140]]; RI,RO,P=2.5,6.05,.21; W=.1; D=math.degrees
pol=lambda r,a:(r*math.cos(math.radians(a)),r*math.sin(math.radians(a)))
def arco(r,a,b): n=max(2,int(abs(b-a)/2)); return [pol(r,t) for t in np.linspace(a,b,n+1)]
capas={i:[] for i in range(1,7)}; vias=[]
def rx(b,la,lb,nom,VF,VI):        # VF: dos vias del extremo final (ángulo, radio); VI: via del extremo inicial
    n=len(b)-1; esc=[]
    for hilo in(0,1):               # 0: va, arranca por afuera; 1: vuelve, arranca por adentro
        for t in(0,1):
            p=[]
            for i in range(n):
                fuera=(i%2==0)==(hilo==0); ext=(t==0)==(i%2==0)        # ext: la pista más externa del par en este lóbulo
                r=(RO if ext else RO-P) if fuera else (RI if ext else RI+P)
                def bo(x,lado):    # ángulo donde sube o baja: los dos hilos separados 0,2 mm
                    s=1 if ext else -1; return x+lado*s*D(P/2/r)
                a0=bo(b[i],-1) if i else b[0]+(0 if t==0 else D(P/r)); a1=bo(b[i+1],1) if i<n-1 else b[-1]-(0 if ext else D(P/r)); p+=arco(r,a0,a1)
            esc.append((hilo,t,p))
    return esc,n
def coser(b,la,lb,VF,VI,sal):
    e,n=rx(b,la,lb,'',None,None); L={}
    for h,t,p in e: L[h,t]=p
    for h in(0,1):                              # en el último lóbulo: el hilo que viene de afuera baja, el otro sube; no se cruzan
        fuera=((n-1)%2==0)==(h==0)
        for t in(0,1):
            ex=(t==0)==((n-1)%2==0); v=VF[1] if fuera==ex else VF[0]; an=b[-1]-(0 if ex else D(P/v[1])); L[h,t]+=[pol(v[1],x) for x in np.linspace(an,v[0],8)]
    # unión inicial: hilo 0 vuelta 1 con hilo 1 vuelta 0; salidas: hilo 0 vuelta 0 e hilo 1 vuelta 1
    L[0,1]=[pol(*VI[::-1]),pol(VI[1],b[0]+D(P/VI[1]))]+L[0,1]
    L[1,1]=[pol(*VI[::-1]),pol(VI[1],b[0]+D(P/VI[1]))]+L[1,1]
    L[0,0]=[pol(6.75,b[0])]+L[0,0]; L[1,0]=[pol(6.75,b[0])]+L[1,0]
    capas[la]+=[L[0,0],L[0,1]]; capas[lb]+=[L[1,0],L[1,1]]; vias.extend(pol(*v[::-1]) for v in(*VF,VI))
coser(B[0],1,2,((111,4.07),(111,3.62)),(25,4.8),1+D(P/6)); coser(B[1],3,4,((125.3,4.86),(125.3,4.41)),(14.7,4.35),D(P/6))
def espiral(c,sent):              # 6 vueltas; el paso de una a otra se hace entre 31 y 44 grados
    p=[]
    for k in range(6):
        r1,r0=6.2-k*.2,2.3+k*.2; ia=lambda r:D(k*.2/r); q=arco(r1,44,143-ia(r1))+arco(r0,143-ia(r0),-3+ia(r0))+arco(r1,-3+ia(r1),31); p+=q+([pol(r1-.2*(x-31)/13,x) for x in range(33,44,2)] if k<5 else [])
    v=pol(4.55,39); capas[c].append([pol(6.95,44 if c==5 else 49)]+([] if c==5 else [pol(6.5,48)])+(p if c==5 else p[1:])+[v]); 
    if c==5: vias.append(v)
espiral(5,1); espiral(6,1)
def control():
    m=9; peor={}
    for c,L in capas.items():
        g=[LineString(l).buffer(W/2,cap_style=1) for l in L]
        for l in L:
            s=LineString(l)
            if not s.is_simple: print('capa',c,'se cruza a sí misma')
        d=min([a.distance(b) for a,b in itertools.combinations(g,2)]+[9])
        for l in L:                # separación consigo misma: tramos lejanos sobre el recorrido
            s=LineString(l); u=np.arange(0,s.length,.05); q=np.array([s.interpolate(x).coords[0] for x in u]); dd=np.hypot(*(q[:,None]-q[None]).transpose(2,0,1)); far=abs(u[:,None]-u[None])>.45; d=min(d,(dd[far].min()-W) if far.any() else 9)
        dv=9
        for v in vias:
            for l in L:
                if min(math.dist(v,l[0]),math.dist(v,l[-1]))<1e-6: 
                    s=LineString(l); u=np.arange(0,s.length,.02); e=0 if math.dist(v,l[0])<1e-6 else s.length; q=[s.interpolate(x) for x in u if abs(x-e)>.4]; dv=min(dv,min(Point(v).distance(x) for x in q)-.15-W/2); continue
                dv=min(dv,Point(v).distance(LineString(l))-.15-W/2)
        peor[c]=(round(float(d),3),round(float(dv),3)); 
    print('separación mínima por capa (pista-pista, corona-pista):',peor); print('entre coronas',round(min(math.dist(a,b) for a,b in itertools.combinations(vias,2))-.3,3)); return peor
if __name__=='__main__':
    control(); print({c:round(sum(LineString(l).length for l in L),1) for c,L in capas.items()})
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f,ax=plt.subplots(1,3,figsize=(15,4.7))
    for a,cs,t in zip(ax,((1,2),(3,4),(5,6)),('Receptora 1: capas 1 y 2','Receptora 2: capas 3 y 4','Emisora: capas 5 y 6')):
        for c,col in zip(cs,('#b5301c','#1f5fae')):
            for l in capas[c]: a.plot(*np.array(l).T,color=col,lw=1.5,alpha=.85,label=f'capa {c}' if l is capas[c][0] else None)
        a.plot(*np.array(vias).T,'o',mfc='w',mec='k',ms=5); a.set_aspect('equal'); a.set_title(t); a.legend(loc='lower left',fontsize=9); a.set_xlabel('mm'); a.set_xlim(-6.6,7.4); a.set_ylim(-1.6,7.3)
    f.tight_layout(); f.savefig(os.path.dirname(os.path.abspath(__file__))+'/../../figuras/fig_inductivo_ips2550.png',dpi=130,bbox_inches='tight')
    import ezdxf; d=ezdxf.new(units=4); m=d.modelspace()
    for c,L in capas.items():
        d.layers.add(f'CAPA_{c}')
        for l in L: m.add_lwpolyline(l,dxfattribs={'layer':f'CAPA_{c}','const_width':W})
    d.layers.add('AGUJEROS_0.15'); [m.add_circle(v,.075,dxfattribs={'layer':'AGUJEROS_0.15'}) for v in vias]; d.saveas(os.path.dirname(os.path.abspath(__file__))+'/bobinas.dxf')
