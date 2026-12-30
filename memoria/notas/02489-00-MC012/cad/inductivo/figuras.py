"""Figuras de las dos placas (fig_inductivo.png, fig_potencia.png) y del esquema de bloques (fig_circuito.png), desde los ruteos y los datos de cada placa."""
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
    if n[0] not in 'JF': A[0].add_patch(Re((x-w,z-h),2*w,2*h,fc='white',alpha=.75,ec='k',zorder=5,lw=.8)); A[0].text(x,z,n,ha='center',va='center',zorder=6,fontsize=11 if n[0] in 'UY' else 7,rotation=0 if w>=h else 90)
A[0].annotate('7 cables a la\nplaca de potencia',(5.3,9.2),(1.6,8.0),arrowprops=dict(arrowstyle='-')); A[0].text(6.6,-1.1,'bobina 1',ha='right'); A[0].text(1.6,6.4,'bobina 2',ha='left'); A[0].annotate('cable plano: acelerómetro y micrófono',(20.8,9.5),(22.4,11.8),ha='left',fontsize=10,arrowprops=dict(arrowstyle='-'))
f.tight_layout(); f.savefig(F+'fig_inductivo.png',dpi=130,bbox_inches='tight'); p.close()
from potencia_datos import P as Q,RB,ANCHO
r=json.load(open(D+'/potencia/rutas.json')); f,A=p.subplots(1,2,figsize=(13,6.4))
for a,l,t in((A[0],6,'Cara de atrás'),(A[1],1,'Cara del solenoide')):
    a.add_patch(Ci((0,0),RB,fc='w',ec='k',lw=1.4))
    for n,c,q in r['pistas']:
        if c==l: a.plot(*zip(*q),c=C[c],lw=14*ANCHO.get(n,.1))
    for n,v in r['agujeros']: a.add_patch(Ci(v,.225,fc='#999',ec='k',lw=.4,zorder=4))
    for n,(v,x,z,w,h,_,pads,c) in Q.items():
        if c!=l: continue
        for _,px,pz,pw,ph,_ in pads: a.add_patch(Re((px-pw/2,pz-ph/2),pw,ph,fc='#e8b04a',ec='none',zorder=3))
        if n[0] in 'JKS': a.text(x,z,v.replace('cable ','').replace('solenoide ',''),ha='center',va='center',fontsize=7,zorder=6,rotation=90 if n[0]=='J' else 0)
        else: a.add_patch(Re((x-w,z-h),2*w,2*h,fc='white',alpha=.75,ec='k',zorder=5,lw=.8)); a.text(x,z,n,ha='center',va='center',zorder=6,fontsize=11 if n[0] in 'UL' else 8,rotation=0 if w>=h else 90)
    a.set_xlim((-6.3,6.3) if l==6 else (6.3,-6.3)); a.set_ylim(-6.3,6.3); a.set_aspect('equal'); a.set_title(t); a.set_xlabel('mm')
f.tight_layout(); f.savefig(F+'fig_potencia.png',dpi=130,bbox_inches='tight'); p.close()
f,a=p.subplots(figsize=(14,6.6)); a.set_xlim(0,28); a.set_ylim(0,13); a.axis('off')
def caja(x,y,w,h,t,s='',c='#f4f4f2'): a.add_patch(Re((x,y),w,h,fc=c,ec='k',lw=1.1)); a.text(x+w/2,y+h/2+(.32 if s else 0),t,ha='center',va='center',weight='bold',fontsize=11); s and a.text(x+w/2,y+h/2-.42,s,ha='center',va='center',fontsize=9)
def flecha(u,v,t='',dy=.25,e='<->'): a.annotate('',v,u,arrowprops=dict(arrowstyle=e,lw=1.2)); t and a.text((u[0]+v[0])/2,(u[1]+v[1])/2+dy,t,ha='center',fontsize=9,color='#1f4e79')
a.add_patch(Re((5.4,.5),7.9,12,fc='none',ec='#148f77',lw=1.6,ls='--')); a.text(9.35,12.65,'Placa delantera',ha='center',color='#148f77',weight='bold')
a.add_patch(Re((16.2,.5),7.2,12,fc='none',ec='#b03a2e',lw=1.6,ls='--')); a.text(19.8,12.65,'Placa de potencia',ha='center',color='#b03a2e',weight='bold')
caja(.2,8.8,3.6,1.6,'2 bobinas','ángulo del balancín','#e9f3ef'); caja(.2,5.4,3.6,1.6,'ADXL382','acelerómetro','#e9f3ef'); caja(.2,2.,3.6,1.6,'Micrófono','analógico, a elegir','#e9f3ef')
caja(6.,8.8,2.9,1.6,'LDC1612'); caja(10.,2.,2.8,8.4,'STM32\nG431'); caja(6.,11.,2.9,1.1,'Reloj 40 MHz'); flecha((3.8,9.6),(6.,9.6)); flecha((8.9,9.6),(10.,9.6),'I2C'); flecha((7.45,11.),(7.45,10.4),e='->'); a.plot([8.9,11.4,11.4],[11.55,11.55,10.4],c='k',lw=1.2)
flecha((3.8,6.2),(10.,6.2),'SPI, por cable plano'); flecha((3.8,2.8),(10.,2.8),'analógico diferencial, por cable plano',e='->')
caja(17.,9.6,5.6,1.6,'TCAN3413','CAN'); caja(17.,6.8,5.6,1.8,'Límite de tiempo','41 a 60 ms, sin programa'); caja(17.,4.,5.6,1.8,'DRV8876','2 A regulados'); caja(17.,1.2,5.6,1.8,'LMR36503','28 V a 3,3 V')
flecha((12.8,10.),(17.,10.),'CAN (2)'); flecha((12.8,7.7),(17.,7.7),'disparo',e='->'); flecha((19.8,6.8),(19.8,5.8),e='->'); flecha((12.8,5.3),(17.,5.3),'corriente pedida',e='->'); flecha((17.,4.4),(12.8,4.4),'corriente medida',dy=-.6,e='->'); flecha((17.,2.1),(13.3,2.1),'3,3 V y masa',dy=-.6,e='->')
caja(24.4,9.6,3.4,1.6,'Kria','CAN, 2 cables','#fff'); flecha((22.6,10.4),(24.4,10.4)); caja(24.4,4.,3.4,1.8,'Solenoide','','#e9f3ef'); flecha((22.6,4.9),(24.4,4.9),e='->'); caja(24.4,1.2,3.4,1.8,'28 V','2 cables','#fff'); flecha((24.4,2.1),(22.6,2.1),e='->')
f.tight_layout(); f.savefig(F+'fig_circuito.png',dpi=130)
