"""Montaje del balancín con el resorte ya cargado. Volúmenes de choque en mm3; el eje todavía no está puesto.
1: hasta dónde se abre sola la pata del chasis antes de apoyar en el balancín. 2: el conjunto entra por arriba, corrido hacia adelante; con una aguja, por la ranura del costado, se baja la pata; al llevar el balancín hacia atrás la punta entra por la ranura baja y, al soltarla, sube a su agujero.
3: enganche: con el eje puesto y la pata en su lugar, qué la frena si se la tira hacia adelante, y cuánto hay que bajarla y correrla a la vez para que salga."""
import math,conjunto as K
S=K.S; cq=K.cq; H=K.chasis(); v=lambda a,b:round(sum(z.Volume() for s in a.solids().vals() for t in b.solids().vals() for z in s.intersect(t).Solids()),4)
q=33.367; m=cq.importers.importStep(K.D+'/02489-00-M12202_modificado.step').rotate((0,0,0),(0,1,0),-q); R=lambda g:K.resorte(math.radians(q),g); pata=lambda g:cq.Workplane(obj=cq.Compound.makeCompound([R(g).val().Solids()[i] for i in(1,3,4)]))
if __name__=='__main__':
    print('1. apertura (grados) y choque con el balancín:',[(g,v(pata(g),m)) for g in(0,5,10,15,20,25,30,35)])
    for dx,dz,g in((2.2,16,0),(2.2,12,0),(2.2,8,0),(2.2,4,-6),(2.2,2,-12),(2.2,1,-12),(2.2,.25,-12),(1.6,.18,-12),(1.,.12,-12),(.5,.06,-12),(0,0,-12),(0,0,-8),(0,0,-4),(0,0,0)):
        t=lambda p:p.translate((dx,0,dz)); print('2. corrido',dx,dz,'pata',g,'| balancín',v(t(m),H),'resorte',v(t(R(g)),H))
    print('3. tirando hacia adelante (mm: choque con el chasis):',[(d,v(pata(0).translate((d,0,0)),H)) for d in(0,.2,.4,.6,.8,1.2)])
    print('   sale solo si avanza 1,3 mm y además baja (grados: choque):',[(g,v(pata(g).translate((1.3,0,0)),H)) for g in(0,-3,-6,-9,-12)])
