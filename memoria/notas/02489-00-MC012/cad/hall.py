"""Imán en la punta de empuje y dos Hall lineales (TI DRV5055, SBAS640C: 0,12 mTpp de ruido a 5 V, 20 kHz, elemento a 0,65 mm). De los dos campos se despejan ángulo y distancia lateral.
Ensayo simulado: 5 grados antes y después del golpe, e = 0,5, 100 000 muestras/s. Campo de un imán cilíndrico solo, sin el acero que lo rodea ni corrientes parásitas: hay que calibrar en banco. Escribe hall.json."""
import json,os,numpy as np
from scipy.interpolate import RectBivariateSpline as Sp
HS=((1.,7.2),(1.5,4.2)); G0=1.35; RI,LI,BR=.75,1.,1300.       # lugar de los dos Hall (x, z desde el eje), distancia imán-elemento; imán de 1,5 x 1, N42, mT
r,p=np.meshgrid((np.arange(12)+.5)/12*RI,(np.arange(24)+.5)/24*2*np.pi); X,Y,W=(r*np.cos(p)).ravel(),(r*np.sin(p)).ravel(),(r*RI/12*2*np.pi/24).ravel()
def B(dx,dz,g): return sum(s*BR/4/np.pi*np.sum(W*h/((dx-X)**2+(dz-Y)**2+h*h)**1.5) for s,h in((1,g),(-1,g+LI)))
Q=np.arange(12,-41,-1.)[::-1]; G=np.arange(.85,1.96,.1); a=np.radians(87+Q); M=[Sp(Q,G,np.array([[B(x-5.8*np.cos(t),z-5.8*np.sin(t),g) for g in G] for t in a])) for x,z in HS]
def despejar(b,q,g=G0):        # Newton con dos incógnitas
    g=np.full_like(q,g)
    for _ in range(12):
        f=[m.ev(q,g)-v for m,v in zip(M,b)]; J=[(m.ev(q,g,dx=1),m.ev(q,g,dy=1)) for m in M]; D=J[0][0]*J[1][1]-J[1][0]*J[0][1]
        q=np.clip(q-np.clip((f[0]*J[1][1]-f[1]*J[0][1])/D,-4,4),-40,12); g=np.clip(g-np.clip((J[0][0]*f[1]-J[1][0]*f[0])/D,-.2,.2),.85,1.95)
    return q
def ensayo(q0,w,rng,ruido=0,corr=0,mov=0,ajeno=0,gan=0,e=.5,n=300):
    R=[]
    for _ in range(n):
        o=[]
        for v,sg in((w,-1),(w*e,1)):
            T=np.radians(5)/v; t=np.arange(0,T,1e-5); q=q0+5-np.degrees(v)*t if sg<0 else q0+np.degrees(v)*t
            g=G0+corr+mov*t/T; o.append(-sg*0+sg*np.polyfit(t,despejar([m.ev(q,g)*(1+s*gan)+ajeno+rng.normal(0,ruido,len(t)) for m,s in zip(M,(1,-1))],q+rng.uniform(-3,3)),1)[0])
        R.append((np.radians(o[0])/w-1,o[1]/o[0]/e-1))
        if not ruido: break
    R=np.array(R)*100; return [round(float(x),1) for x in (R.std(0) if ruido else R[0])]
if __name__=='__main__':
    rng=np.random.default_rng(1); out={}
    for nom,q0,w in(('3 mm',-.8,125),('5 mm',-9,149),('8 mm',-21.8,186),('10 mm',-30.95,213)):
        out[nom]={c:ensayo(q0,w,rng,**k) for c,k in {'ruido (desvío)':dict(ruido=.12/6.6,n=60),'balancín corrido 0,3 mm':dict(corr=.3),'se corre 0,1 mm en cada tramo':dict(mov=.1),'campo ajeno 1 mT':dict(ajeno=1.),'sensores con 1 % de error':dict(gan=.01)}.items()}
        print(nom,'[% velocidad, % e]',out[nom])
    out['campo_mT']={f'{h}':[round(float(m.ev(q,G0)),1) for q in(4,-1,-15,-31)] for h,m in zip(HS,M)}; print(out['campo_mT']); json.dump(out,open(os.path.dirname(os.path.abspath(__file__))+'/hall.json','w'),indent=1,ensure_ascii=False)
