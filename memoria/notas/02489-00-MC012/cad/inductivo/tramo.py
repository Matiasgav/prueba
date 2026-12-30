"""Tramo del contorno de la placa, recta o arco por tres puntos, como lista de puntos."""
import math
def tramo(t,a,m,b,n=24):
    if t=='LINE': return [a,b]
    (x1,y1),(x2,y2),(x3,y3)=a,m,b; d=2*(x1*(y2-y3)+x2*(y3-y1)+x3*(y1-y2)); s=[x*x+y*y for x,y in(a,m,b)]; cx=(s[0]*(y2-y3)+s[1]*(y3-y1)+s[2]*(y1-y2))/d; cy=(s[0]*(x3-x2)+s[1]*(x1-x3)+s[2]*(x2-x1))/d; r=math.hypot(x1-cx,y1-cy)
    u=[math.atan2(y-cy,x-cx) for x,y in(a,m,b)]; w=(u[2]-u[0])%(2*math.pi); w=w if (u[1]-u[0])%(2*math.pi)<w else w-2*math.pi; return [(cx+r*math.cos(u[0]+w*i/n),cy+r*math.sin(u[0]+w*i/n)) for i in range(n+1)]
