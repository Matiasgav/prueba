"""Figura de la curva del resorte ondulado: Krempel, modelo y tolerancia de espesor.  -> ../figuras/ondulado.pdf"""
import json,os,numpy as np,ondulado as O,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
plt.rcParams.update({'font.family':'serif','font.size':8,'axes.spines.top':False,'axes.spines.right':False}); J=json.load(open(O.D+'/ondulado.json'))
fig,ax=plt.subplots(figsize=(5.6,2.7),constrained_layout=True); d=np.linspace(0,1.7,300)
for e,c,lo,hi,yt in(('0.8','#1f5fa8',.05,.20,.50),('0.9','#b5500f',.05,.25,1.02)):
    k=O.krempel(e,d); h=J[e]['h_ajuste']; ax.plot(d,k,color=c,lw=1.6); ax.plot(J[e]['ds'],J[e]['modelo'],color=c,lw=1,ls='--')
    if e=='0.8': ax.fill_between(d,k*((.8-lo)/h)**3,k*((.8+hi)/h)**3,color=c,alpha=.13,lw=0)
    ax.text(1.27 if e=='0.8' else 1.22,.36 if e=='0.8' else 1.05,e.replace('.',',')+' mm',color=c,ha='left' if e=='0.8' else 'right')
for v,t in((.05,'5 %'),(.2,'20 %'),(.5,'50 %'),(.7,'70 %'),(.8,'80 %')): ax.axvline(v*1.8,color='#999',lw=.6,ls=':'); ax.text(v*1.8,1.63,t,ha='center',color='#555',fontsize=7)
ax.plot(1.44,.6,'v',color='#1f5fa8',ms=5); ax.plot(1.44,.9,'v',color='#b5500f',ms=5)
f=FuncFormatter(lambda x,_:f'{x:g}'.replace('.',',')); ax.xaxis.set_major_formatter(f); ax.yaxis.set_major_formatter(f); ax.set(xlim=(0,1.7),ylim=(0,1.6),xlabel='compresión, mm (recorrido total 1,8)',ylabel='presión media sobre la cuña, MPa')
fig.savefig(O.D+'/../figuras/ondulado.pdf'); fig.savefig('/tmp/claude-0/s/094133084225/scratchpad/ond.png',dpi=130)
