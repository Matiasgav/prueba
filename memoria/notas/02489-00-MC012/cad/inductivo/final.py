"""Diseño final contra los límites del IPS2550: tensiones, ganancia, ruido, error por juego y por temperatura. Escribe ips2550.json."""
import json,numpy as np,math; from scipy.interpolate import CubicSpline; from scipy.optimize import least_squares
from layout import *
B1,B2=[1,30,60,100,140],[0,20,48,80,120,140]; I=.016
Rq={k:Rm[k] for k in Rm}
def V(k,T,Ib=I): R=rca*lon*(1+.0039*(T-20))*(1/math.sqrt(1+.0039*(T-20)))**0+Rq[k]; return 4/math.pi*Ib*(W2*Lt[k])**2/R     # Vpp de la emisora con corriente fija
S={k:np.c_[sig(B1,0,k),sig(B2,1,k)] for k in Lt}; U=lambda k,T=20:S[k]*V(k,T)[:,None]*1e3   # mVpp con signo
res={}; a=np.array([U(k,T) for k in('nom','g+','g-') for T in(20,70)]); mx=abs(U('nom')).max(0); 
for T in(20,70): L,R,Rp=tanque(T=T); v=V('nom',T); u=U('nom',T); res[f'T{T}']=dict(L=[L.min(),L.max()],R=[R.min(),R.max()],Rp=[Rp.min(),Rp.max()],Vtx=[v.min(),v.max()],rx_max=abs(u).max(0).tolist(),rx=[u.min(0).tolist(),u.max(0).tolist()])
G=1200/(abs(a).max()/2); res['ganancia']=G; res['pico_salida_V']=(abs(a).max((0,1))*G/2000).tolist(); C=1/(W2**2*Lt['nom'].mean()); res['C_total_pF']=C*1e12; res['f_MHz']=[float(1/(2*math.pi*math.sqrt(l*C))/1e6) for l in(Lt['nom'].max(),Lt['nom'].min())]
sp={k:CubicSpline(Q[::-1],U(k)[::-1]) for k in S}; s70={k:CubicSpline(Q[::-1],U(k,70)[::-1]) for k in S}
def m(q,g,s=sp): t=g/.3; return s['nom'](q)+t/2*(s['g+'](q)-s['g-'](q))+t*t/2*(s['g+'](q)+s['g-'](q)-2*s['nom'](q))
J1=np.gradient(U('nom'),Q,axis=0); J2=(U('g+')-U('g-'))/.6; det=J1[:,0]*J2[:,1]-J1[:,1]*J2[:,0]; inv=np.hypot(J2[:,1],J2[:,0])/abs(det)
for n,mv in(('ruido_tip',2),('ruido_max',5)): r=inv*mv/(G/2); res[n]=[float(r.min()),float(r.max())]
q=np.arange(33,-31.1,-1.); 
def err(f,g0=0,esc=1): return np.array([least_squares(lambda p:(m(p[0],p[1])-f(a)/esc),(a,g0),xtol=1e-12,ftol=1e-12).x[0]-a for a in q])
def rep(n,E): 
    for w in(10,5): res[n+f'_v{w}']=float(max(abs(np.polyfit(q[i:i+w+1],E[i:i+w+1],1)[0]*100) for i in range(len(q)-w)))
    res[n+'_ang']=float(abs(E).max()); print('%-9s ang %.2f v10 %.1f v5 %.1f'%(n,abs(E).max(),res[n+'_v10'],res[n+'_v5']))
rep('lat',err(sp['m+'],.1)); rep('lat-',err(sp['m-'],-.1)); rep('ejex',err(sp['x'])); rep('ejez',err(sp['z'])); rep('incl',err(sp['tilt']))
rep('T70 sin',err(s70['nom'])); 
z0=33.3; k0=least_squares(lambda p:m(z0,p[0])*p[1]-s70['nom'](z0),(0,1)).x; print('escala en reposo',k0); rep('T70 rep',err(s70['nom'],esc=np.linalg.norm(s70['nom'](z0))/np.linalg.norm(sp['nom'](z0))))
gs=.1; f=lambda a:m(a,gs,s70); e2=least_squares(lambda p:m(z0,p[0])*p[1]-f(z0),(0,1)).x; print('con 0,1 mm y 70: escala,juego',e2[::-1]); rep('T70 rep+lat',err(f,gs,e2[1]))
# corrección: calibrar a 20 y 70 °C; en reposo se despeja (juego, temperatura) y se usa la tabla intermedia
def mt(a,g,h): return m(a,g)*(1-h)+m(a,g,s70)*h
def corr(n,T,g,dr=0.,extra=0.):
    sT={k:CubicSpline(Q[::-1],U(k,T)[::-1]) for k in S}; f=lambda a:m(a,g,sT)*(1+extra)
    p=least_squares(lambda p:mt(z0,p[0],p[1])-f(z0+dr),(0,.5)).x; print(n,'juego %.3f temp %.0f'%(p[0],20+50*p[1]))
    rep(n,np.array([least_squares(lambda x:mt(x[0],x[1],p[1])-f(a),(a,p[0])).x[0]-a for a in q]))
corr('T45',45,.1); corr('T70b',70,.1); corr('T85',85,.1); corr('T0',0,.1); corr('T70 rep01',70,.1,.1); corr('T70 rep05',70,.1,.05); corr('amp1',45,.1,0,.01)
json.dump(res,open('ips2550.json','w'),indent=1,default=float)
