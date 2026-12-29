"""Prueba de encierro: corre cada pieza 1,5 mm en las seis direcciones, con las demás quietas, y anota cuál se lo impide. Vacío = se puede salir. Las mitades las sostienen los tornillos. El resorte va
enhebrado (rollo en el eje, un ojal cerrado en cada perno) y no se prueba. En reposo y con el golpe a 10 mm."""
import conjunto as K
from concurrent.futures import ProcessPoolExecutor as P; import multiprocessing as M
DIR={'+X':(1,0,0),'-X':(-1,0,0),'+Y':(0,1,0),'-Y':(0,-1,0),'+Z':(0,0,1),'-Z':(0,0,-1)}
def f(a):
    q,parte=a; k={n:v[0] for n,v in K.conjunto(q,40).items() if n not in('resorte','cuna','solenoide_cables')}; mio=[n for i,n in enumerate(m for m in k if m[:4] not in('chas','torn')) if i%3==parte]; r=[]
    for n in mio:
        o={}
        for d,u in DIR.items():
            m=k[n].translate(tuple(1.5*c for c in u)); B=lambda w:K.cq.Compound.makeCompound(w.vals()).BoundingBox(); b=B(m); h={}
            for j,w in k.items():
                if j==n: continue
                c=B(w)
                if b.xmin>c.xmax or c.xmin>b.xmax or b.ymin>c.ymax or c.ymin>b.ymax or b.zmin>c.zmax or c.zmin>b.zmax: continue
                v=sum(z.Volume() for s in m.solids().vals() for t in w.solids().vals() for z in s.intersect(t).Solids())
                if v>.02: h[j]=v
            o[d]=max(h,key=h.get) if h else 'LIBRE'
        r.append((q,n,o))
    return r
if __name__=='__main__':
    with P(3,mp_context=M.get_context('spawn')) as e:
        for r in e.map(f,[(q,p) for q in(33.367,-30.95) for p in range(3)]):
            for x in r: print(*x)
