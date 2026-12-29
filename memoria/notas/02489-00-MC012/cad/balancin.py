"""Balancín 02489-00-M12202 modificado, sin vuelo: el vástago lo empuja directo hasta la cuña. Mismo origen y ejes que el STEP original:
pivote en el origen, espesor según Y, brazo hacia +X, golpe hacia -Z. Requiere cadquery."""
import os,re,math,json,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); RHO=7.85e-3
E=8.; R=14.; LC,HC=9.,5.5; RT=12.; ZF=-7.; AL=math.radians(69.97); U=(math.cos(AL),math.sin(AL)); P=(4*U[0],4*U[1]); so=lambda s,o:(s*U[0]-o*U[1],s*U[1]+o*U[0]); FIN=(10.3,-4.2)
def cono(a,b,r1,r2):                      # brazo con extremos redondos y lados tangentes
    d=math.hypot(b[0]-a[0],b[1]-a[1]); an=math.atan2(b[1]-a[1],b[0]-a[0]); s=math.acos((r1-r2)/d); p=lambda c,r,t:(c[0]+r*math.cos(t),c[1]+r*math.sin(t))
    return (cq.Workplane('XZ',origin=(0,E/2,0)).moveTo(*p(a,r1,an+s)).lineTo(*p(b,r2,an+s)).threePointArc(p(b,r2,an),p(b,r2,an-s))
            .lineTo(*p(a,r1,an-s)).threePointArc(p(a,r1,an+math.pi),p(a,r1,an+s)).close().extrude(E))
def balancin(ranura=True):
    cab=cq.Workplane('XY').box(LC,E,HC,centered=(True,True,False)).translate((R,0,ZF)).edges('|Y and >Z').fillet(.4)
    cab=cab.intersect(cq.Workplane('XY').sphere(RT).translate((R,0,ZF+RT)))       # cara abombada, radio 12
    pris=lambda L,e:cq.Workplane('XZ',origin=(0,e/2,0)).polyline(L).close().extrude(e)
    cil=lambda c,r:cq.Workplane('XZ',origin=(c[0],E/2,c[1])).circle(r).extrude(E)
    s=pris([so(0,.7),so(4,.7),so(4,-1.),so(0,-1.4)],E).union(cil((0,0),1.5)).union(cil(P,1.)).union(cono((0,0),FIN,1.5,1.3)).union(cab).clean()   # cuello rebajado atrás: solo toca la punta
    def fil(s,x,z,r):
        for e in s.edges('|Y').vals():
            c=e.Center()
            if math.hypot(c.x-x,c.z-z)<.45: return s.newObject([e]).fillet(r)
        raise ValueError((x,z,[(round(e.Center().x,2),round(e.Center().z,2)) for e in s.edges('|Y').vals()]))
    s=fil(s,1.75,.75,.6); s=fil(s,9.5,-2.45,.7)
    if ranura:                            # alojamiento del resorte: 3 mm de ancho, centrado; los 2 costados de 2,5 mm quedan enteros
        hub=cq.Workplane('XZ',origin=(0,1.5,0)).circle(1.7).extrude(3)
        pata=pris([so(*c) for c in((.9,1.2),(2,1.2),(2,.34),(2.6,.04),(2.85,.04),(2.85,-2.2),(1.5,-2.2),(.9,-1.5))],3)
        s=s.cut(hub).cut(pata)
    return s.cut(cq.Workplane('XZ',origin=(0,E,0)).circle(.75).extrude(2*E)).clean()
def prop(s,rho=RHO):
    v=s.val(); I=cq.Shape.matrixOfInertia(v); c=v.Center(); m=v.Volume()*rho
    return dict(valido=v.isValid(),solidos=len(s.solids().vals()),masa_g=m,xg=c.x,zg=c.z,J_pivote=I[1][1]*rho+m*(c.x**2+c.z**2),caja=[(b:=v.BoundingBox()).xlen,b.ylen,b.zlen])
if __name__=='__main__':
    o=cq.importers.importStep(D+'/02489-00-M12202_original.stp'); n=balancin(); r=dict(original=prop(o),modificado=prop(n))
    for s,f in((n,'02489-00-M12202_modificado'),):
        cq.exporters.export(s,f'{D}/{f}.step'); t=open(f'{D}/{f}.step').read(); open(f'{D}/{f}.step','w').write(re.sub(r'Open CASCADE STEP translator [\d. ]+',f,t)); q=cq.importers.importStep(f'{D}/{f}.step'); assert abs(q.val().Volume()-s.val().Volume())<1e-4
    for q,d_ in((34.32,None),(10.645,3),(-9.972,8)):   # barrido del sólido real, pivote a 1,5 mm de la cara
        b=n.rotate((0,0,0),(0,1,0),-q).val().BoundingBox(0.0001); print(q,'abajo',round(b.zmin+1.5,3),'arriba',round(b.zmax+1.5,3),'x max',round(b.xmax,2),'cuña',d_)
    json.dump(r,open(D+'/propiedades.json','w'),indent=1); print(json.dumps(r,indent=0))
    cq.exporters.export(n,'/tmp/n.svg',opt=dict(projectionDir=(.5,-1,.35),width=700,height=500,showHidden=False)); cq.exporters.export(o,'/tmp/o.svg',opt=dict(projectionDir=(.5,-1,.35),width=700,height=500,showHidden=False))
    cq.exporters.export(n,'/tmp/n2.svg',opt=dict(projectionDir=(.4,-.6,-.8),width=700,height=500,showHidden=False))
