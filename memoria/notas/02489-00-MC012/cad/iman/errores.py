"""Errores del sensor de dirección de campo en seis posiciones. uso: errores.py 0..5"""
import sys; from iman import *
rm,b,a,rs,al=[(4.,30,1.,3.6,30),(4.,55,1.,3.6,54),(3.4,55,1.,4.2,54),(4.,79,1.,3.6,78),(3.4,76,1.,4.2,80),(4.5,30,1.,3.6,30)][int(sys.argv[1])]
p=lambda r,t:(r*math.cos(math.radians(t)),r*math.sin(math.radians(t))); I=Iman(*p(rm,b),a,2.,rec=-.6,h=.3); xs,zs=p(rs,al)
Q=np.arange(34,-32.1,-1.); F=lambda **k:np.unwrap(np.radians(2*np.array([I.lee(q,xs,zs,ys=5.2,el=.82,n=4,**k) for q in Q])[:,0]))*90/np.pi
L=np.array([I.lee(q,xs,zs,ys=5.2,el=.82,n=4) for q in Q]); f=F(); g=np.gradient(f,Q); o=dict(sensor=(round(xs,2),round(zs,2)),B=(L[:,1].min().round(1),L[:,2].min().round(1)),gan=(abs(g).min().round(2),abs(g).max().round(2)))
print(sys.argv[1],(rm,b,rs,al),o)
for n,k in (('lateral .05',dict(dy=.05)),('lateral .15',dict(dy=.15)),('eje x .02',dict(dx=.02)),('eje z .02',dict(dz=.02)),('1 mT x',dict(ext=(1e-3,0))),('1 mT z',dict(ext=(0,1e-3)))):
    e=(F(**k)-f); e-=np.round(e/180)*180; e=e/g; v=lambda m:(abs(e[m:]-e[:-m])/m*100).max(); print('  ',n,'ángulo %.2f  | fijo: vel10 %.1f%% vel5 %.1f%% | si aparece en 10°: %.1f%%'%(abs(e).max(),v(10),v(5),abs(e).max()*10))
