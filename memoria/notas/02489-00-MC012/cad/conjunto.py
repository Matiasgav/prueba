"""Conjunto montado y con colores, ejes del balancín (pivote en el origen, golpe hacia -Z). Escribe conjunto_reposo.step conjunto_golpe_3mm.step y conjunto_golpe_10mm.step.
El solenoide es el modelo propio de ledex_195203.py. Chasis 7075 de una pieza, de 14 x 14, con una sola placa electrónica. El mismo bloque sigue hacia adelante con el alojamiento del palpador de la MC013 (palpador_mc013/, leído de su STEP) y, en la pared entre los dos, el micrófono, sobre el mismo cable plano. Cables y cuña, esquemáticos.
La carcasa plástica está en pausa: carcasa() es la del chasis anterior, de 13,1 x 13,7 y sin palpador, y no se monta."""
import os,sys,math,itertools,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,D+'/..']; import resorte as S, ledex_195203 as L
C=cq.Color; V=cq.Vector; caja=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e))
punta=lambda q:5.8*math.cos(math.radians(87+q))-1.5
EJ=5.3; QF=-30.95; XB=punta(QF)+.5-13.6; R=S.D/2; YR=1.6; pf=(S.FX,S.FY-1.5)
def resorte(q,g=0):          # g: grados que se abre (+) o se baja (-) la pata del chasis, para el montaje
    PT=S.patas(q); n=S.vueltas(q); (bx,bz)=PT[0][0]; a0=math.atan2(bz,bx)
    h=cq.Wire.makeHelix(2*YR/n,2*YR,R,lefthand=True); loc=cq.Plane(origin=(0,YR,0),xDir=(math.cos(a0),0,math.sin(a0)),normal=(0,-1,0)).location
    o=[cq.Workplane('XZ').center(R,0).circle(S.d/2).sweep(cq.Workplane(obj=h),isFrenet=True).val().moved(loc)]
    (a,u,_),(b,w,c)=PT; o+=[cq.Solid.makeCylinder(S.d/2,S.LF,V(a[0],YR,a[1]),V(u[0],0,u[1])),cq.Solid.makeCylinder(S.d/2,S.LP,V(b[0],-YR,b[1]),V(w[0],0,w[1])),   # pata del chasis y pata del balancín, las dos con la punta doblada hacia afuera
        cq.Workplane('XY',origin=(a[0]+S.LF*u[0],YR,a[1]+S.LF*u[1])).sphere(S.d/2).val(),cq.Solid.makeCylinder(S.d/2,S.TC,V(a[0]+S.LF*u[0],YR,a[1]+S.LF*u[1]),V(0,1,0)),
        cq.Workplane('XY',origin=(c[0],-YR,c[1])).sphere(S.d/2).val(),cq.Solid.makeCylinder(S.d/2,2+S.TM-YR,V(c[0],-YR,c[1]),V(0,-1,0))]
    for i in(1,3,4): o[i]=o[i].rotate(V(0,0,0),V(0,1,0),g)
    return cq.Workplane(obj=cq.Compound.makeCompound(o))
