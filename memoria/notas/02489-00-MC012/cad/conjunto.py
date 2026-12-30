"""Conjunto montado y con colores, ejes del balancín (pivote en el origen, golpe hacia -Z). Escribe conjunto_reposo.step conjunto_golpe_3mm.step y conjunto_golpe_10mm.step.
El solenoide es el modelo propio de ledex_195203.py. Chasis 7075 entero de 14 x 14 x 77,1 mm: el eje y el perno de la tapa entran de costado y los encierra la pared del robot (ver retencion.py). Cables y cuña, esquemáticos."""
import os,sys,math,itertools,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,D+'/..']; import resorte as S, ledex_195203 as L
C=cq.Color; V=cq.Vector; caja=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e))
punta=lambda q:5.8*math.cos(math.radians(87+q))-1.5
EJ=5.3; QF=-30.95; XB=punta(QF)+.5-13.6; R=S.D/2; YR=1.6; pf=(S.FX,S.FY-1.5)
def resorte(q):
    PT=S.patas(q); n=S.vueltas(q); (bx,bz)=PT[0][0]; a0=math.atan2(bz,bx)
    h=cq.Wire.makeHelix(2*YR/n,2*YR,R,lefthand=True); loc=cq.Plane(origin=(0,YR,0),xDir=(math.cos(a0),0,math.sin(a0)),normal=(0,-1,0)).location
    o=[cq.Workplane('XZ').center(R,0).circle(S.d/2).sweep(cq.Workplane(obj=h),isFrenet=True).val().moved(loc)]
    (a,u,_),(b,w,c)=PT; o+=[cq.Solid.makeCylinder(S.d/2,S.LF,V(a[0],YR,a[1]),V(u[0],0,u[1])),cq.Solid.makeCylinder(S.d/2,S.LP,V(b[0],-YR,b[1]),V(w[0],0,w[1])),   # pata recta y pata con punta doblada
        cq.Workplane('XY',origin=(c[0],-YR,c[1])).sphere(S.d/2).val(),cq.Solid.makeCylinder(S.d/2,2+S.TM-YR,V(c[0],-YR,c[1]),V(0,-1,0))]
    return cq.Workplane(obj=cq.Compound.makeCompound(o))
XR=XB-26.67; XT=XR-16.57; XF=22.5;
XP=punta(33.367); XL=-1.8; LIM=-2*math.degrees(math.atan(-XL/1.5))      # XP: pared donde apoya la punta en reposo; XL: borde del piso que frena el brazo si se lo fuerza
XE=-2.7; HP=(-3.2,.38,.8); PT2=(-43.5,9.7)      # XE: frente del escalón; HP: agujero de Ø1,6 donde engancha la pata recta del resorte (x, z, radio); PT2: perno de la tapa
YE=(-6.,6.); YT=(-6.,6.)                      # eje de 1,5 x 12 y perno de la tapa de 2 x 12 (DIN 6325), entran por +Y, el lado de la pared del robot
cx=lambda x,r,l:cq.Workplane('YZ',origin=(x,0,EJ)).circle(r).extrude(l); cy=lambda x,z,r,y0,y1:cq.Workplane('XZ',origin=(x,y1,z)).circle(r).extrude(y1-y0)
def chasis():                  # prisma 7075 entero de 14 x 14
    c=caja(XT,XF,-7,7,-1.5,12.5).cut(cx(XT-1,6.65,XB-XT+1)).cut(cx(XB-1,4.8,7.4)).cut(cx(XB,1.1,9))                              # agujero del solenoide, desde atrás
    c=c.cut(caja(XR+2,XB-1.6,-3,3,5,20)).cut(caja(XT-1,XB,-3,3,-9,5)).cut(caja(XR+2,XB-1.6,-9,9,EJ-3,EJ+3))                    # ventanas; la de abajo llega hasta atrás
    c=c.cut(caja(XP,19.1,-4.3,4.3,-9,20).cut(caja(-9,XL,-5,5,-9,-.7)).cut(caja(-9,XE,-5,5,-9,2.2)))                             # ventana del balancín, con el piso y el escalón
    c=c.cut(cy(*HP,.4,9)).cut(cy(0,0,.75,YE[0]-.1,9)).cut(cy(0,0,.5,-9,0)).cut(cy(*PT2,1.,YT[0]-.1,9)).cut(cy(*PT2,.6,-9,0))   # atrás de cada perno, un agujero más chico para sacarlo
    c=c.cut(sector(2.05,6.7,.3,4,9).cut(caja(-20,-4.75,3,9,4.2,20)).cut(sector(6.4,9,.3,3,9.5).intersect(caja(-20,-3.5,3,9,0,20)))).cut(pcb(.1)).cut(caja(XT-1,6.5,6.1,9,8.35,9.35))   # ventana de las bobinas, asiento de la placa y canal de cables, por arriba para no pasar detrás de las bobinas
    c=c.cut(caja(XT+3.33,XT+5.83,5,9,8.35,9.35))                                             # los cables del sensor bajan del canal a la tapa
    for x,z in TOR: c=c.cut(cy(x,z,.6,YP+EP-3.4,9))                                     # M1,2 roscado, para los tornillos de la placa
    return c.clean()
