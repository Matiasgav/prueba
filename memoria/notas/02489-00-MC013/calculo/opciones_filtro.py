"""Qué frecuencias sirven, y qué filtro mecánico se acerca al ideal (1 hasta el corte, 0 después) sin que la punta despegue.  Uso: opciones_filtro.py bandas|corte|amort  -> opciones_filtro_<..>.json"""
import io,contextlib,sys; from scipy.signal import sosfiltfilt
q=sys.argv[1]; sys.argv=['x']
with contextlib.redirect_stdout(io.StringIO()): from transferencia import *
R={}; OCT=((300,600),(600,1000),(1000,1500),(1500,2000),(2000,3200),(3200,5000),(5000,8000),(8000,12000)); PS=(.1,.14,.2,.355,.68)
if q=='bandas':        # movimiento verdadero de la cuña; sin palpador
    nd=.35*9.81/math.sqrt(1600)      # ruido, m/s2/raiz(Hz)
    for H in(3,10):
        print('cuña a',H,'mm: nivel en dB respecto de la ajustada, para',PS,'| lo que cambia por posición | sensor sobre ruido en la ajustada')
        for b in OCT:
            L={p:[10*math.log10(en(*fft(acel(V.onda(f'o5.8/p{p:.3f}_{s}','base',H),2999)),b)) for s in 'ce'] for p in PS}; m={p:sum(v)/2 for p,v in L.items()}; r=[m[p]-m[.68] for p in PS]; dis=max(abs(v[0]-v[1]) for v in L.values()); ru=10*math.log10(nd*nd*(b[1]-b[0])*TAU/2)
            R[f'{H}|{b}']=dict(rel=r,disp=dis,sr=m[.68]-ru); print(b,[round(x,1) for x in r],'monótona' if all(a>c for a,c in zip(r,r[1:])) else 'NO monótona','| %.1f | %.0f dB'%(dis,m[.68]-ru),flush=True)
if q=='corte':         # filtro ideal (recorte exacto en frecuencia): aceleración pico que quedaría en la masa del brazo
    F0=S.fuerza(3); print('límite para no despegar: F0/M = %.0f g con todo el brazo (%.2f g); %.0f g con solo la punta'%(F0/MQ/9.81e-3,MQ,F0/MT/9.81e-3)); R['lim']=F0/MQ/9.81e-3
    for E,H,p in((5.8,3,.1),(5.8,3,.14),(5.8,3,.355),(5.8,3,.68),(8.2,10,.14),(16.9,10,.14)):
        w=acel(V.onda(f'o{E:g}/p{p:.3f}_c','base',H),2999)/9.81; r={}
        for fc in(1000,2000,3000,4000,5000,7000,10000,15000,20000): r[fc]=float(abs(sosfiltfilt(butter(8,fc,fs=1e6,output='sos'),np.r_[np.zeros(3000),w])).max())
        R[f'{E}|{H}|{p}']=r; print(E,H,p,'pico en g cortando a',{k:round(v) for k,v in r.items()},flush=True)
if q=='amort':
    x=np.arange(20,8000,10.)
    for kk,M in((1.,1.),(1.9,1.),(1.,.6),(1.9,.6)):
        for z in(.015,.1,.2,.35,.5,.7):
            H=3; k=kh(H)*kk; m=MQ*M; t=abs(T(x,H,M=m,k=k,eta=2*z)); fn=math.sqrt(1/(1/(k*1e3)+1/cont(S.fuerza(H)))/(m*1e-3))/2/math.pi; mal=x[np.argmax((t>1.122)|(t<.891))]; o=[]
            for E,h,p in((5.8,3,.14),(5.8,10,.14),(8.2,10,.14),(5.8,3,.68)):
                d=V.onda(f'o{E:g}/p{p:.3f}_c','base',h); a,fc,_=dos(d,h,MT,m,kh(h)*kk,2*z,None); o.append((float((fc<=0).mean()*100),float(fc.min())))
            R[f'{kk}|{M}|{z}']=dict(k=k,M=m,fn=fn,pico=float(t.max()),plano=float(mal),o=o); print('k %.0f N/mm M %.2f g amort %.0f%%: fn %.0f, pico x%.2f, dentro de ±1 dB hasta %.0f Hz, T(5k) %.2f | aire%%/Fmin'%(k,m,z*100,fn,t.max(),mal,t[np.argmin(abs(x-5000))]),' '.join('%.1f/%.2f'%u for u in o),flush=True)
if q=='real':          # cadena completa: sensor (4 polos en 3,2 kHz, 6400 por segundo, ruido, cuentas) + corrección por la transferencia; error contra la cuña verdadera, dB
    from scipy.signal import sosfreqz
    rng=np.random.default_rng(7); so=butter(4,3200,fs=1e6,output='sos'); H=3; fs=6400; p0=1e6/fs; N=1024; ff=np.fft.rfftfreq(N,1/fs); w1=2*np.pi*(ff-1j/TAU/2/np.pi)/1e6; z1=np.exp(-1j*w1); Hs=np.prod([(b0+b1*z1+b2*z1**2)/(a0+a1*z1+a2*z1**2) for b0,b1,b2,a0,a1,a2 in so],axis=0)
    BB=((500,1000),(1000,2000),(2000,3000),(1000,3000))
    for nom,z,mm in(('actual',.015,1.),('amortiguado 15 %',.15,1.),('15 % y brazo de 1,15 g',.15,.6)):
        for E,h,p in((5.8,3,.14),(5.8,3,.355),(5.8,3,.68),(5.8,10,.68)):
            d=V.onda(f'o{E:g}/p{p:.3f}_c','base',h); a,fc,_=dos(d,h,MT,MQ*mm,kh(h),2*z,None); wv=acel(d,len(a)); f1,W=fft(wv); y=sosfilt(so,np.r_[a,np.zeros(1500)])/9.81; e={(b,c):[] for b in BB for c in(0,1)}
            for _ in range(40):
                u=rng.uniform(0,p0); i=u+np.arange(int((len(a)-p0)/p0))*p0; s=np.interp(i,np.arange(len(y)),y); s=np.clip(np.round((s+rng.normal(0,.35*math.sqrt(2),len(s)))/.1)*.1,-200,200)*9.81*np.exp(-i/1e6/TAU); X=np.fft.rfft(np.r_[s,np.zeros(N-len(s))])/fs
                for c in(0,1): Y=X/Hs/T(np.maximum(ff,1),h,M=MQ*mm,eta=2*z,sg=1/TAU,esc=1+.03*c); [e[b,c].append(10*math.log10(en(ff,Y,b)/en(f1,W,b))) for b in BB]
            R[f'{nom}|{E}|{h}|{p}']={f'{b}|{c}':[float(np.mean(v)),float(np.std(v))] for (b,c),v in e.items()}; print(nom,E,h,p,' '.join(f'{b[0]}-{b[1]}: %+.1f±%.1f (reson. errada 3%%: %+.1f)'%(np.mean(e[b,0]),np.std(e[b,0]),np.mean(e[b,1])) for b in BB),flush=True)
json.dump(R,open(V.D+f'/opciones_filtro_{q}.json','w'),indent=0,default=float)
