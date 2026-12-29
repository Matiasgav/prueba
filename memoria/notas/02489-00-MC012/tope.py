"""Tope de giro: el borde trasero de la ventana del chasis, XV mm detrás del eje, frena la cara de abajo del brazo. Tensión del resorte contra ese tope
(Shigley 8.ª ed., ec. 10-43/44 y 10-57: fluencia a flexión 0,61 Sut inoxidable, 0,78 Sut piano) y carga del eje. Escribe tope.json."""
import json,numpy as np, resorte as S
XV=.8; f=lambda x:-2*np.arctan(x/1.5)                    # giro del brazo al tocar; la cara está a 1,5 mm del eje, igual que la chapa
C=S.D/S.d; Ki=(4*C*C-C-1)/(4*C*(C-1)); mat={'inoxidable':(193e3,1867/S.d**.146,.61),'piano':(196.5e3,2211/S.d**.145,.78)}; R={}
for n,x in(('nominal',XV),('borde_0.1_mas_lejos',XV+.1),('ventana_anterior',1.18)):
    q=f(x); R[n]=dict(angulo=np.degrees(q),pasa_la_cara=-(14*np.sin(q)-4.3)-1.5,giro_resorte=np.degrees(S.giro(q)),int_rollo=S.NC*S.D/S.vueltas(q)-S.d,largo=3.53+S.d*S.giro(q)/2/np.pi)
    for m,(E,Su,fy) in mat.items():
        s=Ki*32*S.k*E/193e3*S.giro(q)/np.pi/S.d**3; R[n][m]=dict(MPa=s,pct_rotura=100*s/Su,margen_fluencia=fy*Su/s)
# tiro sin cuña a 40 W: energía a 10 mm menos la que toma el resorte hasta el tope; eje Ø1,5 apoyado, cargas a 2 mm del apoyo, luz 10 mm (supuesto)
q=f(XV); E8=json.load(open('cad/empujado.json'))['40 W, cuña a 10']['E']; Et=E8-(S.par(q)+S.par(S.Q10))/2*(S.Q10-q); I=np.pi*1.5**4/64; k=12*200e3*I/(4*22); F=(2*k*Et)**.5; W=np.pi*1.5**3/32
R['tiro_sin_cuna_40W']=dict(energia_mJ=Et,fuerza_N=F,eje_MPa=F/2*2/W); R['fuerza_en_bola_para_1500_MPa_en_eje_N']=1500*W*XV/14
r=lambda v:{a:r(b) for a,b in v.items()} if isinstance(v,dict) else round(float(v),2)
json.dump(r(R),open('tope.json','w'),indent=1); print(json.dumps(r(R),indent=0))
