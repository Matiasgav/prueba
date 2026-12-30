"""Giro completo del palpador dentro del bloque: brazo con todo lo que lleva, contra el chasis, el cable plano, el micrófono y la placa. Volúmenes de choque en mm3 y distancia mínima al chasis y al cable."""
import conjunto as K; V=K.V
P=K.palpador('retraido'); g=K.cq.Compound.makeCompound([s for n in P if n not in('palp_flexible','palp_perno','palp_resorte') for s in P[n][0].solids().vals()]); b=P['palp_perno'][0].val().BoundingBox(); ex,ez=(b.xmin+b.xmax)/2,(b.zmin+b.zmax)/2
c=K.conjunto(33.367,3); Q={n:K.cq.Compound.makeCompound(c[n][0].solids().vals()) for n in('chasis','cable_plano','microfono','placa_sensor')}
for a in range(0,36,5):      # 0: retraído; unos 28 grados: 10 mm; tope del palpador, 11 mm
    m=g.rotate(V(ex,0,ez),V(ex,1,ez),-a); print(a,'baja a z=%.1f'%m.BoundingBox().zmin,{n:round(sum(s.Volume() for s in m.intersect(w).Solids()),3) for n,w in Q.items()},'al cable: %.2f mm'%m.distance(Q['cable_plano']),flush=True)
