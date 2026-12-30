"""Montaje: el brazo armado entra por abajo, en la posición del tope de bajada, y se calza el perno desde el lado del robot. Busca choques con el chasis en el recorrido."""
import palpador as P,perfil as F,verificar as V,numpy as np,math
c=P.chasis(); b=P.cuerpo()
for g in(F.TB,F.giro(8),F.giro(3)):
    w=b.rotate((0,0,0),(0,1,0),-math.degrees(g)); print('%.1f grados:'%math.degrees(g),{float(z):round(V.vol(w.translate((0,0,-z)),c),3) for z in(14,11,8,6,4,2,1,.5,0)},flush=True)
