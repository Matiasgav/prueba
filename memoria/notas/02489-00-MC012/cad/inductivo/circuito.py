"""Figura del circuito (hoja del IPS2550, figuras 2 y 14) y de la placa vista desde atrás."""
import os,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.patches import Rectangle
from lugar import R,pl; import trazado as T
f,(a,b)=plt.subplots(1,2,figsize=(14,6.4),gridspec_kw=dict(width_ratios=[1.35,1])); a.axis('off'); a.set_xlim(-7.4,9.2); a.set_ylim(-.9,9.4)
a.add_patch(Rectangle((0,0),3,8.6,fc='#eef2f6',ec='k',lw=1.5)); a.text(1.5,8.15,'IPS2550',ha='center',weight='bold',fontsize=12)
iz=[(1,'ADR'),(2,'RX1'),(3,'RX2'),(4,'RX3'),(5,'RX4'),(6,'TX1'),(7,'TX2'),(8,'VDDA')]; de=[(16,'SDA'),(15,'SCL'),(14,'SIN'),(13,'SINN'),(12,'COS'),(11,'COSN'),(10,'VDD'),(9,'GND')]
y=lambda i:7.5-i*.98
for i,(n,t) in enumerate(iz): a.text(.12,y(i),t,va='center',fontsize=10); a.text(-.08,y(i)+.13,str(n),ha='right',fontsize=8,color='#555'); a.plot([-.5,0],[y(i)]*2,'k',lw=1)
for i,(n,t) in enumerate(de): a.text(2.88,y(i),t,va='center',ha='right',fontsize=10); a.text(3.08,y(i)+.13,str(n),fontsize=8,color='#555'); a.plot([3,3.5],[y(i)]*2,'k',lw=1)
t=lambda x,yy,s,**k:a.text(x,yy,s,va='center',fontsize=9.5,**k)
t(-.6,y(0),'4,7 kΩ a VDD',ha='right')
def bob(x,y1,y2,s,col):
    n=np.linspace(0,1,120); yy=y1+(y2-y1)*n; a.plot(x+.28*abs(np.sin(n*np.pi*5)),yy,color=col,lw=2); t(x-.15,(y1+y2)/2,s,ha='right',color=col)
bob(-3.6,y(1),y(3),'Receptora 1\n(capas 1 y 2)','#b5301c'); a.plot([-3.6,-.5],[y(1)]*2,'k',lw=1); a.plot([-3.6,-.5],[y(3)]*2,'k',lw=1)
bob(-2.0,y(2),y(4),'','#1f5fae'); a.plot([-2,-.5],[y(2)]*2,'k',lw=1); a.plot([-2,-.5],[y(4)]*2,'k',lw=1); t(-3.5,y(4)-.02,'Receptora 2\n(capas 3 y 4)',ha='right',color='#1f5fae'); a.plot([-3.4,-2.1],[y(4),y(3.6)],color='#1f5fae',lw=.6)
bob(-3.6,y(5),y(6),'Emisora\n(capas 5 y 6)\n1,15 µH','#9a6a00')
for i in(5,6): a.plot([-3.6,-1.7],[y(i)]*2,'k',lw=1); a.add_patch(Rectangle((-1.7,y(i)-.14),1.2,.28,fc='w',ec='k')); a.text(-1.1,y(i),'22 Ω',ha='center',va='center',fontsize=8)
t(-3.05,y(5.5),'2,2 nF C0G a masa\nen cada punta'); t(-.6,y(7),'100 nF a masa',ha='right')
for i in(0,1): t(3.6,y(i),'4,7 kΩ a VDD')
for i,n in zip(range(2,8),('SIN','SINN','COS','COSN','5 V','masa')): a.plot([3.5,6.6],[y(i)]*2,'k',lw=1); a.plot(6.6,y(i),'o',mfc='w',mec='k'); t(6.8,y(i),'cable '+n)
t(3.6,y(2.5),'47 nF de cada salida a masa'); t(3.6,y(6.5),'100 nF entre 5 V y masa')
t(-7.3,-.6,'Opcional, contra interferencias: 100 pF de cada pata RX a masa.')
from shapely.geometry import Polygon
b.set_aspect('equal'); fan=[T.pol(7.1,x) for x in range(-4,151,2)]+[T.pol(2.15,x) for x in range(150,-5,-2)]; b.fill(*np.array([(-x,z) for x,z in Polygon(fan).buffer(0).union(pl).exterior.coords]).T,fc='#d7ead9',ec='#2f6b45',lw=1.5)
for l in T.capas[6]: b.plot(*np.array([(-x,z) for x,z in l]).T,color='#9a6a00',lw=1)
for n,r in R.items():
    x0,z0,x1,z1=r.bounds; c='#333' if n=='IPS2550' else('#b9c6d6' if n[0]!='c' else '#e8c46a'); b.add_patch(Rectangle((-x1,z0),x1-x0,z1-z0,fc=c,ec='k',lw=.6)); s=n.replace('cable ',''); b.text(-(x0+x1)/2,(z0+z1)/2,s,ha='center',va='center',fontsize=11 if n=='IPS2550' else 6.5,color='w' if n=='IPS2550' else 'k',rotation=90 if z1-z0>x1-x0 and n!='IPS2550' else 0)
b.add_patch(plt.Circle((0,0),.75,fc='#ccc',ec='k')); b.set_title('Placa vista desde atrás (lado del robot)',fontsize=11); b.set_xlim(-17.2,7.4); b.set_ylim(-2.2,10.6); b.set_xticks([]); b.set_yticks([]); b.plot([-16.6,-11.6],[-1.4]*2,'k',lw=2); b.text(-14.1,-1.1,'5 mm',ha='center',fontsize=9)
f.tight_layout(); f.savefig(os.path.dirname(os.path.abspath(__file__))+'/../../figuras/fig_circuito_ips2550.png',dpi=130,bbox_inches='tight')
