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
ZQ=ZF+1.22; ZL=ZF+3.1; TL=.25; YB=0.     # piso del patín; plano de la lámina y su espesor; botón al medio
CL=2.8; CD=3.7; CW=3.0; CX=1.5; RT=.8; HM=2.0; HPL=.8; ALZA=F.HUND       # medio largo de las patas (la fuerza cae en la mitad: el marco sube sin inclinarse); marco de acero; placa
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
    # zapata: piso con el agujero del botón y el alojamiento de su pestaña; más atrás, el apoyo de la lámina con dos agujeros roscados
    zap=pris(O.intersection(box(XB-2.6,-20,XB+2.6,ZQ)),-YI,YI).union(pris(O.intersection(box(XB+CD,-20,XB+CD+CW+.1,ZL)),-YI,YI)).union(pris(O.intersection(lado(-1)),-YI,YI)); b=b.union(zap).cut(caja(XB-CL-.65,XB,-YI,YI,ZL-.25,ZL+3)).cut(caja(XB,XB+CD+CW+.1,-YI,YI,ZL,ZL+2.5)).cut(cz(XB,YB,.95,-20,ZL))
    b=b.cut(cz(XB,YB,1.4,ZQ-.47,ZQ+1).intersect(caja(XB-1.1,XB+1.1,-9,9,-20,20)))
    for y in(-YT,YT): b=b.cut(cz(XB+CD+CX,y,RT,ZL-1.05,ZL+1))
    b=b.cut(cz((FX0+FX1)/2,FYT,RT,ZF_-.95,ZF_+1))
    b=b.intersect(cy(0,0,F.RMAX+.01,-AN,AN).faces('<Y or >Y').chamfer(.9).union(caja(-15,6,-AN,AN,-30,30)))      # chaflán en los costados de la nariz: libra los rincones R 1,5 del chasis
    b=b.cut(inc(caja(LA-4.4,LA,-YI,-YR+.55,-9,0)))      # paso de la pata del resorte en el piso
    return b.clean()
ven=[]
ZF_=ZL+2.55; FX0,FX1=XB+7.5,XB+9.9; FYC,FAN,FYT=-.6,3.,2.75; TF=.12; RG=1.5; HG=1.      # apoyo del circuito flexible en el brazo, su eje, ancho, tornillo y espesor
YT=2.6                          # tornillos de la brida
BP,BA,VX,VY,MX,MY=.8,.65,2.2,2.5,2.8,3.1      # ancho de pata y de brazo de la araña; medias medidas de la ventana y del marco
EJF=[(FX0-.01,ZF_+TF/2)]+[(FX1-RG*math.sin(math.radians(45))+RG*math.sin(a),ZF_+TF/2+RG-RG*math.cos(a)) for a in np.radians(np.linspace(0,45,8))]      # eje del flexible en la grapa: sale curvado 45 grados hacia arriba
def lado(s): return Polygon([(x,z+s*TF/2) for x,z in EJF]+[(FX1,ZF_+30*s),(FX0-.01,ZF_+30*s)]).buffer(0).intersection(box(FX0,-40,FX1,ZF_+TF+HG))      # -1: apoyo del brazo, debajo; 1: grapa, encima
def lamina2d():                # contorno plano, origen en el botón. Una sola chapa: marco, araña central en S y dos patas por afuera
    c=lambda a,b_,c_,d: box(min(a,b_),min(c_,d),max(a,b_),max(c_,d)); ya,yb=MY+.3,MY+.3+BP
    S=[c(-MX,MX,-MY,MY).difference(c(-VX,VX,-VY,VY)),c(-.6,.6,-2.1,2.1),Point(0,0).buffer(.95,24)]
    for s in(-1,1): S+=[c(s*1.2,s*(1.2+BA),s*(VY+.1),-s*2.1),c(0,s*(1.2+BA),-s*2.1,-s*1.5)]       # brazo de la araña y su unión con la barra central
    for s in(-1,1): S+=[c(-CL-.55,CD+.1,s*ya,s*yb),c(-CL-.55,-CL+.15,s*(MY-1.2),s*yb)]             # pata y su unión con el marco, del lado de la nariz
    S.append(c(CD,CD+CW,-yb,yb)); g=unary_union(S); g=g.buffer(.12,16).buffer(-.12,16); g=g.buffer(-.15,16).buffer(.15,16)
    for y in(-YT,YT): g=g.difference(Point(CD+CX,y).buffer(.85,24))
    for s in(-1,1): g=g.difference(Point(-CL+.42,s*(ya-.17)).buffer(.27,24))      # ojal al fondo de la ranura
    return g.difference(Point(0,0).buffer(.3,24))      # centrado del botón
pris2=lambda p,a,b:cq.Workplane('XY',origin=(0,0,a)).polyline(p).close().extrude(b-a)
VM=2.35; MF=2.85                         # medio ancho del marco de acero: la lámina sobresale 0,25
def chapa(g,z0,z1):
    w=cq.Workplane('XY',origin=(0,0,z0)).polyline(list(g.exterior.simplify(.003).coords)[:-1]).close().extrude(z1-z0)
    for h in g.interiors: w=w.cut(cq.Workplane('XY',origin=(0,0,z0-1)).polyline(list(h.simplify(.003).coords)[:-1]).close().extrude(z1-z0+2))
    return w
