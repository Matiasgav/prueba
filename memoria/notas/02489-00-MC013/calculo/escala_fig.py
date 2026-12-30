"""De escala.json: escala 0-100 por montaje, su error con golpe y contacto variados, y figura.  0 = 0,08 MPa (floja), 100 = 0,7 MPa (ajustada), según la curva base."""
import json,numpy as np,verificacion as V,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.ticker import FuncFormatter
R=json.load(open(V.D+'/escala.json')); P0,P1=.08,.70
def val(mt,h,k,p,v): return next((r[k] for r in R if r['mont']==mt and r['h']==h and abs(r['p']-p)<1e-6 and r['v']==v),None)
def escala(mt,h,k):
    P=sorted({r['p'] for r in R}); b=np.array([val(mt,h,k,p,'base') for p in P],float); ok=np.isfinite(b); P=np.array(P)[ok]; b=b[ok]; a0,a1=val(mt,h,k,P0,'base'),val(mt,h,k,P1,'base'); f=lambda x:100*(x-a0)/(a1-a0)
    vs={p:[f(x) for v in('base','km','kp','Em','Ep') if (x:=val(mt,h,k,p,v)) is not None] for p in P}; vs={p:x for p,x in vs.items() if len(x)>=4}; return P,f(b),vs
if __name__=='__main__':
    for mt,k in(('filtro','idx'),('rigido_1g','rms5'),('flex_1g','rms5'),('rigido_2g','rms5'),('rigido_2g','desc5'),('rigido_2g','vuelo_leido'),('flex_2g','rms5'),('flex_2g','desc10'),('flex_2g','vuelo_leido'),('flex_2g','b3_6')):
        for h in(3,10):
            P,s,vs=escala(mt,h,k); print(f'{mt:10s}{k:12s}{h:3d} base',' '.join(f'{p:.2f}:{x:.0f}' for p,x in zip(P,s))); print(' '*26,'variantes',' '.join(f'{p:.2f}:{min(x):.0f}..{max(x):.0f}' for p,x in vs.items()),' ancho medio %.0f'%np.mean([np.ptp(x) for x in vs.values()]))
    plt.rcParams.update({'font.family':'serif','font.serif':['Latin Modern Roman','DejaVu Serif'],'font.size':9,'axes.spines.top':False,'axes.spines.right':False}); fm=FuncFormatter(lambda v,_:('%g'%v).replace('.',','))
    f,ax=plt.subplots(1,2,figsize=(7.1,2.8),constrained_layout=True,sharey=True)
    for a,(mt,k,c,t) in zip(ax,(('filtro','idx','#1D5FA8','con filtro'),('flex_2g','vuelo_leido','#B45309','sin filtro (2 g): tiempo en el aire'))):
        for h,ls,mk in((3,'-','o'),(10,'--','s')):
            P,s,vs=escala(mt,h,k); x=np.maximum(P,.012); a.plot(x,s,ls,color=c,marker=mk,ms=3.5,lw=1.2,label=f'cuña a {h} mm'); [a.plot([p*(1+.03*(h==10))]*2,[min(q),max(q)],color=c,lw=4,alpha=.3,solid_capstyle='butt') for p,q in vs.items()]
        a.axhspan(-60,0,color='#eee',zorder=0); a.axhline(100,color='#888',lw=.6); a.set(xscale='log',title=t,xlabel='presión de asiento, MPa',ylim=(-60,150)); a.title.set_fontsize(9.5); a.set_xticks([.012,.04,.08,.16,.3,.7,1.2]); a.minorticks_off(); a.xaxis.set_major_formatter(FuncFormatter(lambda v,_:'0' if v<.02 else ('%g'%v).replace('.',','))); a.legend(frameon=False,fontsize=8,loc='upper left')
    ax[0].set_ylabel('escala de ajuste'); ax[0].text(1.25,-50,'suelta',ha='right',fontsize=8,color='#555'); f.savefig(V.D+'/../figuras/escala.pdf')
