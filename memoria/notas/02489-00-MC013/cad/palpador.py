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
ZL=ZF+1.22; TL=.27; YB=-.5     # plano de apoyo de la lámina, espesor, y del botón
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
    # zapata de la lámina: apoyo plano, agujero del botón, dos agujeros roscados
    zap=pris(O.intersection(box(XB-2.6,-20,XB+2.6,ZL)),-YI,YI); b=b.union(zap).cut(caja(XB-2.3,XB+2.3,-YI,YI,ZL,ZL+2.2)).cut(cz(XB,YB,1.15,-20,ZL+1)).cut(cz(XB,YB,1.65,ZL-.47,ZL+1).intersect(caja(XB-1.25,XB+1.25,-9,9,ZL-9,ZL+9)))   # alojamiento de la pestaña que retiene el botón
    for x in(-1.2,1.2): b=b.cut(cz(XB+x,3.,.6,-20,ZL+1))
    for y in(-3.1,3.1): b=b.cut(inc(cz(XS,y,.6,-9,0)))
    b=b.cut(inc(caja(LA-4.4,LA,-YR-.55,-YR+.55,-9,0)))      # paso de la pata del resorte en el piso
    return b.clean()
ven=[]
XS=6.6; SX=6.0                 # placa del sensor: centro a lo largo del piso y largo
def lamina():                  # 17-7PH de 0,22: dos patas, travesaño y lengüeta central; se cotiza por corte químico
    L=caja(-1.95,1.95,2.3,YI-.1,0,TL)
    for s in(-1,1): L=L.union(caja(*sorted((s*1.2,s*1.95)),-3.3,2.3,0,TL))
    L=L.union(caja(-1.95,1.95,-4.05,-3.3,0,TL)).union(caja(-.8,.8,-3.4,YB,0,TL)).union(cz(0,YB,.95,0,TL))
    for s in(-1,1): L=L.union(caja(*sorted((s*.8,s*1.2)),-3.31,-3.1,0,TL).cut(cz(s*1.,-3.1,.2,-1,1)))      # fondo de las ranuras redondeado, R 0,2
    for s in(-1,1): L=L.cut(caja(*sorted((s*1.55,s*2)),-4.1,-3.65,-1,1).cut(cz(s*1.55,-3.65,.4,-2,2)))   # esquinas de afuera, R 0,4
    for x in(-1.2,1.2): L=L.cut(cz(x,3.,.65,-1,1))
    return L.clean().translate((XB,0,ZL))
def boton():                   # acero 1.4125 templado, hueco, soldado con láser a la lengüeta
    zb=XB,YB; z0=F.CT[1]-F.R-F.HUND; h=ZL-z0; e=cq.Workplane('XY',origin=(*zb,z0+F.R)).sphere(F.R).intersect(cz(*zb,.95,z0-1,ZL)).union(cz(*zb,.95,z0+.3,ZL)); e=e.union(cz(*zb,1.5,ZL-.37,ZL-.2).intersect(caja(XB-1.1,XB+1.1,-9,9,-20,20)))      # pestaña con dos chaflanes planos: más larga que el agujero del patín, no sale aunque falle la soldadura
    return e.cut(cz(*zb,.62,z0+.5,ZL+1)).clean()
def brida():                   # 7075: aprieta la lámina y frena la lengüeta si algo angosto la hunde más allá del patín
    z=ZL+TL; b=caja(-1.95,1.95,2.3,YI-.1,0,1.25).union(caja(-1.95,1.95,-1.6,2.4,.5,1.25))
    for x in(-1.2,1.2): b=b.cut(cz(x,3.,.65,-1,3))
    return b.clean().translate((XB,0,z))
def torn(l=2.2): return cz(0,0,.6,-l,0).union(cz(0,0,1.1,0,.75)).cut(caja(-2,2,-.15,.15,.5,2))
def tornillos():
    o=None; T=[torn(2.1).translate((XB+x,3.,ZL+TL+1.25)) for x in(-1.2,1.2)]+[inc(torn(1.6).translate((XS,y,ZI+.8))) for y in(-3.1,3.1)]
    for t in T: o=t if o is None else o.union(t)
    return o
