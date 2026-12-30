"""Prueba de encierro: corre cada pieza 1,5 mm (o 4, 7 y 11, si no toca) en las seis direcciones, con las demás quietas, y anota cuál se lo impide. Vacío = se puede salir. Sin carcasa ni pared del robot. El micrófono va soldado a la placa, como los demás componentes, y no se prueba aparte. En reposo, con el golpe a 10 mm y forzado hasta el tope."""
import conjunto as K
from concurrent.futures import ProcessPoolExecutor as P; import multiprocessing as M
DIR={'+X':(1,0,0),'-X':(-1,0,0),'+Y':(0,1,0),'-Y':(0,-1,0),'+Z':(0,0,1),'-Z':(0,0,-1)}
def f(a):
    q,parte=a; k={n:v[0] for n,v in {**K.conjunto(q,60),**{n:v for n,v in K.palpador('10mm' if q<0 else 'retraido').items() if n in('palp_brazo','palp_perno')}}.items() if n not in('cuna','solenoide_cables','microfono')}; mio=[n for i,n in enumerate(m for m in k if m!='chasis') if i%3==parte]; r=[]
    for n in mio:
        o={}
        for d,u in DIR.items():
            for L in(1.5,4.,7.,11.):      # si a 1,5 mm no toca nada, lo corre más: puede haber lugar, pero no salida
                m=k[n].translate(tuple(L*c for c in u)); B=lambda w:K.cq.Compound.makeCompound(w.vals()).BoundingBox(); b=B(m); h={}
                for j,w in k.items():
                    if j==n: continue
                    c=B(w)
                    if b.xmin>c.xmax or c.xmin>b.xmax or b.ymin>c.ymax or c.ymin>b.ymax or b.zmin>c.zmax or c.zmin>b.zmax: continue
                    v=sum(z.Volume() for s in m.solids().vals() for t in w.solids().vals() for z in s.intersect(t).Solids())
                    if v>.01: h[j]=v
                if h: break
            o[d]=(max(h,key=h.get)+('' if L==1.5 else f' (a menos de {L:g} mm)')) if h else 'LIBRE'
        r.append((q,n,o))
    return r
if __name__=='__main__':
    with P(2,mp_context=M.get_context('spawn')) as e:
        for r in e.map(f,[(q,p) for q in(33.367,-30.95,K.LIM+.3) for p in range(3)]):
            for x in r: print(*x)
