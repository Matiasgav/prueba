"""Choque del resorte de torsión (rollo, patas, ojales de 1,8 mm por fuera) y del perno fijo Ø1 con el balancín real, el vástago y la nariz, en todo el giro."""
import os,sys,math,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import resorte as S
n=cq.importers.importStep(D+'/02489-00-M12202_modificado.step'); V=lambda a,b:sum(s.Volume() for s in a.intersect(b).solids().vals())
cil=lambda x,z,r,y0,y1:cq.Workplane('XZ',origin=(x,y1,z)).circle(r).extrude(y1-y0); L=3.7/2; OJ=S.RO+S.d/2      # rollo: largo máximo, cargado
def pata(p,y):
    a,u,o=p; w=cq.Workplane(cq.Plane(origin=(a[0],y,a[1]),xDir=(0,1,0),normal=(u[0],0,u[1]))).circle(S.d/2).extrude(S.LP); return w.union(cil(*o,OJ,y-S.d/2,y+S.d/2))
rollo=cil(0,0,S.DE/2,-L,L); fija=pata(S.patas(0)[0],L-S.d/2); pf=cil(S.FX,S.FY-1.5,.5,-6,6); out={}
for y0 in(0,.1,-.1):       # rollo centrado y corrido a los costados
    for i in range(19):
        q=33.37-55.16*i/18; b=n.rotate((0,0,0),(0,1,0),-q); m=pata(S.patas(math.radians(q))[1],-L+S.d/2); xp=5.6*math.cos(math.radians(84+q))-1.5
        va=cq.Workplane('YZ',origin=(xp,0,5.3)).circle(.8).extrude(-6); nz=cq.Workplane('YZ',origin=(5.6*math.cos(math.radians(62.2))-1.5+.5-6.25,0,5.3)).circle(4.765).extrude(-6.35)
        for k,a,c in(('balancín-rollo',b,rollo),('balancín-pata móvil',b,m),('balancín-pata fija',b,fija),('balancín-perno fijo',b,pf),('perno fijo-nariz',nz,pf),('pata fija-nariz',nz,fija)):
            c=c.translate((0,y0,0)) if 'perno' not in k else c; o=out.setdefault(k,[0,9]); o[0]=max(o[0],V(a,c)); o[1]=min(o[1],a.val().distance(c.val()))
print({k:[round(float(x),3) for x in v] for k,v in out.items()},'(volumen de choque mm3, luz mínima mm)')
