"""Figura de la placa, sus dos caras (fig_inductivo.png), y del esquema de bloques (fig_circuito.png), desde los datos de la placa."""
import json,os,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p; from matplotlib.patches import Rectangle as Re,Circle as Ci; from placa_datos import P; from tramo import tramo
D=os.path.dirname(os.path.abspath(__file__)); d=json.load(open(D+'/placa/rutas.json')); F=D+'/../../figuras/'; p.rcParams['font.size']=11
C={6:'#b03a2e',5:'#d68910',4:'#7d8a2e',3:'#2e86c1',2:'#7d3c98',1:'#148f77'}
J=json.load(open(D+'/placa/borde.json')); f,A=p.subplots(2,1,figsize=(13,11.2))
for a,l,t in((A[0],6,'Cara de afuera'),(A[1],1,'Cara de adentro, vista a través de la placa')):
    [a.plot(*zip(*tramo(*e)),c='k',lw=1.4) for e in J['borde']]; [a.add_patch(Ci(q,.65,fc='w',ec='k')) for q in J['tornillos']]; a.add_patch(Ci((0,0),.75,fc='#ccc',ec='k'))
    for b in d['bobinas'].values(): a.plot(*zip(*b['capas'][str(l)]),c=C[l],lw=.9)
    for n,(v,x,z,w,h,_,pads,c) in P.items():
        if c!=l: continue
        for _,px,pz,pw,ph,_ in pads: a.add_patch(Re((px-pw/2,pz-ph/2),pw,ph,fc='#e8b04a',ec='none',zorder=3))
        if n[0] in 'SK': a.text(x,z,v.replace('cable ','').replace('solenoide ','sol. '),ha='center',va='center',fontsize=7,zorder=6,rotation=90)
        elif n[0] not in 'FT': n=='M1' and a.add_patch(Ci((pads[2][1],pads[2][2]),.4,fc='w',ec='k',zorder=7,lw=.8)); a.add_patch(Re((x-w,z-h),2*w,2*h,fc='white',alpha=.75,ec='k',zorder=5,lw=.8)); a.text(x,z,n,ha='center',va='center',zorder=6,fontsize=12 if n[0] in 'UYLM' else 8,rotation=0 if w>=h else 90)
    a.set_aspect('equal'); a.set_title(t); a.set_xlim(28.4,-11.4); a.set_ylim(-1.2,13.1); a.set_ylabel('mm')
A[0].text(6.6,-.95,'bobina 1',ha='right'); A[0].text(-5.2,2.6,'bobina 2',ha='left'); A[0].text(28.25,4.9,'cable plano',rotation=90,ha='left',va='center',fontsize=9)
f.tight_layout(); f.savefig(F+'fig_inductivo.png',dpi=130,bbox_inches='tight'); p.close()
f,a=p.subplots(figsize=(14,6.6)); a.set_xlim(0,28); a.set_ylim(0,13); a.axis('off')
def caja(x,y,w,h,t,s='',c='#f4f4f2'): a.add_patch(Re((x,y),w,h,fc=c,ec='k',lw=1.1)); a.text(x+w/2,y+h/2+(.32 if s else 0),t,ha='center',va='center',weight='bold',fontsize=11); s and a.text(x+w/2,y+h/2-(.62 if '\n' in s else .42),s,ha='center',va='center',fontsize=9)
def flecha(u,v,t='',dy=.25,e='<->'): a.annotate('',v,u,arrowprops=dict(arrowstyle=e,lw=1.2)); t and a.text((u[0]+v[0])/2,(u[1]+v[1])/2+dy,t,ha='center',fontsize=9,color='#1f4e79')
a.add_patch(Re((5.4,.5),18,12,fc='none',ec='#148f77',lw=1.6,ls='--')); a.text(14.4,12.65,'Placa única',ha='center',color='#148f77',weight='bold')
caja(.2,8.8,3.6,1.6,'2 bobinas','ángulo del balancín','#e9f3ef'); caja(.2,5.4,3.6,1.6,'ADXL372','acelerómetro, palpador','#e9f3ef'); caja(.2,2.,3.6,1.6,'T5838','micrófono, en la placa','#e9f3ef'); caja(6.,1.8,2.9,2.,'1,8 V','regulador y\nadaptadores')
caja(6.,8.8,2.9,1.6,'LDC1612'); caja(10.,2.,2.8,8.4,'STM32\nG431'); caja(6.,11.,2.9,1.1,'Reloj 40 MHz'); flecha((3.8,9.6),(6.,9.6)); flecha((8.9,9.6),(10.,9.6),'I2C'); flecha((7.45,11.),(7.45,10.4),e='->'); a.plot([8.9,11.4,11.4],[11.55,11.55,10.4],c='k',lw=1.2)
flecha((3.8,6.2),(10.,6.2),'SPI, por cable plano'); flecha((3.8,2.8),(6.,2.8),'PDM'); flecha((8.9,2.8),(10.,2.8),'PDM')
caja(17.,9.6,5.6,1.6,'TCAN3413','CAN'); caja(17.,6.8,5.6,1.8,'Límite de tiempo','41 a 60 ms, sin programa'); caja(17.,4.,5.6,1.8,'DRV8876','2 A regulados'); caja(17.,1.2,5.6,1.8,'LMR36503','28 V a 3,3 V')
flecha((12.8,10.),(17.,10.),'CAN (2)'); flecha((12.8,7.7),(17.,7.7),'disparo',e='->'); flecha((19.8,6.8),(19.8,5.8),e='->'); flecha((12.8,5.3),(17.,5.3),'corriente pedida',e='->'); flecha((17.,4.4),(12.8,4.4),'corriente medida',dy=-.6,e='->'); flecha((17.,2.1),(12.8,2.1),'3,3 V y masa',dy=-.6,e='->')
caja(24.4,9.6,3.4,1.6,'Kria','CAN, 2 cables','#fff'); flecha((22.6,10.4),(24.4,10.4)); caja(24.4,4.,3.4,1.8,'Solenoide','','#e9f3ef'); flecha((22.6,4.9),(24.4,4.9),e='->'); caja(24.4,1.2,3.4,1.8,'28 V','2 cables','#fff'); flecha((24.4,2.1),(22.6,2.1),e='->')
f.tight_layout(); f.savefig(F+'fig_circuito.png',dpi=130)
