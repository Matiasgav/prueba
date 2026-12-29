"""Resorte de torsión del balancín, dentro de una ranura central de 3 mm. Shigley 8.ª ed., ec. 10-14 (Sut), 10-43/44 (tensión), 10-51 (rigidez)."""
import json,numpy as np
d,D,N,M0=.25,2.1,9.72,.85; E=196.5e3; Sut=2211/d**.145     # alambre de piano; mm, N·mm, MPa
q0,q3,q8=np.radians([34.32,10.645,-9.972]); C=D/d; Ki=(4*C*C-C-1)/(4*C*(C-1))
k=E*d**4/(64*D*N); M=lambda q:M0+k*(q0-q); s=lambda m:Ki*32*m/(np.pi*d**3); th=M(q8)/k/(2*np.pi)
W=lambda q:(M(q)-M0)/2*(q0-q)
r=dict(k_Nmm_rad=k,M_reposo=M0,M_3=M(q3),M_8=M(q8),giro_previo_grados=np.degrees(M0/k),tension_max=s(M(q8)),Sut=Sut,relacion=s(M(q8))/Sut,
 int_libre=D-d,int_minimo=N*D/(N+th)-d,ext=D+d,largo=d*(N+1),largo_max=d*(N+1+th),E_extra_3=W(q3),E_extra_8=W(q8))
r={a:round(float(b),3) for a,b in r.items()}; json.dump(r,open('resorte.json','w'),indent=1); print(r)
