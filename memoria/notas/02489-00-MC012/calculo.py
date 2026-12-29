"""Genera resultados.json, las figuras y la animación de la nota 02489-00-MC012."""
import os,json,numpy as np,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle,Polygon
from matplotlib.animation import FuncAnimation,PillowWriter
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
# --- dibujo
r,a,xe,t=P; D=M.D; n=M.YP+5.5; res=M.sim(P,S,17,1,True); q0,q3=np.radians(res['q0']),np.radians(res['q3']); q8=q0-np.radians(res['giro8']); be=np.arcsin(xe/a)
def dib(ax,q,d,nota=''):
    ax.cla(); ax.set_aspect('equal'); ax.axis('off'); ax.set_xlim(-40,24); ax.set_ylim(-14,14)
    ax.add_patch(Rectangle((-40,11),64,1,fc='#d9d9d9')); 
    for x0,x1 in((-40,3),(20.5,24)): ax.add_patch(Rectangle((x0,-.8),x1-x0,.8,fc='#d9d9d9'))
    ax.add_patch(Rectangle((-6,-d-3),30,3,fc='#c9b27c',ec='k',lw=.6)); ax.text(9,-d-1.6,'cuña',ha='center',va='center',fontsize=7)
    b=be-(max(q,q3)-q3); xp=a*np.sin(b)-M.RP; bb=be-(q-q3); Pp=np.array([a*np.sin(bb),M.YP+a*np.cos(bb)])
    xs=a*np.sin(be)-M.RP-9; ax.add_patch(Rectangle((xs-17.5,.65),17.5,9.7,fc='#dce6f2',ec=AZ,lw=1)); ax.text(xs-8.7,5.5,'S-69-38-H\n(empuja)',ha='center',va='center',fontsize=7,color=AZ)
    ax.add_patch(Rectangle((xs,4.7),xp-xs,1.6,fc='#9aa7b5',ec='k',lw=.4)); ax.add_patch(Rectangle((xp-.7,1.2),.7,8.6,fc='#9aa7b5',ec='k',lw=.4))
    rot=lambda x,y:(x*np.cos(q)-y*np.sin(q),M.YP+x*np.sin(q)+y*np.cos(q))
    ax.plot(*zip((0,M.YP),Pp),c='#444',lw=4,solid_capstyle='round'); ax.plot(*zip((0,M.YP),rot(r-D/2,-n+t-1)),c='#444',lw=4,solid_capstyle='round')
    u=np.linspace(-D/2,D/2,15); ax.add_patch(Polygon([rot(r+i,-n+12-np.sqrt(144-i*i)) for i in u]+[rot(r+D/2,-n+t),rot(r-D/2,-n+t)],fc='#f3a65a',ec='k',lw=.7))
    ax.add_patch(Circle(Pp,M.RP,fc='w',ec='k',lw=.8)); ax.add_patch(Circle((0,M.YP),1.5,fc='w',ec='k',lw=.8)); ax.text(-40,13,nota,fontsize=8,va='center')
fig,ax=plt.subplots(3,1,figsize=(5.6,7))
dib(ax[0],q0,3,'a) Reposo'); dib(ax[1],q3,3,'b) Cuña a 3 mm: fin del empuje y golpe'); dib(ax[2],q8,8,'c) Cuña a 8 mm: llegó en vuelo libre')
fig.tight_layout(pad=.3); fig.savefig(FG+'/fig_mecanismo.pdf'); fig.savefig('/tmp/mec.png',dpi=110); plt.close(fig)
# --- animación: q(t) por energía
Q=np.linspace(q0,q3,400); b=be-(Q-q3); h=a*np.cos(b); x=a*np.sin(b); m=res['m']; J=m*(r**2+(n-t/2)**2+(D*D/16+t*t/12))+.35*r*r/3+.15*a*a/3
E=np.cumsum((M.F(S,M.GEND+x[-1]-x)*h*.9-res['Ts'])*-np.gradient(Q)); w=np.sqrt(2e6*np.maximum(E,1e-6)/(J+res['Me']*h*h)); tt=np.r_[0,np.cumsum((Q[0]-Q[1])/((w[1:]+w[:-1])/2))]*1e3
w3=np.sqrt(2e6*res['r3']['E']/J)*1e-3
def caso(d):
    qf=q3 if d==3 else q8; tf=tt[-1]+(q3-qf)/w3; T=np.linspace(0,tf,45); f=np.where(T<tt[-1],np.interp(T,tt,Q),q3-(T-tt[-1])*w3); rb=np.linspace(qf,q0,14)
    return [(q,d,ti) for q,ti in zip(np.maximum(f,qf),T)]+[(qf,d,tf)]*6+[(q,d,tf) for q in rb]+[(q0,d,None)]*6
fr=caso(3)+caso(8); fig,ax=plt.subplots(figsize=(7,3.3)); fig.subplots_adjust(0,0,1,1)
FuncAnimation(fig,lambda i:dib(ax,fr[i][0],fr[i][1],f'Cuña a {fr[i][1]} mm'+('' if fr[i][2] is None else f'   t = {fr[i][2]:.1f} ms')),len(fr)).save(FG+'/animacion.gif',PillowWriter(18),dpi=110)
if __name__=='__main__': 
    for s,v in R['solenoides'].items(): print(s,[(k,None if v[k] is None else (v[k]['r3']['E'],v[k]['r8']['E'],v[k]['r3']['son'],v[k]['r3']['p'])) for k in v],v['eta_1']['s'],v['eta_1']['vast'])
    print(R['cad'],R['push_mas_pull']['r3'],R['push_mas_pull']['r8'],w3)
