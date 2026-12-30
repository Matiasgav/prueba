"""Verificación dinámica del palpador con los parámetros del modelo 3D y los golpes del balancín (datos/*.npz de cuna_balancin.py).
Sensor: ADXL382, +-60 g, segundo orden a -3 dB en 8 kHz (Q 0,707, supuesto), ruido 55 ug/raiz(Hz), 16 kHz de muestreo (supuesto), solo el eje normal a la placa.
Uso: verificacion.py  -> verificacion.json y tablas"""
import json,math,os,sys,glob,numpy as np,dinamica as Q,perfil as F,resorte as S; from scipy.signal import butter,sosfiltfilt,sosfilt
D=os.path.dirname(os.path.abspath(__file__)); M=json.load(open(D+'/../cad/masas_lamina.json'))
NIV=['muy_ajustada','ajustada','moderada','floja','muy_floja_juego']; ALT=(3,5,8,10); FS=16000
r=F.RC*1e-3; LAM=json.load(open(D+'/../cad/lamina.json'))      # rigideces y tensiones de cad/fe.py
BASE=dict(r=r,J=M['J']*1e-9,mp=M['mp_mg']*1e-6,mt=M['mt_mg']*1e-6,k1=LAM['k1']*1e3,k2=LAM['k2']*1e3,kx1=2e4,kx2=5e4,z=.005,R=2e-3,mu=.2,be=F.AC,fp=.2)
PULSO=lambda ms:ms*math.pi/2/80e-6*np.sin(np.pi*np.arange(80)/80)      # sacudida del perno: medio seno de 80 us que le deja al chasis una velocidad ms (m/s)
SOS8=butter(2,8000,fs=1e6,output='sos')
_c={}
def onda(n,v,h):
    if (n,v,h) in _c: return _c[n,v,h]
    f=f'{D}/datos/{n}__{v}.npz'
    if not os.path.exists(f): return None
    z=np.load(f); t=F.giro(h); x=F.XP+F.rot(F.CT,t)[0]-14*math.cos(math.radians(np.interp(h,[3,10],[.8,31]))); dd=z['d']; i=min(max(np.searchsorted(dd,x)-1,0),len(dd)-2); s=(x-dd[i])/(dd[i+1]-dd[i])
    o=dict(t=z['t'],w=((1-s)*z['w'][:,i]+s*z['w'][:,i+1])[:,None],vw=((1-s)*z['vw'][:,i]+s*z['vw'][:,i+1])[:,None],x=x); _c[n,v,h]=o; return o
def leer(a,rng=np.random.default_rng(1),fondo=60.):      # a en m/s2 cada 1 us -> lecturas en g y pico antes del recorte
    y=sosfilt(SOS8,a)/9.81; k=np.arange(0,len(y),1e6/FS).astype(int); m=y[k]+rng.normal(0,55e-6*math.sqrt(FS/2),len(k)); return np.clip(np.round(m/.002)*.002,-fondo,fondo),abs(y).max()
def banda(m,b): q=sosfiltfilt(butter(4,b,'band',fs=FS,output='sos'),np.r_[np.zeros(64),m,np.zeros(64)]); return np.sum(q*q)/FS
def indice(m,b,E): return math.log10(banda(m,b)/(E/5e-3))
def caso(n,v,h,pin=None,puro=False,**k):
    d=onda(n,v,h)
    if d is None: return None
    p={**BASE,'F0':S.fuerza(h),**k}; E=float(np.load(f'{D}/datos/{n}__{v}.npz')['E']); al=F.AC+F.giro(h); t,a,fc,l1,l2,al_=Q.simular(d,p,al,pin=pin); a=a+.01*al_      # 1 % de cruce del eje lateral
    if puro: return t,a,fc
    m,pk=leer(a); return dict(Fmin=float(fc.min()),sep=float((fc<=0).mean()*100),Fmax=float(fc.max()),hunde=float((l1+l2).max()*1e3),pico=float(pk),indice=indice(m,(1000,3000),E))
def tabla(tit,hs=ALT,vs=('base','Em','Ep','km','kp'),**k):
    R={}; print('---',tit)
    for h in hs:
        for n in NIV:
            q=[c for c in(caso(n,v,h,**k) for v in vs) if c]
            if q: x=[c['indice'] for c in q]; R[f'{n}|{h}']=dict(n=len(q),Fmin=min(c['Fmin'] for c in q),sep=max(c['sep'] for c in q),pico=max(c['pico'] for c in q),hunde=max(c['hunde'] for c in q),imin=min(x),imax=max(x),ibase=q[0]['indice']); print(f'{h:3d} mm {n:16s} {len(q)}  Fmin %.2f N  separado %.1f %%  pico %.0f g  hunde %.3f mm  índice %.2f a %.2f'%tuple(R[f'{n}|{h}'][c] for c in('Fmin','sep','pico','hunde','imin','imax')),flush=True)
    return R
if __name__=='__main__':
    print({k:float('%.4g'%v) for k,v in BASE.items()},'f1 = %.0f Hz'%(math.sqrt((BASE['k1']+BASE['k2'])/BASE['mp'])/2/math.pi)); R={}
    R['base']=tabla('base'); b=dict(hs=(3,10),vs=('base',))
    for nom,k in dict(mu0=dict(mu=.05),mu35=dict(mu=.35),blanda=dict(k1=BASE['k1']*.85,k2=BASE['k2']*.85),dura=dict(k1=BASE['k1']*1.15,k2=BASE['k2']*1.15),amort1=dict(z=.0025),amort2=dict(z=.01),pesada=dict(mp=BASE['mp']*1.1),chasis=dict(pin=PULSO(.0076))).items(): R[nom]=tabla(nom,**b,**k)
    print('--- golpe de 10 mJ y estados con defecto local'); X=R['extremos']={}
    for f in sorted(glob.glob(D+'/datos/*.npz')):
        n,v=os.path.basename(f)[:-4].split('__')
        if v=='fuerte' or n not in NIV:
            for h in(3,10): c=X[f'{n}|{v}|{h}']=caso(n,v,h); print(f'{n:22s}{v:7s}{h:3d}  Fmin %.2f  separado %.2f %%  pico %.0f  índice %.2f'%(c['Fmin'],c['sep'],c['pico'],c['indice']))
    print('--- sacudida del chasis, cuña a 10 mm: índice por nivel'); C=R['sacudida']={}
    for m in(0,.0076,.02,.05):
        for fp in(.2,1.): C[f'{m}|{fp}']=[caso(n,'base',10,pin=PULSO(m),fp=fp)['indice'] for n in NIV]; print(m*1e3,'mm/s, llega',fp,np.round(C[f'{m}|{fp}'],2))
    print('--- descartado: sensor atornillado en el piso del brazo (a 0,62 del radio), lámina de 15,7 N/mm'); B=R['en_brazo']={}
    for n in NIV: B[n]=.62*caso(n,'base',5,k1=15.7e3,k2=1e7)['pico']
    print({k:round(v,1) for k,v in B.items()})
    json.dump(R,open(D+'/verificacion.json','w'),indent=0)
