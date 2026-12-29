"""Choque del resorte de torsión (rollo, patas, ojales de 1,8 mm por fuera) y del perno fijo Ø1 con el balancín real, el vástago y la nariz, en todo el giro."""
import os,sys,math,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import resorte as S
n=cq.importers.importStep(D+'/02489-00-M12202_modificado.step'); V=lambda a,b:sum(s.Volume() for s in a.intersect(b).solids().vals())
cil=lambda x,z,r,y0,y1:cq.Workplane('XZ',origin=(x,y1,z)).circle(r).extrude(y1-y0); L=3.7/2; OJ=S.RO+S.d/2      # rollo: largo máximo, cargado
def pata(p,y):
    a,u,o=p; w=cq.Workplane(cq.Plane(origin=(a[0],y,a[1]),xDir=(0,1,0),normal=(u[0],0,u[1]))).circle(S.d/2).extrude(S.LP); return w.union(cil(*o,OJ,y-S.d/2,y+S.d/2))
rollo=cil(0,0,S.DE/2,-L,L); fija=pata(S.patas(0)[0],L-S.d/2); pf=cil(S.FX,S.FY-1.5,.5,-6,6)
def corrida(a):            # rollo centrado o corrido a un costado, un tramo del giro
    y0,I=a; out={}
    for i in I:
        q=33.37-64.32*i/18; b=n.rotate((0,0,0),(0,1,0),-q); m=pata(S.patas(math.radians(q))[1],-L+S.d/2); xp=5.8*math.cos(math.radians(87+q))-1.5
        va=cq.Workplane('YZ',origin=(xp,0,5.3)).circle(.8).extrude(-6); nz=cq.Workplane('YZ',origin=(5.8*math.cos(math.radians(56.05))-1.5+.5-7.25,0,5.3)).circle(4.765).extrude(-6.35)
        for k,a,c in(('balancín-rollo',b,rollo),('balancín-pata móvil',b,m),('balancín-pata fija',b,fija),('balancín-perno fijo',b,pf),('perno fijo-nariz',nz,pf),('pata fija-nariz',nz,fija)):
            c=c.translate((0,y0,0)) if 'perno' not in k else c; o=out.setdefault(k,[0,9]); o[0]=max(o[0],V(a,c)); o[1]=min(o[1],a.val().distance(c.val()))
    return out
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor; out={}
    with ProcessPoolExecutor(3,mp_context=__import__("multiprocessing").get_context("spawn")) as p:
        for r in p.map(corrida,[(y,range(k,19,4)) for y in(0,.1,-.1) for k in range(4)]):
            for k,(v,l) in r.items(): o=out.setdefault(k,[0,9]); o[0]=max(o[0],v); o[1]=min(o[1],l)
    print({k:[round(float(x),3) for x in v] for k,v in out.items()},'(volumen de choque mm3, luz mínima mm)')
