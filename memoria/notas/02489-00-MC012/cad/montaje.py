"""Montaje del balancín con el resorte ya cargado: primero, hasta dónde deja abrirse la pata recta la propia ranura del balancín; después, si el conjunto entra por arriba,
corrido hacia adelante, y engancha la pata en el agujero del chasis al ir hacia atrás. Volúmenes de choque en mm3; el eje todavía no está puesto."""
import math,conjunto as K
S=K.S; V=K.V; cq=K.cq; H=K.chasis(); v=lambda a,b:round(sum(z.Volume() for s in a.solids().vals() for t in b.solids().vals() for z in s.intersect(t).Solids()),4)
def pata(q,g):                 # pata recta girada g grados hacia afuera respecto de su lugar final
    (a,u,_),_=S.patas(math.radians(q)); return cq.Workplane(obj=cq.Solid.makeCylinder(S.d/2,S.LF,V(a[0],K.YR,a[1]),V(u[0],0,u[1]))).rotate((0,0,0),(0,1,0),g)
b=lambda q:cq.importers.importStep(K.D+'/02489-00-M12202_modificado.step').rotate((0,0,0),(0,1,0),-q)
print('apertura de la pata (grados) y choque con el balancín:',[(g,v(pata(33.367,g),b(33.367))) for g in(0,10,20,25,30,40,50,57)])
q=33.367; m=b(q); r=K.resorte(math.radians(q))
for dx,dz in((2.2,16),(2.2,12),(2.2,8),(2.2,4),(2.2,2),(2.2,1),(2.2,.25),(1.6,.18),(1.,.12),(.5,.06),(0,0)):
    t=lambda p:p.translate((dx,0,dz)); print('corrido',dx,dz,'balancín',v(t(m),H),'resorte',v(t(r),H))
