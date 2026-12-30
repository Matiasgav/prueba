"""Retracción vertical contra brazo basculante, con el escalón viniendo de cualquiera de los dos lados.
Émbolo: alto útil HU dentro del chasis (14 - 1 de techo); asoma e, quedan guiados g = HU - e. Escalón de altura s, contacto con normal inclinada fi, rozamiento mu en la punta y mg en la guía.
Sube si cos fi - mu sen fi > mg (1 + 2 a/g)(sen fi + mu cos fi), con a = e - s la distancia del contacto a la guía (el momento lo toman las dos puntas de la guía)."""
import math,numpy as np,perfil as F
HU=13.
def sube(e,s,fi,mu,mg):
    g=HU-e; a=e-s; return math.cos(fi)-mu*math.sin(fi)>mg*(1+2*a/g)*(math.sin(fi)+mu*math.cos(fi))
def mu_lim(e,s,fi): 
    m=[u for u in np.arange(.01,.9,.005) if sube(e,s,fi,u,u)]; return max(m) if m else 0.
if __name__=='__main__':
    R=5.
    print('Émbolo vertical, mismo rozamiento en punta y guía: rozamiento máximo con el que sube')
    for e in(3,5,7,10):
        print(f' asoma {e} mm, guiado {HU-e:.0f}:','punta esférica R5',{s:round(mu_lim(e,s,math.acos((R-s)/R) if s<R else math.pi/2),2) for s in(1,2,3,4,5) if s<=e},'| rampa 45°',{s:round(mu_lim(e,s,math.radians(45)),2) for s in(1,3,5) if s<=e})
    P=F.nariz(F.MUD if hasattr(F,'MUD') else .35); print('Brazo basculante, escalón del lado del impactador:')
    for d in(5,8,10): print(f' cuña a {d} mm',{s:round(F.mu_max(P,d,s) or 0,2) for s in(1,2,3,4,5,6) if s<=d})
    # del otro lado el escalón corre desde el perno hacia la punta: normal y rozamiento dan momento de subida los dos, con cualquier mu