XR=XB-26.67; XT=XR-10.95; XF=28.4;
XP=punta(33.367); XL=-1.8; LIM=-2*math.degrees(math.atan(-XL/1.5))      # XP: pared donde apoya la punta en reposo; XL: borde del piso que frena el brazo si se lo fuerza
XE=-2.7; HP=(-3.2,.38,.8); GP=(-3.85,.7,.6); GE=(-2.6,-3.85,-.1,.45); YG=2.; PT2=(-43.5,.3)      # XE: frente del escalón; HP: agujero de Ø1,6, desde el lado ciego, por donde pasa la pata del resorte (x, z, radio); GP: agujero donde queda la punta doblada, detrás de una pared; GE: ranura baja por donde entra, desde el lado de la placa; YG: cara de esa pared; PT2: perno de la tapa
YE=(-6.,6.); YT=(-6.,6.)                      # eje de 1,5 x 12 y perno de la tapa de 2 x 12 (DIN 6325), entran por +Y, el lado de la pared del robot
cx=lambda x,r,l:cq.Workplane('YZ',origin=(x,0,EJ)).circle(r).extrude(l); cy=lambda x,z,r,y0,y1:cq.Workplane('XZ',origin=(x,y1,z)).circle(r).extrude(y1-y0)
YA,YB,ZT=-7.,7.,12.5              # costados y cara de arriba del chasis: 14 x 14, como el palpador
GA=((-41,-32),(-27,-14),(-6,6),(9,20)); GB=((-37,-27),(-22,-8))      # ganchos de la carcasa: tramos en x del costado ciego y del costado de la placa
def chasis():                  # bloque 7075 de una pieza
    c=caja(XT,XF,YA,YB,-1.5,ZT).cut(cx(XT-1,6.65,XB-XT+1)).cut(cx(XB-1,4.8,7.4)).cut(cx(XB,1.1,9))                              # agujero del solenoide, desde atrás
    c=c.cut(caja(XT-1,XB,-3,3,5,20)).cut(caja(XT-1,XB,-3,3,-9,5)).cut(caja(XR+2,XB-1.6,-9,9,EJ-3,EJ+3)).cut(caja(XT-1,XB,-9,-5,EJ-1.6,EJ+1.6))      # ventanas donde el solenoide queda casi a ras
    c=c.cut(caja(XP,19.1,-4.3,4.3,-9,20).cut(caja(-9,XL,-5,5,-9,-.7)).cut(caja(-9,XE,-5,5,-9,2.2)))                             # ventana del balancín, con el piso y el escalón
    c=c.cut(cy(*HP,-9,YG)).cut(cy(*GP,1.2,9)).cut(cy(GE[0],GE[2],GE[3],1.2,9)).cut(cy(GE[1],GE[2],GE[3],1.2,9)).cut(caja(GE[1],GE[0],1.2,9,GE[2]-GE[3],GE[2]+GE[3])).cut(cy(0,0,.75,YE[0]-.1,9)).cut(cy(0,0,.5,-9,0)).cut(cy(*PT2,1.,YT[0]-.1,9)).cut(cy(*PT2,.6,-9,0))   # atrás de cada perno, un agujero más chico para sacarlo
    c=c.cut(sector(2.05,6.7,.3,4,9).cut(caja(-20,-4.75,3,9,4.2,20)).cut(sector(6.4,9,.3,3,9.5).intersect(caja(-20,-3.5,3,9,0,20)))).cut(pcb(.1)).cut(caja(-10.7,27.4,YP-.1,9,11.1,20)).cut(caja(-5.75,-4.9,YP-.2,YP+.1,EJ-1.4,EJ+1.4))      # ventana de las bobinas y asiento de la placa
    c=c.cut(caja(20.5,27.45,1.9,9,.05,20).cut(caja(24.85,31,0,9,-9,2.55)))                  # bolsillo de los componentes altos, adelante de la ventana del balancín
    c=c.cut(caja(XT-1,-10.4,5.85,9,8.3,20)).cut(caja(XR-3.6,XR,2,9,EJ+2.6,EJ+5.2))      # canal de cables; subida de los cables del solenoide
    q=palpador('retraido',True).intersect(caja(XF,99,-9,9,-9,20)); c=c.union(q).cut(caja(XF,XF+6,-YS,YS,-9,ZT-1).edges('|Z and <X').fillet(1.5)).cut(bolsillo())      # el alojamiento del palpador sigue en el mismo bloque; sin su pared delantera
    for x,z in TOR: c=c.cut(cy(x,z,.6,YP+EP-3.4,9))                                     # M1,2 roscado, para los tornillos de la placa
    return c.clean()
