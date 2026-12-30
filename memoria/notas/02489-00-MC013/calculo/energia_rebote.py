"""¿Cambia la "energía" (suma de a^2 dt) si la punta rebota?  Mismos casos que la animación: 5,8 mJ, cuña a 3 mm, con barra y con el botón fijo.  -> energia_rebote.json"""
import io,contextlib,sys
with contextlib.redirect_stdout(io.StringIO()): from transferencia import *
H=3; F0=S.fuerza(H); M=MQ*1e-3; R={}
def I(a,n,b=None):
    if b: a=sosfilt(butter(4,b,'band',fs=1e6,output='sos'),a)
    return float((a[:n]**2).sum()*1e-6)
for p in(.14,.355,.68):
    d=V.onda(f'o5.8/p{p:.3f}_c','base',H); a1,f1,_=dos(d,H,MT,MQ,kh(H),ETA,None); N=int(d['t'][-1]/5e-8); a2,f2=Q._uno(d['t'],d['w'][:,0].astype(float),d['vw'][:,0].astype(float),5e-8,N,M,0.,0.,0.,F0,.236,KC); a2=a2[::2]; f2=f2[::2]; w=acel(d,len(a1)); r={}
    for nom,a,f in(('cuña',w,None),('con barra',a1,f1),('sin barra',a2,f2)):
        m=min(len(a),2990); v=np.cumsum(a)*1e-6; r[nom]=dict(total=I(a,m),mitad1=I(a,1000),b13=I(a,m,(1000,3000)),b38=I(a,m,(3000,8000)),fmed=float(f[:m].mean()) if f is not None else None,vmax=float(.5*M*(v**2).max()*1e6),aire=float((f<=0).mean()*100) if f is not None else None)
        print(p,nom,'suma a2dt: total %.3g, primer ms %.3g, 1-3k %.3g, 3-8k %.3g'%tuple(r[nom][k] for k in('total','mitad1','b13','b38')),'fuerza media',r[nom]['fmed'],'aire',r[nom]['aire'],'energía cinética máx uJ %.2f'%r[nom]['vmax'])
    c,s=r['con barra'],r['sin barra']; print('   sin/con: total x%.1f, 1-3k x%.1f, 3-8k x%.1f'%tuple(s[k]/c[k] for k in('total','b13','b38'))); R[p]=r
print('suelta/ajustada:',{n:[round(R[.14][n][k]/R[.68][n][k],1) for k in('total','b13','b38')] for n in('cuña','con barra','sin barra')}); json.dump(R,open(V.D+'/energia_rebote.json','w'),indent=0)
