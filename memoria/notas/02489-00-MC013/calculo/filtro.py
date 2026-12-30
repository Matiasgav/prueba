"""¿Hace falta el filtro mecánico? Mismos golpes, tres montajes del sensor:
  rigido : punta y sensor fijos al brazo (o a un émbolo vertical): una masa M sobre el contacto de Hertz, con la fuerza del resorte
  apoyo  : punta y sensor en una plataforma liviana m sobre patas blandas k2, sin araña
  filtro : el diseño, dinamica.py
Sensor de rango G y ancho de banda BW (segundo orden); después, el mismo índice de 1 a 3 kHz.   -> filtro.json"""
import json,math,numpy as np,numba as nb,verificacion as V,resorte as S,perfil as F
from scipy.signal import butter,sosfilt,sosfiltfilt
from dinamica import EST
KC=4/3*EST*math.sqrt(2e-3)
@nb.njit(cache=True)
def _uno(tw,w,vw,h,N,m,M,k2,c2,F0,chi,KC):      # m sobre la cuña; m--k2,c2--M; M empujada con F0. M=0: una sola masa
    x=v=X=Vv=0.; d0=(F0/KC)**(2/3); n=N//10; a=np.empty(n); fc=np.empty(n); j=0
    for i in range(N):
        t=i*h
        while j<len(tw)-2 and tw[j+1]<t: j+=1
        s=min(max((t-tw[j])/(tw[j+1]-tw[j]),0.),1.); wi=w[j]+s*(w[j+1]-w[j]); vi=vw[j]+s*(vw[j+1]-vw[j])
        d=d0+wi-x; f=0.
        if d>0: f=max(KC*d**1.5*(1+chi*(vi-v)),0.)
        if M>0: q=k2*(x-X)+c2*(v-Vv); ac=(f-F0-q)/m; Vv+=h*q/M; X+=h*Vv
        else: ac=(f-F0)/m
        v+=h*ac; x+=h*v
        if i%10==0: a[i//10]=ac; fc[i//10]=f
    return a,fc
def montaje(n,v,H,tipo,m=None,M=0.,f=0.,R=2e-3,z=.01,F0=None):      # M, f: resto del brazo unido a la punta con un modo libre de f Hz
    d=V.onda(n,v,H); F0=F0 or S.fuerza(H); T=d['t'][-1]; h=1e-7; N=int(T/h)
    if tipo=='filtro': t,a,fc=V.caso(n,v,H,puro=True); return a,fc
    m=m*1e-3; M=M*1e-3 if tipo=='rigido' else V.M['Meq_g']*1e-3; k2=(2*math.pi*f)**2*m*M/(m+M) if tipo=='rigido' and M else V.BASE['k2']
    return _uno(d['t'],d['w'][:,0],d['vw'][:,0],h,N,m,M,k2,2*z*math.sqrt(k2*(m*M/(m+M) if f else m)),F0,.3,KC*math.sqrt(R/2e-3))
def leer(a,G,BW,fs=1e6):
    y=sosfilt(butter(2,min(BW,2e5),fs=fs,output='sos'),a)/9.81; return np.clip(y,-G,G),abs(y).max()
def ind(y,E,fs=1e6,b=(1000,3000)): q=sosfiltfilt(butter(4,b,'band',fs=fs,output='sos'),np.r_[np.zeros(4000),y,np.zeros(4000)]); return math.log10((q*q).sum()/fs/(E/5e-3))
SENS=dict(g60=(60,8e3),g200=(200,8e3),g500=(500,24e3),g2000=(2000,20e3))
MONT=dict(vertical_2g=('rigido',2.),rigido_1g=('rigido',1.05),apoyo_03g=('apoyo',.31),filtro=('filtro',None))
if __name__=='__main__':
    R={}
    for nm,(tp,m) in MONT.items():
        for H in(3,10):
            print('==',nm,H,'mm')
            for n in V.NIV:
                r={}
                for v in('base','Em','Ep','km','kp'):
                    a,fc=montaje(n,v,H,tp,m); E={'base':5e-3,'Em':4.5e-3,'Ep':5.5e-3}.get(v,5e-3)
                    r.setdefault('sep',[]).append(float((fc<=0).mean()*100)); r.setdefault('fmax',[]).append(float(fc.max()))
                    for s,(G,B) in SENS.items():
                        y,p=leer(a,G,B); r.setdefault(s,[]).append(ind(y,E)); r.setdefault(s+'_pico',[]).append(float(p))
                R[f'{nm}|{H}|{n}']=r; print(f'{n:16s} sep %4.1f%% Fmax %5.1f N | '%(max(r['sep']),max(r['fmax']))+' | '.join(f"{s} pico {max(r[s+'_pico']):5.0f} ind {min(r[s]):5.2f}..{max(r[s]):5.2f}" for s in SENS),flush=True)
    json.dump(R,open('filtro.json','w'),indent=0)
