"""Modelo dimensional del Ledex 195203-231 (NO es el CAD oficial): medidas exteriores de fuentes/ledex_tubular_push_50_51.pdf, p. 4, en su valor máximo o
nominal. El diámetro trasero del émbolo (5,1) se midió sobre el dibujo; el interior del cuerpo es macizo, sin bobina ni cables. Escribe:
ledex_195203_no_oficial.step (de fábrica, energizado; origen en el eje, sobre la cara de apoyo). El conjunto montado sale de conjunto.py."""
import os,math,cadquery as cq
D=os.path.dirname(os.path.abspath(__file__)); X=lambda x:cq.Workplane('YZ',origin=(x,0,0)); C=cq.Color
def partes(largo=19.05,atras=0.):          # atras: cuánto retrocede el émbolo desde la posición energizada
    cu=X(-26.67).circle(6.605).extrude(26.67).union(X(0).circle(4.7625).extrude(6.35).faces('>X').chamfer(.4))
    cu=cu.cut(X(-26.67).circle(2.7).extrude(17.67)).cut(X(-9).circle(.95).extrude(16))
    em=X(-29.44).circle(2.55).extrude(17.44).union(X(-12).circle(2.55).workplane(offset=2.5).circle(1.).loft()).union(X(-9.6).circle(.795).extrude(9.6+largo).faces('>X').chamfer(.3 if largo<19 else .15))
    tu=X(3.5).polygon(6,12.7/math.cos(math.pi/6)).circle(4.7625).extrude(2.3)
    return cu,em.translate((-atras,0,0)),tu
if __name__=='__main__':
    a=cq.Assembly(name='Ledex_195203_no_oficial')
    for n,c,p in zip(('cuerpo','embolo_y_vastago','tuerca'),(C(.55,.6,.65),C(.78,.8,.83),C(.8,.68,.35)),partes()): a.add(p,name=n,color=c)
    a.export(D+'/ledex_195203_no_oficial.step')
