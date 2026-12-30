"""Figura del diseño con puente: lectura contra presión de asiento, y efecto de la distancia al golpe.  -> ../figuras/puente.pdf"""
import json,os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.ticker import FuncFormatter
D=os.path.dirname(os.path.abspath(__file__)); A=json.load(open(D+'/puente_diseno.json')); B=json.load(open(D+'/puente_distancia.json')); plt.rcParams.update({'font.family':'serif','font.size':8,'axes.spines.top':False,'axes.spines.right':False})
f,(a,b)=plt.subplots(1,2,figsize=(7.1,2.8),constrained_layout=True); fm=FuncFormatter(lambda x,_:f'{x:g}'.replace('.',',')); P=(.035,.1,.14,.2,.355,.68)
for E,H,c,mk in((5.8,3,'#1D5FA8','o'),(5.8,10,'#7C8794','s'),(8.2,5,'#B45309','^')):
    r=[(p,A[f'{E}|{H}|{p}']) for p in P if f'{E}|{H}|{p}' in A]
    if len(r)<2: continue
    a.plot([p for p,_ in r],[sum(z[3] for z in q)/len(q) for _,q in r],'-',marker=mk,color=c,ms=4,lw=1.2,label=f'{E:g} mJ, cuña a {H} mm'.replace('.',','))
a.axvspan(.02,.14,color='#eee',zorder=0); a.text(.022,-33.,'suelta: 0',color='#555'); a.set(xscale='log',xlim=(.02,.8),ylim=(-35,10),xlabel='presión de asiento, MPa',ylabel='lectura, dB (1 a 2 kHz)',title='diseño con puente macizo'); a.set_xticks([.035,.07,.14,.35,.7]); a.minorticks_off(); a.xaxis.set_major_formatter(fm); a.legend(frameon=False,fontsize=7,loc='upper right')
x=[float(k) for k in B]
for p,c,t in((.14,'#B45309','suelta, 0,14 MPa'),(.68,'#1D5FA8','ajustada, 0,68 MPa')): lo=[min(B[k][f'{p}c'][2],B[k][f'{p}e'][2]) for k in B]; hi=[max(B[k][f'{p}c'][2],B[k][f'{p}e'][2]) for k in B]; b.fill_between(x,lo,hi,color=c,alpha=.25,lw=0); b.plot(x,[(u+v)/2 for u,v in zip(lo,hi)],color=c,lw=1.3); b.text(70,(-32 if p==.14 else -56),t,color=c,ha='right')
b.axvspan(15,21,color='#FFE3C2',zorder=0); b.text(18,-78,'nuestro',ha='center',fontsize=7); b.axvline(70,color='#999',lw=.7,ls=':'); b.set(xlim=(10,72),ylim=(-80,-5),xlabel='distancia al golpe, mm',title='5,8 mJ: qué llega según la distancia'); f.savefig(D+'/../figuras/puente.pdf'); f.savefig('/tmp/claude-0/s/094133084225/scratchpad/pu.png',dpi=130)
