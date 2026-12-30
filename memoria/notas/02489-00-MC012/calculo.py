"""Compara solenoides con la primera versión (martillo de tungsteno) y grafica la cuña. La pieza final está en balancin_acero.py y la animación en animacion/index.html. Nota 02489-00-MC012."""
import os,json,numpy as np,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import mecanismo as M
AQ=M.AQUI; FG=os.path.join(AQ,'figuras')
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.3})
P=(14.5,8.,-1.,5.); S=['S-69-38-H push']; AZ,GR,RO,VE='#1f4e8c','#8a8a8a','#b0322a','#2b7a4b'
def lim(d): return {k:(lim(v) if isinstance(v,dict) else [round(float(q),3) for q in v] if isinstance(v,tuple) else round(float(v),3)) for k,v in d.items()}
R={'diseno':dict(zip(('R','a','xP_final','espesor'),P)),'solenoides':{}}
for s in M.SOL:
    R['solenoides'][s]={f'eta_{fk}':lim(M.sim(P,[s],17,fk,True)) for fk in(1,.75,.6)}
R['push_mas_pull']=lim(M.sim(P,['S-69-38-H push','S-69-38 pull'],17,1,True))
# CAD actual, con bola de acero de 6 mm supuesta
def cad(s):
    r,a,m=12.5,5.9,.888; q0=np.arcsin(6.2/r); q3=np.arcsin(-1.5/r); Q=np.linspace(q0,q3,400); b=-np.radians(30)+(q0-Q)
    h=a*np.cos(b); x=a*np.sin(b); g=M.GEND+x[-1]-x; Me=M.emb([s])+M.DISCO
    J=m*(r*r+.4*9)+.35*r*r/3+.15*a*a/3; Ts=1.3*9.81e-3*(m*r+Me*a)
    E=np.trapezoid(M.F([s],g)*h*.9-Ts,-Q)*J/(J+Me*h[-1]**2); me=J/(r*np.cos(q3))**2
    return dict(E=E,m=me,son=M.sonido(E,me)/(1+.2*4.5/12.4),p_R3=M.hertz_impact(E*1e-3,me*1e-3,.003,M.STEEL,M.G11_HERTZ).p_max/1e6)
R['cad']={s:lim(cad(s)) for s in('S-10-38-H push','S-69-38-H push')}
json.dump(R,open(os.path.join(AQ,'resultados.json'),'w'),indent=1,ensure_ascii=False)
# --- figura cuña
B=M.B; W=list(dict.fromkeys(b['w'] for b in B)); C=[AZ,RO,VE,'#c98a00']
g=lambda w,s,k,**q:[(b[k],b['vrms']) for b in B if b['w']==w and b['s']==s and all(b[i]==j for i,j in q.items())]
fig,ax=plt.subplots(1,3,figsize=(7.4,2.7))
N={'chica G11 50x23x6':'G11 50×23×6','media G11 100x26x8':'G11 100×26×8','grande G11 150x30x12':'G11 150×30×12','magnetica 100x26x8':'magnética 100×26×8'}
for w,c in zip(W,C):
    a=dict(g(w,'S6','E',m=2.5,R=12)); t=dict(g(w,'S0','E',m=2.5,R=12)); E=sorted(a)
    ax[0].plot(E,[a[e] for e in E],'o-',ms=3,c=c,label=N[w]); ax[2].plot(E,[a[e]/t[e] for e in E],'o-',ms=3,c=c)
    k=dict(g(w,'S6','m',E=5,R=12)); mm=sorted(k); ax[1].plot(mm,[k[e] for e in mm],'o-',ms=3,c=c)
for x,t,xl,yl in zip(ax,('Cuña floja: energía','Cuña floja: masa, a 5 mJ','Contraste floja / ajustada'),('energía del golpe [mJ]','masa del martillo [g]','energía del golpe [mJ]'),('velocidad RMS [mm/s]','velocidad RMS [mm/s]','veces')): x.set_title(t,fontsize=9); x.set_xlabel(xl); x.set_ylabel(yl); x.set_ylim(0)
fig.legend(*ax[0].get_legend_handles_labels(),loc='lower center',ncol=4,fontsize=7.5,frameon=False); fig.tight_layout(rect=(0,.07,1,1)); fig.savefig(FG+'/fig_cuna.pdf'); plt.close(fig)
if __name__=='__main__': 
    for s,v in R['solenoides'].items(): print(s,[(k,None if v[k] is None else (v[k]['r3']['E'],v[k]['r8']['E'],v[k]['r3']['son'],v[k]['r3']['p'])) for k in v],v['eta_1']['s'],v['eta_1']['vast'])
    print(R['cad'],R['push_mas_pull']['r3'],R['push_mas_pull']['r8'])
