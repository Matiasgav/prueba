"""Giro completo, del reposo (33,4°) al tope con el balancín forzado: qué choca y cuándo. El resorte se prueba centrado y corrido 0,15 mm a cada lado."""
import sys,conjunto as K
from concurrent.futures import ProcessPoolExecutor as P; import multiprocessing as M
def f(q):
    p={n:v[0] for n,v in K.conjunto(q,60).items() if n!='solenoide_cables'}; X={}; H=('chasis','tapa','perno_tapa','sensor','placa_sensor')
    for a,o,c in(('balancin',H+('solenoide_cuerpo',),(0,)),('resorte',H+('solenoide_cuerpo','balancin','eje'),(0,.15,-.15)),('solenoide_embolo',H,(0,))):
        for b in o:
            v=max(sum(z.Volume() for u in p[a].translate((0,y,0)).solids().vals() for w in p[b].solids().vals() for z in u.intersect(w).Solids()) for y in c)
            if v>1e-3: X[a+'/'+b]=round(v,3)
    return q,X
if __name__=='__main__':
    print('tope calculado',round(K.LIM,1))
    with P(3,mp_context=M.get_context('spawn')) as e:
        for r in e.map(f,(34.5,33.36,20,5,-.8,-15,-30.95,-45,-60,-75,-90,round(K.LIM+.3,1),round(K.LIM-2,1))): print(*r)
