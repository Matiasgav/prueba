"""Giro completo dentro del chasis: qué choca y cuándo. Reposo 33,4°, golpe a 10 mm -31°, límite -40°."""
import conjunto as K
from concurrent.futures import ProcessPoolExecutor as P; import multiprocessing as M
def f(q):
    p={n:v[0] for n,v in K.conjunto(q,40).items()}; X={}
    H=('chasis_A','chasis_B','tornillo_1','tornillo_2')
    for a,o in(('balancin',H+('solenoide_cuerpo','perno_fijo')),('perno_tope',H),('resorte',H+('solenoide_cuerpo','balancin')),('perno_balancin',H),('solenoide_embolo',H)):
        for b in o:
            v=sum(z.Volume() for u in p[a].solids().vals() for w in p[b].solids().vals() for z in u.intersect(w).Solids())
            if v>1e-3: X[a+'/'+b]=round(v,3)
    return q,X
if __name__=='__main__':
    with P(3,mp_context=M.get_context('spawn')) as e:
        for r in e.map(f,(34.5,33.367,20,5,-.8,-15,-30.95,-39.9,-42)): print(*r)
