"""Transmisibilidad del palpador (aceleración del sensor / aceleración de la cuña), corrección, energía leída contra energía entregada, y pernito de PEEK.  -> transferencia.json"""
from puente import *; from sensor import *; from requisito import _dos
TAU=.5e-3      # ventana exp(-t/TAU): apaga la señal antes del corte a 3 ms y la corrección sigue siendo exacta (transformada en s = 1/TAU + j w)
R={}; BANDAS=((500,1000),(1000,2000),(500,2000),(2000,3200))
def cont(F0,K=KC): return 1.5*K**(2/3)*F0**(1/3)      # rigidez del contacto, N/m
def T(f,H,M=None,k=None,eta=ETA,kc=None,esc=1.,sg=0.):
    M=(M or MQ)*1e-3; k=(k or kh(H))*1e3; kc=kc or cont(S.fuerza(H)); c=eta*math.sqrt(k*M); s=(sg+2j*np.pi*np.asarray(f,float))/esc; q=k+c*s; z=1/(1/q+1/(kc)); m=MT*1e-3      # punta m entre contacto kc y puente q
    return kc*q/((kc+q+m*s*s)*(q+M*s*s)-q*q)
def fft(a,fs=1e6,N=2**15): return np.fft.rfftfreq(N,1/fs),np.fft.rfft(np.r_[a*np.exp(-np.arange(len(a))/fs/TAU),np.zeros(N-len(a))])/fs
def acel(d,n): 
    t=np.arange(n)*1e-6; v=np.interp(t,d['t'],d['vw'][:,0]); v=sosfilt(butter(4,2e4,fs=1e6,output='sos'),v); return np.gradient(v,1e-6)
def en(f,A,b): m=(f>=b[0])&(f<=b[1]); return 2*np.trapezoid(abs(A[m])**2,f[m])
def ev(f,A,b): m=(f>=b[0])&(f<=b[1]); return 2*np.trapezoid(abs(A[m]/(2*np.pi*f[m]))**2,f[m])      # integral de la velocidad al cuadrado
f=np.arange(10,12000,5.)
for H in(3,10):
    t=abs(T(f,H)); fr=f[t.argmax()]; g=lambda x:f[np.argmax(t>1+x)]; b=f[(f>fr)&(t<1)][0]; R[f'T{H}']=dict(fr=float(fr),pico=float(t.max()),f5=float(g(.05)),f10=float(g(.1)),f25=float(g(.25)),f41=float(g(.413)),baja=float(b)); print('cuña a',H,'mm: resonancia %.0f Hz x%.0f; +5%% en %.0f, +10%% en %.0f, +25%% en %.0f, +3 dB en %.0f; vuelve a 1 en %.0f Hz'%(fr,t.max(),g(.05),g(.1),g(.25),g(.413),b),{x:round(float(abs(T([x],H))[0]),2) for x in(500,1000,1500,2000,2500,3000,4000,6000,10000)})
rng=np.random.default_rng(5)
print('\nenergía (dB, integral de a^2 / energía entregada): cuña verdadera | sensor | corregido | corregido con resonancia errada 5%')
for E,H,ps in((5.8,3,(.1,.14,.2,.355,.68)),(5.8,10,(.14,.355,.68)),(2.5,3,(.14,.68)),(8.2,10,(.14,.68)),(16.9,10,(.14,.68))):
    for p in ps:
        if not existe(E,p,'c'): continue
        d=V.onda(f'o{E:g}/p{p:.3f}_c','base',H); a,fc,_=dos(d,H,MT,MQ,kh(H),ETA,None); w=acel(d,len(a)); f1,W=fft(w); f1,A=fft(a); f2=np.maximum(f1,1); C=A/T(f2,H,sg=1/TAU); C5=A/T(f2,H,esc=1.05,sg=1/TAU); db=lambda x:10*math.log10(x/E/96.2*1e0)
        r={}
        for b in BANDAS: r[str(b)]=[db(en(f2,x,b)) for x in(W,A,C,C5)]
        vt=ev(f2,W,(200,20000)); r['fr_vel']=[ev(f2,W,b)/vt for b in((200,1000),(1000,2000),(2000,3200),(3200,20000))]; at=en(f2,W,(200,20000)); r['fr_ac']=[en(f2,W,b)/at for b in((200,1000),(1000,2000),(2000,3200),(3200,20000))]
        R[f'{E}|{H}|{p}']=r; print(E,H,p,'pico cuña %.0f g'%(abs(w).max()/9.81),' '.join(f'{b[0]}-{b[1]}: '+'|'.join('%.1f'%x for x in r[str(b)]) for b in BANDAS),' vel% <1k,1-2k,2-3,2k,>3,2k:',[round(100*x) for x in r['fr_vel']],'ac%',[round(100*x) for x in r['fr_ac']],flush=True)
print('\npernito'); 
Ea=1/((1-.3**2)/200e9); Eg=1/(1/EST-1/Ea)
for nom,E1,mt in(('acero',200e9/(1-.09),MT),('PEEK, una pieza con la barra',4e9/(1-.16),MT-.0526*(1-1.3/7.7)),):
    for Rr in(2e-3,5e-3):
        Es=1/(1/E1+1/Eg); K=4/3*Es*math.sqrt(Rr); 
        for H,p in((3,.14),(10,.14),(3,.68)):
            d=V.onda(f'o5.8/p{p:.3f}_c','base',H); F0=S.fuerza(H); k=kh(H)*1e3; M=MQ*1e-3; a,fc=_dos(d['t'],d['w'][:,0],d['vw'][:,0],2e-8,int(d['t'][-1]/2e-8),mt*1e-3,M,k,ETA*math.sqrt(k*M),F0,.236,K,0); ks=1/(1/k+1/cont(F0,K)); pr=lambda F:(6*F*Es*Es/Rr**2/math.pi**3)**(1/3)/1e6
            print(nom,'R%g'%(Rr*1e3),H,p,'punta %.0f mg contacto %.0f, total %.0f N/mm, resonancia %.0f Hz, Fmin %.2f, aire %.1f, presión pico %.0f MPa'%(mt*1e3,cont(F0,K)/1e3,ks/1e3,math.sqrt(ks/M)/2/math.pi,fc.min(),(fc<=0).mean()*100,pr(fc.max())))
print('\nsensor sobre el botón: masa de la punta con sensor, plaquita y parte del flexible')
for mt in(.09,.11,.13):
    for H,p in((3,.14),(10,.14),(3,.68)):
        d=V.onda(f'o5.8/p{p:.3f}_c','base',H); F0=S.fuerza(H); k=kh(H)*1e3; M=(MQ-.05)*1e-3; a,fc=_dos(d['t'],d['w'][:,0],d['vw'][:,0],5e-8,int(d['t'][-1]/5e-8),mt*1e-3,M,k,ETA*math.sqrt(k*M),F0,.236,KC,0); x=(fc-F0)/(mt*1e-3); y=a*M/(mt*1e-3); ap=sosfilt(butter(4,3200,fs=1e6,output='sos'),x-y)/9.81
        print(mt,H,p,'Fmin %.2f aire %.1f%% pico en el botón %.0f g sin filtrar, %.0f g con 3,2 kHz; resonancia %.1f kHz'%(fc.min(),(fc<=0).mean()*100,abs(x-y).max()/9.81,abs(ap).max(),math.sqrt((cont(F0)+k)/(mt*1e-3))/2/math.pi/1e3),flush=True)
json.dump(R,open(V.D+'/transferencia.json','w'),indent=0,default=float)