EC,HC=.8,.05                   # carcasa: pared y huelgo
def carcasa():                 # solo el perímetro: entra desde el lado del golpe. Abajo, un labio que hace tope; arriba, ganchos rectos que se traban sobre el chasis
    e=EC+HC; o=caja(XT-e,XF+e,YA-e,YB+e,-1.6,12.4).edges('|Z').fillet(.5).cut(caja(XT-HC,XF+HC,YA-HC,YB+HC,-9,20))
    o=o.union(caja(XT-e+.3,XF+e-.3,YA-e+.3,YB+e-.3,-1.6,-1.1).cut(caja(XT+1,XF-1,YA+1,YB-1,-9,9)).cut(caja(XT-HC,XT+2,-3.4,3.4,-9,9)).cut(caja(-6.1,4.1,YA-HC,YB+HC,-9,9)))
    for x0,x1 in GA: o=o.union(caja(x0,x1,YA-HC-.1,YA+1.,ZT+HC,12.4))
    for x0,x1 in GB: o=o.union(caja(x0,x1,YB-.95,YB+HC+.1,8.35,9.15))                            # sobre el piso del canal de cables
    return o.cut(caja(XT-3,XT,5.75,YB+HC,8.25,20)).cut(caja(XF,XF+3,5.4,YB+HC,2.6,20)).clean()      # salidas de los 4 cables, atrás, y del cable plano, adelante: abiertas arriba para no enhebrarlos
YP=4.7; EP=.8                  # sensor inductivo: cara de la placa a 0,7 mm del costado del balancín; placa de 6 capas y 0,8 mm (inductivo/placa)
TOR=((26.1,1.05),(-9.4,11.05)); BMAX=143.      # tornillos de la placa, M1,2 x 3 DIN 84, donde el chasis es macizo hasta y=2,1; BMAX: radial donde termina la bobina 2
def sector(r0,r1,m,y0,y1):     # arcos concéntricos con el eje, y rectas paralelas a las radiales de 0 y BMAX, a distancia m
    p=lambda r,t:(r*math.cos(math.radians(t)),r*math.sin(math.radians(t))); g=lambda r:math.degrees(math.asin(m/r)); a,b=-g(r1),BMAX+g(r1); c,d=-g(r0),BMAX+g(r0)
    return cq.Workplane('XZ',origin=(0,y1,0)).moveTo(*p(r1,a)).threePointArc(p(r1,70),p(r1,b)).lineTo(*p(r0,d)).threePointArc(p(r0,70),p(r0,c)).close().extrude(y1-y0)
PV=[((-10.6,12.35),1.25),((27.3,12.35),1.),((27.3,-.3),1.5),((15.,-.3),None),(None,0),(None,.35),((-5.3,7.45),1.),((-10.6,7.45),.6)]   # vértices del contorno (x, z) y radio de cada uno; los None salen de la radial de BMAX. Atrás llega al cuerpo del solenoide, por encima de su nariz
def pcb(h=0.):                 # placa: rectángulo redondeado con un tornillo en cada punta, rebajado atrás por la nariz del solenoide y con un hueco concéntrico con el eje; h: huelgo del asiento
    y1=YP+EP if not h else 9; t=math.radians(BMAX); u=(math.cos(t),math.sin(t)); n=(-u[1],u[0]); m=.3; k=(-.3-m*n[1])/u[1]; r=6.6
    V=[p for p,_ in PV]; V[4]=(k*u[0]+m*n[0],-.3); V[5]=(r*u[0]+m*n[0],r*u[1]+m*n[1]); N=len(V); W=[]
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
def comp(f):                   # componentes de la placa: nombre: (valor, x, z, medio ancho, medio alto, altura, patas, capa)
    o=None
    for n,(_,x,z,a,b,h,_,l) in COMP.items():
        if f(n): c=caja(x-a,x+a,*((YP+EP,YP+EP+h) if l==6 else (YP-h,YP)),z-b,z+b); o=c if o is None else o.union(c)
    return o
