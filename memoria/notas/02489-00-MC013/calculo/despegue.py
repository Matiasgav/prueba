"""Sin filtro (punta de R 5 mm fija al brazo): ¿desde qué presión no se despega, y cuánto distingue la lectura?  Golpes de 1, 2,5 y 5 mJ, cada uno calculado con el modelo de la cuña
(datos/e1, datos/e2, datos): no vale escalar uno a otro, porque la cuña floja no responde en forma lineal.   -> despegue.json"""
import json,os,math,sys,numpy as np,filtro as Q,verificacion as V,resorte as S,escala as X,cuna_balancin as C
DIR={1.:'e1',2.5:'e2',5.:''}; EJ=1.; _o=V.onda; D0=V.D; VS=('base','km','kp','Em','Ep')
def existe(p,v): return os.path.exists(f'{D0}/datos/{DIR[EJ]}/{p}__{v}.npz')
def onda(n,v,h):
    V._c.clear(); D=V.D; g=np.load; np.load=lambda f,*a,**k:g(str(f).replace('/datos/',f'/datos/{DIR[EJ]}/')); ex=os.path.exists
    try: return _o(n,v,h)
    finally: np.load=g
def punto(p,v,h,m,Mb,fb,F0):
    a,fc=Q.montaje(p,v,h,'rigido',m,Mb,fb,5e-3,F0=F0); e=EJ*1e-3*{'Em':.9,'Ep':1.1}.get(v,1); q=X.med(a,fc,(m+Mb)*1e-3,F0,500,24e3,e,125e-6,np.random.default_rng(1)); return q['vuelo_real'],q['rms5']
if __name__=='__main__':
    V.onda=onda; J={}; P=(0.,.04,.08,.16,.2,.25,.3,.4,.55,.7,1.,1.2)
    for EJ in(1.,2.5,5.):
        for nom,m,Mb,fb in(('2 g rígida',2.,0,0),('2 g flexible',.9,1.1,8400.),('4 g rígida',4.,0,0),('4 g flexible',1.3,2.7,8400.),('6 g rígida',6.,0,0)):
            for h in(3,10):
                r=[]
                for p in P:
                    q=[punto(f'p{p:.3f}',v,h,m,Mb,fb,5.) for v in VS if existe(f'p{p:.3f}',v)]
                    if q: s,d=zip(*q); r.append((p,max(s),min(d),max(d)))
                J[f'{EJ}|{nom}|{h}']=r; print(f'{EJ} mJ {nom:13s}{h:3d} mm ',' '.join(f'{p}:{s:.1f}%/{a:.1f}'+(f'..{b:.1f}' if b>a else '') for p,s,a,b in r),flush=True)
        for h in(3,10): 
            r=[]
            for p in P:
                q=[10*Q.ind(Q.leer(Q.montaje(f'p{p:.3f}',v,h,'filtro')[0],200,8e3)[0],EJ*1e-3*{'Em':.9,'Ep':1.1}.get(v,1)) for v in VS if existe(f'p{p:.3f}',v)]
                if q: r.append((p,min(q),max(q)))
            J[f'{EJ}|filtro|{h}']=r; print(EJ,'mJ filtro',h,' '.join(f'{p}:{a:.1f}..{b:.1f}' for p,a,b in r))
    json.dump(J,open(D0+'/despegue.json','w'))
