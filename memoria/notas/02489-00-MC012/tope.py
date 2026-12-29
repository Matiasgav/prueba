"""Balancín forzado hacia afuera: gira hasta apoyar en el borde del piso del chasis, XL mm detrás del eje, sin piezas de tope. Tensión del resorte ahí (Shigley 8.ª ed.,
ec. 10-43/44 y 10-57: fluencia 0,61 Sut inoxidable, 0,78 Sut piano), en el rollo y en el codo de la punta, y carga del eje. Escribe tope.json.
El eje se toma como viga apoyada, sin concentración de tensiones: estimación."""
import json,numpy as np, resorte as S
XL=1.8; q=-2*np.arctan(XL/1.5); C=S.D/S.d; Ki=(4*C*C-C-1)/(4*C*(C-1)); W=np.pi*S.d**3/32; mat={'inoxidable':(193e3,1867/S.d**.146,.61),'piano':(196.5e3,2211/S.d**.145,.78)}
R=dict(angulo=np.degrees(q),giro_resorte=np.degrees(S.giro(q)),par_tope=S.par(q),int_rollo=S.NC*S.D/S.vueltas(q)-S.d,largo_rollo=3.53+S.d*S.giro(q)/2/np.pi)
for m,(E,Su,fy) in mat.items():
    k=S.k*E/193e3; t=lambda g:Ki*k*g/W; pa=lambda g:k*g/S.RP*(2-1.6+.3)/W         # punta doblada: voladizo del rollo al costado de la ranura, más 0,3 mm dentro del agujero
    R[m]={n:dict(rollo_MPa=t(S.giro(a)),rollo_pct=100*t(S.giro(a))/Su,margen_fluencia=fy*Su/t(S.giro(a)),punta_pct=100*pa(S.giro(a))/Su) for n,a in(('golpe_10',S.Q10),('tope',q))}
E10=json.load(open('cad/empujado.json'))['40 W, cuña a 10']['E']; Et=E10-(S.par(q)+S.par(S.Q10))/2*(S.Q10-q); I=np.pi*1.5**4/64; We=np.pi*1.5**3/32; a,L=2.,10.; ke=12*200e3*I/(a*a*(3*L-4*a)); F=(2*ke*Et)**.5
R['tiro_sin_cuna_40W']=dict(energia_mJ=Et,fuerza_N=F,eje_MPa=F/2*a/We); R['fuerza_en_bola_para_1500_MPa_en_eje_N']=1500*We/a*2*XL/14
r=lambda v:{a:r(b) for a,b in v.items()} if isinstance(v,dict) else round(float(v),2)
json.dump(r(R),open('tope.json','w'),indent=1); print(json.dumps(r(R),indent=0))