def sensor(): return comp(lambda n:n[0] in 'UYLD')      # chips, reloj, bobina de la fuente y protección
def placa(): return pcb().union(comp(lambda n:n[0] in 'CR')).clean()
DX=.7; PM=(XF-22.5-DX,0,0); XC=XF-.35; TF,FY0,FY1,ZR=.12,-2.1,.9,11.42; MIC=(3.5,2.65,.98); ZM=.2; ZFA,ZFB=2.6,7.2; YM=-1.1      # palpador, corrido desde donde lo ubica la MC013, y DX más cerca porque comparte el bloque y no lleva pared delantera propia; cable plano: plano, espesor, ancho y altura del techo; micrófono T5838: ancho, alto, espesor y altura; franja que va a la placa; centro del micrófono, corrido para dejar pared contra el bolsillo de la placa
def tira(P,plano): 
    from shapely.geometry import LineString; return list(LineString(P).buffer(TF/2,cap_style=2).exterior.coords)[:-1]
arco=lambda c,r,a,b:[(c[0]+r*math.cos(math.radians(a+(b-a)*i/10)),c[1]+r*math.sin(math.radians(a+(b-a)*i/10))) for i in range(11)]
def union():                   # cable plano: del techo del palpador baja por la ranura hasta el micrófono, y un ramal dobla hacia la placa
    r=.6; v=tira([(XF+.45,ZR)]+arco((XC+r,ZR-r),r,90,180)+[(XC,ZM)],0); r=.75; y=YP+EP+TF/2+.01; h=tira([(XC,FY1-.1)]+arco((XC-r,y-r),r,0,90)+[(25.9,y)],0); m=YM
    a=cq.Workplane('XZ',origin=(0,FY1,0)).polyline(v).close().extrude(FY1-FY0).union(cq.Workplane('XY',origin=(0,0,ZFA)).polyline(h).close().extrude(ZFB-ZFA))
    return a.union(caja(XC-TF/2,XC+TF/2,m-MIC[0]/2,m+MIC[0]/2,ZM,ZM+MIC[1])).cut(cq.Workplane('YZ',origin=(XC-1,m,ZM+.45)).circle(.4).extrude(3))
def microfono(): m=YM; return caja(XC-TF/2-MIC[2],XC-TF/2,m-MIC[0]/2,m+MIC[0]/2,ZM,ZM+MIC[1])
YS=5.32                        # medio ancho del alojamiento del palpador (MC013)
def bolsillo():                # ranura del micrófono y del cable plano, en la pared entre los dos alojamientos. Se fresa desde arriba con fresa de 2 (piso debajo del micrófono) y, desde el costado de la placa, la ventana del ramal
    m=YM; x=XC-TF/2-MIC[2]-.2; y=MIC[0]/2+.45
    a=caja(x,XF+1.6,m-y,m+y,ZM-.1,20).edges('|Z').fillet(1.)
    return a.union(caja(XC-1,XF+1.2,FY1,9,ZFA-.36,ZFB+.36).edges('|Y').fillet(1.))
def palpador(d,solo_chasis=False):      # piezas del palpador, del STEP de la MC013: retraído, a 3 mm y a 10 mm. Su chasis ya es parte de chasis()
    A=cq.Assembly.importStep(f'{D}/palpador_mc013/palpador_{d}.step'); o={}
    for c in A.children: o[c.name]=(cq.Workplane(obj=c.toCompound().moved(cq.Location(V(*PM)))),c.color or dict(palp_tornillos=C(.2,.2,.22),palp_sensor=C(.1,.1,.12)).get(c.name,C(.55,.1,.5)))
    h=o.pop('palp_chasis')[0]
    if solo_chasis: return h
    f,c=o['palp_flexible']; o['palp_flexible']=(f.cut(caja(XF-3,XF+.45,-9,9,-9,20)),c)      # sigue en union()
    return o
def tapa():                    # taco 7075 de 13,2: encierra solenoide y émbolo; ranura para los cables del solenoide
    return cx(XT,6.6,XR-XT-.05).cut(cx(XT+1,2.7,20)).cut(cy(*PT2,1.,-9,9)).cut(caja(XR-3.6,XR+1,2,9,EJ+2.6,EJ+5.2)).clean()
