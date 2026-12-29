"""Conjunto montado y con colores, ejes del balancín (pivote en el origen, golpe hacia -Z). Escribe conjunto_reposo.step conjunto_golpe_3mm.step y conjunto_golpe_10mm.step.
El solenoide es el modelo propio de ledex_195203.py. Chasis 7075 entero de 14 x 14 mm: el eje y el perno de la tapa entran de costado y los encierra la pared del robot (ver retencion.py). Cables y cuña, esquemáticos."""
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
XR=XB-26.67; XT=XR-10.95; XF=21.;
XP=punta(33.367); XL=-1.8; LIM=-2*math.degrees(math.atan(-XL/1.5))      # XP: pared donde apoya la punta en reposo; XL: borde del piso que frena el brazo si se lo fuerza
XE=-2.7; HP=(-3.2,.38,.8); PT2=(-43.5,9.7)      # XE: frente del escalón; HP: agujero de Ø1,6 donde engancha la pata recta del resorte (x, z, radio); PT2: perno de la tapa
YE=(-6.,6.); YT=(-5.7,6.3)                      # eje de 1,5 x 12 y perno de la tapa de 2 x 12 (DIN 6325), entran por +Y, el lado de la pared del robot
cx=lambda x,r,l:cq.Workplane('YZ',origin=(x,0,EJ)).circle(r).extrude(l); cy=lambda x,z,r,y0,y1:cq.Workplane('XZ',origin=(x,y1,z)).circle(r).extrude(y1-y0)
def chasis():                  # prisma 7075 entero de 14 x 14
    c=caja(XT,XF,-7,7,-1.5,12.5).cut(cx(XT-1,6.65,XB-XT+1)).cut(cx(XB-1,4.8,7.4)).cut(cx(XB,1.1,9))                              # agujero del solenoide, desde atrás
    c=c.cut(caja(XR+2,XB-1.6,-3,3,5,20)).cut(caja(XT-1,XB,-3,3,-9,5)).cut(caja(XR+2,XB-1.6,-9,9,EJ-3,EJ+3))                    # ventanas; la de abajo llega hasta atrás
    c=c.cut(caja(XP,19.1,-4.3,4.3,-9,20).cut(caja(-9,XL,-5,5,-9,-.7)).cut(caja(-9,XE,-5,5,-9,2.2)))                             # ventana del balancín, con el piso y el escalón
    c=c.cut(cy(*HP,.4,9)).cut(cy(0,0,.75,YE[0]-.1,9)).cut(cy(0,0,.5,-9,0)).cut(cy(*PT2,1.,YT[0]-.1,9)).cut(cy(*PT2,.6,-9,0))   # atrás de cada perno, un agujero más chico para sacarlo
    c=c.cut(caja(XS-.4,XS+.4,4,5,ZS-1,ZS+1)).cut(caja(XS-1.05,XS+1.05,4.9,9,ZS-1.3,ZS+1.3)).cut(caja(XS-1.75,XS+2.85,5.7,9,ZS-1.45,ZS+1.45)).cut(caja(XT-1,XS,6.2,9,1.3,2.2))      # alojamiento escalonado del sensor y canal de sus cables
    return c.clean()
XS,ZS=3.4,.75                  # sensor óptico reflectivo VCNT2020 (2,5 x 2 x 0,8) en la pared del lado del robot, mirando el costado del balancín por una ventana de 0,8 x 2
def sensor(): return caja(XS-1,XS+1,4.9,5.7,ZS-1.25,ZS+1.25)
def placa(): return caja(XS-1.7,XS+2.8,5.7,6.7,ZS-1.4,ZS+1.4)
def tapa():                    # taco 7075 de 13,2: encierra solenoide y émbolo, con salida de cables
    return cx(XT,6.6,XR-XT-.05).cut(cx(XT+1,2.7,20)).cut(cy(*PT2,1.,-9,9)).cut(caja(XT-1,XR+1,-1.6,1.6,-9,EJ-4.2)).clean()
def pared(): return caja(XT-3,XF+3,7,10,-4,15)      # pared del robot, para las pruebas de encierro
def conjunto(qg,d):
    q=math.radians(qg); cu,em,_=(p.translate((XB,0,EJ)) for p in L.partes(13.6,max(0,punta(QF)+.5-punta(qg))))
    bal=cq.importers.importStep(D+'/02489-00-M12202_modificado.step').rotate((0,0,0),(0,1,0),-qg); ac=C(.90,.91,.93); al=C(.70,.73,.76)
    cab=cq.Workplane('YZ',origin=(XR-16,0,EJ)).pushPoints([(-.8,-4.9),(.8,-4.9)]).circle(.6).extrude(16); y=cy
    return dict(solenoide_cuerpo=(cu,C(.42,.47,.53)),solenoide_embolo=(em,C(.80,.83,.86)),solenoide_cables=(cab,C(.12,.12,.13)),balancin=(bal,C(.04,.31,.54)),resorte=(resorte(q),C(.76,.07,.12)),
     eje=(y(0,0,.75,*YE),ac),perno_tapa=(y(*PT2,1.,*YT),ac),tapa=(tapa(),C(.36,.62,.45)),chasis=(chasis(),al),sensor=(sensor(),C(.1,.1,.12)),placa_sensor=(placa(),C(.05,.45,.2)),cuna=(caja(4,30,-13,13,-1.5-d-6,-1.5-d),C(.77,.64,.35)))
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