YP=4.7; EP=.8                  # sensor inductivo: cara de la placa a 0,7 mm del costado del balancín; placa de 6 capas y 0,8 mm (inductivo/placa)
TOR=((20.4,5.2),(-5.7,10.55)); BMAX=143.      # tornillos de la placa, M1,2 x 3 DIN 84, donde el chasis es macizo hasta y=2,1; BMAX: radial donde termina la bobina 2
def sector(r0,r1,m,y0,y1):     # arcos concéntricos con el eje, y rectas paralelas a las radiales de 0 y BMAX, a distancia m
    p=lambda r,t:(r*math.cos(math.radians(t)),r*math.sin(math.radians(t))); g=lambda r:math.degrees(math.asin(m/r)); a,b=-g(r1),BMAX+g(r1); c,d=-g(r0),BMAX+g(r0)
    return cq.Workplane('XZ',origin=(0,y1,0)).moveTo(*p(r1,a)).threePointArc(p(r1,70),p(r1,b)).lineTo(*p(r0,d)).threePointArc(p(r0,70),p(r0,c)).close().extrude(y1-y0)
PV=[(None,1.3),((21.7,10.4),2.),((21.7,-.3),2.),((15.,-.3),None),(None,0),(None,.35),((-4.2,5.2),1.6)]   # vértices del contorno (x, z) y radio de cada uno; los None se calculan: el del tornillo de atrás y los de la radial de BMAX
def pcb(h=0.):                 # placa: una sola forma de cuña redondeada, con los tornillos en las puntas y un hueco concéntrico con el eje; h: huelgo del asiento
    y1=YP+EP if not h else 9; t=math.radians(BMAX); u=(math.cos(t),math.sin(t)); n=(-u[1],u[0]); m=.3; k=(-.3-m*n[1])/u[1]; r=6.6
    V=[p for p,_ in PV]; V[4]=(k*u[0]+m*n[0],-.3); V[5]=(r*u[0]+m*n[0],r*u[1]+m*n[1]); N=len(V); W=[]
    def tan(p,s_):             # dirección de la tangente desde p al círculo de radio 1,3 del tornillo de atrás
        x,z=TOR[1]; L=math.dist(p,(x,z)); a=math.atan2(z-p[1],x-p[0])+s_*math.asin(1.3/L); return math.cos(a),math.sin(a)
    (a1,b1),(a2,b2)=tan(V[1],-1),tan(V[6],1); (x1,z1),(x2,z2)=V[1],V[6]; k=((x2-x1)*b2-(z2-z1)*a2)/(a1*b2-b1*a2); V[0]=(x1+k*a1,z1+k*b1)
    for i in range(N):         # corre cada lado h hacia afuera
        a,b,c=V[i-1],V[i],V[(i+1)%N]; d1,d2=[((q[0]-p[0])/math.dist(p,q),(q[1]-p[1])/math.dist(p,q)) for p,q in((a,b),(b,c))]; e=h/(1+d1[0]*d2[0]+d1[1]*d2[1]); W.append((b[0]-e*(d1[1]+d2[1]),b[1]+e*(d1[0]+d2[0])))
    o=cq.Workplane('XZ',origin=(0,y1,0)).polyline(W).close().extrude(y1-YP); q=lambda p:min(o.edges('|Y').vals(),key=lambda e:math.hypot(e.Center().x-p[0],e.Center().z-p[1]))
    for i in range(N):
        if PV[i][1]: o=o.newObject([q(W[i])]).fillet(PV[i][1]+(h if i!=6 else -h))
    o=o.cut(cy(0,0,2.1-h,0,9.5))
    if not h:
        for p in((2.08,-.3),(2.08*u[0]+m*n[0],2.08*u[1]+m*n[1])): o=o.newObject([q(p)]).fillet(.3)
        for x,z in TOR: o=o.cut(cy(x,z,.65,0,9))
    return o.clean()
def tornillos():               # M1,2 x 3, cabeza cilíndrica ranurada DIN 84: 2,3 x 0,8
    o=None
    for x,z in TOR: w=cy(x,z,.6,YP+EP-3,YP+EP).union(cy(x,z,1.15,YP+EP,YP+EP+.8)).cut(caja(x-2,x+2,YP+EP+.5,9,z-.15,z+.15)); o=w if o is None else o.union(w)
    return o
sys.path.insert(1,D+'/inductivo'); from placa_datos import P as COMP
def comp(f):                   # componentes de la placa: nombre: (valor, x, z, medio ancho, medio alto, altura, patas)
    o=None
    for n,(_,x,z,a,b,h,_) in COMP.items():
        if f(n): c=caja(x-a,x+a,YP+EP,YP+EP+h,z-b,z+b); o=c if o is None else o.union(c)
    return o
