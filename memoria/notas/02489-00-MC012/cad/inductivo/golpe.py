"""Golpe completo simulado, para comparar chips: el balancín acelera, se corta la corriente, pega y rebota. Cada chip promedia la frecuencia
durante su lectura, con el ruido que midió TI. Después se ajusta la ecuación de movimiento a las lecturas y se compara con la verdad.
La verdad lleva lo que el ajuste no sabe: fuerza con otra forma y un par constante. Usa rea_0.npz y rea_1.npz (reales.py 0 y 1) de la carpeta actual.
golpe.py golpes chip [clave=valor ...]"""
import os,sys,math,numpy as np; from scipy.optimize import least_squares
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/..'); import empujado as M
d=np.load('rea_0.npz'); Q=d['Q'][::-1]; z=np.log((d['L']+d['La'])[::-1,:2]); d1=np.load('rea_1.npz'); g1=(np.log((d1['L']+d['La'])[::-1,:2])-z)/.05     # ln L(ángulo) y su cambio por mm de separación
F0=np.array([9.6e6,7.5e6]); zm=z.mean(0)
from scipy.interpolate import CubicSpline as CS
zs,gs=CS(Q,z),CS(Q,g1); f=lambda q,g:F0*np.exp(-(zs(q)-zm+g*gs(q))/2)               # frecuencia de cada bobina
class Mundo:               # inercia, resorte y fuerza del solenoide a lo largo del giro; incl: cuánto cambia la fuerza de una punta a la otra del recorrido; par: N mm constantes
    def __init__(s,incl=0.,par=0.,P=40):
        q=np.linspace(M.q0+.6,M.qd(10)-.3,60000)[::-1]; H=M.A*np.sin(M.AL+q); N=np.interp(.5+M.X(M.qd(10))-M.X(q),M.G,M.f16*(P/16)**M.EX); N=np.where(q>M.q0,N[np.searchsorted(q,M.q0)],N); x=(q-M.q0)/(M.qd(10)-M.q0)-.5
        J=M.J+3.1*H**2; s.a0,s.dq=q[0],q[1]-q[0]; s.S=(N*H*.9*(1+incl*x)*1e6).tolist(); s.R=((M.RT.par(q)+par)*1e6).tolist(); s.J=J.tolist(); s.D=(.5*np.gradient(J,q)).tolist()
def recorre(m,q,w,t,tc,tau,qc,e,F=1.,dur=4e-3,h=8e-6,ex=0.):   # integra desde (q, w, t) hasta dur después del golpe; la corriente se corta en tc
    T,Q,tg,w1=[t],[q],None,0.; n=0
    while n<4000:
        n+=1; k=min(max(int((q-m.a0)/m.dq),0),59999); f=F if t<tc else F*math.exp(-min((t-tc)/tau,50)); a=lambda w:(m.R[k]+ex-f*m.S[k]-m.D[k]*w*w)/m.J[k]
        w2=w+h*a(w+h/2*a(w)); q2=q+h*(w+w2)/2; t+=h
        if tg is None and q2<=qc: u=(q-qc)/(q-q2); tg=t-h+u*h; w1=-(w+u*(w2-w)); w2=e*w1; T.append(tg); Q.append(qc); q2=qc+w2*(t-tg)
        elif tg is not None and q2<=qc: break            # vuelve a tocar
        q,w=q2,w2; T.append(t); Q.append(q)
        if tg is not None and t-tg>dur: break
    return np.array(T),np.degrees(Q),tg,w1
def golpe(m,dist,e,corte,tau):  # dispara desde el reposo; corte: cuánto antes del golpe se corta (s)
    r=recorre(m,M.q0,0.,0.,9.,tau,M.qd(dist),e); tc=r[2]-corte; return (*recorre(m,M.q0,0.,0.,tc,tau,M.qd(dist),e),tc)
class Chip:                    # Ts: período por par (s); Tc: duración de cada lectura; rms: ruido relativo de cada bobina; desf: comienzo de la bobina 2
    def __init__(s,n,Ts,Tc,rms,desf=0.): s.n,s.Ts,s.Tc,s.rms,s.desf=n,Ts,Tc,np.array(rms),desf
