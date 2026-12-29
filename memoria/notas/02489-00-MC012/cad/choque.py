"""Volumen de choque entre el balancín real y el vástago Ø1,6 (chaflán 0,3) apoyado en la punta, y nariz roscada Ø9,53 (extremo a 5,15 mm del vástago energizado), en todo el giro."""
import os,math,numpy as np,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); n=cq.importers.importStep(D+'/02489-00-M12202_modificado.step'); A,AL,rn=5.6,math.radians(90),1.5; PX=lambda q:A*math.cos(AL+math.radians(q))
for alt in(5.4,5.2,5.6):          # altura del vástago sobre el pivote: nominal y +-0,2
    r=[]
    for q in np.linspace(20.487,-21.8,12):
        b=n.rotate((0,0,0),(0,1,0),-q); x=PX(q)-rn-.005
        v=cq.Workplane('YZ',origin=(x,0,alt)).circle(.8).extrude(-6).faces('>X').chamfer(.3); r.append(sum(s.Volume() for s in b.intersect(v).solids().vals()))
    nz=cq.Workplane('YZ',origin=(PX(-21.8)-rn+.5-5.15,0,alt)).circle(4.765).extrude(-6.35); r2=max(sum(s.Volume() for s in n.rotate((0,0,0),(0,1,0),-q).intersect(nz).solids().vals()) for q in(20.487,0,-21.8)); print('nariz',round(r2,4),end=' ')
    print('vástago a',alt,'choque máx mm3',round(max(r),4))
