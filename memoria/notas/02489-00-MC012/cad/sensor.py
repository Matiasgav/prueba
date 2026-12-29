"""Sensor óptico: qué parte de su ventana tapa el costado del balancín en cada ángulo (señal ideal, proporcional al área) y la velocidad angular al golpear. Escribe sensor.json."""
import json,math,numpy as np,conjunto as K
b=K.cq.importers.importStep(K.D+'/02489-00-M12202_modificado.step'); w=K.caja(K.XS-.4,K.XS+.4,3.8,3.9,K.ZS-1,K.ZS+1); A=w.val().Volume(); T={}
for q in (33.4,20,10,6,4,2,-.8,-5,-10,-15,-20,-25,-28,-30.95,-34,-38):
    v=b.rotate((0,0,0),(0,1,0),-q).intersect(w); T[q]=round(100*sum(s.Volume() for s in v.solids().vals())/A,1)
J=json.load(open(K.D+'/propiedades.json'))['modificado']['J_pivote']*1e-9; e=json.load(open(K.D+'/empujado.json'))
W={d:round(math.sqrt(2*e[f'40 W, cuña a {d}']['E']*1e-3/J),0) for d in(3,5,8,10)}
r=dict(area_tapada_pct=T,omega_golpe_rad_s_40W=W); json.dump(r,open(K.D+'/sensor.json','w'),indent=1); print(r)
