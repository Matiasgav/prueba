"""Escribe los STEP de las piezas (en su posición plana o propia) y del palpador montado con colores: exportar.py piezas | retraido | 3mm | 10mm | conexion"""
import os,sys,cadquery as cq,palpador as P,perfil as F
D=P.D+'/step'; os.makedirs(D,exist_ok=True); q=sys.argv[1]
if q=='piezas':
    for n in('chasis','cuerpo','lamina','boton','marco','brida','grapa','placa','perno'): cq.exporters.export(getattr(P,n)(),f'{D}/{"brazo" if n=="cuerpo" else n}.step')
    cq.exporters.exportDXF(P.chapa(P.lamina2d(),0,P.TL),D+'/lamina.dxf')
elif q=='conexion':      # circuito flexible y micrófono entre módulos, y lo que hay que fresar en la pared del balancín (ejes del conjunto de la MC012)
    import conexion as X; a=cq.Assembly(name='conexion')
    for n,w,c in(('flexible_entre_modulos',X.flexible(),(.95,.62,.1)),('microfono_supuesto',X.micro(),(.1,.1,.12)),('bolsillo_a_fresar',X.bolsillo().intersect(P.caja(0,22.5,-7,7,-1.5,12.5)),(.8,.3,.3))): a.add(w,name=n,color=cq.Color(*c))
    a.export(D+'/conexion.step')
else:      # en los ejes del conjunto de la MC012; el rollo del resorte va como aros, para abrirlo junto con conjunto_*.step
    t=dict(retraido=F.TR)[q] if q=='retraido' else F.giro(float(q[:-2])); a=cq.Assembly(name='palpador_'+q)
    for n,(w,c) in P.partes(t,'aros').items(): a.add(w.translate((F.XP,0,F.ZP)),name=n,color=c)
    a.export(f'{D}/palpador_{q}.step')
