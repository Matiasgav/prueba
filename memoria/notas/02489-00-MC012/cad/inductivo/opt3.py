import sys,numpy as np,time
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
tag,seed=sys.argv[1],int(sys.argv[2]); d0=np.load('A.npz'); D=abs(d0['D']); L0=d0['L0']; z={}
for p in range(len(__import__('glob').glob(tag+'_?.npz'))):
    f=np.load(f'{tag}_{p}.npz'); z.update({k:f[k] for k in f.files})
Q=z['Q']; S={k:np.real((D+v[:,1:])/(L0+v[:,:1])) for k,v in z.items() if k!='Q'}; NM=.0014    # ruido relativo a plena salida: 2 mV sobre ~1,4 V
dq=np.gradient(S['nom'],Q,axis=0); dg=(S['g+']-S['g-'])/.6
def lin(W):
    U=S['nom']@W; J1,J2=dq@W,dg@W; det=J1[:,0]*J2[:,1]-J1[:,1]*J2[:,0]; det=np.where(abs(det)<1e-12,1e-12,det)
    inv=np.c_[J2[:,1],-J2[:,0]]/det[:,None]                  # fila que da el ángulo
    fs=np.abs(U).max(); ru=NM*fs*np.hypot(*inv.T); e={k:((S[k]-S['nom'])@W*inv).sum(1) for k in('x','z','tilt')}
    return ru,e,U,fs
def costo(W):
    U=S['nom']@W
    if abs(U).max()<.02: return 1e3
    ru,e,_,_=lin(W); return 4*np.sqrt((ru**2).mean())+2*ru.max()+sum(np.sqrt((v**2).mean())+.3*np.abs(np.gradient(v,Q)).max()*10 for v in e.values())
rng=np.random.default_rng(seed); best=(1e9,); t0=time.time(); x=np.linspace(-1,1,14)
while time.time()-t0<40:
    W=np.array([np.clip(np.round(2*np.sin(rng.uniform(1,5)*x+rng.uniform(0,6.3))),-2,2) for _ in(0,1)]).T; c=costo(W); m=True
    while m:
        m=False
        for i in range(14):
            for j in(0,1):
                for v in range(-2,3):
                    o=W[i,j]
                    if v==o: continue
                    W[i,j]=v; c2=costo(W)
                    if c2<c-1e-6: c=c2;m=True
                    else: W[i,j]=o
    if c<best[0]: best=(c,W.copy())
c,W=best; ru,e,U,fs=lin(W); print('##',tag,'costo %.2f'%c,'Rx1',W[:,0].astype(int).tolist(),'Rx2',W[:,1].astype(int).tolist())
print('  señal/emisora %.1f..%.1f %% / %.1f..%.1f %%'%tuple(100*v for v in(U[:,0].min(),U[:,0].max(),U[:,1].min(),U[:,1].max())),'ruido por lectura ° %.3f..%.3f'%(ru.min(),ru.max()))
# inversión completa (ángulo, separación) con tabla en -0,3 / 0 / +0,3 mm y prueba en puntos no usados
s={k:CubicSpline(Q[::-1],(S[k]@W)[::-1]) for k in S}
def u(q,g): t=g/.3; return s['nom'](q)+t/2*(s['g+'](q)-s['g-'](q))+t*t/2*(s['g+'](q)+s['g-'](q)-2*s['nom'](q))
q=np.arange(31,-31.1,-1.); 
for k,g in(('m+',.15),('m-',-.15),('x',0),('z',0),('tilt',0)):
    E=np.array([least_squares(lambda p:(u(p[0],p[1])-s[k](a))/fs,(a,g*.5),xtol=1e-12,ftol=1e-12).x[0]-a for a in q]); v=np.array([np.polyfit(q[i:i+11],E[i:i+11],1)[0]*100 for i in range(len(q)-10)])
    print('  %-5s error ángulo máx %.2f°; velocidad en 10°: mediana %.1f %%, máx %.1f %%'%(k,abs(E).max(),np.median(abs(v)),abs(v).max()))
