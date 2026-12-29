"""Resorte de torsión sobre el eje del balancín, de fabricación propia en alambre estándar de 0,30 mm. Copia las medidas de un comercial (Accu HSPRT-270R-9.52-1.57-5.31-SS,
5,31 N·mm a 270°; diámetro 2,62 y 9,75 espiras, del equivalente MW TO-5000RSCS), que valida la rigidez. Cada pata termina en un ojal, tangente a la pata, que pasa por un perno Ø1 (uno en el balancín, otro en el chasis). Shigley 8.ª ed.: ec. 10-14, 10-43/44, 10-48 y 10-51."""
import json,os,numpy as np
d,DE,NC=.30,2.62,9.75; D=DE-d; R=D/2; KC=5.31/np.radians(270); E=193e3; Sut=1867/d**.146     # mm, N·mm, MPa; inoxidable 302
Q0,Q3,Q8,Q10=np.arcsin(7.7/14),np.radians(-.82),np.radians(-21.8),np.arcsin(-7.2/14); RP=3.2; RO=.75; AF=np.radians(165.6)   # RP: eje a perno; RO: radio medio del ojal
FX,FY=RP*np.cos(AF),1.5+RP*np.sin(AF); OF=np.arcsin((R-RO)/RP); LP=np.sqrt(RP**2-(R-RO)**2)  # LP: tramo recto de pata
dA=lambda q:q-OF; dB=AF+OF                                       # dirección de la pata móvil y de la fija; libres difieren 90° (9,75 espiras)
giro=lambda q:dB-dA(q)-np.pi/2; NA=E*d**4/(64*D*KC)-2*(9.52-LP)/(3*np.pi*D); k=E*d**4/(64*D*NA)   # más rígido al cortar las patas
par=lambda q:k*giro(q); vueltas=lambda q:NC+giro(q)/(2*np.pi)
def patas(q):   # (punto tangente, dirección, centro del ojal) de la fija y de la móvil, en el plano, con el eje en el origen
    f=lambda a,s,p:((R*np.cos(a+s*np.pi/2),R*np.sin(a+s*np.pi/2)),(np.cos(a),np.sin(a)),p)
    return f(dB,-1,(FX,FY-1.5)),f(dA(q),1,(RP*np.cos(q),RP*np.sin(q)))
if __name__=='__main__':
    C=D/d; Ki=(4*C*C-C-1)/(4*C*(C-1)); s=lambda m:Ki*32*m/(np.pi*d**3); m8=par(Q8); m10=par(Q10)
    r=dict(k_Nmm_rad=k,k_catalogo=KC,M_reposo=par(Q0),M_3=par(Q3),M_8=m8,M_10=m10,giro_previo_grados=np.degrees(giro(Q0)),M_reposo_si_5_grados_menos=par(Q0)-k*np.radians(5),M_reposo_si_5_grados_mas=par(Q0)+k*np.radians(5),
     perno_fijo_x=FX,perno_fijo_altura=FY,pata_recta=LP,cortar_pata_a=LP+2*np.pi*RO,tension_max=s(m10),Sut=Sut,pct=100*s(m10)/Sut,int_libre=D-d,int_minimo=NC*D/vueltas(Q10)-d,largo_max=3.53+d*giro(Q10)/(2*np.pi),fuerza_en_ojal_10=m10/RP)
    r={a:round(float(b),3) for a,b in r.items()}; json.dump(r,open(os.path.dirname(os.path.abspath(__file__))+'/resorte.json','w'),indent=1); print(r)