def sensor(): return comp(lambda n:n[0] in 'UY')      # LDC1612, microcontrolador y reloj de 40 MHz
def placa(): return pcb().union(comp(lambda n:n[0] in 'CR')).clean()
XA=XT+2.33; XW=XA+EP+2.7; ZL=(8.35,9.35)      # cara de atrás de la placa de potencia; fin del bolsillo; altura del canal de cables
def tapa():                    # taco 7075 de 13,2 de una pieza: adelante macizo, con el tope del émbolo y el perno; atrás, un bolsillo abierto hacia abajo donde entra la placa de potencia. Dentro del chasis la placa no puede salir
    b=lambda x0,x1,r:cx(x0,r,x1-x0).union(caja(x0,x1,-r,r,-9,EJ))
    t=cx(XT,6.6,XR-XT-.05).cut(cx(XW+.8,2.7,20)).cut(cy(*PT2,1.,-9,9)).cut(b(XT+.8,XA+EP,5.95)).cut(b(XT+.8,XW,5.55))
    return t.cut(caja(XT-1,XR+1,-1.6,1.6,-9,EJ-4.2)).cut(caja(XT-1,XT+1,-2.5,2.5,-9,EJ-3.5)).cut(caja(XA+EP+.2,XW,4,7,*ZL)).clean()      # cables del solenoide, por abajo; salida de los 4 cables; entrada de los 7 cables del sensor
from potencia_datos import P as POT, RB
def potencia():                # placa de potencia con sus componentes: cara A hacia atrás, cara B hacia el solenoide; u = -y, v = z - EJ
    o=cx(XA,RB,EP)
    for n,(_,u,v,a,b,h,_,l) in POT.items():
        if n[0] in 'UCRLD': x=(XA-h,XA) if l==6 else (XA+EP,XA+EP+h); o=o.union(caja(*x,-u-a,-u+a,EJ+v-b,EJ+v+b))
    return o.clean()
def pared(): return caja(XT-3,XF+3,7,10,-4,15)      # pared del robot, para las pruebas de encierro
def conjunto(qg,d):
    q=math.radians(qg); cu,em,_=(p.translate((XB,0,EJ)) for p in L.partes(13.6,max(0,punta(QF)+.5-punta(qg))))
    bal=cq.importers.importStep(D+'/02489-00-M12202_modificado.step').rotate((0,0,0),(0,1,0),-qg); ac=C(.90,.91,.93); al=C(.70,.73,.76)
    cab=cq.Workplane('YZ',origin=(XW,0,EJ)).pushPoints([(-.8,-4.9),(.8,-4.9)]).circle(.6).extrude(XR-XW); y=cy      # los cables siguen sueltos hasta la placa de potencia
    return dict(solenoide_cuerpo=(cu,C(.42,.47,.53)),solenoide_embolo=(em,C(.80,.83,.86)),solenoide_cables=(cab,C(.12,.12,.13)),balancin=(bal,C(.04,.31,.54)),resorte=(resorte(q),C(.76,.07,.12)),
     eje=(y(0,0,.75,*YE),ac),perno_tapa=(y(*PT2,1.,*YT),ac),tapa=(tapa(),C(.36,.62,.45)),placa_potencia=(potencia(),C(.05,.45,.2)),chasis=(chasis(),al),sensor=(sensor(),C(.1,.1,.12)),placa_sensor=(placa(),C(.05,.45,.2)),tornillos=(tornillos(),ac),cuna=(caja(4,30,-13,13,-1.5-d-6,-1.5-d),C(.77,.64,.35)))
if __name__=='__main__':
    for nom,qg,d in(('conjunto_reposo',33.367,3),('conjunto_golpe_3mm',-.819,3),('conjunto_golpe_10mm',-30.95,10)):
        ps=conjunto(qg,d); a=cq.Assembly(name=nom)
        for n,(p,c) in ps.items(): a.add(p,name=n,color=c)
        a.export(f'{D}/{nom}.step'); s=cq.importers.importStep(f'{D}/{nom}.step'); t=open(f'{D}/{nom}.step').read()
        print(nom,'sólidos',len(s.solids().vals()),'válidos',all(v.isValid() for v in s.solids().vals()),'colores',t.count('COLOUR_RGB'),'MB',round(len(t)/1e6,2),'nombres',all(n in t for n in ps))
        X={}
        for (i,(p,_)),(j,(k,_)) in itertools.combinations(ps.items(),2):
            A,B=(cq.Compound.makeCompound(w.vals()).BoundingBox() for w in(p,k))
            if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax: continue
            v=sum(z.Volume() for u in p.solids().vals() for w in k.solids().vals() for z in u.intersect(w).Solids())
            if v>1e-3: X[f'{i} / {j}']=round(v,4)
        print('  choques mm3:',X or 'ninguno'); 
        if len(sys.argv)>1:      # para las figuras: entero y cortado por el plano medio
            a.export(f'{sys.argv[1]}/{nom}.glb',tolerance=.03,angularTolerance=.2); b=cq.Assembly(name=nom)
            for n,(p,c) in ps.items(): b.add(p.intersect(caja(-60,30,0,9,-9,20)) if n in('chasis','tapa') else p,name=n,color=c)
            b.export(f'{sys.argv[1]}/{nom}_corte.glb',tolerance=.03,angularTolerance=.2)
