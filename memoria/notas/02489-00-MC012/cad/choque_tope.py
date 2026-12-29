"""Giro forzado: comprueba en 3D que el balancín toca el borde de la ventana cerca del ángulo calculado y que antes no toca nada más."""
import conjunto as K,itertools
from concurrent.futures import ProcessPoolExecutor as P
def f(q):
    p={n:v[0] for n,v in K.conjunto(q,40).items() if n!='solenoide_embolo'}; X={}
    for a,b in [('balancin',n) for n in p if n not in('balancin','eje','perno_balancin','cuna')]+[('resorte',n) for n in('chasis_piso','costados','solenoide_cuerpo','solenoide_tuerca')]:
        v=sum(z.Volume() for u in p[a].solids().vals() for w in p[b].solids().vals() for z in u.intersect(w).Solids())
        if v>1e-3: X[a+'/'+b]=round(v,3)
    return q,X
if __name__=='__main__':
    with P(4) as e:
        for r in e.map(f,(33.3,15,-.8,-21.8,-30,-40,-50,-55,-56,-57,-58,-60)): print(*r)
