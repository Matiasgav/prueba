"""Perfil del patín y condición para subir un escalón sin trabarse. Ejes del brazo a mitad de carrera (cuña a 6,5 mm de la cara): origen en el perno, x hacia la derecha (alejándose del impactador), z hacia arriba.
Un escalón que empuja en el punto c con normal inclinada fi (respecto de la vertical) y rozamiento mu levanta el brazo si el momento de esa fuerza sobre el perno es de subida, cualquiera sea su valor: tan(fi+lam) < |xc|/zc."""
import math,numpy as np
HP=3.3                         # altura del perno sobre la cara del chasis
XP=47.3; ZP=-1.5+HP            # perno en los ejes del conjunto de la MC012
R=2.; CT=(-16.6,-7.8)         # punta: esfera de R 2 y su centro, con la cuña a 6,5 mm
RC=math.hypot(*CT); AC=math.atan2(-CT[1],-CT[0])
giro=lambda d:math.asin((HP+d-R)/RC)-AC        # giro del brazo con la cuña a d mm de la cara (positivo: baja)
def rot(p,t): c,s=math.cos(t),math.sin(t); p=np.asarray(p,float); return np.stack([p[...,0]*c-p[...,1]*s,p[...,0]*s+p[...,1]*c],-1)
TR=giro(0)-math.radians(.9)    # tope de retracción: 0,9 grados más adentro que al ras
TB=giro(11.)                   # tope de bajada
RS=4.5; ASOMA=.20; HUND=.006   # arco del patín; lo que asoma la punta ya cargada y lo que se hundió al cargarse (libre asoma la suma)
CS=(CT[0],CT[1]-R+ASOMA+RS)    # centro del arco del patín
MUD=.35                        # rozamiento de diseño para subir escalones
RMAX=23.76                     # radio máximo de la nariz: a 0,24 de la pared delantera en todo el giro
def nariz(mu=MUD):
    """nariz: arranca del arco y crece con la pendiente máxima que todavía sube con ese rozamiento y la cuña a 10 mm; no pasa del radio RMAX"""
    t=giro(10.); lam=math.atan(mu); c=rot(CS,t); f=0.; P=[]
    while f<math.radians(80):  # arco mientras la pendiente sea admisible
        q=(c[0]-RS*math.sin(f),c[1]-RS*math.cos(f)); lim=math.atan(abs(q[0])/abs(q[1]))-lam
        if f>=lim: break
        P.append(q); f+=math.radians(1)
    q=np.array(P[-1]); ds=.1
    while True:
        lim=min(math.atan2(abs(q[0]),max(-q[1],1e-6))-lam,math.radians(88)); q=q+ds*np.array([-math.cos(lim),math.sin(lim)]); r=rot(q,TR-t)
        if math.hypot(*q)>RMAX or r[1]>8.9: break
        P.append(tuple(q))
    P=rot(np.array(P),-t); a=math.atan2(P[-1][1],-P[-1][0])     # vuelve a los ejes a mitad de carrera; de ahí, arco alrededor del perno hasta arriba
    while rot(P[-1],TR)[1]<8.9: a+=.004; P=np.vstack([P,[-RMAX*math.cos(a),RMAX*math.sin(a)]])
    return P
def mu_max(P,d,h):
    """rozamiento máximo con el que un escalón de altura h, viniendo del lado del impactador, todavía levanta el brazo"""
    Q=rot(P,giro(d)); z0=Q[:,1].min(); i=np.where(Q[:,1]-z0>=h)[0]
    if len(i)==0: return None
    i=max(i[0],1); a=min(i+1,len(Q)-1); u=Q[a]-Q[i-1]; fi=math.atan2(u[1],-u[0]); return math.tan(math.atan2(abs(Q[i][0]),-Q[i][1])-fi)
if __name__=='__main__':
    P=nariz(); print('giros: retraído %.1f, 3 mm %.1f, 10 mm %.1f, tope %.1f'%tuple(math.degrees(v) for v in(TR,giro(3),giro(10),TB)))
    for d in(0,3,5,8,10): t=giro(d); c=rot(CT,t); print('cuña a',d,'punta en x=%.2f del conjunto, a %.1f mm del golpe'%(XP+c[0],XP+c[0]-14*math.cos(math.radians(np.interp(d,[3,10],[.8,31])))),'inclinación del brazo respecto de la media %.1f°'%math.degrees(t))
    print('nariz, retraída, x de %.2f a %.2f, z hasta %.2f'%(rot(P,TR)[:,0].min(),rot(P,TR)[:,0].max(),rot(P,TR)[:,1].max()))
    print('mu máximo para subir un escalón de h mm:'); H=(.5,1,2,3,4,5,6,8)
    for d in(3,5,8,10): print(' cuña a',d,{h:(None if (m:=mu_max(P,d,h)) is None else round(m,2)) for h in H})
