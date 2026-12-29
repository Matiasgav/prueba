"""Resorte de torsión sobre el eje del balancín, en una ranura de 3,4 mm. Las dos patas terminan en ojal: una en un perno del balancín, la otra
en un perno fijo del chasis. Shigley 8.ª ed.: ec. 10-14 y tabla 10-4 (Sut), 10-43/44 (tensión), 10-48 (espiras de las patas), 10-51 (rigidez)."""
import json,os,numpy as np
d,D,VUELTAS,M0=.25,2.1,10,1.2; E=196.5e3; Sut=2211/d**.145     # alambre de piano; mm, N·mm, MPa
Q0,Q3,Q8=np.arcsin(7.7/14),np.radians(-.82),np.radians(-21.8)
RM=3.2; FX,FY=-3.2,1.2                                          # perno del balancín a 3,2 mm del eje; perno fijo desde el eje y desde la cara del chasis
RF=np.hypot(FX,FY-1.5); AF=np.pi+np.arctan((FY-1.5)/FX); tg=lambda r:np.arccos(D/2/r); pata=lambda r:np.sqrt(r*r-D*D/4)
NR=VUELTAS+((AF-tg(RF))-(Q0+tg(RM)))/(2*np.pi)                  # espiras del cuerpo en reposo; al cargar, el rollo se cierra
NB=NR
for _ in range(50): NA=NB+(pata(RM)+pata(RF))/(3*np.pi*D); k=E*d**4/(64*D*NA); NB=NR-M0/k/(2*np.pi)
par=lambda q:M0+k*(Q0-q)
if __name__=='__main__':
    C=D/d; Ki=(4*C*C-C-1)/(4*C*(C-1)); s=lambda m:Ki*32*m/(np.pi*d**3); N8=NR+(Q0-Q8)/(2*np.pi)
    r=dict(k_Nmm_rad=k,M_reposo=M0,M_3=par(Q3),M_8=par(Q8),espiras_libre=NB,espiras_reposo=NR,giro_previo_grados=np.degrees(M0/k),angulo_libre_entre_patas=np.degrees(AF-Q0-M0/k),
     pata_balancin=pata(RM),pata_fija=pata(RF),tension_max=s(par(Q8)),Sut=Sut,pct=100*s(par(Q8))/Sut,int_libre=D-d,int_minimo=NB*D/N8-d,ext=D+d,largo_libre=d*(NB+1),largo_max=d*(N8+1),fuerza_en_ojal_8=par(Q8)/RM)
    r={a:round(float(b),3) for a,b in r.items()}; json.dump(r,open(os.path.dirname(os.path.abspath(__file__))+'/resorte.json','w'),indent=1); print(r)
