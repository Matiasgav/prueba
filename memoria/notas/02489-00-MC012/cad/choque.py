"""Volumen de choque entre el balancín real y el vástago Ø1,6 (chaflán 0,3) apoyado en la punta, y rosca/cuerpo Ø7,9, en todo el giro."""
import os,math,numpy as np,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); n=cq.importers.importStep(D+'/02489-00-M12202_modificado.step'); A,AL,rn=4.2,math.radians(85.8),1.5; PX=lambda q:A*math.cos(AL+math.radians(q))
for alt in(4.,3.8,4.2):          # altura del vástago sobre el pivote: nominal y +-0,2
    r=[]
    for q in np.linspace(20.487,-21.8,12):
        b=n.rotate((0,0,0),(0,1,0),-q); x=PX(q)-rn-.005
        v=cq.Workplane('YZ',origin=(x,0,alt)).circle(.8).extrude(-6).faces('>X').chamfer(.3); r.append(sum(s.Volume() for s in b.intersect(v).solids().vals()))
    print('vástago a',alt,'choque máx mm3',round(max(r),4))
