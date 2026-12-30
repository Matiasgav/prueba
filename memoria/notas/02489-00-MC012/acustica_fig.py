"""Figura fig_acustica.png: sonido que llega al micrófono en cada montaje, contra la frecuencia. Lee acustica.json (junta las corridas de cad/acustica.py)."""
import json,os,glob,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p
D=os.path.dirname(os.path.abspath(__file__)); J=D+'/acustica.json'
if os.environ.get('SAL'): json.dump({os.path.basename(f)[3:-5]:json.load(open(f)) for f in sorted(glob.glob(os.environ['SAL']+'/ac_*.json'))},open(J,'w'))
d=json.load(open(J)); p.rcParams.update({'font.size':11}); f,A=p.subplots(1,2,figsize=(11,4.1),sharey=True); r={}
for a,c in zip(A,('3','10')):
    ref=d['abajo_'+c]['p'][1]
    for k,n,col in(('hueco','antes: en el hueco del palpador','#c1121f'),('abajo','centrado, mirando a la cuña','#6b7280'),('boca','en la placa, con boca ancha (elegido)','#1b7f4b')):
        q=d[k+'_'+c]; y=20*np.log10(np.array(q['p'])/ref); a.plot(q['f'],y,marker='o',ms=3.5,c=col,label=n,lw=2 if k!='abajo' else 1.4,ls='-' if k!='abajo' else '--'); F=np.array(q['f']); m=(F>=1)&(F<=8); r[k+'_'+c]=dict(nivel_1k=round(float(y[1]),1),max_1_8=round(float((y-y[1])[m].max()),1),min_1_8=round(float((y-y[1])[m].min()),1))
    a.set_xscale('log'); a.set_xticks([.5,1,2,3,5,8,12,20]); a.set_xticklabels(['0,5','1','2','3','5','8','12','20']); a.minorticks_off(); a.axvspan(3,8,color='#1b7f4b',alpha=.08,lw=0); a.set_xlabel('kHz'); a.set_title(f'Cuña a {c} mm'); a.grid(alpha=.3); a.set_ylim(-32,25)
A[0].set_ylabel('dB (0: centrado, a 1 kHz)'); A[0].legend(fontsize=9.5,loc='upper left'); f.tight_layout(); f.savefig(D+'/figuras/fig_acustica.png',dpi=140); print(r)
