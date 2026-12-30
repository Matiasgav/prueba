"""Palpador de aceleración: modelo 3D. Ejes del brazo: origen en el perno, x alejándose del impactador, z hacia arriba, a mitad de carrera (cuña a 6,5 mm de la cara).
En el conjunto de la MC012 el perno va en (XP, 0, ZP). Uso: palpador.py [carpeta de glb]  -> STEP de piezas y de conjuntos, choques y masas."""
import os,sys,math,json,itertools,numpy as np,cadquery as cq
from shapely.geometry import Polygon,Point,box; from shapely.ops import unary_union
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/../calculo'); import perfil as F
C=cq.Color; caja=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e))
cy=lambda x,z,r,y0,y1:cq.Workplane('XZ',origin=(x,y1,z)).circle(r).extrude(y1-y0); cz=lambda x,y,r,z0,z1:cq.Workplane('XY',origin=(x,y,z0)).circle(r).extrude(z1-z0)
def pris(P,y0,y1):             # polígono de shapely (x, z) extruido en y
    P=P.simplify(TOL); return cq.Workplane('XZ',origin=(0,y1,0)).polyline(list(P.exterior.coords)[:-1]).close().extrude(y1-y0)
TOL=.004; AN=5.2; PL=.8; YI=AN-PL        # medio ancho del brazo, espesor de los costados
LA=math.hypot(*F.CS); RH=3.; DP=2.                   # maza y perno
XB,ZB=F.CT; ZF=F.CS[1]-F.RS    # punta; fondo del patín
YB=0.                          # botón al medio
ZP=ZF+2.4; TP=1.; LP,LG=3.6,4.1; BPU=1.4       # barra de PEEK, cruzada al brazo (a lo largo de y): cara de abajo, espesor, media luz, medio largo y medio ancho
RP=1.4; RH_=1.2                # pestaña de la punta; agujero del piso: 0,45 de luz alrededor de la punta, y la pestaña no pasa
ZTA=ZP+TP; HT=.9; GAP=.05; HPL=.8; RT=.8       # tapa: cara de abajo, espesor y luz hasta el puente (tope); placa del sensor; agujero M1,6
SX,SY=2.65,2.85; MX,MY=4.,4.3                    # tornillos de la tapa y medias medidas de tapa y placa
def contorno():
    n=F.nariz(); cs=F.CS; dx,dz=-cs[0],-cs[1]; L=math.hypot(dx,dz); a=math.atan2(dz,dx)+math.asin((F.RS-RH)/L)      # tangente de abajo entre el arco y la maza
    arco=[(cs[0]+F.RS*math.sin(t),cs[1]-F.RS*math.cos(t)) for t in np.linspace(a,0,25)[:-1]]
    maza=[(RH*math.cos(t),RH*math.sin(t)) for t in np.linspace(a-math.pi/2,math.pi/2+.35,30)]
    return Polygon([*[tuple(p) for p in n[::-1]],*arco[::-1],*maza]).buffer(0),a
