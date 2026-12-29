"""Conjunto montado y con colores, ejes del balancín (pivote en el origen, golpe hacia -Z). Escribe conjunto_reposo.step conjunto_golpe_3mm.step y conjunto_golpe_10mm.step.
El solenoide es el modelo propio de ledex_195203.py. Chasis 7075 de 14 x 14 mm en dos mitades con dos shoulder screws: encierran todo (ver retencion.py). Cables y cuña, esquemáticos."""
import os,sys,math,itertools,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,D+'/..']; import resorte as S, ledex_195203 as L
C=cq.Color; V=cq.Vector; caja=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e))
pin=lambda x,z,r,l:cq.Workplane('XZ',origin=(x,l/2,z)).circle(r).extrude(l); punta=lambda q:5.8*math.cos(math.radians(87+q))-1.5
EJ=5.3; QF=-30.95; XB=punta(QF)+.5-13.6; R=S.D/2; YR=1.6; pf=(S.FX,S.FY-1.5)
def resorte(q):
    PT=S.patas(q); n=S.vueltas(q); (bx,bz)=PT[0][0]; a0=math.atan2(bz,bx)
    h=cq.Wire.makeHelix(2*YR/n,2*YR,R,lefthand=True); loc=cq.Plane(origin=(0,YR,0),xDir=(math.cos(a0),0,math.sin(a0)),normal=(0,-1,0)).location
    o=[cq.Workplane('XZ').center(R,0).circle(S.d/2).sweep(cq.Workplane(obj=h),isFrenet=True).val().moved(loc)]
    for (a,u,c),y,y1 in zip(PT,(YR,-YR),(4.3+S.TF,-2-S.TM)):       # pata recta, codo y punta paralela al eje
        o+=[cq.Solid.makeCylinder(S.d/2,S.LP,V(a[0],y,a[1]),V(u[0],0,u[1])),cq.Workplane('XY',origin=(c[0],y,c[1])).sphere(S.d/2).val(),cq.Solid.makeCylinder(S.d/2,abs(y1-y),V(c[0],y,c[1]),V(0,1 if y1>y else -1,0))]
    return cq.Workplane(obj=cq.Compound.makeCompound(o))
XR=XB-26.67; XT=XR-10.95; XF=21.; TOR=((-43.5,9.7),(18.4,9.7))     # TOR: tornillos, según Y
XP=punta(33.367); XL=-1.8; LIM=-2*math.degrees(math.atan(-XL/1.5))      # XP: pared donde apoya la punta en reposo; XL: borde del piso que frena el brazo si se lo fuerza
def tornillo(x,z):             # shoulder screw Accu SSHE-M2-3-6-A2, entero: cabeza 5 x 2, hombro 3 x 6, rosca M2 x 4
    c=lambda y0,y1,r:cq.Workplane('XZ',origin=(x,y1,z)).circle(r).extrude(y1-y0); return c(4.9,6.9,2.5).union(c(-1.1,4.9,1.49)).union(c(-5.1,-1.1,1.))
def mitades():                 # prisma 7075 de 14 x 14, partido por el plano medio (Y=0); todo se mecaniza desde la cara de unión, salvo ventanas y cabezas
    eje=lambda x,r,l:cq.Workplane('YZ',origin=(x,0,EJ)).circle(r).extrude(l); y=lambda x,z,r,y0,y1:cq.Workplane('XZ',origin=(x,y1,z)).circle(r).extrude(y1-y0)
    c=caja(XT,XF,-7,7,-1.5,12.5).cut(eje(XT+1,2.7,20)).cut(eje(XR-.05,6.65,XB-XR+.05)).cut(eje(XB-1,4.8,7.4)).cut(eje(XB,1.1,9))
    c=c.cut(caja(XR+2,XB-1.6,-3,3,-9,20)).cut(caja(XR+2,XB-1.6,-9,9,EJ-3,EJ+3)).cut(cq.Workplane('YZ',origin=(XT-1,0,EJ)).center(0,-4.9).slot2D(3.2,1.4).extrude(XR-XT+1))
    x,z=TOR[1]; hor=caja(XP,19.1,-4.3,4.3,-9,20).cut(y(x,z,2.45,-5,5)).cut(caja(x,25,-5,5,z,20)).cut(caja(-9,XL,-5,5,-9,-.7)); c=c.cut(hor)
    c=c.cut(y(0,0,.75,-6.1,6.1)).cut(y(*pf,.25,4,4.3+S.TF+.3))
    for x,z in TOR: c=c.cut(y(x,z,2.6,4.9,8)).cut(y(x,z,1.5,-1.2,4.9)).cut(y(x,z,1.,-5.4,-1.2))
    return [c.intersect(caja(-60,30,a,a+9,-9,20)).clean() for a in(0,-9)]
def conjunto(qg,d):
    q=math.radians(qg); cu,em,_=(p.translate((XB,0,EJ)) for p in L.partes(13.6,max(0,punta(QF)+.5-punta(qg))))
    bal=cq.importers.importStep(D+'/02489-00-M12202_modificado.step').rotate((0,0,0),(0,1,0),-qg); ac=C(.90,.91,.93); al=C(.70,.73,.76); A,B=mitades()
    cab=cq.Workplane('YZ',origin=(XR-16,0,EJ)).pushPoints([(-.8,-4.9),(.8,-4.9)]).circle(.6).extrude(16); y=lambda x,z,r:pin(x,z,r,12)
    return dict(solenoide_cuerpo=(cu,C(.42,.47,.53)),solenoide_embolo=(em,C(.80,.83,.86)),solenoide_cables=(cab,C(.12,.12,.13)),balancin=(bal,C(.04,.31,.54)),resorte=(resorte(q),C(.76,.07,.12)),
     eje=(y(0,0,.75),ac),     tornillo_1=(tornillo(*TOR[0]),C(.85,.70,.30)),tornillo_2=(tornillo(*TOR[1]),C(.85,.70,.30)),chasis_A=(A,al),chasis_B=(B,C(.36,.62,.45)),cuna=(caja(4,30,-13,13,-1.5-d-6,-1.5-d),C(.77,.64,.35)))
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
        if len(sys.argv)>1: a.export(f'{sys.argv[1]}/{nom}.glb',tolerance=.03,angularTolerance=.2)
