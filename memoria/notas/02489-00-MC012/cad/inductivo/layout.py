"""Elige los bordes de los lóbulos de cada receptora real (2 vueltas, 2 capas) y da señal, ruido, error de velocidad y carga de la emisora a 20 y 70 °C."""
import numpy as np,math,sys,time
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from real import TH,RR,FR,NV; from tx import L_aire,R_ca,emisora
z={}
for p in range(4):
    f=np.load(f'campo_{p}.npz'); z.update({k:f[k] for k in f.files})
Q=z.pop('Q'); nt,nr=len(TH),len(RR); W2=2*math.pi*FR
tx=emisora(NV); lon=sum(np.linalg.norm(l-np.roll(l,-1,0),axis=1).sum() for l in tx); La=L_aire(tx); rca,_=R_ca(NV,2)
Lt={k:La+np.real(v[:,0]) for k,v in z.items()}; Rm={k:-W2*np.imag(v[:,0]) for k,v in z.items()}
def tanque(k='nom',T=20): R=rca*lon*(1+.0039*(T-20))+Rm[k]*1.; return Lt[k]*1e6,R,(W2*Lt[k])**2/R
# flujo acumulado en ángulo y radio, relativo a la inductancia de la emisora: señal/tensión de emisora
VU=2; RI,RO,PA=2.5,6.05,.2
CUM={}
for k,v in z.items():
    B=v[:,1:].reshape(len(Q),2,nt,nr)*RR*.1*math.radians(1); c=[]
    for t in range(VU):
        wr=np.clip((np.minimum(RR+.05,RO-t*PA)-np.maximum(RR-.05,RI+t*PA))/.1,0,1); s=(B*wr).sum(3); c.append(np.concatenate([np.zeros((len(Q),2,1)),np.cumsum((s[:,:,1:]+s[:,:,:-1])/2,2)],2))
    CUM[k]=[np.real(x/(Lt[k]-1j*(rca*lon+Rm[k])/W2)[:,None,None]) for x in c]
def sig(b,j,k):         # b: bordes de los lóbulos; j: receptora 0/1
    u=0
    for t in range(VU):
        d=math.degrees(t*PA/4.2); C=CUM[k][t][:,j]
        for i in range(len(b)-1):
            for x,sg in((b[i+1]-d,1),(b[i]+d,-1)):
                f=x-TH[0]; n=int(f); u=u+(-1)**i*sg*(C[:,n]*(1-f+n)+C[:,min(n+1,nt-1)]*(f-n))
    return u
def lin(b1,b2):
    U={k:np.c_[sig(b1,0,k),sig(b2,1,k)] for k in('nom','g+','g-','x','z','tilt')}; n=U['nom']; J1=np.gradient(n,Q,axis=0); J2=(U['g+']-U['g-'])/.6
    det=J1[:,0]*J2[:,1]-J1[:,1]*J2[:,0]; det=np.where(abs(det)<1e-9,1e-9,det); inv=np.c_[J2[:,1],-J2[:,0]]/det[:,None]; return n,inv,{k:((U[k]-n)*inv).sum(1) for k in('x','z','tilt')}
def costo(b):
    b1,b2=b
    n,inv,e=lin(b1,b2); m=abs(n).max(0); h=np.ptp(n,0)/2; ru=2e-3/2*abs(n).max()/1.2*np.hypot(*inv.T)       # 2 mV sobre 1,2 V de pico por pata, salida diferencial = 2x
    return 3*ru.max()+3*np.sqrt((ru**2).mean())+sum(np.sqrt((v**2).mean())+3*abs(np.gradient(v,Q)).max()for v in e.values())+3*np.maximum(m/h-1.5,0).sum()+100*np.maximum(.012-h,0).sum()
def ok(b): return b[0]>=0 and b[-1]<=140 and min(np.diff(b))>=20 and b[1]>=22 and b[-2]<=118
if __name__=='__main__':
    INI=[([1,30,60,100,140],[0,22,48,80,118,140]),([0,24,56,94,118],[0,30,70,110,140]),([2,30,60,100,138],[0,24,50,82,118,140])]
    b=[list(map(float,x)) for x in INI[int(sys.argv[1])]]; c=costo(b); t0=time.time()
    for st in(4,2,1):
        m=True
        while m and time.time()-t0<25:
            m=False
            for j in(0,1):
                for i in range(len(b[j])):
                    for s in(-st,st):
                        o=b[j][i]; b[j][i]=o+s; c2=costo(b) if ok(b[j]) else 1e9
                        if c2<c-1e-5: c=c2;m=True
                        else: b[j][i]=o
    n,inv,e=lin(*b); print('%.2f'%c,b,'señal %',np.round(100*np.r_[n.min(0),n.max(0)],2),'vel local %',{k:round(100*abs(np.gradient(v,Q)).max(),1) for k,v in e.items()},'ang',{k:round(abs(v).max(),2) for k,v in e.items()})
    if sys.argv[1]=='0':
        for T in(20,70,125): L,R,Rp=tanque(T=T); print('T',T,'L uH %.2f..%.2f'%(L.min(),L.max()),'R %.2f..%.2f'%(R.min(),R.max()),'Rp %.0f..%.0f'%(Rp.min(),Rp.max()),'Vtx a 20 mA Vpp %.1f..%.1f'%(4/math.pi*.02*Rp.min(),4/math.pi*.02*Rp.max()))
        print('C total pF %.0f'%(1e12/(W2**2*L.mean()*1e-6)))