O,AT=contorno()
def ej(x,z): return F.CS[0]+x*math.cos(AT)-z*math.sin(AT),F.CS[1]+x*math.sin(AT)+z*math.cos(AT)   # ejes del piso: a lo largo de la recta de abajo, z desde el centro del arco
inc=lambda w:w.rotate((0,0,0),(0,1,0),-math.degrees(AT)).translate((F.CS[0],0,F.CS[1]))            # de los ejes del piso a los del brazo
ZI=-F.RS+1.01                    # cara de arriba del piso, en sus ejes
NN=3.                          # medio ancho de la nariz, arriba de los costados
def brazo():
    b=pris(O,-AN,AN); hue=O.buffer(-1.,join_style=1)
    # hueco abierto hacia arriba y hacia atrás: el contorno interior barrido hacia el perno y el techo
    q=[p for p in hue.exterior.coords]; barr=unary_union([Polygon([q[i],q[i+1],(q[i+1][0]+9,q[i+1][1]+14),(q[i][0]+9,q[i][1]+14)]).buffer(1e-4) for i in range(len(q)-1)]+[hue])
    barr=unary_union([barr,Point(0,0).buffer(RH+.35),box(-3,-3,9,9)]).buffer(.01).buffer(-.01)
    b=b.cut(pris(Polygon(barr.exterior),-YI,YI)).cut(cy(0,0,DP/2+.01,-9,9))
    # costados: solo hasta la recta entre la maza y la mitad de la nariz; más arriba queda la nariz sola, más angosta
    g=F.rot((-23.5,3.6),-F.TR); al=math.atan2(g[1],g[0]); n=(math.sin(al),-math.cos(al)); u=(math.cos(al),math.sin(al)); q=(n[0]*RH,n[1]*RH)
    arriba=Polygon([(q[0]+u[0]*a+n[0]*c,q[1]+u[1]*a+n[1]*c) for a,c in((0,0),(40,0),(40,20),(0,20))]); B=O.difference(arriba)
    for s in(-1,1): b=b.cut(pris(arriba,*sorted((s*NN,s*9))))
    b=b.cut(pris(Polygon(F.rot([(-23.15,6.),(-10.,6.),(-10.,10.),(-23.15,10.)],-F.TR)),-9,9))
    s=B.buffer(-1.25).intersection(box(-14.9,-9,-3.9,9)); s=s.buffer(-.8).buffer(.8)
    if s.geom_type!='Polygon': s=max(s.geoms,key=lambda g:g.area)
    ven.append(s); b=b.cut(pris(s,-9,9))
    # zapata maciza hasta la cara de la tapa, con la ranura del puente; más atrás, el apoyo del circuito flexible
    zap=pris(O.intersection(box(XB-9,-20,XB+MX+.4,ZTA-.03)),-YI-.1,YI+.1).union(pris(O.intersection(lado(-1)),-YI,YI)); b=b.union(zap).cut(caja(XB-MX-.1,XB+MX+3.2,-YI,YI,ZTA-.03,ZTA+6))
    b=b.cut(caja(XB-BPU-.05,XB+BPU+.05,-LG-.05,LG+.05,ZP,ZTA+1)).cut(caja(XB-BPU-.05,XB+BPU+.05,-LP,LP,ZP-.55,ZP)).cut(cz(XB,YB,RH_,-20,ZP))
    for x in(-SX,SX):
        for y in(-SY,SY): b=b.cut(cz(XB+x,y,RT,ZTA-1.45,ZTA+1))
    b=b.cut(cz((FX0+FX1)/2,FYT,RT,ZF_-.95,ZF_+1))
    b=b.intersect(cy(0,0,F.RMAX+.01,-AN,AN).faces('<Y or >Y').chamfer(.9).union(caja(-15,6,-AN,AN,-30,30)))      # chaflán en los costados de la nariz: libra los rincones R 1,5 del chasis
    b=b.cut(inc(caja(LA-4.4,LA,-YI,-YR+.55,-9,0)))      # paso de la pata del resorte en el piso
    return b.clean()
ven=[]
ZF_=ZF+5.65; FX0,FX1=XB+7.5,XB+9.9; FYC,FAN,FYT=-.6,3.,2.75; TF=.12; RG=1.5; HG=1.      # apoyo del circuito flexible en el brazo, su eje, ancho, tornillo y espesor
EJF=[(FX0-.01,ZF_+TF/2)]+[(FX1-RG*math.sin(math.radians(45))+RG*math.sin(a),ZF_+TF/2+RG-RG*math.cos(a)) for a in np.radians(np.linspace(0,45,8))]      # eje del flexible en la grapa: sale curvado 45 grados hacia arriba
def lado(s): return Polygon([(x,z+s*TF/2) for x,z in EJF]+[(FX1,ZF_+30*s),(FX0-.01,ZF_+30*s)]).buffer(0).intersection(box(FX0,-40,FX1,ZF_+TF+HG))      # -1: apoyo del brazo, debajo; 1: grapa, encima
def boton():                   # punta de 440C templado, remachada a la barra: pestaña abajo, cabeza cónica al ras arriba. No toca el brazo
    zb=XB,YB; z0=F.CT[1]-F.R-F.HUND; e=cq.Workplane('XY',origin=(*zb,z0+F.R)).sphere(F.R).intersect(cz(*zb,.75,z0-1,z0+.6)).union(cz(*zb,.75,z0+.2,ZP-.3))
    return e.union(cz(*zb,RP,ZP-.35,ZP)).union(cz(*zb,.5,ZP-.1,ZTA-.03)).union(_cono(ZTA-.03)).clean()
