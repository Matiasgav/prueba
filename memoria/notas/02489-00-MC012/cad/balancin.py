"""Balancín 02489-00-M12202 modificado y disco del vástago. Mismo origen y ejes que el STEP original:
pivote en el origen, espesor según Y, brazo hacia +X, golpe hacia -Z. Requiere cadquery."""
import os,re,math,json,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); RHO=7.85e-3
E=8.; R=14.; LC,HC=9.,5.5; RT=12.; ZF=-7.; B=math.radians(3.464); P=(8*math.sin(B),8*math.cos(B)); FIN=(10.3,-4.2)
def cono(a,b,r1,r2):                      # brazo con extremos redondos y lados tangentes
    d=math.hypot(b[0]-a[0],b[1]-a[1]); an=math.atan2(b[1]-a[1],b[0]-a[0]); s=math.acos((r1-r2)/d); p=lambda c,r,t:(c[0]+r*math.cos(t),c[1]+r*math.sin(t))
    return (cq.Workplane('XZ',origin=(0,E/2,0)).moveTo(*p(a,r1,an+s)).lineTo(*p(b,r2,an+s)).threePointArc(p(b,r2,an),p(b,r2,an-s))
            .lineTo(*p(a,r1,an-s)).threePointArc(p(a,r1,an+math.pi),p(a,r1,an+s)).close().extrude(E))
def balancin(ranura=True):
    cab=cq.Workplane('XY').box(LC,E,HC,centered=(True,True,False)).translate((R,0,ZF)).edges('|Y and >Z').fillet(.4)
    cab=cab.intersect(cq.Workplane('XY').sphere(RT).translate((R,0,ZF+RT)))       # cara abombada, radio 12
    s=cono((0,0),P,1.5,1.).union(cono((0,0),FIN,1.5,1.3)).union(cab).clean()
    def fil(s,x,z,r):
        for e in s.edges('|Y').vals():
            c=e.Center()
            if math.hypot(c.x-x,c.z-z)<.45: return s.newObject([e]).fillet(r)
        raise ValueError((x,z,[(round(e.Center().x,2),round(e.Center().z,2)) for e in s.edges('|Y').vals()]))
    s=fil(s,1.5,.95,1.); s=fil(s,9.5,-2.45,.7)
    if ranura:                            # alojamiento del resorte: 3 mm de ancho, centrado; los 2 costados de 2,5 mm quedan enteros
        hub=cq.Workplane('XY').box(8,3,3.2).translate((-1,0,0)).rotate((0,0,0),(0,1,0),-32)
        pata=cq.Workplane('XZ',origin=(0,1.5,0)).polyline([(-1.1,1.),(-.089,4.2),(0,4.5),(2.5,4.5),(2.5,1.)]).close().extrude(3)
        s=s.cut(hub).cut(pata)
    return s.cut(cq.Workplane('XZ',origin=(0,E,0)).circle(.75).extrude(2*E)).clean()
def disco():                              # eje del vástago según X, cara de empuje en x=0
    return cq.Workplane('YZ').circle(4.3).extrude(-.7).faces('<X').workplane().circle(1.75).extrude(2).cut(cq.Workplane('YZ',origin=(-.4,0,0)).circle(.81).extrude(-4)).edges('%CIRCLE and >X').fillet(.15)
def prop(s,rho=RHO):
    v=s.val(); I=cq.Shape.matrixOfInertia(v); c=v.Center(); m=v.Volume()*rho
    return dict(valido=v.isValid(),solidos=len(s.solids().vals()),masa_g=m,xg=c.x,zg=c.z,J_pivote=I[1][1]*rho+m*(c.x**2+c.z**2),caja=[(b:=v.BoundingBox()).xlen,b.ylen,b.zlen])
if __name__=='__main__':
    o=cq.importers.importStep(D+'/02489-00-M12202_original.stp'); n=balancin(); d=disco(); r=dict(original=prop(o),modificado=prop(n),disco_al=prop(d,2.8e-3))
    for s,f in((n,'02489-00-M12202_modificado'),(d,'disco_vastago')):
        cq.exporters.export(s,f'{D}/{f}.step'); t=open(f'{D}/{f}.step').read(); open(f'{D}/{f}.step','w').write(re.sub(r'Open CASCADE STEP translator [\d. ]+',f,t)); q=cq.importers.importStep(f'{D}/{f}.step'); assert abs(q.val().Volume()-s.val().Volume())<1e-4
    for q,d_ in((34.32,None),(10.645,3),(-9.972,8)):   # barrido del sólido real, pivote a 1,5 mm de la cara
        b=n.rotate((0,0,0),(0,1,0),-q).val().BoundingBox(0.0001); print(q,'abajo',round(b.zmin+1.5,3),'arriba',round(b.zmax+1.5,3),'x max',round(b.xmax,2),'cuña',d_)
    json.dump(r,open(D+'/propiedades.json','w'),indent=1); print(json.dumps(r,indent=0))
    cq.exporters.export(n,'/tmp/n.svg',opt=dict(projectionDir=(.5,-1,.35),width=700,height=500,showHidden=False)); cq.exporters.export(o,'/tmp/o.svg',opt=dict(projectionDir=(.5,-1,.35),width=700,height=500,showHidden=False))
    cq.exporters.export(n,'/tmp/n2.svg',opt=dict(projectionDir=(.4,-.6,-.8),width=700,height=500,showHidden=False))
