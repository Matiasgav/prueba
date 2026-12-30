"""Figura de las dos bobinas en una sola placa y su señal. Usa fin_0.npz (par.py 0)."""
import numpy as np,os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from sim import perfil; from par import bob
d=np.load('fin_0.npz'); Q=d['Q']; L=d['L']; f,ax=plt.subplots(1,3,figsize=(11,3.4),gridspec_kw=dict(width_ratios=[1,1,1.15]))
x,z=np.meshgrid(np.linspace(-8,12,500),np.linspace(-6,9,400))
for a,q,t in((ax[0],33,'En reposo'),(ax[1],-30,'Golpe a 10 mm')):
    c,s=np.cos(np.radians(q)),np.sin(np.radians(q)); a.contourf(x,z,perfil(5.6)(c*x+s*z,-s*x+c*z).astype(float),levels=[.5,2],colors=['#c3ccd6'])
    for (p,k) in(((-3,43),'#b3402a'),((47,143),'#1f5fa8')):
        for l in bob(*p,nc=1): l=np.vstack([l,l[:1]]); a.plot(l[:,0],l[:,2],color=k,lw=1)
    a.set_aspect('equal'); a.set_xlim(-8,12); a.set_ylim(-6,9); a.set_xticks([]); a.set_yticks([]); a.set_title(t,fontsize=10)
ax[0].text(6.6,1.2,'bobina 1',color='#b3402a',fontsize=9); ax[0].text(-7.6,6.6,'bobina 2',color='#1f5fa8',fontsize=9)
for i,k in((0,'#b3402a'),(1,'#1f5fa8')): ax[2].plot(Q,(L[:,i]/L[:,i].max()-1)*100,color=k,marker='o',ms=3,label=f'bobina {i+1}')
ax[2].invert_xaxis(); ax[2].set_xlabel('ángulo del balancín [°]'); ax[2].set_ylabel('cambio de inductancia [%]'); ax[2].legend(frameon=False,fontsize=9); ax[2].grid(alpha=.3); [ax[2].spines[s].set_visible(False) for s in('top','right')]
plt.tight_layout(); plt.savefig(os.path.dirname(os.path.abspath(__file__))+'/../../figuras/fig_dos_ldc.png',dpi=170)