def _cono(z): return cq.Workplane('XY',origin=(XB,YB,ZTA-.33)).circle(.5).workplane(offset=z-ZTA+.33).circle(.5+.3*(z-ZTA+.33)/.33).loft()      # cabeza del remache
def puente(): return caja(XB-BPU,XB+BPU,-LG,LG,ZP,ZTA).cut(cz(XB,YB,.5,ZP-1,ZTA+1)).cut(_cono(ZTA))      # barra de PEEK macizo de 1 mm, cortada de placa
def _agu(w):
    for x in(-SX,SX):
        for y in(-SY,SY): w=w.cut(cz(XB+x,y,.85,-30,30))
    return w
YP0,YP1=.35,1.35; HPE=5.4; ZC=ZTA+HT+1.15      # pestaña de la tapa donde va parado el sensor: caras en y, alto sobre la tapa; abajo del sensor
PX0,PX1=XB-2.75,XB+6.; ZPT=ZTA+HT+6.3          # placa parada: extremos en x y borde de arriba
def tapa():                    # titanio grado 5, de una pieza: aprieta las puntas de la barra, el rebaje del medio es el tope, la pestaña lleva el sensor parado
    t=_agu(caja(XB-MX,XB+MX,-MY,MY,ZTA,ZTA+HT)).cut(caja(XB-BPU-.1,XB+BPU+.1,-LP,LP,ZTA-1,ZTA+GAP))
    p=caja(XB-2.7,XB+2.7,YP0,YP1,ZTA+HT-.1,ZTA+HT+HPE)
    for x in(-SX,SX): p=p.cut(cz(XB+x,SY,1.6,ZTA+HT,ZTA+HT+1.1))
    return t.union(p).clean()
def torn(l=2.): return cz(0,0,.8,-l,0).union(cz(0,0,1.5,0,1.)).cut(caja(-2,2,-.2,.2,.6,2))      # M1,6, DIN 84
def tornillos():
    o=None
    for x in(-SX,SX):
        for y in(-SY,SY): w=torn(2.).translate((XB+x,y,ZTA+HT)); o=w if o is None else o.union(w)
    return o.union(torn().translate(((FX0+FX1)/2,FYT,ZF_+TF+HG)))
def grapa(): return pris(lado(1),-YI+.1,YI-.1).cut(cz((FX0+FX1)/2,FYT,.85,-20,20))      # aprieta el circuito flexible contra el brazo
HPL=.6                         # refuerzo de la placa parada
def placa():                   # circuito flexible con refuerzo de FR4, pegado a la pestaña; atrás sigue el flexible, doblado 90 grados hacia el plano de la grapa
    w=caja(PX0,PX1,YP0-HPL,YP0,ZTA+HT+.05,ZPT)
    for x in(-SX,SX): w=w.cut(cz(XB+x,-SY,1.6,0,30))
    return w.cut(caja(XB+4.05,PX1+1,-9,9,-30,ZF_+TF+.15)).edges('<X and >Z').chamfer(.6) if False else w.cut(caja(XB+4.05,PX1+1,-9,9,-30,ZF_+TF+.15))
def chip():                    # ADXL1004 parado (5 x 5 x 1,8; eje sensible vertical), conversor de 1,5 x 1,5 y capacitores
    y=YP0-HPL; w=caja(XB-2.5,XB+2.5,y-1.8,y,ZC,ZC+5.); z=ZF_+TF+.5
    for a,b,c,d,e in((3.6,z,1.5,1.5,.4),(3.5,z+2.,.5,1.,.5),(4.6,z+2.,.5,1.,.5)): w=w.union(caja(XB+a,XB+a+c,y-e,y,b,b+d))
    return w
