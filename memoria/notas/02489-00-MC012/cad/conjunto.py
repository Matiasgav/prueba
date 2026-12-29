"""Conjunto montado y con colores, ejes del balancín (pivote en el origen, golpe hacia -Z). Escribe conjunto_reposo.step conjunto_golpe_3mm.step y conjunto_golpe_10mm.step.
El solenoide es el modelo propio de ledex_195203.py. Chasis, soporte, goma, cables y cuña son esquemáticos."""
import os,sys,math,itertools,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D,D+'/..']; import resorte as S, ledex_195203 as L
C=cq.Color; V=cq.Vector; caja=lambda a,b,c,d,e,f:cq.Workplane('XY').box(b-a,d-c,f-e,centered=False).translate((a,c,e))
pin=lambda x,z,r,l:cq.Workplane('XZ',origin=(x,l/2,z)).circle(r).extrude(l); punta=lambda q:5.8*math.cos(math.radians(87+q))-1.5
EJ=5.3; QF=-30.95; XB=punta(QF)+.5-13.6; R=S.D/2; YR=1.6; pf=(S.FX,S.FY-1.5)
def resorte(q):
    PT=S.patas(q); n=S.vueltas(q); (bx,bz)=PT[0][0]; a0=math.atan2(bz,bx)
    h=cq.Wire.makeHelix(2*YR/n,2*YR,R,lefthand=True); loc=cq.Plane(origin=(0,YR,0),xDir=(math.cos(a0),0,math.sin(a0)),normal=(0,-1,0)).location
    o=[cq.Workplane('XZ').center(R,0).circle(S.d/2).sweep(cq.Workplane(obj=h),isFrenet=True).val().moved(loc)]
    for (a,u,c),y in zip(PT,(YR,-YR)): o+=[cq.Solid.makeCylinder(S.d/2,S.LP,V(a[0],y,a[1]),V(u[0],0,u[1])),cq.Solid.makeTorus(S.RO,S.d/2,V(c[0],y,c[1]),V(0,1,0))]
    return cq.Workplane(obj=cq.Compound.makeCompound(o))
def conjunto(qg,d):
    q=math.radians(qg); cu,em,tu=(p.translate((XB,0,EJ)) for p in L.partes(13.6,punta(QF)+.5-punta(qg)))
    bal=cq.importers.importStep(D+'/02489-00-M12202_modificado.step').rotate((0,0,0),(0,1,0),-qg)
    costados=caja(-4.4,3,4.6,6.2,-1.5,3).union(caja(-4.4,3,-6.2,-4.6,-1.5,3)).cut(pin(0,0,.75,20)).cut(pin(*pf,.5,20))
    techo=caja(-48,24,-8,8,12.5,13.7); piso=caja(-48,24,-8,8,-2.4,-1.5).cut(caja(-.8,20.6,-4.6,4.6,-5,0))
    sop=caja(XB,XB+3.5,-8,8,-1.5,12.5).cut(cq.Workplane('YZ',origin=(XB,0,EJ)).circle(4.8).extrude(4))
    cab=cq.Workplane('YZ',origin=(XB-26.67-9,0,EJ)).pushPoints([(-.8,-4.9),(.8,-4.9)]).circle(.6).extrude(9)
    return dict(solenoide_cuerpo=(cu,C(.42,.47,.53)),solenoide_embolo=(em,C(.80,.83,.86)),solenoide_tuerca=(tu,C(.85,.70,.30)),solenoide_cables=(cab,C(.12,.12,.13)),
     balancin=(bal,C(.04,.31,.54)),resorte=(resorte(q),C(.76,.07,.12)),eje=(pin(0,0,.75,12.4),C(.90,.91,.93)),perno_fijo=(pin(*pf,.5,12.4),C(.90,.91,.93)),
     perno_balancin=(pin(S.RP*math.cos(q),S.RP*math.sin(q),.5,8),C(.90,.91,.93)),goma=(caja(9.7,13.7,-4,4,12,12.5),C(.10,.10,.11)),soporte=(sop,C(.95,.48,.10)),
     costados=(costados,C(.36,.62,.45)),chasis_techo=(techo,C(.62,.66,.63,.35)),chasis_piso=(piso,C(.62,.66,.63)),cuna=(caja(4,30,-13,13,-1.5-d-6,-1.5-d),C(.77,.64,.35)))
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
