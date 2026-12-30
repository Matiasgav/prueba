"""Componentes de la placa única (LDC1612, STM32G431, potencia, CAN y micrófono), en x, z del conjunto (mm). P: nombre: (valor, x, z, medio ancho, medio alto, altura, pads, capa); cada pad: (número, x, z, ancho x, alto z, red). Capa 6: cara de afuera, que se mira con x hacia la izquierda. Capa 1: cara de adentro; solo adelante de la ventana del balancín, en un bolsillo del chasis.
Huellas de la potencia: DRV8876 RGT0016C, TCAN3413 DDF0008A, LMR36503 RPE0009A, SN74LVC1G97 DCK (hojas de TI). LDC1612 DNT0012B (TI SNOSCY9) y UFQFPN32 (ST DS12589, fig. 41), con el pad central achicado para poder poner agujeros entre él y las patas."""
def c(x,z,a,b,v=1): d=.45; return [('1',x,z-d,.55,.5,a),('2',x,z+d,.55,.5,b)] if v else [('1',x-d,z,.5,.55,a),('2',x+d,z,.5,.55,b)]
def ldc(x,z):
    r=['SCL','SDA','CK','GND','INTB','GND']; q=['VDD','GND','A1','B1','A2','B2']      # 1 a 6: SCL SDA CLKIN ADDR INTB SD; 7 a 12: VDD GND IN0A IN0B IN1A IN1B
    return [(str(i+1),x+1.9,z+1.25-.5*i,.6,.25,r[i]) for i in range(6)]+[(str(i+7),x-1.9,z-1.25+.5*i,.6,.25,q[i]) for i in range(6)]+[('13',x,z,1.6,2.4,'GND')]
MCU={1:'VDD',2:'CK',4:'NRST',5:'INTB',8:'PCK3',10:'IREF',12:'IS',13:'EN',14:'GND',15:'VDD',16:'GND',17:'VDD',18:'SDA',19:'SCL',20:'PD3',21:'CRX',22:'CTX',23:'SWDIO',24:'SWCLK',26:'SCLK',27:'SDO',28:'SDI',29:'CS',31:'GND',32:'GND'}      # PF0 reloj, PA0 aviso del LDC1612, PA3/PA10 micrófono (SAI1_CK1 y SAI1_D1, en modo PDM), PA5 DAC, PA7 ADC, PB0 temporizador, PA8/PA9 I2C2, PA11/PA12 FDCAN1, PB3 a PB5 SPI1
def mcu(x,z):
    o=[]
    for n in range(1,33):
        k=(n-1)%8; e=1.75-.5*k; l=(n-1)//8; px,pz,w,h=[(x+2.35,z+e,.6,.3),(x+e,z-2.35,.3,.6),(x-2.35,z-e,.6,.3),(x-e,z+2.35,.3,.6)][l]; o.append((str(n),px,pz,w,h,MCU.get(n,'NC%d'%n)))
    return o+[('33',x,z,2.5,2.5,'GND')]
osc=lambda x,z:[('1',x-.7,z+.55,.8,.65,'VDD'),('2',x+.7,z+.55,.8,.65,'GND'),('3',x+.7,z-.55,.8,.65,'CKO'),('4',x-.7,z-.55,.8,.65,'VDD')]
P={}                          # nombre: (valor, x, z, medio ancho, medio alto del cuerpo, altura, pads)
def pone(n,v,x,z,a,b,vert=1,alto=.55): P[n]=(v,x,z,*((.25,.5) if vert else (.5,.25)),alto,c(x,z,a,b,vert),6)
P['U1']=('LDC1612DNTR',10.75,5.6,2.,2.,.8,ldc(10.75,5.6),6); P['U2']=('STM32G431KBU6',16.2,5.9,2.5,2.5,.6,mcu(16.2,5.9),6)
P['Y1']=('Oscilador 40 MHz 3,3 V 2,0x1,6',18.35,1.45,1.,.8,.8,osc(18.35,1.45),6)
pone('C1','130 pF C0G 1%',7.9,4.9,'A1','B1'); pone('C2','82 pF C0G 1%',7.9,6.9,'A2','B2'); pone('R2','6,8 kohm 1%',8.5,8.5,'B2','A2',0,.35)
pone('C3','100 nF X7R',9.0,2.7,'GND','VDD',0); pone('C4','1 uF X7R',9.0,1.5,'GND','VDD',0)
pone('R3','2,2 kohm',11.2,8.6,'VDD','SCL',0,.35); pone('R4','2,2 kohm',11.2,9.7,'VDD','SDA',0,.35)
pone('C5','100 nF X7R',12.3,2.4,'GND','VDD',0); pone('C6','1 uF X7R',14.5,2.3,'GND','VDD',0); pone('C7','100 nF X7R',18.4,9.6,'VDD','GND',0); pone('C8','100 nF X7R',16.2,9.6,'GND','NRST',0)
pone('C9','100 nF X7R',16.7,1.3,'GND','VDD'); pone('R1','33 ohm',20.5,3.1,'CK','CKO',0,.35)
def gira(L,g):                 # pads locales (número, a, b, w, h, red) girados g x 90 grados
    for _ in range(g%4): L=[(k,-b,a,h,w,r) for k,a,b,w,h,r in L]
    return L
