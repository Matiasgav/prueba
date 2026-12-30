"""¿Es rápido el ADXL372? Lectura (1 a 2 kHz, dB) con sensor ideal y con el sensor real: filtro de 4 polos en 3,2 kHz, 6,4 kHz de muestreo en fase al azar, 0,1 g por cuenta, +-200 g y ruido.  -> sensor.json
Ruido: 0,35 g eficaces con 1,6 kHz de banda (hoja del ADXL372), pasado a 3,2 kHz con la raíz de la banda."""
from puente import *; from scipy.signal import butter,sosfilt,resample_poly
def real(a,E,rng,ru=.35*math.sqrt(2),fs=6400.,G=200,q=.1,n=40):
    y=sosfilt(butter(4,3200,fs=1e6,output='sos'),np.r_[a,np.zeros(1500)])/9.81; p=1e6/fs; o=[]
    for _ in range(n):
        i=rng.uniform(0,p)+np.arange(int((len(y)-p)/p))*p; s=np.interp(i,np.arange(len(y)),y); s=np.clip(np.round((s+rng.normal(0,ru,len(s)))/q)*q,-G,G)
        N=1024; F=np.fft.rfft(np.r_[s,np.zeros(N-len(s))]); f=np.fft.rfftfreq(N,1/fs); m=(f>=BL[0])&(f<=BL[1]); o.append(10*math.log10(2*(abs(F[m])**2).sum()/N/fs/(E*1e-3/5e-3)))
    return o
def ideal(a,E):
    N=2**15; F=np.fft.rfft(np.r_[a/9.81,np.zeros(N-len(a))]); f=np.fft.rfftfreq(N,1e-6); m=(f>=BL[0])&(f<=BL[1]); return 10*math.log10(2*(abs(F[m])**2).sum()/N/1e6/(E*1e-3/5e-3))
if __name__=='__main__':
    rng=np.random.default_rng(3); R={}
    for H in(3,10):
        for p in(.035,.1,.14,.2,.355,.68):
            a,fc,_=dos(V.onda(f'o5.8/p{p:.3f}_c','base',H),H,MT,MQ,kh(H),ETA,None); r=real(a,5.8,rng); y=sosfilt(butter(4,3200,fs=1e6,output='sos'),a)/9.81; z=real(a*0,5.8,rng)
            R[f'{H}|{p}']=dict(ideal=ideal(a,5.8),media=float(np.mean(r)),disp=float(np.std(r)),pico=float(abs(y).max()),piso=float(np.mean(z))); print(H,'mm',p,'MPa: ideal %.1f dB, real %.1f ± %.2f, pico que ve el sensor %.0f g, piso de ruido %.0f dB'%(R[f'{H}|{p}']['ideal'],np.mean(r),np.std(r),abs(y).max(),np.mean(z)),flush=True)
    json.dump(R,open(V.D+'/sensor.json','w'),indent=0)
