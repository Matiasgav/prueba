"""Figura: con y sin filtro mecánico (filtro.json)"""
import json,os,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
D=os.path.dirname(os.path.abspath(__file__)); R=json.load(open(D+'/filtro.json')); plt.rcParams.update({'font.family':'serif','font.serif':['Latin Modern Roman','DejaVu Serif'],'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.formatter.use_locale':False})
NIV=['muy_ajustada','ajustada','moderada','floja','muy_floja_juego']; NO=['muy\najust.','ajust.','mode-\nrada','floja','muy\nfloja']; M=[('rigido_1g','sin filtro, sensor fijo al brazo','#B45309'),('apoyo_03g','sin filtro, apoyo liviano','#7C8794'),('filtro','con filtro','#1D5FA8')]
f,(a,b)=plt.subplots(1,2,figsize=(7.1,2.7),constrained_layout=True)
for i,(m,n,c) in enumerate(M):
    x=np.arange(5)+(i-1)*.26; s=[max(max(R[f'{m}|{h}|{k}']['sep']) for h in(3,10)) for k in NIV]; p=[max(max(R[f'{m}|{h}|{k}']['g60_pico']) for h in(3,10)) for k in NIV]
    a.bar(x,s,.24,color=c,label=n); b.bar(x,p,.24,color=c)
    for u,v in zip(x,s): a.text(u,v+1.2,f'{v:.0f}',ha='center',fontsize=7,color='#444')
b.axhline(60,color='#B91C1C',lw=1,ls='--'); b.text(-.45,68,'rango del sensor, 60 g',color='#B91C1C',fontsize=7.5); b.set_yscale('log'); b.set_ylim(5,5000); b.set_ylabel('pico hasta 8 kHz, g'); a.set_ylabel('tiempo sin contacto, %'); a.set_ylim(0,100); a.legend(frameon=False,fontsize=7.5,loc='upper left')
b.set_yticks([10,100,1000],['10','100','1000'])
for q in(a,b): q.set_xticks(range(5),NO)
f.savefig(D+'/../figuras/filtro.pdf')
