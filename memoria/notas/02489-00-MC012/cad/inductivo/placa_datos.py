"""Componentes de la placa del sensor con dos LDC1101, en x, z del conjunto (mm). Cada pad: (número, x, z, ancho x, alto z, red). Todo en la cara de atrás (capa 6)."""
def ldc(x,z,n):              # VSON 3x3 de 10; visto de atrás, las patas 6 a 10 miran a las bobinas (x chico)
    r=['SDO','CLK','SCLK','SDI','CS%d'%n]; q=['B%d'%n,'A%d'%n,'GND','VDD','LDO%d'%n]
    return [(str(i+1),x+1.4,z+1-.5*i,.6,.25,r[i]) for i in range(5)]+[(str(i+6),x-1.4,z-1+.5*i,.6,.25,q[i]) for i in range(5)]+[('11',x,z,1.65,2.4,'GND')]
def c(x,z,a,b,v=1): d=.45; return [('1',x,z-d,.55,.5,a),('2',x,z+d,.55,.5,b)] if v else [('1',x-d,z,.5,.55,a),('2',x+d,z,.5,.55,b)]
osc=lambda x,z:[('1',x-.7,z+.55,.8,.65,'VDD'),('2',x+.7,z+.55,.8,.65,'GND'),('3',x+.7,z-.55,.8,.65,'CKO'),('4',x-.7,z-.55,.8,.65,'VDD')]      # 1 habilitar, 2 masa, 3 salida, 4 VDD: antihorario visto de atrás (x hacia la izquierda)
P={}                          # nombre: (valor, x, z, medio ancho, medio alto del cuerpo, altura, pads)
for n,z in((1,3.3),(2,7.4)):
    P[f'U{n}']=('LDC1101DRCR',10.9,z,1.5,1.5,1.0,ldc(10.9,z,n))
    P[f'C{n}1']=(('130 pF','82 pF')[n-1]+' C0G 1%',8.3,z-1.,.25,.5,.5,c(8.3,z-1.,f'B{n}',f'A{n}'))
    P[f'C{n}2']=('100 nF X7R',8.3,z+.55,.25,.5,.5,c(8.3,z+.55,'GND','VDD'))
    P[f'C{n}3']=('15 nF X7R',7.3,z+.7,.25,.5,.5,c(7.3,z+.7,'GND',f'LDO{n}'))
P['C14']=('1 uF X7R',14.8,2.0,.5,.25,.5,c(14.8,2.,'VDD','GND',0)); P['R1']=('33 ohm',14.8,3.2,.5,.25,.35,c(14.8,3.2,'CLK','CKO',0))
P['Y1']=('Oscilador 16 MHz 3,3 V 2,0x1,6',14.8,4.9,1.,.8,.8,osc(14.8,4.9)); P['C5']=('100 nF X7R',14.8,6.6,.5,.25,.5,c(14.8,6.6,'VDD','GND',0)); P['C24']=('1 uF X7R',14.8,8.0,.5,.25,.5,c(14.8,8.,'VDD','GND',0))
P['R2']=('20 kohm 1%',8.3,5.1,.5,.25,.35,c(8.3,5.1,'B2','A2',0))      # en paralelo con la bobina 2: achica la variación de resistencia equivalente
for i,n in enumerate(('GND','VDD','SCLK','SDI','SDO','CS1','CS2')): P['J%d'%(i+1)]=('cable '+n,5.75,5.5+.6*i,.5,.2,.4,[('1',5.75,5.5+.6*i,1.,.4,n)])
