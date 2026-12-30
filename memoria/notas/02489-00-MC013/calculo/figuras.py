"""Gráficos de la nota: señal e índice por nivel y altura; plano de la lámina."""
import json,sys,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.ticker import FuncFormatter
import verificacion as V; sys.path.insert(0,V.D+'/../cad')
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.25}); FIG=V.D+'/../figuras/'; dec=FuncFormatter(lambda v,_:('%g'%round(v,3)).replace('.',','))
COL=['#1b4f72','#2e86c1','#1e8449','#b9770e','#922b21']; NOM=['muy ajustada','ajustada','moderada','floja','muy floja']
R=json.load(open(V.D+'/verificacion.json'))['base']
f,(a,b)=plt.subplots(1,2,figsize=(7.2,3.1),gridspec_kw=dict(width_ratios=[1.1,1]))
for i in(0,2,3):
    t,s,fc=V.caso(V.NIV[i],'base',5,puro=True); a.plot(t*1e3,V.sosfilt(V.SOS8,s)/9.81,color=COL[i],lw=.9,label=NOM[i],zorder=5-i)
a.axhline(60,color='k',lw=.6,ls='--'); a.axhline(-60,color='k',lw=.6,ls='--'); a.set(xlabel='tiempo desde el golpe, ms',ylabel='aceleración en el sensor, g',xlim=(0,2.5),ylim=(-72,95)); a.legend(frameon=False,fontsize=8,loc='upper right',ncol=3,columnspacing=1,handlelength=1.2); a.text(2.48,61.5,'fondo de escala',ha='right',fontsize=7)
for i,n in enumerate(V.NIV):
    x=np.array(V.ALT)+(i-2)*.09; c=[R[f'{n}|{h}'] for h in V.ALT]; m=[(q['imin']+q['imax'])/2 for q in c]; b.errorbar(x,m,yerr=[(q['imax']-q['imin'])/2 for q in c],color=COL[i],marker='o',ms=3.5,lw=1,capsize=2.5); b.text(10.45,m[-1]+(.09 if i==1 else -.12 if i==0 else 0),NOM[i],color=COL[i],va='center',fontsize=8)
b.set(xlabel='distancia de la cara a la cuña, mm',ylabel='índice, log$_{10}$ de energía 1–3 kHz',xlim=(2.5,13.2),xticks=V.ALT,ylim=(-2.15,1.05)); a.xaxis.set_major_formatter(dec); b.yaxis.set_major_formatter(dec); f.tight_layout(); f.savefig(FIG+'senal.pdf'); plt.close(f)
import importlib.util as iu; sp=iu.spec_from_file_location('cadp',V.D+'/../cad/palpador.py'); P=iu.module_from_spec(sp); sp.loader.exec_module(P)
g=P.lamina2d(); f,a=plt.subplots(figsize=(4.9,3.35)); a.fill(*g.exterior.xy,fc='#c9d6e3',ec='k',lw=.8); [a.fill(*h.xy,fc='w',ec='k',lw=.8) for h in g.interiors]; a.set_aspect('equal'); a.axis('off')
m=[(-P.MX+P.CH,-P.MF),(P.MX,-P.MF),(P.MX,P.MF),(-P.MX+P.CH,P.MF),(-P.MX,P.MF-P.CH),(-P.MX,-P.MF+P.CH)]; a.plot(*zip(*m,m[0]),color='#b03a2e',lw=.9,ls='--'); a.add_patch(plt.Circle((0,0),.95,fill=False,color='#b03a2e',lw=.9,ls='--'))
n=lambda v:('%.2f'%v).rstrip('0').rstrip('.').replace('.',',')
def cota(x0,x1,y,t,v=False):
    p,q=((y,x0),(y,x1)) if v else ((x0,y),(x1,y)); a.annotate('',p,q,arrowprops=dict(arrowstyle='<->',lw=.6,shrinkA=0,shrinkB=0)); a.text((p[0]+q[0])/2-(.18 if v else 0),(p[1]+q[1])/2+(0 if v else .12),t,ha='right' if v else 'center',va='center' if v else 'bottom',fontsize=7.5,rotation=90 if v else 0)
x0,y0,x1,y1=g.bounds; cota(x0,x1,y1+1.1,n(x1-x0)); cota(P.CD,x1,y1+.3,n(x1-P.CD)); cota(y0,y1,x0-.4,n(y1-y0),True)
for xy,tx,s in(((1.7,.9),(8.0,2.2),'araña (filtro)\nbrazo de '+n(P.BA)),((0,0),(8.0,.6),'botón soldado'),((-1.,-3.85),(8.0,-3.3),'pata de guía\nde '+n(P.BP)),((2.8,-1.2),(8.0,-1.2),'marco de acero y\nplaca, encima'),((4.95,2.6),(8.0,3.9),'2 agujeros '+n(1.3)+'\n(brida, M1,2)')): a.annotate(s,xy,tx,fontsize=7.5,va='center',arrowprops=dict(arrowstyle='-',lw=.5))
a.set_xlim(-4.6,11.4); a.set_ylim(-4.5,6.1); f.tight_layout(pad=.2); f.savefig(FIG+'lamina.pdf')
