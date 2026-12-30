"""Palpador con el sensor en el puente de la lámina plegada: modelo dinámico en el plano x-z.

  cuña w(t) --Hertz-- punta mt --lengüeta k1 (filtro)-- plataforma mp (sensor) --patas k2 (blandas)-- brazo rígido sobre el perno (Meq = J/r2), resorte de torsión
Las dos partes de la lámina son blandas en su normal y duras (kx1, kx2) a lo largo. Contacto unilateral con pérdida y rozamiento de Coulomb regularizado.
Movimientos chicos alrededor del equilibrio con precarga. 'pin': aceleración vertical del perno (vibración del chasis), m/s2, muestreada cada 1 us."""
import math,numpy as np,numba as nb
EST=1/((1-.29**2)/210e9+(1-.2**2)/20e9)
@nb.njit(cache=True)
def _int(tw,w,vw,h,N,Meq,mp,mt,k1,c1,k2,c2,kx1,kx2,cx1,cx2,Kc,chi,mu,F0,ca,sa,cg,sg,dec,pin,fp):
    # todo en ejes de la lámina (l: a lo largo, n: normal) y, para la punta, además x-z de la cuña. q: giro del brazo por su radio
    nx,nz=-sg,cg; lx,lz=nz,-nx; tn=-sa*nx+ca*nz; tl=-sa*lx+ca*lz; tz=ca     # tangente del brazo en la lámina
    q=vq=xl=xn=vl=vn=pl=pn=ul=un=0.; zp=vzp=0.; d0=(F0/Kc)**(2/3); M=N//dec; o=np.empty((M,5)); j=0; Fn0=F0*nz; Fl0=F0*lz; vs=2e-4
    for i in range(N):
        t=i*h
        while j<len(tw)-2 and tw[j+1]<t: j+=1
        s=min(max((t-tw[j])/(tw[j+1]-tw[j]),0.),1.); wi=w[j]+s*(w[j+1]-w[j]); vwi=vw[j]+s*(vw[j+1]-vw[j])
        z=xl*lz+xn*nz; vz=vl*lz+vn*nz; vx=vl*lx+vn*nx; d=d0+wi-z
        Fc=max(Kc*d**1.5*(1+chi*(vwi-vz)),0.) if d>0 else 0.
        T=-mu*Fc*np.tanh(vx/vs)
        f1n=Fn0+k1*(xn-pn)+c1*(vn-un); f1l=Fl0+kx1*(xl-pl)+cx1*(vl-ul)          # punta sobre plataforma
        # punto de anclaje en el brazo: giro + traslación del perno (fracción fp llega a la altura de la lámina)
        an=q*tn+zp*nz; al=q*tl+zp*lz; van=vq*tn+vzp*nz; val=vq*tl+vzp*lz
        f2n=Fn0+k2*(pn-an)+c2*(un-van); f2l=Fl0+kx2*(pl-al)+cx2*(ul-val)       # plataforma sobre brazo
        axn=(Fc*nz+T*nx-f1n)/mt; axl=(Fc*lz+T*lx-f1l)/mt; apn=(f1n-f2n)/mp; apl=(f1l-f2l)/mp; aq=(f2n*tn+f2l*tl-F0*tz)/Meq
        k=int(t*1e6); ap=pin[k] if k<len(pin) else 0.
        if i%dec==0 and i//dec<M: k=i//dec; o[k,0]=apn; o[k,1]=Fc; o[k,2]=xn-pn; o[k,3]=pn-an; o[k,4]=apl
        vl+=h*axl; vn+=h*axn; ul+=h*apl; un+=h*apn; vq+=h*(aq-fp*0.); vzp+=h*fp*ap; xl+=h*vl; xn+=h*vn; pl+=h*ul; pn+=h*un; q+=h*vq; zp+=h*vzp
    return o
def simular(d,p,al,dt=2e-8,dec=50,pin=None):
    """Devuelve t, aceleración normal de la plataforma, fuerza de contacto, flexión de la lengüeta y de las patas, aceleración a lo largo"""
    g=al-p['be']; Kc=4/3*EST*math.sqrt(p['R']); Meq=p['J']/p['r']**2; mp,mt=p['mp'],p['mt']; ze=p['z']
    N=int(d['t'][-1]/dt); o=_int(d['t'],d['w'][:,0].astype(float),d['vw'][:,0].astype(float),dt,N,Meq,mp,mt,p['k1'],2*ze*math.sqrt(p['k1']*mp),p['k2'],2*ze*math.sqrt(p['k2']*Meq),p['kx1'],p['kx2'],2*.01*math.sqrt(p['kx1']*mt),2*.01*math.sqrt(p['kx2']*mp),
        Kc,p.get('chi',.236),p['mu'],p['F0'],math.cos(al),math.sin(al),math.cos(g),math.sin(g),dec,np.zeros(1) if pin is None else pin,p.get('fp',.33))
    return (np.arange(len(o))*dt*dec,*o.T)
