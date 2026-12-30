"""Figura de las dos bobinas y su señal. Usa las pistas reales (placa/rutas.json) y rea_0.npz (reales.py 0)."""
import numpy as np,os,json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from sim import perfil
D=os.path.dirname(os.path.abspath(__file__)); B=json.load(open(D+'/placa/rutas.json'))['bobinas']; d=np.load('rea_0.npz'); Q=d['Q']; L=d['L']+d['La']; f,ax=plt.subplots(1,3,figsize=(11,3.4),gridspec_kw=dict(width_ratios=[1,1,1.15]))
x,z=np.meshgrid(np.linspace(-8,12,700),np.linspace(-6,9,560)); C=('#b3402a','#1f5fa8')
for a,q,t in((ax[0],33,'En reposo'),(ax[1],-30,'Golpe a 10 mm')):
    c,s=np.cos(np.radians(q)),np.sin(np.radians(q)); X,Z=c*x+s*z,-s*x+c*z; m=perfil(6.2)(X,Z).astype(bool); g=np.degrees(np.arctan2(Z,X)); r=np.hypot(X,Z); e=(r>1.5)&(((g>94.5)&(Z>0))|((r>6.2)&(g>60)))
    a.contourf(x,z,(m&e).astype(float),levels=[.5,2],colors=['#e4e8ed']); a.contourf(x,z,(m&~e).astype(float),levels=[.5,2],colors=['#b4bfcc'])
    for i in(0,1): a.plot(*zip(*B[str(i+1)]['capas']['6']),color=C[i],lw=.9)
    a.set_aspect('equal'); a.set_xlim(-8,12); a.set_ylim(-6,9); a.set_xticks([]); a.set_yticks([]); a.set_title(t,fontsize=10)
ax[0].text(6.8,.6,'bobina 1',color=C[0],fontsize=9); ax[0].text(-7.6,7.4,'bobina 2',color=C[1],fontsize=9)
for i in(0,1): ax[2].plot(Q,(L[:,i]/L[:,i].max()-1)*100,color=C[i],marker='o',ms=3,label=f'bobina {i+1}')
ax[2].invert_xaxis(); ax[2].set_xlabel('ángulo del balancín [°]'); ax[2].set_ylabel('cambio de inductancia [%]'); ax[2].legend(frameon=False,fontsize=9); ax[2].grid(alpha=.3); [ax[2].spines[s].set_visible(False) for s in('top','right')]
plt.tight_layout(); plt.savefig(D+'/../../figuras/fig_dos_ldc.png',dpi=170)
