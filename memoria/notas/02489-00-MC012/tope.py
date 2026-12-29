"""Tope de giro: un perno Ø1,5 en la punta de empuje corre por dos ranuras curvas, una en cada mitad del chasis, y frena el balancín en reposo y a -40°.
Tensión del resorte ahí (Shigley 8.ª ed., ec. 10-43/44 y 10-57: fluencia 0,61 Sut inoxidable, 0,78 Sut piano) y carga del balancín y del perno. Escribe tope.json.
Rigideces de viga, sin contacto ni concentración de tensiones: estimación."""
import json,numpy as np, resorte as S
q=np.radians(-40.); C=S.D/S.d; Ki=(4*C*C-C-1)/(4*C*(C-1)); R=dict(angulo=-40,salida_bola=-(14*np.sin(q)-4.3)-1.5,giro_resorte=np.degrees(S.giro(q)))
for m,(E,Su,fy) in {'inoxidable':(193e3,1867/S.d**.146,.61),'piano':(196.5e3,2211/S.d**.145,.78)}.items():
    s=Ki*32*S.k*E/193e3*S.giro(q)/np.pi/S.d**3; R[m]=dict(MPa=s,pct_rotura=100*s/Su,margen_fluencia=fy*Su/s)
b=5.8; a=.3+1.8/2                       # palanca del tope; brazo de flexión del perno: luz del costado más media ranura
I=lambda w,h:w*h**3/12; Ip=np.pi*1.5**4/64; Ws=4*3**2/6; Wp=np.pi*1.5**3/32      # brazo en la ranura: 4 x 3 mm útiles
k=1/(a**3/(6*200e3*Ip)+4**3/(3*200e3*I(4,2.9))+(14-4.3)**3/(3*200e3*I(8,3))*(b/14)**2)
F=lambda e:(2*k*e)**.5; carga=lambda f:dict(fuerza_en_perno=f,perno_MPa=f/2*a/Wp,brazo_MPa=f*b/Ws,base_empuje_MPa=f*(b-1.5)/(4*2.9**2/6),aluminio_MPa=f/2/(1.5*1.8))
E10=json.load(open('cad/empujado.json'))['40 W, cuña a 10']['E']; R['tiro_sin_cuna_40W']=dict(energia_mJ=E10,**carga(F(E10)))
R['fuerza_en_bola_para_1000_MPa_N']=min(1000*Ws/14,1500*Wp/a*2*b/14)
r=lambda v:{a:r(b) for a,b in v.items()} if isinstance(v,dict) else round(float(v),2)
json.dump(r(R),open('tope.json','w'),indent=1); print(json.dumps(r(R)))
