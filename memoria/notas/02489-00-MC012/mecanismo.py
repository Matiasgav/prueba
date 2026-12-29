"""Mecanismo solenoide-leva-balancín-martillo. y=0: cara del chasis; banda 0..11 mm; cuña en y=-d; pivote (0,YP).
La leva es un rodillo P empujado por un disco plano en la punta del vástago: dx/dphi = altura de P sobre el pivote.
Curvas de fuerza: tablas de MSS / ElectroMechanicsOnline a 20 W. Supuestos: 10 % de pérdida en la leva, resorte de retorno
1,3 veces el peso, entrehierro final 0,5 mm, tungsteno de 17 g/cm3, roce punta-cuña 0,2."""
import sys,json,numpy as np
import os; AQUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(AQUI,'../../../impacto_wtd'))
from scipy.optimize import differential_evolution as DE
from wtd.hertz import hertz_impact
from wtd.materials import STEEL,G11_HERTZ
OZ=.27801; IN=25.4
T=lambda L:(np.array([a for a,_ in L])*IN,np.array([b for _,b in L])*OZ)
SOL={ # nombre:(x mm,F N),emb g
'S-10-38-H push':(T([(.01,11.3),(.05,6.3),(.1,3.9),(.2,2.9),(.3,2.2),(.4,1.2),(.5,.4)]),2.4),
'S-69-38-H push':(T([(.01,14.5),(.05,9.1),(.1,4.1),(.15,2.1),(.2,1.1),(.25,.5)]),1.8),
'S-69-38 pull':(T([(.01,14.7),(.05,9.7),(.1,6.3),(.15,4.1),(.2,2.7),(.25,1.7),(.3,1.0)]),1.8),
'S-10-38 pull':(T([(.01,12.),(.05,6.6),(.1,4.3),(.2,3.3),(.3,3.0)]),2.4)}
Ti=['S-10-38-H push','S-10-38 pull']
def F(sol,g):
    return sum(np.interp(g,*SOL[s][0]) for s in sol)
