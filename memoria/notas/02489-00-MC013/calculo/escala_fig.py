"""De escala_suelta.json y despegue.json: escala con filtro y ADXL372 (0 = 0,04 MPa, 100 = 0,70 MPa) y lectura sin filtro según la energía."""
import json,numpy as np,verificacion as V,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.ticker import FuncFormatter
R=json.load(open(V.D+'/escala_suelta.json')); D=json.load(open(V.D+'/despegue.json'))
plt.rcParams.update({'font.family':'serif','font.serif':['Latin Modern Roman','DejaVu Serif'],'font.size':9,'axes.spines.top':False,'axes.spines.right':False})
f,(a,b)=plt.subplots(1,2,figsize=(7.1,2.9),constrained_layout=True)
for h,ls,mk in((3,'-','o'),(10,'--','s')):
    q=R[str(h)]['ADXL372']; i0,i1=q['p0.040']['base'],q['p0.700']['base']; g=lambda x:100*(x-i0)/(i1-i0); P=sorted(n for n in q if n[0]=='p')
    a.plot([max(float(n[1:]),.012) for n in P],[g(q[n]['base']) for n in P],ls,color='#1D5FA8',marker=mk,ms=3.5,lw=1.2,label=f'cuña a {h} mm')
    for n in P+['muy_floja_juego']:
        lo,hi=sorted((g(min(q[n].values())),g(max(q[n].values())))); full=len(q[n])>=12 
        if n[0]=='p' and full: a.plot([float(n[1:])*(1+.04*(h==10))]*2,[lo,hi],color='#1D5FA8',lw=4,alpha=.3,solid_capstyle='butt')
        if full: print(h,n,'%.0f a %.0f'%(lo,hi))
a.axhspan(-45,0,color='#eee',zorder=0); a.text(1.25,-38,'se informa 0',ha='right',fontsize=8,color='#555'); a.set(ylim=(-45,125),ylabel='escala de ajuste',title='con filtro, sensor de 200 g, 5 mJ')
for E,c in((1.,'#7C8794'),(2.5,'#C98A3A'),(5.,'#B45309')):
    q=[r for r in D[f'{E}|4 g rígida|3'] if r[0]>=.08]; x=[r[0] for r in q]; y=np.array([(r[2]+r[3])/2 for r in q]); b.plot(x,y,color=c,lw=1.2,zorder=2)
    for r,yy in zip(q,y): b.plot(r[0],yy,'o',ms=5,mfc=c if r[1]<=.7 else 'w',mec=c,zorder=3); b.plot([r[0]]*2,[r[2],r[3]],color=c,lw=4,alpha=.3)
    b.text(.076,y[0],('%g'%E).replace('.',',')+' mJ',ha='right',va='center',color=c,fontsize=8)
b.plot([],[],'o',mfc='#555',mec='#555',ms=5,label='sin despegue'); b.plot([],[],'o',mfc='w',mec='#555',ms=5,label='se despega'); b.legend(frameon=False,fontsize=8); b.set(ylabel='lectura, dB',title='sin filtro, punta de 4 g y 5 N')
for q,t in((a,[.012,.04,.08,.16,.3,.7,1.2]),(b,[.08,.16,.3,.7,1.2])):
    q.set(xscale='log',xlabel='presión de asiento, MPa'); q.title.set_fontsize(9.5); q.set_xticks(t); q.minorticks_off(); q.xaxis.set_major_formatter(FuncFormatter(lambda v,_:'0' if v<.02 else ('%g'%v).replace('.',',')))
b.yaxis.set_major_formatter(FuncFormatter(lambda v,_:('%g'%v).replace('.',','))); b.set_xlim(.052,1.4); a.legend(frameon=False,fontsize=8,loc='upper left'); f.savefig(V.D+'/../figuras/escala.pdf')