def lamina(): return chapa(lamina2d(),0,TL).translate((XB,0,ZL))        # 17-7PH CH900 de 0,20, grabado químico
def boton():                   # 440C templado, macizo, torneado. Un tetón de 0,56 lo centra en la lámina; va pegado y siempre trabaja a compresión. La pestaña lo retiene dentro del patín aunque se despegue
    zb=XB,YB; z0=F.CT[1]-F.R-F.HUND; e=cq.Workplane('XY',origin=(*zb,z0+F.R)).sphere(F.R).intersect(cz(*zb,.75,z0-1,z0+.6)).union(cz(*zb,.75,z0+.2,ZQ-.3)).union(cz(*zb,.6,z0+.3,ZL))
    return e.union(cz(*zb,1.25,ZQ-.46,ZQ-.21).intersect(caja(XB-.95,XB+.95,-9,9,-20,20))).union(cz(*zb,.28,ZL-.1,ZL+TL)).clean()
CH=.8                          # chaflán del marco junto a la raíz de las patas: reparte la flexión
def marco(): return pris2([(-MX+CH,-MF),(MX,-MF),(MX,MF),(-MX+CH,MF),(-MX,MF-CH),(-MX,-MF+CH)],TL,TL+HM).cut(caja(-VX,VX,-VM,VM,0,9)).translate((XB,0,ZL))          # inoxidable, cortado por hilo; pegado a la lámina y a la placa
def brida(): 
    b=caja(CD,CD+CW,-YI+.1,YI-.1,TL,TL+.8)
    for y in(-YT,YT): b=b.cut(cz(CD+CX,y,.85,-1,3))
    return b.translate((XB,0,ZL))
def torn(l=2.): return cz(0,0,.8,-l,0).union(cz(0,0,1.5,0,1.)).cut(caja(-2,2,-.2,.2,.6,2))      # M1,6 x 2, DIN 84
def tornillos():
    o=None
    for y in(-YT,YT): w=torn().translate((XB+CD+CX,y,ZL+TL+.8)); o=w if o is None else o.union(w)
    return o.union(torn().translate(((FX0+FX1)/2,FYT,ZF_+TF+HG)))
def grapa(): return pris(lado(1),-YI+.1,YI-.1).cut(cz((FX0+FX1)/2,FYT,.85,-20,20))      # aprieta el circuito flexible contra el brazo
def placa(): return caja(XB-MX,XB+MX,-MY,MY,ZL+TL+HM,ZL+TL+HM+HPL)
def chip():
    z=ZL+TL+HM+HPL; w=caja(XB-1.5,XB+1.5,-1.625,1.625,z,z+1.06)
    for s in(-1,1): w=w.union(caja(XB-.5,XB+.5,*sorted((s*1.9,s*2.4)),z,z+.5))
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
    for s in(-1,1): c=c.cut(caja(3.2,X1+1,*sorted((s*(YI-.1),s*YS)),.8,6.6))      # dos ventanas atrás, para los talones con el brazo retraído
    return c.cut(caja(X0-1,X0+PF+1,FYC-2.3,FYC+2.3,ZT-1.8,ZT)).clean()          # paso del circuito flexible, y del micrófono al armar
TX=.3                          # cara de los resaltos
def cuerpo():                  # brazo con dos talones: giran con él y apoyan en los resaltos del techo a la bajada máxima
    P=[(TX+.02,6.3),(TX+1.4,5.8),(2.4,1.),(TX+.02,1.)]; Q=Polygon(F.rot(P,-F.TB)).convex_hull
    return brazo().union(pris(Q,-AN,AN).cut(caja(-20,20,-YI,YI,-20,20))).cut(cy(0,0,DP/2+.01,-9,9)).clean()
def partes(t,tubo=False):
    g=lambda w:w.rotate((0,0,0),(0,1,0),-math.degrees(t)); R,_=resorte3d(t,tubo); al=C(.70,.73,.76)
    o=dict(palp_chasis=(chasis(),al),palp_brazo=(g(cuerpo()),C(.85,.45,.10)),palp_lamina=(g(lamina()),C(.25,.28,.32)),palp_boton=(g(boton()),C(.75,.07,.12)),palp_marco=(g(marco()),C(.45,.5,.6)),palp_brida=(g(brida()),C(.36,.62,.45)),
      palp_grapa=(g(grapa()),C(.36,.62,.45)),palp_tornillos=(g(tornillos()),C(.2,.2,.22)),palp_flexible=(flex(t),C(.95,.62,.10)),palp_placa=(g(placa()),C(.05,.45,.2)),palp_sensor=(g(chip()),C(.1,.1,.12)),palp_perno=(perno(),C(.9,.91,.93)),palp_resorte=(R,C(.55,.1,.5)))
    return o
