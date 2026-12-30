"""Escribe los STEP de las piezas (en su posición plana o propia) y del palpador montado con colores: exportar.py piezas | retraido | 3mm | 10mm"""
import os,sys,cadquery as cq,palpador as P,perfil as F
D=P.D+'/step'; os.makedirs(D,exist_ok=True); q=sys.argv[1]
if q=='piezas':
    for n in('chasis','cuerpo','lamina','boton','marco','brida','placa','perno'): cq.exporters.export(getattr(P,n)(),f'{D}/{"brazo" if n=="cuerpo" else n}.step')
    cq.exporters.exportDXF(P.chapa(P.lamina2d(),0,P.TL),D+'/lamina.dxf')
else:      # en los ejes del conjunto de la MC012; el rollo del resorte va como aros, para abrirlo junto con conjunto_*.step
    t=dict(retraido=F.TR)[q] if q=='retraido' else F.giro(float(q[:-2])); a=cq.Assembly(name='palpador_'+q)
    for n,(w,c) in P.partes(t,'aros').items(): a.add(w.translate((F.XP,0,F.ZP)),name=n,color=c)
    a.export(f'{D}/palpador_{q}.step')
