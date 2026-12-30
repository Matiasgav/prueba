"""Datos de la animación del palpador: cuña, botón y brazo (um), fuerza (N), con la barra de PEEK y con el botón fijo al mismo brazo. Golpe de 5,8 mJ, cuña a 3 mm.  -> animacion.json"""
import sys; from puente import *
sys.path.insert(0,V.D+'/../cad'); import perfil as F, palpador as P
@nb.njit(cache=True)
def mov(tw,w,vw,h,N,mt,M,k,c,F0,chi,KC,sal):      # como requisito._dos, pero guarda los movimientos; k<0: una sola masa
    x=v=X=Vv=0.; d0=(F0/KC)**(2/3); n=N//sal; o=np.zeros((n,5)); j=0
    for i in range(N):
        t=i*h
        while j<len(tw)-2 and tw[j+1]<t: j+=1
        s=min(max((t-tw[j])/(tw[j+1]-tw[j]),0.),1.); wi=w[j]+s*(w[j+1]-w[j]); vi=vw[j]+s*(vw[j+1]-vw[j]); d=d0+wi-x; f=max(KC*d**1.5*(1+chi*(vi-v)),0.) if d>0 else 0.
        if k<0: v+=h*(f-F0)/M; x+=h*v; X=x
        else: q=k*(x-X)+c*(v-Vv); v+=h*(f-F0-q)/mt; x+=h*v; Vv+=h*q/M; X+=h*Vv
        if i%sal==0: o[i//sal]=(wi,x,X,f,max(-d,0.))
    return o
H=3; h=5e-8; k=kh(H)*1e3; M=MQ*1e-3; F0=S.fuerza(H); R=dict(dt_us=10,F0=F0,d0=float((F0/KC)**(2/3)*1e6),flecha=F0/k*1e6,casos={})
for p in(.14,.355,.68):
    d=V.onda(f'o5.8/p{p:.3f}_c','base',H); a=(d['t'],d['w'][:,0].astype(float),d['vw'][:,0].astype(float),h,int(d['t'][-1]/h)); c=ETA*math.sqrt(k*M); r={}
    for n,q in(('con',(MT*1e-3,M,k,c)),('sin',(0.,M,-1.,0.))):
        o=mov(*a,*q,F0,.236,KC,200); r[n]=dict(b=[round(v*1e6,2) for v in o[:,1]],a=[round(v*1e6,2) for v in o[:,2]],f=[round(v,2) for v in o[:,3]]); fino=mov(*a,*q,F0,.236,KC,20); print(p,n,'aire %.1f %%  Fmin %.2f Fmáx %.1f  separación %.2f um  cuña %.1f..%.1f botón %.1f..%.1f brazo %.1f..%.1f'%((fino[:,3]<=0).mean()*100,fino[:,3].min(),fino[:,3].max(),fino[:,4].max()*1e6,*[g(o[:,i])*1e6 for i in(0,1,2) for g in(min,max)])); r[n]['aire']=round(float((fino[:,3]<=0).mean()*100),1)
    r['w']=[round(v*1e6,2) for v in o[:,0]]; R['casos'][p]=r
R['brazo']=[[round(u,2) for u in q] for q in P.O.simplify(.03).exterior.coords]; R['giros']=[[d,F.giro(d)] for d in range(0,11)]; R['TR']=F.TR
json.dump(R,open(V.D+'/animacion.json','w'),separators=(',',':')); print(F0,R['d0'],R['flecha'],len(R['brazo']),P.O.bounds,R['TR'],F.CT)