def perno(): return cy(0,0,DP/2,-6.,6.)
# resorte de torsión: alambre 0,90; rollo sobre el perno; pata A empuja el piso del brazo, pata B el techo del chasis
DW=.9; DM=5.; NA=8.25; YR=3.83; ZT=9.7
def resorte(t):
    R=DM/2
    def tang(p,s): d=math.hypot(*p); return math.atan2(p[1],p[0])+s*math.acos(R/d)   # ángulo del punto de tangencia
    A=F.rot(np.array(ej(LA-5.7,ZI+DW/2+.24)),t)             # la pata A apoya sobre el piso, a 5,7 mm del perno; B=np.array([-6.,ZT-DW/2-.02])
    B=np.array([-6.,ZT-DW/2-.02]); ta=tang(A,1); tb=tang(B,-1); return A,B,ta,tb
def resorte3d(t,tubo=False):   # tubo: el rollo como cilindro hueco que lo contiene, para verificar choques rápido
    A,B,ta,tb=resorte(t); R=DM/2; n=NA; pt=lambda a:np.array([R*math.cos(a),R*math.sin(a)]); giro=(tb-ta)%(2*math.pi); vu=giro+2*math.pi*(int(NA)-(1 if giro>math.pi else 0))
    m=0 if tubo else math.ceil(vu/2.5); o=[cy(0,0,R+DW/2,-YR-DW/2,YR+DW/2).cut(cy(0,0,R-DW/2,-9,9)).val()] if tubo is True else [cq.Solid.makeTorus(R,DW/2-.005,cq.Vector(0,-YR+DW/2*0+2*YR*i/8,0),cq.Vector(0,1,0)) for i in range(9)] if tubo=='aros' else []                    # el rollo, por tramos cortos: hélice con vueltas casi pegadas
    for i in range(m):
        pts=[cq.Vector(R*math.cos(ta+vu*u),-YR+2*YR*u,R*math.sin(ta+vu*u)) for u in np.linspace(i/m,(i+1)/m,7)]; e=cq.Edge.makeSpline(pts,tangents=[cq.Vector(-R*vu*math.sin(ta+vu*u),2*YR,R*vu*math.cos(ta+vu*u)).normalized() for u in(i/m,(i+1)/m)])
        o.append(cq.Workplane(cq.Plane(origin=pts[0].toTuple(),normal=e.tangentAt(0).toTuple())).circle(DW/2).sweep(cq.Workplane(obj=cq.Wire.assembleEdges([e])),isFrenet=False).val())
    for p,q,y in((pt(ta),A,-YR),(pt(tb),B,YR)): v=cq.Vector(q[0]-p[0],0,q[1]-p[1]); o.append(cq.Solid.makeCylinder(DW/2,v.Length,cq.Vector(p[0],y,p[1]),v))
    return cq.Workplane(obj=cq.Compound.makeCompound(o)),vu/2/math.pi
X0,X1=22.5-F.XP,52.5-F.XP      # el módulo, en los ejes del perno: 30 mm a continuación del balancín
Z0,Z1=-F.HP,14-F.HP; YS=AN+.12 # caras; medio ancho de la ranura
PF,PT_=.8,.8                    # pared delantera y trasera
def chasis():
    hueco=caja(X0+PF,X1-PT_,-YS,YS,Z0-1,ZT).edges('|Z').fillet(1.5)
    c=caja(X0,X1,-7,7,Z0,Z1).cut(hueco).cut(cy(0,0,DP/2,-6.05,9)).cut(cy(0,0,.6,-9,9))
    for s in(-1,1): c=c.union(caja(TX-3,TX,*sorted((s*YI,s*(YS+.1))),5.1,ZT+.1))      # dos resaltos bajo el techo: tope de bajada
    for s in(-1,1): c=c.cut(caja(3.2,X1+1,*sorted((s*(YI-.1),s*YS)),-.45,6.6))      # dos ventanas atrás, para los talones con el brazo retraído
    c=c.union(caja(TXB-3,TXB,-YS-.1,YB1,ZS-1.2,ZT+.1)).cut(cy_x(YS_,ZS,.8,TXB-4,TXB+1)).cut(cy_x(YS_,ZS,.5,3,X1+1)).cut(caja(3.2,X1+1,-YS,YB1-.1,-.45,5.8))      # taco roscado del tornillo de regulación, agujero para la llave en la cara libre, ventana para el talón
    return c.cut(caja(X0-1,X0+PF+1,FYC-2.3,FYC+2.3,ZT-1.8,ZT)).clean()          # paso del circuito flexible, y del micrófono al armar