# afuera (cara A) se ve con x hacia la izquierda
def pon(n,v,u,w,hw,hh,alto,L,cara='A',g=0):
    s=-1 if cara=='A' else 1; L=gira(L,g); hw,hh=(hh,hw) if g%2 else (hw,hh)
    P[n]=(v,u,w,hw,hh,alto,[(k,u+s*a,w+b,x,y,r) for k,a,b,x,y,r in L],6 if cara=='A' else 1)
def dos(a,b,e,w,h): return [('1',-e,0,w,h,a),('2',e,0,w,h,b)]
def chico(n,v,u,w,a,b,cara='A',g=0,alto=.55): pon(n,v,u,w,.5,.25,alto,dos(a,b,.45,.5,.55),cara,g)
qfn=['VDD','NF','IREF','IS','GND','OUT1','GND','OUT2','VM','VCP','CPH','CPL','GND','VDD','IN1','GND']      # nSLEEP nFAULT VREF IPROPI IMODE OUT1 PGND OUT2 VM VCP CPH CPL GND PMODE EN/IN1 PH/IN2
def drv():
    o=[]
    for i,r in enumerate(qfn):
        e=.75-.5*(i%4); o.append((str(i+1),*[(-1.4,e,.6,.24),(-e,-1.4,.24,.6),(1.4,-e,.6,.24),(e,1.4,.24,.6)][i//4],r))
    return o+[('17',0,0,1.68,1.68,'GND')]
can=[(str(i+1),-1.3,.975-.65*i,1.05,.45,r) for i,r in enumerate(('CTX','GND','VDD','CRX'))]+[(str(i+5),1.3,-.975+.65*i,1.05,.45,r) for i,r in enumerate(('VDD','CANL','CANH','GND'))]      # 5 VIO, 8 STB a masa
buck=[('1',-.825,.738,.75,.225,'VCC'),('2',-.9,.25,.6,.25,'PG'),('3',-.9,-.25,.6,.25,'VM'),('4',-.825,-.738,.75,.225,'VM'),('5',.825,-.738,.75,.225,'SW'),('6',.9,-.25,.6,.25,'BOOT'),('7',.9,.25,.6,.25,'VCC'),('8',.825,.738,.75,.225,'FB'),('9',0,.55,.35,1.3,'GND')]
gate=[(str(i+1),-.95,.65-.65*i,.8,.4,r) for i,r in enumerate(('EN','GND','GND'))]+[(str(i+4),.95,-.65+.65*i,.8,.4,r) for i,r in enumerate(('IN1','VDD','TM'))]      # In1 GND In0 Y VCC In2

# --- potencia y CAN. LUGAR (lugar.json, de ubicar.py): nombre: (x, z, cara, giro)
import json,os; _L=os.environ.get('LUGAR') or os.path.dirname(os.path.abspath(__file__))+'/placa/lugar.json'; LUGAR=json.load(open(_L)) if os.path.exists(_L) else {}; LUGAR=LUGAR.get('l',LUGAR)
POT=dict(U3=('DRV8876RGTR',1.5,1.5,1.,drv()),U4=('TCAN3413DDFR',.8,1.45,1.1,can),U5=('LMR36503RFRPER',1.,1.,1.,buck),U6=('SN74LVC1G97DCKR',.65,1.,1.1,gate),
 L1=('33 uH 3x3',1.5,1.5,1.5,dos('SW','VDD',1.2,.9,2.7)),C10=('10 uF 50 V X7R 1210',1.6,1.25,2.5,dos('VM','GND',1.45,1.1,2.6)),D1=('SMF28A',1.4,.9,1.1,dos('GND','VM',1.55,1.2,1.5)),C11=('22 uF 6,3 V X7R 0805',1.,.65,1.4,dos('VDD','GND',.95,.95,1.4)))
for n,v,a,b in(('C12','100 nF 50 V X7R','VM','GND'),('C13','100 nF X7R (salto)','SW','BOOT'),('C14','1 uF X7R','GND','VCC'),('R10','43,2 kohm 1%','GND','FB'),('R11','100 kohm 1%','VDD','FB'),('C15','22 nF 50 V X7R','CPH','CPL'),('C16','100 nF 16 V X7R (VCP)','VM','VCP'),('C17','100 nF 50 V X7R','VM','GND'),('R12','1,65 kohm 1%','IS','GND'),('C18','1 uF X7R','TM','GND'),('R13','62 kohm','EN','TM'),('R14','100 kohm','EN','GND'),('C19','100 nF X7R','VDD','GND')): POT[n]=(v,.5,.25,.35 if n[0]=='R' else .55,dos(a,b,.45,.5,.55))
for n,(x,z,cara,g) in LUGAR.items(): v,hw,hh,al,L=POT[n]; pon(n,v,x,z,hw,hh,al,L,cara,g)
for i,(n,x,z,a) in enumerate((('OUT1',-8.,9.45,.475),('OUT2',-6.45,9.45,.475),('VM',-4.9,9.45,.475),('GND',-4.9,8.2,.475),('CANH',-8.35,8.2,.475),('CANL',-9.75,8.2,.475))): P[('S%d'%(i+1)) if i<2 else 'K%d'%(i-1)]=('cable '+{'OUT1':'solenoide 1','OUT2':'solenoide 2','VM':'28 V'}.get(n,n),x,z,a,a,.6,[('1',x,z,2*a,2*a,n)],6)      # dos filas: 28 V y masa, separados
for i,n in enumerate(('GND','VDD','CS','SDI','SDO','SCLK')): z=round(3.5+.5*i,2); P['F%d'%(i+1)]=('cable plano '+n,26.5,z,.6,.1,.2,[('1',26.5,z,1.2,.2,n)],6)     # acelerómetro
for i,n in enumerate(('SWDIO','SWCLK')): P['T%d'%(i+1)]=('punto de programación '+n,14.2-1.2*i,9.7,.4,.4,.05,[('1',14.2-1.2*i,9.7,.8,.8,n)],6)
ANCHO={'OUT1':.3,'OUT2':.3,'SW':.3,'VDD':.15,'VM':.2,'GND':.2}

# --- micrófono T5838, a 1,8 V: regulador y dos adaptadores de nivel, SC70 de 5 patas (hojas de TI: TLV700 p. 4, SN74LV1T34 p. 4)
sc5=lambda a:[(str(i+1),-.95,.65-.65*i,.8,.4,r) for i,r in enumerate(a[:3])]+[(str(i+4),.95,-.65+1.3*i,.8,.4,r) for i,r in enumerate(a[3:])]
for n,v,x,z,q in(('U7','TLV70018DCKR (1,8 V)',2.2,9.2,('VDD','GND','VDD','NC41','V18')),('U8','SN74LV1T34DCKR (reloj, 3,3 a 1,8 V)',5.5,9.2,('NC42','PCK3','GND','MCK','V18')),('U9','SN74LV1T34DCKR (dato, 1,8 a 3,3 V)',8.8,10.7,('NC43','MDAT','GND','PD3','VDD'))): pon(n,v,x,z,.65,1.,1.1,sc5(q))
chico('C20','1 uF X7R',2.2,11.4,'VDD','GND'); chico('C21','1 uF X7R',4.1,11.4,'V18','GND'); chico('C22','100 nF X7R',6.0,11.4,'V18','GND')
# T5838 en la cara de afuera; escucha a través de un agujero de 0,8 mm de la placa (OIDO). Huella 1:1, hoja DS-000383 p. 39 y 41: 1 DATA, 2 SELECT, 3 GND (anillo), 4 WAKE, 5 THSEL, 6 CLK, 7 VDD
MX,MZ=22.4,1.25; OIDO=(MX+.71,MZ); pon('M1','T5838 micrófono, 1,8 V',MX,MZ,1.75,1.325,.98,[('1',1.364,.8375,.522,.725,'MDAT'),('2',.542,.8375,.522,.725,'GND'),('3',-.71,0,1.625,1.625,'GND'),('4',-1.475,1.05,.3,.3,'GND'),('5',-1.475,-1.05,.3,.3,'GND'),('6',.542,-.8375,.522,.725,'MCK'),('7',1.364,-.8375,.522,.725,'V18')]); chico('C23','100 nF X7R (al lado de la pata 7)',20.05,1.1,'V18','GND',g=1)
