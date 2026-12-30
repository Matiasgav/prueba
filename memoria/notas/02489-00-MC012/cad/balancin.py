"""Balancín 02489-00-M12202 modificado, sin vuelo: el vástago lo empuja directo hasta la cuña. Mismo origen y ejes que el STEP original:
pivote en el origen, espesor según Y, brazo hacia +X, golpe hacia -Z. Requiere cadquery."""
import os,re,math,json,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); RHO=7.85e-3
RAN=(-9.,5.8); E=8.; R=14.; RB=4.3; RS=6.2; BT=94.5; ESC=1.5; AL=math.radians(87); U=(math.cos(AL),math.sin(AL)); P=(5.8*U[0],5.8*U[1]); so=lambda s,o:(s*U[0]-o*U[1],s*U[1]+o*U[0])   # so: largo sobre el brazo de empuje, corrimiento hacia atrás
def balancin(ranura=True):
    # misma forma que el original: brazo recto de 3 mm, cabeza de bola y curva suave detrás de la punta
    pris=lambda L,e:cq.Workplane('XZ',origin=(0,e/2,0)).polyline(L).close().extrude(e)
    cil=lambda c,r:cq.Workplane('XZ',origin=(c[0],E/2,c[1])).circle(r).extrude(E)
    lev=pris([so(0,0),so(.967,1.144),so(4.833,1.144),so(5.8,0),so(5.8,-1.5),so(0,-1.5)],E).cut(cil(so(2.9,3.431),3.))
    cab=cil((R,0),RB).intersect(cq.Workplane('XY').box(20,E,20,centered=(True,True,False)).translate((R,0,-1.5))).union(cq.Workplane('XY').sphere(RB).translate((R,0,0)).intersect(cq.Workplane('XY').box(20,E,8.5,centered=(True,True,False)).translate((R,0,-10))))
    s=lev.union(cil((0,0),1.5)).union(cil(P,1.5)).union(pris([(0,1.5),(R,1.5),(R,-1.5),(0,-1.5)],E)).union(cab).clean()
    def fil(s,x,z,r):
        e=min(s.edges('|Y').vals(),key=lambda e:math.hypot(e.Center().x-x,e.Center().z-z)); c=e.Center(); assert math.hypot(c.x-x,c.z-z)<.3,(x,z,c.x,c.z)
        return s.newObject([e]).fillet(r)
    s=fil(s,1.666,1.5,1.5); s=fil(s,R-math.sqrt(RB**2-1.5**2),1.5,1.5)
    s=s.union(cil((0,0),RS).intersect(pris([(0,0),(12,0),(12,12),(.63,12)],E))).clean()       # codo relleno hasta RS: es el metal que miran las bobinas
    if ranura:                            # escalón del lado de la placa (+Y): sector limpio para las bobinas, borde radial a BT y arco de radio RS; el resto queda ESC más abajo y conserva el perfil curvo donde apoya el vástago
        t=math.radians(BT); L=[(0,0),(12*math.cos(t),12*math.sin(t)),(-9,12),(-9,-1.5),(0,-1.5)]; m=pris([(0,0),(9,9),(12*math.cos(t),12*math.sin(t))],E).cut(cil((0,0),RS)).union(pris([(0,0),L[1],L[2],(-9,0)],E)).cut(cil((0,0),1.5)); s=s.cut(m.intersect(cq.Workplane('XY').box(40,ESC,40,centered=(True,False,True)).translate((0,E/2-ESC,0)))).clean()
    if ranura:                            # ranura de 4 mm fresada desde abajo, hasta 2,3 mm sobre el eje
        s=s.cut(cq.Workplane('XY').box(RAN[1]-RAN[0],4.,21.7).edges('|Z').fillet(1.95).translate(((RAN[0]+RAN[1])/2,0,2.3-21.7/2)))
        s=s.cut(cq.Workplane('XZ',origin=(3.2,0,0)).circle(.25).extrude(E))      # agujero de 0,5 en un costado: punta doblada del resorte
    return s.cut(cq.Workplane('XZ',origin=(0,E,0)).circle(.75).extrude(2*E)).clean()
def prop(s,rho=RHO):
    v=s.val(); I=cq.Shape.matrixOfInertia(v); c=v.Center(); m=v.Volume()*rho
    return dict(valido=v.isValid(),solidos=len(s.solids().vals()),masa_g=m,xg=c.x,zg=c.z,J_pivote=I[1][1]*rho+m*(c.x**2+c.z**2),caja=[(b:=v.BoundingBox()).xlen,b.ylen,b.zlen])
if __name__=='__main__':
    o=cq.importers.importStep(D+'/02489-00-M12202_original.stp'); n=balancin(); r=dict(original=prop(o),modificado=prop(n))
    for s,f in((n,'02489-00-M12202_modificado'),):
        cq.exporters.export(s,f'{D}/{f}.step'); t=open(f'{D}/{f}.step').read(); open(f'{D}/{f}.step','w').write(re.sub(r'Open CASCADE STEP translator [\d. ]+',f,t)); q=cq.importers.importStep(f'{D}/{f}.step'); print('volumen',s.val().Volume(),q.val().Volume()); assert abs(q.val().Volume()/s.val().Volume()-1)<1e-4
    for q,d_ in ((33.37,None),(-.82,3),(-21.79,8),(-30.95,10)):   # barrido del sólido real, pivote a 1,5 mm de la cara
        b=n.rotate((0,0,0),(0,1,0),-q).val().BoundingBox(0.0001); print(q,'abajo',round(b.zmin+1.5,3),'arriba',round(b.zmax+1.5,3),'x max',round(b.xmax,2),'cuña',d_)
    json.dump(r,open(D+'/propiedades.json','w'),indent=1); print(json.dumps(r,indent=0))
    cq.exporters.export(n,'/tmp/n.svg',opt=dict(projectionDir=(.5,-1,.35),width=700,height=500,showHidden=False)); cq.exporters.export(o,'/tmp/o.svg',opt=dict(projectionDir=(.5,-1,.35),width=700,height=500,showHidden=False))
    cq.exporters.export(n,'/tmp/n2.svg',opt=dict(projectionDir=(.4,-.6,-.8),width=700,height=500,showHidden=False))