TX=.3                          # cara de los resaltos
TPU=1.2; TXB=TX-TPU; YS_,ZS,YB1=-3.5,6.35,-2.35; LT=6.      # taco de poliuretano pegado al talón; cara del taco roscado; eje del tornillo de regulación; prisionero M1,6 x 6
cy_x=lambda y,z,r,x0,x1:cq.Workplane('YZ',origin=(x0,y,z)).circle(r).extrude(x1-x0)
TR_=[(2.4,4.95),(3.05,4.),(3.1,2.5),(2.4,1.),(.32,1.)]      # espalda de los talones: lo más gruesa que deja la cara trasera del chasis con el brazo retraído
def cuerpo():                  # brazo con dos talones: giran con él y apoyan en los resaltos del techo a la bajada máxima
    g=lambda P:Polygon(F.rot(P,-F.TB)).convex_hull; b=brazo()
    Q=g([(TX+.02,6.3),(TX+1.55,5.8),*TR_]); N=g([(TX+.02,4.9),(-1.3,4.6),(-2.4,1.5),(2.4,1.)])      # talón y nervio que lo refuerza
    for s in(-1,1): b=b.union(pris(unary_union([Q,N]),*sorted((s*YI,s*AN))))
    Q2=unary_union([g([(TX+.02,ZS+.75),(TX+.6,ZS+.75),(TX+1.2,6.35),(TX+1.55,5.8),*TR_]),N])      # el del lado del tornillo es más alto y más ancho: lleva el taco de poliuretano
    return b.union(pris(Q2,-AN,-YI)).union(pris(Q2.difference(Point(0,0).buffer(3.2)),-YI-.1,-2.65)).cut(cy(0,0,DP/2+.01,-9,9)).clean()
def taco(): return caja(TX+.02-TPU,TX+.02,-4.3,-2.7,ZS-.75,ZS+.75).rotate((0,0,0),(0,1,0),math.degrees(F.TB))      # poliuretano 95 Shore A
def asoma(t):                  # cuánto asoma el tornillo del taco roscado para frenar el brazo en el giro t
    q=F.rot([(TX+.02-TPU,z) for z in np.linspace(ZS-.75,ZS+.75,31)],t-F.TB); q=q[abs(q[:,1]-ZS)<=.8]; return float(q[:,0].min()-TXB)
def regula(p): return cy_x(YS_,ZS,.79,TXB+p-LT,TXB+p).cut(cy_x(YS_,ZS,.38,TXB+p-.8,TXB+p+1))
def partes(t,tubo=False,tope=10.):
    g=lambda w:w.rotate((0,0,0),(0,1,0),-math.degrees(t)); R,_=resorte3d(t,tubo); al=C(.70,.73,.76)
    o=dict(palp_chasis=(chasis(),al),palp_brazo=(g(cuerpo()),C(.85,.45,.10)),palp_puente=(g(puente()),C(.80,.70,.50)),palp_boton=(g(boton()),C(.75,.07,.12)),palp_tapa=(g(tapa()),C(.45,.5,.6)),
      palp_grapa=(g(grapa()),C(.36,.62,.45)),palp_tornillos=(g(tornillos()),C(.2,.2,.22)),palp_flexible=(flex(t),C(.95,.62,.10)),palp_placa=(g(placa()),C(.05,.45,.2)),palp_sensor=(g(chip()),C(.1,.1,.12)),palp_perno=(perno(),C(.9,.91,.93)),palp_taco=(g(taco()),C(.35,.75,.95)),palp_regula=(regula(max(asoma(F.giro(tope)),0)-.01),C(.15,.35,.75)),palp_resorte=(R,C(.55,.1,.5)))
    return o