def conjunto(qg,d):
    q=math.radians(qg); cu,em,_=(p.translate((XB,0,EJ)) for p in L.partes(13.6,max(0,punta(QF)+.5-punta(qg))))
    bal=cq.importers.importStep(D+'/02489-00-M12202_modificado.step').rotate((0,0,0),(0,1,0),-qg); ac=C(.90,.91,.93); al=C(.70,.73,.76)
    cab=caja(XR-2.6,XR-.02,2.6,3.7,EJ+3.95,EJ+5.05).union(caja(XR-2.6,XR-1.5,2.6,6.95,EJ+3.95,EJ+5.05)).union(caja(XR-2.6,XR+1,5.9,6.95,EJ+3.3,EJ+5.05)).union(caja(XR-2.6,-8.2,6.12,6.95,EJ+3.3,EJ+4.35)); y=cy      # cables del solenoide, esquemáticos
    return dict(solenoide_cuerpo=(cu,C(.42,.47,.53)),solenoide_embolo=(em,C(.80,.83,.86)),solenoide_cables=(cab,C(.12,.12,.13)),balancin=(bal,C(.04,.31,.54)),resorte=(resorte(q),C(.76,.07,.12)),
     eje=(y(0,0,.75,*YE),ac),perno_tapa=(y(*PT2,1.,*YT),ac),tapa=(tapa(),C(.55,.58,.62)),chasis=(chasis(),al),sensor=(sensor(),C(.1,.1,.12)),placa_sensor=(placa(),C(.05,.45,.2)),tornillos=(tornillos(),ac),cable_plano=(union(),C(.95,.62,.10)),microfono=(microfono(),C(.85,.85,.88)),cuna=(caja(4,64,-13,13,-1.5-d-6,-1.5-d),C(.77,.64,.35)))
if __name__=='__main__':
    for nom,qg,d,pa in(c_ for c_ in (('conjunto_reposo',33.367,3,'retraido'),('conjunto_golpe_3mm',-.819,3,'3mm'),('conjunto_golpe_10mm',-30.95,10,'10mm')) if not os.environ.get('SOLO') or c_[3]==os.environ['SOLO']):
        ps={**conjunto(qg,d),**{k:v for k,v in palpador(pa).items()}}; a=cq.Assembly(name=nom)
        for n,(p,c) in ps.items(): a.add(p,name=n,color=c)
        a.export(f'{D}/{nom}.step'); s=cq.importers.importStep(f'{D}/{nom}.step'); t=open(f'{D}/{nom}.step').read()
        print(nom,'sólidos',len(s.solids().vals()),'válidos',all(v.isValid() for v in s.solids().vals()),'colores',t.count('COLOUR_RGB'),'MB',round(len(t)/1e6,2),'nombres',all(n in t for n in ps))
        X={}
        for (i,(p,_)),(j,(k,_)) in itertools.combinations(ps.items(),2):
            if i[:5]==j[:5]=='palp_': continue      # las piezas del palpador entre sí se revisan en la MC013
            A,B=(cq.Compound.makeCompound(w.vals()).BoundingBox() for w in(p,k))
            if A.xmin>B.xmax or B.xmin>A.xmax or A.ymin>B.ymax or B.ymin>A.ymax or A.zmin>B.zmax or B.zmin>A.zmax: continue
            v=sum(z.Volume() for u in p.solids().vals() for w in k.solids().vals() for z in u.intersect(w).Solids())
            if v>1e-3: X[f'{i} / {j}']=round(v,4)
        print('  choques mm3:',X or 'ninguno'); 
        if len(sys.argv)>1:      # para las figuras: entero y cortado por el plano medio
            a.export(f'{sys.argv[1]}/{nom}.glb',tolerance=.03,angularTolerance=.2); b=cq.Assembly(name=nom)
            for n,(p,c) in ps.items(): b.add(p.intersect(caja(-60,30,0,9,-9,20)) if n in('chasis','tapa') else p,name=n,color=c)
            b.export(f'{sys.argv[1]}/{nom}_corte.glb',tolerance=.03,angularTolerance=.2)