# Ruido medido por TI (SNOA944, fig. 7, reloj externo): 1000 cuentas eficaces de 2^28 con RCOUNT=256, 300 con 1024, 50 con 4096; por debajo de 256 se supone que va como 1/RCOUNT. Mismo núcleo (LHR) en el LDC1101 y el LDC161x.
def hz(rc,fr): return fr/2**28*np.exp(np.interp(np.log(rc),np.log([16,256,1024,4096]),np.log([16000,1000,300,50])))
def ldc1101(rc): r=hz(rc,16e6); return Chip(f'2 x LDC1101, {(55+16*rc)/16:.0f} us',(55+16*rc)/16e6,rc/1e6,[r/2.4e6,r/3.75e6])      # la frecuencia de la bobina se divide por 4 y por 2
def multi(n,Ts,bits): Tc=Ts/2-4e-6; r=np.hypot(hz(Tc*40e6/16,40e6),40e6/2**bits/12**.5); return Chip(n,Ts,Tc,[r/4.8e6,r/7.5e6],Ts/2)   # una bobina por vez, 4 us de arranque
def contador(Tc): return Chip(f'contador en la FPGA, {Tc*1e6:.0f} us',Tc,Tc,[1/(Tc*400e6)/6**.5]*2)
CH=[ldc1101(0x40),ldc1101(0x80),ldc1101(0x100),ldc1101(0x200),multi('LDC1312, 240 us',240e-6,16),multi('LDC1612, 480 us',480e-6,28),contador(100e-6),multi('LDC1612, 600 us',600e-6,28)]
u,wu=np.polynomial.legendre.leggauss(7); u=(u+1)/2; wu=wu/2
def corre(ch,dist,e,n,extra=1.,gap=0.,P=40,seed=0,gir=None,corte=1.5e-3,tau=.5e-3,incl=.2,par=1.):
    R=np.random.default_rng(seed); ver,mod=Mundo(incl,par,P),Mundo(0,0,P); T,Q,tg,w1,tc=golpe(ver,dist,e,corte,tau); qc=M.qd(dist); gir=gir or (25 if dist==3 else 40); k0=T<=tg; t0=np.interp(-(np.degrees(qc)+gir),-Q[k0],T[k0]); r=[]; mal=[]
    for k in range(n):
        ini=t0+R.random()*ch.Ts; m=np.arange(int((T[-1]-ini-ch.Tc-ch.desf)/ch.Ts)+1)*ch.Ts+ini; V=np.stack([m,m+ch.desf],1)[:,:,None]+ch.Tc*u; lsb=F0*ch.rms
        med=np.stack([(f(np.interp(V[:,i].ravel(),T,Q),gap)[:,i].reshape(-1,7)*wu).sum(1) for i in(0,1)],1); med=med+lsb*extra*R.normal(size=med.shape)
        if (m>tg).sum()<3 or (m<tg).sum()<3: r.append((np.nan,)*3); continue
        q0=np.radians(np.interp(ini,T,Q)); v0=np.radians(np.interp(ini+1e-4,T,Q)-np.interp(ini-1e-4,T,Q))/2e-4                    # punto de partida, con error
        def sim(p): return recorre(mod,p[0],p[1]*100,ini,tc,max(p[2],.05)*1e-3,p[3],p[4],p[5],dur=T[-1]-tg,ex=p[7]*1e6)
        def res(p):
            t,q,_,_=sim(p); o=[]
            for i in(0,1): o.append(((f(np.clip(np.interp(V[:,i].ravel(),t,q),-45,40),p[6])[:,i].reshape(-1,7)*wu).sum(1)-med[:,i])/(lsb[i]*max(extra,1)))
            return np.r_[np.concatenate(o),(p[6]-gap)/.05,(p[2]-tau*1e3)/(.5*tau*1e3),(p[5]-1)/.5,p[7]]                        # se sabe de antes: separación a 0,05 mm, caída a 50 % fuerza a 50 % y par ajeno a 1 N mm
        g=None
        for z in range(8):                 # si el residuo no baja a lo que da el ruido, prueba otro arranque; queda el mejor
            y=least_squares(res,[q0+R.normal()*.005,v0/100*(1+.03*R.normal()),tau*1e3*(1+.3*R.normal()),qc+.01*R.normal(),e+.1*R.normal(),1+.1*R.normal(),gap,.3*R.normal()],x_scale=[.01,.05,.2,.01,.05,.1,.02,.5],diff_step=np.array([1e-3,1e-3,2e-2,2e-3,3e-3,3e-3,1e-2,3e-2]),max_nfev=25)
            g=y if g is None or y.cost<g.cost else g
            if g.cost<.75*2*len(m)*min(extra,1)**2+1: break
        p=g.x; w=sim(p)[3]; mal.append(g.cost/len(m))
        r.append((w/w1-1,p[4]/e-1,(p[3]-qc)*180/np.pi/100))
    r=np.array(r)*100; return len(m),np.degrees(w1)*np.pi/180,np.nanmean(r,0),np.nanpercentile(abs(r),95,0),np.mean(np.array(mal)>1.5)
if __name__=='__main__':       # claves: ruido, P (W), corte y tau (ms), incl, par (N mm), e, gap (mm), g3, g10 (grados usados antes del golpe)
    n=int(sys.argv[1]); ch=CH[int(sys.argv[2])]; a=dict(x.split('=') for x in sys.argv[3:]); v=lambda k,d:float(a.get(k,d))
    for dist in(3,10):
        m,w,b,p,x=corre(ch,dist,v('e',.5),n,v('ruido',1),v('gap',0),v('P',40),gir=v(f'g{dist}',0) or None,corte=v('corte',1.5)*1e-3,tau=v('tau',.5)*1e-3,incl=v('incl',.2),par=v('par',1.))
        print(f'{ch.n:28s} {" ".join(sys.argv[3:]):26s} cuña {dist:2d}: {w:3.0f} rad/s {m:3d} lecturas | llegada: sesgo {b[0]:+.2f} 95% {p[0]:.2f} | e: sesgo {b[1]:+.2f} 95% {p[1]:.2f} | posición 95% {p[2]:.2f} grados | ajuste dudoso {x*100:.0f} %',flush=True)