def placa():
    p=caja(XS-SX/2,XS+SX/2,-YI+.1,YI-.1,ZI,ZI+.8)
    for y in(-3.1,3.1): p=p.cut(cz(XS,y,.65,-9,9))
    return inc(p)
def chip(): return inc(caja(XS-1.4,XS+1.4,-1.45,1.45,ZI+.8,ZI+1.67)).union(inc(caja(XS+1.7,XS+2.2,-1.6,-.6,ZI+.8,ZI+1.3))).union(inc(caja(XS+1.7,XS+2.2,.6,1.6,ZI+.8,ZI+1.3)))
def perno(): return cy(0,0,DP/2,-6.,6.)
# resorte de torsión: alambre 0,90; rollo sobre el perno; pata A empuja el piso del brazo, pata B el techo del chasis
DW=.9; DM=5.; NA=6.25; YR=DW*NA/2; ZT=9.7
def resorte(t):
    R=DM/2
    def tang(p,s): d=math.hypot(*p); return math.atan2(p[1],p[0])+s*math.acos(R/d)   # ángulo del punto de tangencia
    A=F.rot(np.array(ej(LA-5.7,ZI+DW/2+.24)),t)             # la pata A apoya sobre el piso, a 5,7 mm del perno; B=np.array([-6.,ZT-DW/2-.02])
    B=np.array([-6.,ZT-DW/2-.02]); ta=tang(A,1); tb=tang(B,-1); return A,B,ta,tb
def resorte3d(t):
    A,B,ta,tb=resorte(t); R=DM/2; n=NA; pt=lambda a:np.array([R*math.cos(a),R*math.sin(a)]); giro=(tb-ta)%(2*math.pi); vu=giro+2*math.pi*(int(NA)-(1 if giro>math.pi else 0))
    N=160; pts=[cq.Vector(R*math.cos(ta+vu*i/N),-YR+2*YR*i/N,R*math.sin(ta+vu*i/N)) for i in range(N+1)]; e=cq.Edge.makeSpline(pts); w=cq.Wire.assembleEdges([e])
    s=cq.Workplane(cq.Plane(origin=pts[0].toTuple(),normal=e.tangentAt(0).toTuple())).circle(DW/2).sweep(cq.Workplane(obj=w),isFrenet=False).val(); o=[s]
    for p,q,y in((pt(ta),A,-YR),(pt(tb),B,YR)): v=cq.Vector(q[0]-p[0],0,q[1]-p[1]); o.append(cq.Solid.makeCylinder(DW/2,v.Length,cq.Vector(p[0],y,p[1]),v))
    return cq.Workplane(obj=cq.Compound.makeCompound(o)),vu/2/math.pi
X0,X1=22.5-F.XP,52.5-F.XP      # el módulo, en los ejes del perno: 30 mm a continuación del balancín
Z0,Z1=-F.HP,14-F.HP; YS=AN+.12 # caras; medio ancho de la ranura
def chasis():
    c=caja(X0,X1,-7,7,Z0,Z1).cut(caja(X0-1,X1-1.2,-YS,YS,Z0-1,ZT)).cut(cy(0,0,DP/2,-6.05,9)).cut(cy(0,0,.6,-9,9))
    for s in(-1,1): c=c.union(caja(TX-3,TX,*sorted((s*YI,s*(YS+.1))),5.1,ZT+.1))      # dos resaltos bajo el techo: tope de bajada
    for s in(-1,1): c=c.cut(caja(4.,X1-.7,*sorted((s*(YI-.1),s*YS)),2.4,6.))      # lugar para los talones, brazo retraído
    c=c.cut(caja(X0-1,2.6,5.9,9,6.6,8.2)).cut(caja(.6,2.6,0,9,6.6,8.2))   # canal de cables hacia la placa del balancín, y su entrada
    return c.clean()
