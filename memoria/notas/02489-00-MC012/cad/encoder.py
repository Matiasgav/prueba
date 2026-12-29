"""Encoder AEDR-9820 (hoja de datos AEDR-9820-DS108): escala de 256 rayas/vuelta grabada en el costado del balancín. Escribe escala_encoder.dxf y encoder.json.
Comprueba que la pista cubra la zona que mira el sensor en todo el giro, y estima el error de velocidad por: cuantización, error de paso del grabado y juego del eje."""
import json,math,numpy as np,ezdxf,conjunto as K
RP,RI,RO,N=4.5995,4.324,4.9495,256; PASO=360/N; A0,A1=-10*PASO,69*PASO        # 256 rayas/vuelta: ángulos medidos desde la línea eje-centro de la bola
d=ezdxf.new(); d.units=4; m=d.modelspace(); d.layers.add('REFLECTIVO'); d.layers.add('REFERENCIA')
for i in range(-10,69):
    a,b=math.radians(i*PASO),math.radians(i*PASO+PASO/2); m.add_lwpolyline([(r*math.cos(t),r*math.sin(t)) for r,t in((RI,a),(RO,a),(RO,b),(RI,b))],close=True,dxfattribs={'layer':'REFLECTIVO'})
for r in(.75,4.1,5.2): m.add_circle((0,0),r,dxfattribs={'layer':'REFERENCIA'})
m.add_line((0,0),(14,0),dxfattribs={'layer':'REFERENCIA'}); d.saveas(K.D+'/escala_encoder.dxf')
b=K.cq.importers.importStep(K.D+'/02489-00-M12202_modificado.step'); w=K.enc(RI,RO,1.,3.7,3.8); V=w.val().Volume(); cub={}
for q in(33.4,15,-.8,-15,-30.95,-34,-38): cub[q]=round(100*sum(s.Volume() for s in b.rotate((0,0,0),(0,1,0),-q).intersect(w).solids().vals())/V,1)
print('pista bajo la zona de 2 mm que mira el sensor, %:',cub); print('ángulos de escala usados',[K.AS-33.4-13,K.AS+34+13],'grabados',[A0,A1])
J=json.load(open(K.D+'/propiedades.json'))['modificado']['J_pivote']*1e-9; E=json.load(open(K.D+'/empujado.json')); rng=np.random.default_rng(1); T={}
for D,q0 in((3,-.8),(5,-9.),(8,-21.8),(10,-30.95)):
    v=math.sqrt(2*E[f'40 W, cuña a {D}']['E']*1e-3/J); o=dict(omega_rad_s=v,rayas_kHz=v*N/2/math.pi/1e3,flancos_16x_kHz=v*N*64/2/math.pi/1e3)
    for A in(5,10):
        u=math.degrees(v); t=np.arange(0,A/u,1e-5); q=u*t; R=[]
        for _ in range(400):
            k=np.arange(-3,80); pe=np.interp(q+rng.uniform(0,1),k*PASO,rng.normal(0,math.degrees(.002/RP),len(k))); x=np.floor((q+rng.uniform(0,1)+pe)/(PASO/64))*PASO/64; R.append((np.polyfit(t,x,1)[0]/u-1)*100)
        o[f'error_pct_tramo_{A}']=dict(paso_2um_y_conteo=float(np.std(R)),eje_se_corre_10um=math.degrees(.01/RP)/A*100)
    T[f'{D} mm']=o
r=lambda v:{a:r(b) for a,b in v.items()} if isinstance(v,dict) else round(float(v),2)
json.dump(dict(pista_pct=cub,golpe_40W=r(T)),open(K.D+'/encoder.json','w'),indent=1); print(json.dumps(r(T)))