def eje_rollo(t):              # puntos del eje del alambre, para dibujar
    A,B,ta,tb=resorte(t); R=DM/2; vu=resorte3d(t,True)[1]*2*math.pi; o=[(A[0],-YR,A[1])]+[(R*math.cos(ta+vu*u),-YR+2*YR*u,R*math.sin(ta+vu*u)) for u in np.linspace(0,1,400)]+[(B[0],YR,B[1])]; return o
import flexible as FX
def tira(P,y0=FYC-FAN/2,y1=FYC+FAN/2,e=TF): return pris(__import__('shapely.geometry',fromlist=['x']).LineString(P).buffer(e/2,cap_style=2),y0,y1)
def flex(t):                   # circuito flexible: del sensor a la grapa (plano), lazo hasta el techo y tramo pegado al techo hasta la pared delantera
    a=F.rot([(XB+4.3,ZF_+TF/2)]+EJF[1:-1],t); L=FX.lazo(t); return tira([tuple(p) for p in a]+[tuple(p) for p in L]+[(X0-.45,ZT-TF/2-.02)])
def choques(ps):
    X={}
    for (i,(p,_)),(j,(k,_)) in itertools.combinations(ps.items(),2):
        A,B=(cq.Compound.makeCompound(w.vals()).BoundingBox() for w in(p,k))
        if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax: continue
        v=sum(z.Volume() for u in p.solids().vals() for w in k.solids().vals() for z in u.intersect(w).Solids())
        if v>2e-3: X[f'{i[5:]} / {j[5:]}']=round(v,3)
    return X
RHO=dict(palp_taco=1.2e-3,palp_grapa=2.81e-3,palp_brazo=2.81e-3,palp_tapa=4.43e-3,palp_puente=1.3e-3,palp_boton=7.7e-3,palp_tornillos=7.9e-3,palp_placa=1.85e-3,palp_sensor=2.3e-3)
def masas():                   # todo gira con el brazo, menos el botón y la parte del puente que se mueve con él (13/35 de la luz)
    ps=dict(palp_brazo=cuerpo(),palp_taco=taco(),palp_tapa=tapa(),palp_puente=puente(),palp_grapa=grapa(),palp_tornillos=tornillos(),palp_placa=placa(),palp_sensor=chip()); m=mx=mz=J=0; rp=math.hypot(*F.CT); d={}
    for n,w in ps.items():
        for v in w.solids().vals(): r=RHO[n]; k=v.Volume()*r; c=v.Center(); J+=cq.Shape.matrixOfInertia(v)[1][1]*r+k*(c.x**2+c.z**2); m+=k; mx+=k*c.x; mz+=k*c.z; d[n[5:]]=d.get(n[5:],0)+k
    bo=sum(v.Volume() for v in boton().solids().vals())*7.7; pu=2*LP*2*BPU*TP*1.3*13/35; u=np.array(F.CT)/rp; al=-(mx*F.CT[0]+mz*F.CT[1])/m/rp      # al: distancia del centro de masa al perno, a lo largo del brazo
    return dict(piezas_g=d,gira_g=m,xg=mx/m,zg=mz/m,J=J,Meq_g=J/rp**2,boton_mg=bo,mt_mg=bo+pu,percusion=1-m*abs(al)*rp/J)
if __name__=='__main__':
    M=masas(); print(M); json.dump(M,open(D+'/masas.json','w'),indent=1)
    for n,w in dict(brazo=cuerpo(),puente=puente(),boton=boton(),tapa=tapa(),chasis=chasis()).items():
        s=w.solids().vals(); b=w.val().BoundingBox(); print(n,'sólidos',len(s),'válido',w.val().isValid(),'vol',round(sum(v.Volume() for v in s),2),'caja',[round(v,2) for v in(b.xlen,b.ylen,b.zlen)])
    for nom,t in(('retraído',F.TR),('3 mm',F.giro(3)),('10 mm',F.giro(10)),('tope de bajada',F.TB)):
        ps=partes(t,True); print(nom,'choques mm3:',choques(ps) or 'ninguno','abajo del brazo z=%.2f (cara %.2f)'%(min(ps[k][0].val().BoundingBox(1e-4).zmin for k in('palp_brazo','palp_boton')),Z0),'vueltas %.2f'%resorte3d(t,True)[1])
