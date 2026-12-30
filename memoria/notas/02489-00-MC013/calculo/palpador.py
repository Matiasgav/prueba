"""Palpador de brazo basculante: modelo dinámico en el plano x-z.

  brazo rígido, giro th sobre un perno en P (resorte de torsión)  ->  lleva el acelerómetro a distancia rs del perno
  punta: masa puntual mt, unida al brazo por una lámina: blanda (kf) en la normal al brazo-lámina y dura (kx) a lo largo
  cuña: sube y baja w(t); contacto de Hertz unilateral con pérdida (chi) y rozamiento de Coulomb regularizado

Ejes: x alejándose del impactador, z hacia arriba, origen en el perno: la punta está en (-r cos al, -r sen al) con al = ángulo bajo la horizontal.
La lámina se orienta a 'be' grados del radio, para que quede paralela a la cuña a mitad de carrera.
Desplazamientos chicos alrededor del equilibrio con precarga."""
import math,numpy as np,numba as nb
G=9.81; EST=1/((1-.29**2)/210e9+(1-.2**2)/20e9)
@nb.njit(cache=True)
def _int(tw,w,vw,dt,N,Meq,mt,kf,cf,kx,cx,Kc,chi,mu,F0,kp,cp,ca,sa,cg,sg,dec):
    # q: desplazamiento del brazo en la punta, a lo largo de la tangente que sube (-sen al, cos al); Meq = J/r2. (px,pz): punta
    # ejes de la lámina: normal n = (-sen g, cos g) y largo l = (nz,-nx)
    tx,tz,nx,nz=-sa,ca,-sg,cg; lx,lz=nz,-nx
    q=vq=px=pz=vx=vz=0.; d0=(F0/Kc)**(2/3); M=N//dec; aq=np.empty(M); fc=np.empty(M); fl=np.empty(M); j=0; h=dt; vs=2e-4
    # estático: la punta recibe F0 hacia arriba y rozamiento cero; el brazo lo equilibra con el resorte
    Fn0=F0*nz; Fl0=F0*lz
    for i in range(N):
        t=i*h
        while j<len(tw)-2 and tw[j+1]<t: j+=1
        s=(t-tw[j])/(tw[j+1]-tw[j]); s=min(max(s,0.),1.); wi=w[j]+s*(w[j+1]-w[j]); vwi=vw[j]+s*(vw[j+1]-vw[j])
        d=d0+wi-pz
        Fc=0.
        if d>0: Fc=max(Kc*d**1.5*(1+chi*(vwi-vz)),0.)
        T=-mu*Fc*np.tanh(vx/vs)
        dn=(px-q*tx)*nx+(pz-q*tz)*nz; dl=(px-q*tx)*lx+(pz-q*tz)*lz; un=(vx-vq*tx)*nx+(vz-vq*tz)*nz; ul=(vx-vq*tx)*lx+(vz-vq*tz)*lz
        Fn=Fn0+kf*dn+cf*un; Fl=Fl0+kx*dl+cx*ul           # fuerza de la punta sobre el brazo, en ejes de la lámina
        FX=Fn*nx+Fl*lx; FZ=Fn*nz+Fl*lz
        ax=(T-FX)/mt; az=(Fc-FZ)/mt; a=(FX*tx+FZ*tz-F0*tz-kp*q-cp*vq)/Meq
        if i%dec==0 and i//dec<M: k=i//dec; aq[k]=a; fc[k]=Fc; fl[k]=Fn
        vx+=h*ax; vz+=h*az; vq+=h*a; px+=h*vx; pz+=h*vz; q+=h*vq      # Euler simpléctico, paso de 20 ns
    return aq,fc,fl
def simular(d,j,p,al,dt=2e-8,dec=50):
    """d: npz de la cuña; j: índice de distancia; p: parámetros; al: ángulo del brazo bajo la horizontal [rad]. Devuelve t, aceleración en el sensor, Fc, Fn"""
    g=al-p['be']; Kc=4/3*EST*math.sqrt(p['R']); Meq=p['J']/p['r']**2; cf=2*p['z']*math.sqrt(p['kf']*Meq); cx=2*.02*math.sqrt(p['kx']*p['mt'])
    N=int(d['t'][-1]/dt); aq,fc,fl=_int(d['t'],d['w'][:,j].astype(float),d['vw'][:,j].astype(float),dt,N,Meq,p['mt'],p['kf'],cf,p['kx'],cx,Kc,p.get('chi',.236),p['mu'],p['F0'],p['kp'],0.,math.cos(al),math.sin(al),math.cos(g),math.sin(g),dec)
    return np.arange(len(aq))*dt*dec,aq*p['rs']/p['r'],fc,fl