def eje_rollo(t):              # puntos del eje del alambre, para dibujar
    A,B,ta,tb=resorte(t); R=DM/2; vu=resorte3d(t,True)[1]*2*math.pi; o=[(A[0],-YR,A[1])]+[(R*math.cos(ta+vu*u),-YR+2*YR*u,R*math.sin(ta+vu*u)) for u in np.linspace(0,1,400)]+[(B[0],YR,B[1])]; return o
import flexible as FX
def tira(P,y0=FYC-FAN/2,y1=FYC+FAN/2,e=TF): return pris(__import__('shapely.geometry',fromlist=['x']).LineString(P).buffer(e/2,cap_style=2),y0,y1)
def flex(t):                   # circuito flexible: del sensor a la grapa (plano), lazo hasta el techo y tramo pegado al techo hasta la pared delantera
    a=F.rot([(XB+MX-.02,ZF_+TF/2)]+EJF[1:-1],t); L=FX.lazo(t); return tira([tuple(p) for p in a]+[tuple(p) for p in L]+[(X0-.45,ZT-TF/2-.02)])
def choques(ps):
    X={}
    for (i,(p,_)),(j,(k,_)) in itertools.combinations(ps.items(),2):
        A,B=(cq.Compound.makeCompound(w.vals()).BoundingBox() for w in(p,k))
        if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax: continue
        v=sum(z.Volume() for u in p.solids().vals() for w in k.solids().vals() for z in u.intersect(w).Solids())
        if v>2e-3: X[f'{i[5:]} / {j[5:]}']=round(v,3)
    return X
RHO=dict(palp_grapa=2.81e-3,palp_brazo=2.81e-3,palp_brida=2.81e-3,palp_lamina=7.8e-3,palp_boton=7.7e-3,palp_tornillos=7.9e-3,palp_placa=1.85e-3,palp_sensor=2.3e-3)
def masas():                   # brazo con lo que va fijo a él (gira) y, aparte, la plataforma y la punta
    ps=dict(palp_brazo=cuerpo(),palp_brida=brida(),palp_grapa=grapa(),palp_tornillos=tornillos()); m=mx=mz=J=0; rp=math.hypot(*F.CT)
    for n,w in ps.items():
        for v in w.solids().vals(): r=RHO[n]; k=v.Volume()*r; c=v.Center(); J+=cq.Shape.matrixOfInertia(v)[1][1]*r+k*(c.x**2+c.z**2); m+=k; mx+=k*c.x; mz+=k*c.z
    vol=lambda w:sum(v.Volume() for v in w.solids().vals()); g=lamina2d(); ring=g.intersection(box(-MX,-MY,MX,MY)).difference(box(-VX,-VY,VX,VY)).area*TL*7.8e-3; ara=g.intersection(box(-VX,-VY,VX,VY)).area*TL*7.8e-3
    pl=dict(marco=vol(marco())*7.8e-3,placa=vol(placa())*1.85e-3,sensor=vol(chip())*2.3e-3,adhesivo=.01,lamina=ring); bo=vol(boton())*7.7e-3
    return dict(brazo_g=m,xg=mx/m,zg=mz/m,J=J,Meq_g=J/rp**2,plataforma_mg={k:v*1e3 for k,v in pl.items()},mp_mg=sum(pl.values())*1e3+ara*.3e3,boton_mg=bo*1e3,mt_mg=bo*1e3+ara*.5e3)
def asoma_tornillos():         # lo que los tornillos salen por debajo del brazo, mm3
    return sum(v.Volume() for v in tornillos().cut(pris(O.union(O.buffer(0)).union(box(-40,ZF+1.2,20,30)),-9,9)).solids().vals()),{round(float(x-XB),2):round(float(z-O.intersection(box(x-.8,-40,x+.8,30)).bounds[1]),2) for x,z in((XB+CD+CX,ZL+TL+.8-2.),((FX0+FX1)/2,ZF_+TF+HG-2.))}
if __name__=='__main__':
    M=masas(); print(M); json.dump(M,open(D+'/masas.json','w'),indent=1)
    for n,w in dict(brazo=cuerpo(),lamina=lamina(),boton=boton(),brida=brida(),marco=marco(),chasis=chasis()).items():
        s=w.solids().vals(); b=w.val().BoundingBox(); print(n,'sólidos',len(s),'válido',w.val().isValid(),'vol',round(sum(v.Volume() for v in s),2),'caja',[round(v,2) for v in(b.xlen,b.ylen,b.zlen)])
    for nom,t in(('retraído',F.TR),('3 mm',F.giro(3)),('10 mm',F.giro(10)),('tope de bajada',F.TB)):
        ps=partes(t,True); print(nom,'choques mm3:',choques(ps) or 'ninguno','abajo del brazo z=%.2f (cara %.2f)'%(min(ps[k][0].val().BoundingBox(1e-4).zmin for k in('palp_brazo','palp_boton')),Z0),'vueltas %.2f'%resorte3d(t,True)[1])
