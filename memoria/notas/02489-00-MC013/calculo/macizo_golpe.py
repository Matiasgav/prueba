"""Golpe sobre el brazo macizo, con sus modos propios (cad/macizo_fe.py modos): contacto de Hertz que puede abrirse, roce del perno como resorte de adherencia.  macizo_golpe.py archivo_de_modos k_estatica"""
import sys,io,contextlib,json,math,perfil as F; arg=sys.argv[1:]; sys.argv=['x']
with contextlib.redirect_stdout(io.StringIO()): from transferencia import *
KB=KC*float(__import__('os').environ.get('FK','1'))         # contacto PEEK contra la cuña: FK 0,26 apoyado en una punta (cuña torcida), 1 intermedio, 9,5 apoyado en toda la línea
@nb.njit(cache=True)
def modal(tw,w,vw,h,N,om,pt,ps,z,F0,K,cr,chi,kf):      # q'' + 2 z om q' + om2 q = pt (f-F0);  a_sensor = sum ps q''.  cr: flexibilidad local que no traen los modos
    n=len(om); q=np.zeros(n); v=np.zeros(n); d0=(F0/K)**(2/3)+cr*F0; M=N//20; a=np.empty(M); fc=np.empty(M); j=0; f=F0
    for i in range(N):
        t=i*h
        while j<len(tw)-2 and tw[j+1]<t: j+=1
        s=min(max((t-tw[j])/(tw[j+1]-tw[j]),0.),1.); wi=w[j]+s*(w[j+1]-w[j]); vi=vw[j]+s*(vw[j+1]-vw[j]); x=0.; xp=0.
        for k in range(n): x+=pt[k]*q[k]; xp+=pt[k]*v[k]
        d=d0+wi-x
        if d<=0: f=0.
        else:
            f=max(f,1e-6)
            for _ in range(6): g=(f/K)**(2/3)+cr*f-d; f=max(f-g/(2/3*(f/K)**(2/3)/f+cr),1e-9)
            f=max(f*(1+chi*(vi-xp)),0.)
        ac=0.
        for k in range(n):
            u=pt[k]*(f-F0)-2*z*om[k]*v[k]-om[k]**2*q[k]-(kf*pt[0]**2*q[0] if k==0 else 0.); v[k]+=h*u; q[k]+=h*v[k]; ac+=ps[k]*u
        if i%20==0: a[i//20]=ac; fc[i//20]=f
    return a,fc
def corre(d,Z,h,F0,cr,kf=0.,z=.02,nm=16):
    t=F.giro(h); n=np.array([math.sin(t),0,math.cos(t)]); om=2*np.pi*Z['f'][:nm]; pt=(Z['pun']@n)[:nm]*1e0; ps=Z['chip'][:nm,2]; return modal(d['t'],d['w'][:,0].astype(float),d['vw'][:,0].astype(float),5e-8,int(d['t'][-1]/5e-8),om,pt,ps,z,F0,KB,cr,.236,kf*1e3)
if __name__=='__main__':
    Z=dict(np.load(arg[0])); k=float(arg[1]); B=((1000,3000),(3500,6000),(3000,8000)); R={}
    # modos en 1/sqrt(t) y mm -> 1/sqrt(kg)
    Z['pun']=Z['pun']*math.sqrt(1e-3)**0*1.; e=1/math.sqrt(1e3); Z['pun']=Z['pun']*e; Z['chip']=Z['chip']*e
    print('masa equivalente del giro %.2f g'%(1e3/Z['pun'][0,2]**2)); cm=sum(Z['pun'][i,2]**2/(2*np.pi*Z['f'][i])**2 for i in range(1,16)); print('flexibilidad de los modos %.3g m/N = %.0f N/mm; total medida %.0f'%(cm,1e-3/cm,k)); cr=max(1/(k*1e3)-cm,0)*.5
    for h,E,ps_ in((3,5.8,(.10,.14,.355,.68)),(3,8.2,(.14,.68)),(10,5.8,(.10,.14,.68)),(10,16.9,(.14,))):
        for p in ps_:
            d=V.onda(f'o{E:g}/p{p:.3f}_c','base',h)
            if d is None: continue
            a,f=corre(d,Z,h,S.fuerza(h),cr); g,A=fft(a); g1,W=fft(acel(d,len(a))); a2,f2=corre(d,Z,h,S.fuerza(h),cr,kf=36.); _,A2=fft(a2); r=[10*math.log10(en(g,A,b)) for b in B]; rw=[10*math.log10(en(g1,W,b)) for b in B]; r2=[10*math.log10(en(g,A2,b)) for b in B]
            R[f'{h}|{E}|{p}']=dict(aire=float((f<=0).mean()*100),Fmin=float(f.min()),pico=float(abs(a).max()/9.81),leida=r,real=rw,roce=r2); print(f'{h} mm {E} mJ {p} MPa: aire {(f<=0).mean()*100:.1f} %, Fmin {f.min():.2f}, pico {abs(a).max()/9.81:.0f} g | leída-real dB',' '.join('%.1f'%(x-y) for x,y in zip(r,rw)),'| leída',' '.join('%.1f'%x for x in r),'| corrimiento con perno trabado',' '.join('%+.1f'%(x-y) for x,y in zip(r2,r)),flush=True)
    if len(arg)<3:
        for z in(.01,.03):
            for h,p in((3,.14),(10,.68)): a,f=corre(V.onda(f'o5.8/p{p:.3f}_c','base',h),Z,h,S.fuerza(h),cr,z=z); g,A=fft(a); g1,W=fft(acel(V.onda(f'o5.8/p{p:.3f}_c','base',h),len(a))); print(f'amortiguamiento {z}: {h} mm {p} MPa Fmin {f.min():.2f} pico {abs(a).max()/9.81:.0f} g leída-real 3,5-6k {10*math.log10(en(g,A,B[1])/en(g1,W,B[1])):.1f}')
    if len(arg)<3: json.dump(R,open(V.D+'/macizo_golpe.json','w'),indent=0)