TX=.3                          # cara de los resaltos
def cuerpo():                  # brazo con dos talones: giran con él y apoyan en los resaltos del techo a la bajada máxima
    P=[(TX+.02,6.3),(TX+1.4,5.8),(2.4,1.),(TX+.02,1.)]; Q=Polygon(F.rot(P,-F.TB)).convex_hull
    return brazo().union(pris(Q,-AN,AN).cut(caja(-20,20,-YI,YI,-20,20))).cut(cy(0,0,DP/2+.01,-9,9)).clean()
def partes(t,cuna=None):
    g=lambda w:w.rotate((0,0,0),(0,1,0),-math.degrees(t)); R,_=resorte3d(t); al=C(.70,.73,.76)
    o=dict(palp_chasis=(chasis(),al),palp_brazo=(g(cuerpo()),C(.85,.45,.10)),palp_lamina=(g(lamina()),C(.25,.28,.32)),palp_boton=(g(boton()),C(.75,.07,.12)),palp_brida=(g(brida()),C(.36,.62,.45)),
      palp_tornillos=(g(tornillos()),C(.2,.2,.22)),palp_placa=(g(placa()),C(.05,.45,.2)),palp_sensor=(g(chip()),C(.1,.1,.12)),palp_perno=(perno(),C(.9,.91,.93)),palp_resorte=(R,C(.55,.1,.5)))
    return o
def choques(ps):
    X={}
    for (i,(p,_)),(j,(k,_)) in itertools.combinations(ps.items(),2):
        A,B=(cq.Compound.makeCompound(w.vals()).BoundingBox() for w in(p,k))
        if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax: continue
        v=sum(z.Volume() for u in p.solids().vals() for w in k.solids().vals() for z in u.intersect(w).Solids())
        if v>2e-3: X[f'{i[5:]} / {j[5:]}']=round(v,3)
    return X
RHO=dict(palp_brazo=2.81e-3,palp_brida=2.81e-3,palp_lamina=7.8e-3,palp_boton=7.7e-3,palp_tornillos=7.9e-3,palp_placa=1.85e-3,palp_sensor=2.3e-3)
def masas():                   # todo lo que gira, en los ejes del brazo a mitad de carrera
    ps=dict(palp_brazo=cuerpo(),palp_brida=brida(),palp_tornillos=tornillos(),palp_placa=placa(),palp_sensor=chip()); m=mx=mz=J=0; o={}
    for n,w in ps.items():
        for v in w.solids().vals():
            r=RHO[n]; k=v.Volume()*r; c=v.Center(); I=cq.Shape.matrixOfInertia(v)[1][1]*r; dJ=I+k*(c.x**2+c.z**2); m+=k; mx+=k*c.x; mz+=k*c.z; J+=dJ; a=o.setdefault(n[5:],[0,0]); a[0]+=k; a[1]+=dJ
    lm=lamina().val().Volume()*7.8e-3; bo=boton().val().Volume()*7.7e-3; rp=abs(XB)
    return dict(masa_g=m,xg=mx/m,zg=mz/m,J=J,Meq_g=J/rp**2,percusion=J/(m*math.hypot(mx/m,mz/m)),lamina_mg=lm*1e3,boton_mg=bo*1e3,detalle={k:[round(v,3) for v in w] for k,w in o.items()})
if __name__=='__main__':
    M=masas(); print(M); json.dump(M,open(D+'/masas.json','w'),indent=1)
    for n,w in dict(brazo=cuerpo(),lamina=lamina(),boton=boton(),brida=brida(),chasis=chasis()).items():
        s=w.solids().vals(); b=w.val().BoundingBox(); print(n,'sólidos',len(s),'válido',w.val().isValid(),'vol',round(sum(v.Volume() for v in s),2),'caja',[round(v,2) for v in(b.xlen,b.ylen,b.zlen)])
    for nom,t in(('retraído',F.TR),('3 mm',F.giro(3)),('10 mm',F.giro(10)),('tope de bajada',F.TB)):
        ps=partes(t); print(nom,'choques mm3:',choques(ps) or 'ninguno','abajo del brazo z=%.2f (cara %.2f)'%(min(ps[k][0].val().BoundingBox(1e-4).zmin for k in('palp_brazo','palp_boton')),Z0),'vueltas %.2f'%resorte3d(t)[1])
