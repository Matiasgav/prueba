"""Choque del resorte (cilindro Ø3 y ganchos de 0,3) y de su perno fijo Ø1 con el balancín real, en todo el giro; y del cuerpo con el vástago."""
import os,sys,math,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import resorte as S
n=cq.importers.importStep(D+'/02489-00-M12202_modificado.step'); V=lambda a,b:sum(s.Volume() for s in a.intersect(b).solids().vals()); peor=[0,0,0]; dm=[9,9]
for q in [33.37-55.16*i/18 for i in range(19)]:
    x,y,L,_=S.geo(math.radians(q)); u=((S.XA-x)/L,(S.YA-y)/L); g=S.DE-2*S.d-.5       # largo de gancho más allá del centro del perno
    pl=cq.Plane(origin=(x+u[0]*g,0,y-1.5+u[1]*g),xDir=(0,1,0),normal=(u[0],0,u[1])); cu=cq.Workplane(pl).circle(S.DE/2).extrude(L-2*g)
    b=n.rotate((0,0,0),(0,1,0),-q); pf=cq.Workplane('XZ',origin=(S.XA,6,S.YA-1.5)).circle(.5).extrude(12); xp=5.6*math.cos(math.radians(84+q))-1.5
    va=cq.Workplane('YZ',origin=(xp,0,5.3)).circle(.8).extrude(-6)
    for i,v in enumerate((V(b,cu),V(b,pf),V(cu,va))): peor[i]=max(peor[i],v)
    dm[0]=min(dm[0],b.val().distance(cu.val())); dm[1]=min(dm[1],b.val().distance(pf.val()))
print('choque máx mm3: resorte-balancín, perno fijo-balancín, resorte-vástago',[round(float(v),4) for v in peor],'luz mínima resorte y perno fijo',[round(float(v),2) for v in dm])
