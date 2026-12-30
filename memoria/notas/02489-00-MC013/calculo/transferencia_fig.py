"""Transmisibilidad del palpador y lectura con dos energías.  -> ../figuras/transferencia.pdf"""
import sys,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, io, contextlib
from matplotlib.ticker import FuncFormatter
with contextlib.redirect_stdout(io.StringIO()): from transferencia import *
plt.rcParams.update({'font.family':'serif','font.size':8,'axes.spines.top':False,'axes.spines.right':False}); fg,(a,b)=plt.subplots(1,2,figsize=(7.1,2.8),constrained_layout=True); x=np.geomspace(100,10000,900)
a.axvspan(1000,2000,color='#FFE3C2',zorder=0); a.text(1420,.045,'banda\nmedida',ha='center',fontsize=7); a.loglog(x,abs(T(x,3)),color='#1D5FA8',lw=1.4); a.axhline(1,color='#999',lw=.7,ls=':'); a.set(xlabel='frecuencia, Hz',ylabel='aceleración del sensor / de la cuña',ylim=(.03,70),title='transmisibilidad, cuña a 3 mm'); a.xaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}')); a.yaxis.set_major_formatter(FuncFormatter(lambda v,_:f'{v:g}'.replace('.',',')))
for p,c,t in((.14,'#B45309','suelta, 0,14 MPa'),(.68,'#1D5FA8','ajustada, 0,68 MPa')):
    for H,E,m in((3,(2.5,5.8),'o'),(10,(5.8,8.2,16.9),'s')): y=[R[f'{e}|{H}|{p}']['(1000, 2000)'][1] for e in E]; b.plot(E,y,'-',marker=m,color=c,ms=4,lw=1.2); b.text(E[-1]+.3,y[-1]-.5,f'{H} mm',color=c,fontsize=7)
b.text(8,-16.5,'suelta, 0,14 MPa',color='#B45309'); b.text(8,-34,'ajustada, 0,68 MPa',color='#1D5FA8'); b.set(xlabel='energía del golpe, mJ',ylabel='energía leída / entregada, dB',title='misma cuña, distinta energía',xlim=(1,19.5),ylim=(-46,-12)); fg.savefig(V.D+'/../figuras/transferencia.pdf'); fg.savefig('/tmp/claude-0/s/094133084225/scratchpad/tr.png',dpi=130)
