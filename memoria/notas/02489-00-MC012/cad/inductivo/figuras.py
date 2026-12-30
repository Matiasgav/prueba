"""Figuras de la placa (fig_inductivo.png) y del circuito (fig_circuito.png), desde placa/rutas.json y placa_datos.py."""
import json,os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p; from matplotlib.patches import Rectangle as Re,Circle as Ci; from placa_datos import P; from rutear import tramo
D=os.path.dirname(os.path.abspath(__file__)); d=json.load(open(D+'/placa/rutas.json')); F=D+'/../../figuras/'; p.rcParams['font.size']=11
C={6:'#b03a2e',5:'#d68910',4:'#7d8a2e',3:'#2e86c1',2:'#7d3c98',1:'#148f77'}
f,A=p.subplots(1,2,figsize=(15,6.4),sharey=True)
for a,cs,t in((A[0],(6,),'Cara de atrás: componentes'),(A[1],(1,2,3,4,5),'Las otras cinco capas')):
    J=json.load(open(D+'/placa/borde.json')); [a.plot(*zip(*tramo(*e)),c='k',lw=1.4) for e in J['borde']]; [a.add_patch(Ci(q,.65,fc='w',ec='k')) for q in J['tornillos']]
    for b in d['bobinas'].values():
        for c in cs: a.plot(*zip(*b['capas'][str(c)]),c=C[c],lw=1.1)
        for v in b['agujeros']: a.add_patch(Ci(v,.225,fc='#999',ec='k',lw=.4,zorder=4))
    for n,c,q in d['pistas']:
        if c in cs: a.plot(*zip(*q),c=C[c],lw=1.3)
    for n,v in d['agujeros']: a.add_patch(Ci(v,.225,fc='#999',ec='k',lw=.4,zorder=4))
    a.set_aspect('equal'); a.set_title(t); a.invert_xaxis(); a.set_xlabel('mm'); a.add_patch(Ci((0,0),.75,fc='#ccc',ec='k'))
for n,(v,x,z,w,h,_,pads) in P.items():
    for _,px,pz,pw,ph,_ in pads: A[0].add_patch(Re((px-pw/2,pz-ph/2),pw,ph,fc='#e8b04a',ec='none',zorder=3))
    if n[0]!='J': A[0].add_patch(Re((x-w,z-h),2*w,2*h,fc='white',alpha=.75,ec='k',zorder=5,lw=.8)); A[0].text(x,z,n,ha='center',va='center',zorder=6,fontsize=11 if n[0] in 'UY' else 7,rotation=0 if w>=h else 90)
A[0].annotate('7 cables',(5.75,9.2),(1.2,9.6),arrowprops=dict(arrowstyle='-')); A[0].text(7.8,-1.1,'bobina 1',ha='right'); A[0].text(21.2,3.5,'tornillo',ha='left'); A[0].text(-7.7,10.4,'tornillo',ha='left'); A[0].text(1.6,7.3,'bobina 2',ha='left'); A[0].text(-1,-.3,'eje',ha='left')
f.tight_layout(); f.savefig(F+'fig_inductivo.png',dpi=130,bbox_inches='tight'); p.close()
f,a=p.subplots(figsize=(13,6.4)); a.set_xlim(0,26); a.set_ylim(-.4,12.8); a.axis('off'); L=lambda x,y,**k:a.plot(x,y,c='k',lw=1.2,**k); T=lambda x,y,s,**k:a.text(x,y,s,va='center',**{'ha':'center',**k})
def cap(x,y,s): L([x,x],[y,y-.45]); L([x-.35,x+.35],[y-.45]*2); L([x-.35,x+.35],[y-.65]*2); L([x,x],[y-.65,y-1.05]); L([x-.25,x+.25],[y-1.05]*2); L([x-.12,x+.12],[y-1.17]*2); T(x+.5,y-.55,s,ha='left',fontsize=9.5)
for i,y in((1,7),(2,.6)):
    a.add_patch(Re((9,y),5,5,fc='#f4f4f2',ec='k')); T(11.5,y+4.5,f'U{i}  LDC1101',weight='bold')
    s,b,k={1:('130 pF','bobina 1','CS1'),2:('82 pF','bobina 2','CS2')}[i]
    for yy,n in((y+3.4,'7 INA'),(y+1.9,'6 INB')): T(9.15,yy,n,ha='left',fontsize=9.5); L([3,9],[yy]*2)
    L([5.6]*2,[y+3.4,y+2.8]); L([5.2,6],[y+2.8]*2); L([5.2,6],[y+2.55]*2); L([5.6]*2,[y+2.55,y+1.9]); T(6.2,y+2.67,f'C{i}1  {s}',ha='left',fontsize=9.5)
    import numpy as np; t=np.linspace(0,1,200); L(3-.35*np.abs(np.sin(4*np.pi*t)),y+3.4-1.5*t); T(2.3,y+2.65,b,ha='right')
    if i==2: L([4.2]*2,[y+3.4,y+3.]); a.add_patch(Re((4.05,y+2.3),.3,.7,fc='w',ec='k')); L([4.2]*2,[y+2.3,y+1.9]); T(4.2,y+1.5,'R2  20 kΩ',fontsize=9.5)
    T(9.15,y+.7,'10 CLDO',ha='left',fontsize=9.5); L([7.4,9],[y+.7]*2); cap(7.4,y+.7,f''); T(6.9,y+.15,f'C{i}3  15 nF',ha='right',fontsize=9.5); T(11.5,y+.3,'8, 11 GND a masa',fontsize=9.5)
    for j,(n,r) in enumerate((('9 VDD','VDD'),('2 CLKIN','CLK'),('3 SCLK','SCLK'),('4 SDI','SDI'),('1 SDO','SDO'),('5 CSB',k))): yy=y+4.1-.62*j; T(13.85,yy,n,ha='right',fontsize=9.5); L([14,15.2],[yy]*2); T(15.4,yy,r,ha='left',color='#1f4e79',weight='bold')
T(20.2,12.2,'Alimentación, 3,3 V',ha='left',weight='bold'); L([19.6,25],[11.4]*2); T(19.4,11.4,'VDD',ha='right',color='#1f4e79',weight='bold')
for x,s in((20,'C12, C22\n100 nF'),(22,'C14, C24\n1 µF'),(24,'C5\n100 nF')): cap(x,11.4,''); T(x,9.55,s,fontsize=9.5)
a.add_patch(Re((19.6,6),3,2,fc='#f4f4f2',ec='k')); T(21.1,7.3,'Y1',weight='bold'); T(21.1,6.6,'16 MHz'); L([22.6,23.2],[7]*2); a.add_patch(Re((23.2,6.8),.9,.4,fc='w',ec='k')); L([24.1,24.8],[7]*2); T(23.65,7.7,'R1  33 Ω',fontsize=9.5); T(24.9,7,'CLK',ha='left',color='#1f4e79',weight='bold')
T(20.2,4.9,'Cable, 7 hilos',ha='left',weight='bold')
for j,n in enumerate(('GND','VDD','SCLK','SDI','SDO','CS1','CS2')): yy=4.2-.6*j; a.add_patch(Ci((20.3,yy),.13,fc='#e8b04a',ec='k')); L([20.45,21.4],[yy]*2); T(21.6,yy,n,ha='left',color='#1f4e79',weight='bold')
f.tight_layout(); f.savefig(F+'fig_circuito.png',dpi=130)
