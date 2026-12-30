"""Todo en el tiempo, golpe a golpe: sensor ADXL372 contra ADXL1004, corrección en el tiempo, y rozamiento de las guías mientras mide.  Uso: transitorio.py sensor|roce|vertical"""
import io,contextlib,sys; from scipy.signal import sosfiltfilt
q=sys.argv[1]; sys.argv=['x']
with contextlib.redirect_stdout(io.StringIO()): from transferencia import *
def onda(p,x,E=5.8,s='c'): z=np.load(f'{V.D}/datos/o{E:g}/p{p:.3f}_{s}__base.npz'); i=int(np.argmin(abs(z['d']-x))); return dict(t=z['t'],w=z['w'][:,i:i+1],vw=z['vw'][:,i:i+1])
@nb.njit(cache=True)
def din(tw,w,vw,h,N,mt,M,k,c,F0,chi,KC,Ff,kf):          # como _dos, más un rozamiento Ff (N) entre la masa y el chasis, con adherencia kf (N/m)
    x=v=X=Vv=0.; d0=(F0/KC)**(2/3); n=N//20; a=np.empty(n); fc=np.empty(n); j=0; g=0.
    for i in range(N):
        t=i*h
        while j<len(tw)-2 and tw[j+1]<t: j+=1
        s=min(max((t-tw[j])/(tw[j+1]-tw[j]),0.),1.); wi=w[j]+s*(w[j+1]-w[j]); vi=vw[j]+s*(vw[j+1]-vw[j]); d=d0+wi-x; f=max(KC*d**1.5*(1+chi*(vi-v)),0.) if d>0 else 0.
        r=0.
        if Ff>0:
            r=kf*(X-g)
            if abs(r)>Ff: r=Ff if r>0 else -Ff; g=X-r/kf
        qk=k*(x-X)+c*(v-Vv); v+=h*(f-F0-qk)/mt; x+=h*v; ac=(qk-r)/M; Vv+=h*ac; X+=h*Vv
        if i%20==0: a[i//20]=ac; fc[i//20]=f
    return a,fc
def corre(d,mt,M,k,eta,F0,Ff=0.,kf=2e6): M*=1e-3; k*=1e3; h=5e-8; return din(d['t'],d['w'][:,0].astype(float),d['vw'][:,0].astype(float),h,int(d['t'][-1]/h),mt*1e-3,M,k,eta*math.sqrt(k*M),F0,.236,KC,Ff,kf)
SEN={'ADXL372':dict(fs=6400,fp=3200,np=4,ru=.35/math.sqrt(1600),G=200,q=.1,fr=16e3),'ADXL1004':dict(fs=200e3,fp=30e3,np=2,ru=125e-6,G=500,q=1000/2**14,fr=45e3)}
def leida(a,s,rng):            # g muestreados, con la resonancia propia (Q=5 supuesto), filtro, ruido, cuentas y tope
    w0=2*np.pi*s['fr']; f=np.fft.rfftfreq(2**14,1e-6); y=np.fft.irfft(np.fft.rfft(a/9.81,2**14)/(1-(f/s['fr'])**2+1j*f/s['fr']/5))[:len(a)+1500]; y=sosfilt(butter(s['np'],s['fp'],fs=1e6,output='sos'),np.clip(y,-2*s['G'],2*s['G'])); p=1e6/s['fs']; i=rng.uniform(0,p)+np.arange(int((len(a)-p)/p))*p; z=np.interp(i,np.arange(len(y)),y)+rng.normal(0,s['ru']*math.sqrt(min(s['fp']*1.1,s['fs']/2)),len(i)); return i/1e6,np.clip(np.round(z/s['q'])*s['q'],-s['G'],s['G'])
R={}
if q=='sensor':
    F0=S.fuerza(3); BB=((1000,3000),(3000,6000),(6000,10000)); rng=np.random.default_rng(2)
    for x in(17.5,25):
        for nom,k,M,z in(('hoy',640,1.92,.015),('rígida y liviana',640,1.15,.1)):
            for p in(.14,.68):
                d=onda(p,x); a,fc=corre(d,MT,M,k,2*z,F0); wv=acel(d,len(a)); f1,W=fft(wv); l=f'{x} mm, {nom}, {p} MPa: Fmin {fc.min():.2f} N, aire {(fc<=0).mean()*100:.1f}%, pico {abs(a).max()/9.81:.0f} g |'
                for sn,s in SEN.items():
                    o={b:[] for b in BB}
                    for _ in range(25):
                        t,y=leida(a,s,rng); N=2**15 if s['fs']>1e5 else 1024; ff=np.fft.rfftfreq(N,1/s['fs']); sg=1/TAU; Y=np.fft.rfft(np.r_[y*9.81*np.exp(-t/TAU),np.zeros(N-len(y))])/s['fs']; sc=(sg+2j*np.pi*ff)/2/np.pi/1j; pol=butter(s['np'],s['fp'],analog=True,output='zpk'); H=np.prod([1/(1j*sc-r) for r in pol[1]],0)*pol[2]/(1-(sc/s['fr'])**2+1j*sc/s['fr']/5); C=Y/H/T(np.maximum(ff,1),3,M=M,k=k,eta=2*z,sg=sg)
                        for b in BB:
                            if b[1]<s['fs']/2: o[b].append(10*math.log10(en(ff,C,b)/en(f1,W,b)))
                    R[f'{x}|{nom}|{p}|{sn}']={str(b):[float(np.mean(v)),float(np.std(v))] for b,v in o.items() if v}; l+=f' {sn}: '+' '.join(f'{b[0]//1000}-{b[1]//1000}k {np.mean(v):+.1f}±{np.std(v):.1f}' for b,v in o.items() if v)+' |'
                print(l,flush=True)
if q=='roce':                  # cuánto corre la lectura el rozamiento de las guías
    F0=S.fuerza(3)
    for nom,x,M in(('pivote',17.5,1.92),('vertical',25,3.)):
        for p in(.14,.355,.68):
            d=onda(p,x); base=None; l=[]
            for Ff in(0.,.02,.05,.1,.2,.5,1.):
                a,fc=corre(d,MT,M,640,.03,F0,Ff); f1,A=fft(a); e=10*math.log10(en(f1,A,(1000,3000))); e2=10*math.log10(en(f1,A,(3000,8000))); base=base or (e,e2); l.append((Ff,round(e-base[0],1),round(e2-base[1],1)))
            R[f'{nom}|{p}']=l; print(nom,p,'MPa, roce N: corrimiento dB en 1-3k / 3-8k:',' '.join(f'{u[0]}: {u[1]:+.1f}/{u[2]:+.1f}' for u in l),flush=True)
if q=='vertical':
    for F0 in(3.,4.):
        for M in(2.,3.,4.):
            for k in(350,640,1000):
                l=[]
                for E,p in((5.8,.14),(5.8,.68),(8.2,.14)):
                    a,fc=corre(onda(p,25,E),MT,M,k,.03,F0); l.append((float((fc<=0).mean()*100),float(fc.min()),float(abs(a).max()/9.81)))
                R[f'{F0}|{M}|{k}']=l; print(f'F0 {F0} N, carro {M} g, barra {k} N/mm: aire%/Fmin/pico g',' '.join('%.1f/%.2f/%.0f'%u for u in l),flush=True)
if q=='boton':                 # botón que roza con las paredes de su agujero: el roce trabaja en paralelo con la barra
    @nb.njit(cache=True)
    def dib(tw,w,vw,h,N,mt,M,k,c,F0,chi,KC,Ff,kf):
        x=v=X=Vv=0.; d0=(F0/KC)**(2/3); n=N//20; a=np.empty(n); fc=np.empty(n); j=0; g=0.
        for i in range(N):
            t=i*h
            while j<len(tw)-2 and tw[j+1]<t: j+=1
            s=min(max((t-tw[j])/(tw[j+1]-tw[j]),0.),1.); wi=w[j]+s*(w[j+1]-w[j]); vi=vw[j]+s*(vw[j+1]-vw[j]); d=d0+wi-x; f=max(KC*d**1.5*(1+chi*(vi-v)),0.) if d>0 else 0.; r=kf*(x-X-g)
            if abs(r)>Ff: r=Ff if r>0 else -Ff; g=x-X-r/kf
            qk=k*(x-X)+c*(v-Vv)+r; v+=h*(f-F0-qk)/mt; x+=h*v; Vv+=h*qk/M; X+=h*Vv
            if i%20==0: a[i//20]=qk/M; fc[i//20]=f
        return a,fc
    F0=S.fuerza(3)
    for p in(.14,.68):
        d=onda(p,17.5); b=None; l=[]
        for Ff in(0.,.05,.1,.2,.5,1.,2.):
            M=1.92e-3; a,fc=dib(d['t'],d['w'][:,0].astype(float),d['vw'][:,0].astype(float),2e-8,int(d['t'][-1]/2e-8),MT*1e-3,M,640e3,.03*math.sqrt(640e3*M),F0,.236,KC,Ff,2e6); f1,A=fft(a,fs=2.5e6,N=2**16) if len(a)>4000 else fft(a); e=[10*math.log10(en(f1,A,z)) for z in((1000,3000),(3000,8000))]; b=b or e; l.append((Ff,round(e[0]-b[0],1),round(e[1]-b[1],1),round(float((fc<=0).mean()*100),1)))
        R[str(p)]=l; print('botón',p,'roce N: 1-3k/3-8k dB, aire%:',' '.join('%g: %+.1f/%+.1f, %.1f'%u for u in l),flush=True)
if q=='flotante':              # cabezal de medición apoyado en goma dentro del carro; carro trabado del todo (peor caso)
    for x,M in((25,1.9),):
        for p in(.14,.355,.68):
            d=onda(p,x); a0,_=corre(d,MT,M,640,.03,3.5); f1,A0=fft(a0); l=[]
            for kp in(15,30,60):
                a,fc=corre(d,MT,M,640,.03,3.5,1e3,kp*1e3); f1,A=fft(a); l.append((kp,round(10*math.log10(en(f1,A,(1000,3000))/en(f1,A0,(1000,3000))),1),round(10*math.log10(en(f1,A,(3000,8000))/en(f1,A0,(3000,8000))),1),round(float(fc.min()),2)))
            R[str(p)]=l; print('flotante',p,'goma N/mm: 1-3k/3-8k dB, Fmin',' '.join('%g: %+.1f/%+.1f, %.2f'%u for u in l),flush=True)
json.dump(R,open(V.D+f'/transitorio_{q}.json','w'),indent=0)
