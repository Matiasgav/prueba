"""Componentes de la placa delantera (LDC1612 + STM32G431), en x, z del conjunto (mm). Cada pad: (número, x, z, ancho x, alto z, red). Todo en la cara de atrás (capa 6), que se mira con x hacia la izquierda.
Huellas: LDC1612 DNT0012B (TI SNOSCY9) y UFQFPN32 (ST DS12589, fig. 41), con el pad central achicado para poder poner agujeros entre él y las patas."""
def c(x,z,a,b,v=1): d=.45; return [('1',x,z-d,.55,.5,a),('2',x,z+d,.55,.5,b)] if v else [('1',x-d,z,.5,.55,a),('2',x+d,z,.5,.55,b)]
def ldc(x,z):
    r=['SCL','SDA','CK','GND','INTB','GND']; q=['VDD','GND','A1','B1','A2','B2']      # 1 a 6: SCL SDA CLKIN ADDR INTB SD; 7 a 12: VDD GND IN0A IN0B IN1A IN1B
    return [(str(i+1),x+1.9,z+1.25-.5*i,.6,.25,r[i]) for i in range(6)]+[(str(i+7),x-1.9,z-1.25+.5*i,.6,.25,q[i]) for i in range(6)]+[('13',x,z,1.6,2.4,'GND')]
MCU={1:'VDD',2:'CK',4:'NRST',5:'MICP',6:'MICN',10:'IREF',12:'IS',13:'EN',14:'GND',15:'VDD',16:'GND',17:'VDD',18:'SDA',19:'SCL',20:'INTB',21:'CRX',22:'CTX',23:'SWDIO',24:'SWCLK',26:'SCLK',27:'SDO',28:'SDI',29:'CS',31:'GND',32:'GND'}      # PF0 reloj, PA0/PA1 micrófono (ADC diferencial), PA5 DAC, PA7 ADC, PB0 temporizador, PA8/PA9 I2C2, PA11/PA12 FDCAN1, PB3 a PB5 SPI1
def mcu(x,z):
    o=[]
    for n in range(1,33):
        k=(n-1)%8; e=1.75-.5*k; l=(n-1)//8; px,pz,w,h=[(x+2.35,z+e,.6,.3),(x+e,z-2.35,.3,.6),(x-2.35,z-e,.6,.3),(x-e,z+2.35,.3,.6)][l]; o.append((str(n),px,pz,w,h,MCU.get(n,'NC%d'%n)))
    return o+[('33',x,z,2.5,2.5,'GND')]
osc=lambda x,z:[('1',x-.7,z+.55,.8,.65,'VDD'),('2',x+.7,z+.55,.8,.65,'GND'),('3',x+.7,z-.55,.8,.65,'CKO'),('4',x-.7,z-.55,.8,.65,'VDD')]
P={}                          # nombre: (valor, x, z, medio ancho, medio alto del cuerpo, altura, pads)
def pone(n,v,x,z,a,b,vert=1,alto=.55): P[n]=(v,x,z,*((.25,.5) if vert else (.5,.25)),alto,c(x,z,a,b,vert))
P['U1']=('LDC1612DNTR',10.75,5.6,2.,2.,.8,ldc(10.75,5.6)); P['U2']=('STM32G431KBU6',16.2,5.9,2.5,2.5,.6,mcu(16.2,5.9))
P['Y1']=('Oscilador 40 MHz 3,3 V 2,0x1,6',18.9,1.45,1.,.8,.8,osc(18.9,1.45))
pone('C1','130 pF C0G 1%',7.9,4.9,'A1','B1'); pone('C2','82 pF C0G 1%',7.9,6.9,'A2','B2'); pone('R2','6,8 kohm 1%',8.5,8.5,'B2','A2',0,.35)
pone('C3','100 nF X7R',9.0,2.7,'GND','VDD',0); pone('C4','1 uF X7R',9.0,1.5,'GND','VDD',0)
pone('R3','2,2 kohm',11.2,8.6,'VDD','SCL',0,.35); pone('R4','2,2 kohm',11.2,9.7,'VDD','SDA',0,.35)
pone('C5','100 nF X7R',12.3,2.4,'GND','VDD',0); pone('C6','1 uF X7R',14.5,2.3,'GND','VDD',0); pone('C7','100 nF X7R',18.4,9.6,'VDD','GND',0); pone('C8','100 nF X7R',16.2,9.6,'GND','NRST',0)
pone('C9','100 nF X7R',16.7,1.3,'GND','VDD'); pone('R1','33 ohm',20.5,3.1,'CK','CKO',0,.35)
for i,n in enumerate(('GND','VDD','CTX','CRX','EN','IREF','IS')): P['J%d'%(i+1)]=('cable '+n,5.75,5.5+.6*i,.5,.2,.4,[('1',5.75,5.5+.6*i,1.,.4,n)])      # a la placa de potencia
for i,n in enumerate(('GND','MICN','MICP','VDD','CS','SDI','SDO','SCLK')): z=6.78+.36*i; P['F%d'%(i+1)]=('cable plano '+n,20.65,z,.6,.1,.2,[('1',20.65,z,1.2,.2,n)])     # acelerómetro y micrófono
for i,n in enumerate(('SWDIO','SWCLK')): P['T%d'%(i+1)]=('punto de programación '+n,14.2-1.2*i,9.7,.4,.4,.05,[('1',14.2-1.2*i,9.7,.8,.8,n)])
