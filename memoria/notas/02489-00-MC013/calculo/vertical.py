"""Carro vertical con patín en arco (flecha 5 mm) y costados rectos, que baja dentro del chasis de 30 x 14 x 14.  ¿Con qué rozamiento se traba?  -> vertical.json
Ejes: x a lo largo, z hacia arriba, z=0 cara del chasis. El carro toca la pared trasera en la boca (z=0) y la delantera en su borde de arriba (z=Lg), o al revés; las cuatro combinaciones con rozamiento en contra de la subida.
Se traba si un empuje cualquiera en el obstáculo no alcanza a levantarlo: la suma de rozamientos en las guías crece tanto como el empuje."""
import json,math,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__)); W=28.; FL=5.; R=((W/2)**2+FL**2)/2/FL
def levanta(ext,h,mu,mug,H=13.,W=W,FL=FL):       # h: alto del escalón; mu: contra el escalón; mug: en las guías. Devuelve fuerza neta de subida por unidad de empuje
    R=((W/2)**2+FL**2)/2/FL; Lg=H-ext
    if Lg<=0: return -1
    h=min(h,FL); fi=math.acos(1-h/R); xc=R*math.sin(fi); zc=-ext+h; a=fi+math.atan(mu); Cx,Cz=-math.sin(a),math.cos(a)      # el obstáculo empuja hacia atrás (-x) y hacia arriba
    peor=9.
    for (x1,z1,s1),(x2,z2,s2) in(((-W/2,0.,1),(W/2,Lg,-1)),((-W/2,Lg,1),(W/2,0.,-1)),((-W/2,0.,1),(-W/2,Lg,1))):       # apoyos: posición y sentido de la normal en x
        A=np.array([[s1,s2],[x1*-mug-z1*s1,x2*-mug-z2*s2]]); b=-np.array([Cx,xc*Cz-zc*Cx])       # suma en x y momento; el giro lo toman las guías
        try: N=np.linalg.solve(A,b)
        except np.linalg.LinAlgError: continue
        if N.min()>=-1e-9: peor=min(peor,Cz-mug*N.sum())
    return peor
def limite(ext,h,mu=None,**k):       # rozamiento máximo; mu None: el mismo en el escalón y en las guías
    m=0.
    while m<1.2 and 0<levanta(ext,h,m if mu is None else mu,m,**k)<9: m+=.002
    return m
if __name__=='__main__':
    print('radio del arco %.1f mm, pendiente en la punta %.0f°'%(R,math.degrees(math.asin(W/2/R)))); r={}
    for H in(12.5,13.):
        for ext in(3,5,6,7,8,9,10):
            q=[round(limite(ext,h,H=H),2) for h in(0.,1,3,5)]; g=[round(limite(ext,h,mu=.3,H=H),2) for h in(0.,1,3,5)]; r[f'{H}|{ext}']=dict(igual=q,guia=g); print(f'alto {H}, asoma {ext}: guía {H-ext:.1f} mm | mismo rozamiento en todo, escalón 0/1/3/5 mm: {q} | con 0,3 en el escalón, máximo en las guías: {g}')
    print('carro angosto de 8 mm, asoma 10 (como la punta vertical anterior):',[round(limite(10,h,W=8.,FL=4.),2) for h in(0.,1,3)])
    json.dump(r,open(D+'/vertical.json','w'),indent=0)
