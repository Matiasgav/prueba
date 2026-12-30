"""Dibuja las bobinas elegidas (caso acero sin recubrir) sobre el balancín en reposo y en el golpe a 10 mm. Lee resultados.txt."""
import re,os,ast,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from sim import perfil,sector
H=os.path.dirname(os.path.abspath(__file__)); m=re.search(r'## acero.*?Rx1 (\[.*?\]) Rx2 (\[.*?\])',open(H+'/resultados.txt').read()); W=[ast.literal_eval(m[i]) for i in(1,2)]
f,ax=plt.subplots(1,3,figsize=(13,5.2)); X,Z=np.meshgrid(np.linspace(-8,20,900),np.linspace(-14,13,870))
def bal(a,q,**k):
    c,s=np.cos(np.radians(q)),np.sin(np.radians(q)); a.contourf(X,Z,perfil(5.6)(c*X+s*Z,-s*X+c*Z).astype(float),[.5,1.5],colors=['#0a4f8a'],**k)
tx=sector(2.3,6.2,-3,143)
for q,al in((33.4,.9),(-30.95,.35)): bal(ax[0],q,alpha=al)
ax[0].fill(tx[:,0],tx[:,2],fc='#d9a441',alpha=.55,ec='k'); ax[0].axhline(-1.5,c='gray',lw=.8); ax[0].text(9,-1.1,'cara del chasis',fontsize=9,color='gray'); ax[0].set_title('Zona de las bobinas y balancín\n(reposo, y golpe a 10 mm en claro)',fontsize=11); ax[0].set_xlim(-8,19); ax[0].set_ylim(-14,13)
C={2:'#b5301c',1:'#e59a86',0:'#ffffff',-1:'#94b6e0',-2:'#1f5fae'}
for a,w,t in((ax[1],W[0],'Receptora 1'),(ax[2],W[1],'Receptora 2')):
    for i,n in enumerate(w):
        p=sector(2.45,6.05,10*i+.5,10*i+9.5); a.fill(p[:,0],p[:,2],fc=C[n],ec='#555',lw=.7); u=np.radians(10*i+5)
        a.text(5.*np.cos(u),5.*np.sin(u),f'{n:+d}' if n else '0',ha='center',va='center',fontsize=9,color='w' if abs(n)==2 else 'k')
    a.plot(*np.r_[tx,tx[:1]][:,[0,2]].T,'k',lw=1.5); a.add_patch(plt.Circle((0,0),.75,fc='#ccc',ec='k')); a.set_title(t+': vueltas y sentido por sector',fontsize=11); a.set_xlim(-6.5,7.5); a.set_ylim(-1.8,7.2)
for a in ax: a.set_aspect('equal'); a.set_xlabel('mm')
f.tight_layout(); f.savefig(H+'/../../figuras/fig_inductivo.png',dpi=140,bbox_inches='tight')