def emb(sol): return sum(SOL[s][1] for s in sol)
mg=np.array([1,1.5,2.5,4,6,10]); 
B=json.load(open(os.path.join(AQUI,'barrido.json'))); 
G=np.mean([[next(b['vrms'] for b in B if b['w']==w and b['s']==s and b['m']==m and b['E']==5 and b['R']==12) for m in mg]/np.array(next(b['vrms'] for b in B if b['w']==w and b['s']==s and b['m']==1 and b['E']==5)) for w in {b['w'] for b in B} for s in('S3','S6')],axis=0)
def sonido(E,m): return np.sqrt(E/5)*np.interp(m,mg,G)
YP=1.5; DISCO=.15; RP=1.; GEND=.5; D=8.
def sim(p,sol,rho=17.,fk=1.,det=False):
    R,a,xe,t=p   # brazo al centro del martillo, brazo de leva, x de P al final, espesor del martillo
    m=rho*np.pi*D*D/4*t*1e-3
    # martillo: cilindro D x t, cara de golpe abajo; paralelo a la cuña en d=5.5. n=distancia pivote-cara (normal)
    n=YP+5.5   # cara queda n debajo del pivote en la orientacion nominal
    # rotacion psi>0 hacia arriba. punto central cara: x=R cos+ n sin ; y=YP + R sin - n cos
    yc=lambda q:YP+R*np.sin(q)-n*np.cos(q)
    # punta abombada R12: punto mas bajo de la esfera centro (R,-n+12)
    ys=lambda q:YP+R*np.sin(q)+(12-n)*np.cos(q)-12
    q=np.linspace(-.6,1.2,3601)
    # reposo: maximo q con esquinas superiores bajo 10.7
    top=np.max([YP+(R+s*D/2)*np.sin(q)+(t-n)*np.cos(q) for s in(-1,1)],axis=0)
    ok=np.where((top<=10.7)&(q>0))[0]
    if len(ok)==0: return None
    q0=q[ok[-1]]
    mono=np.interp
    qs=np.linspace(-.6,q0,3000); yq=ys(qs)
    q3=np.interp(-3,yq,qs); q8=np.interp(-8,yq,qs)
    if yq[0]>-8 or yq[-1]<.3: return None
    # contacto dentro de la cara
    if max(abs(12*np.sin(q3)),abs(12*np.sin(q8)))>D/2-.2: return None
    be=np.arcsin(np.clip(xe/a,-1,1))      # angulo de P desde vertical (+ = hacia martillo) en d=3
    Q=np.linspace(q0,q3,400); b=be-(Q-q3); xP=a*np.sin(b); h=a*np.cos(b)
    if b[0]<-1.15 or YP+h.max()+RP>10.7 or h.min()<1.5: return None
    if xe-RP>-(1.5+.3): return None
    if YP+h.max()>5.5+4.3 : return None
    st=xP[-1]-xP; g=GEND+st; gm={'S-10-38-H push':12.7}.get(sol[0],6.4)
    if g[0]>gm: return None
    Me=emb(sol)+DISCO*len(sol)
    J=m*(R**2+(n-t/2)**2+(D*D/16+t*t/12))+ .35*(R**2)/3+.15*a*a/3   # g mm2; brazo de aluminio/acero fino supuesto
    Ts=1.3*(m*9.81e-3*R+Me*9.81e-3*a)      # N mm*... g*m/s2=mN ; mN*mm=uJ -> /1000
    # trabajo en mJ (N mm)
    dq=-np.gradient(Q)
    Wm=np.cumsum((F(sol,g)*fk*h*.90)*dq); Wr=np.cumsum(Ts*np.ones_like(Q)*dq)
    E=np.maximum(Wm-Wr,1e-9); Jt=J+Me*h**2
    Eh3=E[-1]*J/Jt[-1]; Eh8=Eh3-Ts*(q3-q8)
    w=np.sqrt(2*E*1e-3/(Jt*1e-9)); t3=np.sum(dq[1:]/((w[1:]+w[:-1])/2))*1e3
    res={}
    for d,qq,Eh in((3,q3,Eh3),(8,q8,Eh8)):
        xc=R*np.cos(qq)-(12-n)*np.sin(qq); yc_=YP+d
        me=J/xc**2; res[d]=dict(E=Eh,m=me,ang=np.degrees(np.arctan(yc_/xc)),v=np.sqrt(2*Eh/me),son=sonido(max(Eh,0),me)/(1+.2*yc_/xc),p=hertz_impact(Eh*1e-3,me*1e-3,.012,STEEL,G11_HERTZ).p_max/1e6 if Eh>0 else 0)
    if det: return dict(R=R,a=a,xP=(xP[0],xP[-1]),t=t,m=m,s=st[0],W=Wm[-1],Wres=Wr[-1],vast=np.sqrt(2*E[-1]*1e-3/(Jt[-1]*1e-9))*h[-1]*1e-3,giro=np.degrees(q0-q3),giro8=np.degrees(q0-q8),q0=np.degrees(q0),q3=np.degrees(q3),yrest=float(ys(q0)),Ts=Ts,t3=t3,Me=Me,r3=res[3],r8=res[8])
    return res[3]['son']
def opt(sol,rho=17.,fk=1.,b=((11,20),(4,8.3),(-6,-.8),(2,7.5))):
    f=lambda p:-(sim(p,sol,rho,fk) or 0)
    r=DE(f,b,seed=3,maxiter=90,popsize=14,tol=1e-6,polish=False); return r.x
if __name__=='__main__':
    print('G(m) relativo a 1 g',dict(zip(mg,G.round(2))))
    for s,(c,_) in SOL.items():
        print(s,{S:round(float(np.trapezoid(np.interp(x:=np.linspace(.3,S,800),*c),x)),1) for S in(3,4,5,6,8,10)})
    fm=lambda d:' '.join(f'{k}={fm(v) if isinstance(v,dict) else v if isinstance(v,tuple) else round(float(v),2)}' for k,v in d.items()) 
    for nm,sol,rho,fk in [('1 S-10-38-H W',['S-10-38-H push'],17,1),('1 S-10-38-H W eta.75',['S-10-38-H push'],17,.75),('1 S-10-38-H acero',['S-10-38-H push'],7.85,1),('S-69-38-H push W',['S-69-38-H push'],17,1),('S-69-38 pull W (lado martillo)',['S-69-38 pull'],17,1),('S-10-38 pull W',['S-10-38 pull'],17,1),('push+pull S-10-38',Ti,17,1),('push+pull eta.75',Ti,17,.75)]:
        x=opt(sol,rho,fk); d=sim(x,sol,rho,fk,True); print('\n##',nm,'\n',fm(d))
