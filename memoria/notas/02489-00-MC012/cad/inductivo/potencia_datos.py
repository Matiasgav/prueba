"""Placa de potencia, redonda, dentro de la tapa trasera. Coordenadas locales (mm): u = -y, v = z - 5,3 del conjunto, vista desde atrás. Cara A (capa 6) hacia atrás; cara B (capa 1) hacia el solenoide.
P: nombre: (valor, u, v, medio ancho, medio alto, altura, pads, capa). Huellas: DRV8876 RGT0016C, TCAN3413 DDF0008A, LMR36503 RPE0009A, SN74LVC1G97 DCK (hojas de TI)."""
RP=5.75; RB=5.9; P={}      # RP: hasta donde llega lo que se dibuja; RB: borde de la placa, el anillo de afuera apoya en el escalón de la tapa
def gira(L,g):                 # pads locales (número, a, b, w, h, red) girados g x 90 grados
    for _ in range(g%4): L=[(k,-b,a,h,w,r) for k,a,b,w,h,r in L]
    return L
def pone(n,v,u,w,hw,hh,alto,L,cara='A',g=0):
    s=1 if cara=='A' else -1; L=gira(L,g); hw,hh=(hh,hw) if g%2 else (hw,hh)
    P[n]=(v,u,w,hw,hh,alto,[(k,u+s*a,w+b,x,y,r) for k,a,b,x,y,r in L],6 if cara=='A' else 1)
def dos(a,b,e,w,h): return [('1',-e,0,w,h,a),('2',e,0,w,h,b)]
def chico(n,v,u,w,a,b,cara='A',g=0,alto=.55): pone(n,v,u,w,.5,.25,alto,dos(a,b,.45,.5,.55),cara,g)
qfn=['VDD','NF','IREF','IS','GND','OUT1','GND','OUT2','VM','VCP','CPH','CPL','GND','VDD','IN1','GND']      # nSLEEP nFAULT VREF IPROPI IMODE OUT1 PGND OUT2 VM VCP CPH CPL GND PMODE EN/IN1 PH/IN2
def drv():
    o=[]
    for i,r in enumerate(qfn):
        e=.75-.5*(i%4); o.append((str(i+1),*[(-1.4,e,.6,.24),(-e,-1.4,.24,.6),(1.4,-e,.6,.24),(e,1.4,.24,.6)][i//4],r))
    return o+[('17',0,0,1.68,1.68,'GND')]
can=[(str(i+1),-1.3,.975-.65*i,1.05,.45,r) for i,r in enumerate(('CTX','GND','VDD','CRX'))]+[(str(i+5),1.3,-.975+.65*i,1.05,.45,r) for i,r in enumerate(('VDD','CANL','CANH','GND'))]      # 5 VIO, 8 STB a masa
buck=[('1',-.825,.738,.75,.225,'VCC'),('2',-.9,.25,.6,.25,'PG'),('3',-.9,-.25,.6,.25,'VM'),('4',-.825,-.738,.75,.225,'VM'),('5',.825,-.738,.75,.225,'SW'),('6',.9,-.25,.6,.25,'BOOT'),('7',.9,.25,.6,.25,'VCC'),('8',.825,.738,.75,.225,'FB'),('9',0,.55,.35,1.3,'GND')]
gate=[(str(i+1),-.95,.65-.65*i,.8,.4,r) for i,r in enumerate(('EN','GND','GND'))]+[(str(i+4),.95,-.65+.65*i,.8,.4,r) for i,r in enumerate(('IN1','VDD','TM'))]      # In1 GND In0 Y VCC In2
pone('U3','DRV8876RGTR',.1,3.0,1.5,1.5,1.,drv()); pone('U4','TCAN3413DDFR',2.9,-1.6,.8,1.45,1.1,can); pone('U5','LMR36503RFRPER',-2.2,-1.75,1.,1.,1.,buck); pone('U6','SN74LVC1G97DCKR',-2.9,2.05,.65,1.,1.1,gate,'B',2)
for i,n in enumerate(('VM','GND','CANH','CANL')): u=-1.95+1.3*i; P['K%d'%(i+1)]=('cable '+n.replace('VM','28 V'),u,-4.3,.45,.45,.6,[('1',u,-4.3,.95,.95,n)],6)
chico('C1','100 nF 50 V X7R',-4.55,-1.6,'VM','GND',g=1); chico('C2','100 nF X7R (salto)',-.35,-2.5,'SW','BOOT',g=1); chico('C3','1 uF X7R',-.35,-.7,'GND','VCC',g=1)
chico('R1','43,2 kohm 1%',-2.0,.0,'GND','FB'); chico('R2','100 kohm 1%',-4.2,.2,'VDD','FB')
chico('C10','22 nF 50 V X7R',2.7,3.8,'CPH','CPL',g=1); chico('C9','100 nF 16 V X7R (VCP)',2.7,2.2,'VM','VCP',g=1); chico('C4','100 nF 50 V X7R',3.8,2.0,'VM','GND',g=1)
chico('R3','1,65 kohm 1%',-1.6,.85,'IS','GND',alto=.35); chico('C12','1 uF X7R',-3.1,3.3,'TM','GND',g=1); chico('R5','62 kohm',-3.1,1.6,'EN','TM',g=1,alto=.35); chico('R6','100 kohm',-4.1,2.5,'EN','GND',g=1,alto=.35)
# cara B
pone('L1','33 uH 3x3',-1.7,-1.3,1.5,1.5,1.5,dos('SW','VDD',1.2,.9,2.7),'B'); pone('C7','10 uF 50 V X7R 1210',2.3,-1.0,1.6,1.25,2.5,dos('VM','GND',1.45,1.1,2.6),'B',g=1)
pone('D1','SMF28A',0.,-4.2,1.4,.9,1.1,dos('GND','VM',1.55,1.2,1.5),'B') ; pone('C8','22 uF 6,3 V X7R 0805',-4.35,-.65,1.,.65,1.4,dos('VDD','GND',.95,.95,1.4),'B',g=1)
chico('C11','100 nF X7R',4.6,-1.7,'VDD','GND','B',g=1)
for i,n in enumerate(('IS','IREF','EN','GND','VDD','CTX','CRX')): u=-2.4+.8*i; P['J%d'%(i+1)]=('cable '+n,u,4.15,.25,.5,.4,[('1',u,4.15,.5,1.,n)],1)
for i,n in enumerate(('OUT1','OUT2')): u=.25+1.6*i; P['S%d'%(i+1)]=('solenoide '+n,u,2.0,.6,.6,.8,[('1',u,2.0,1.2,1.2,n)],1)
# agujeros puestos a mano: calor del DRV8876, entrada de 28 V y capacitor grande
FIJA=[('VDD',6,[(-1.3,3.75),(-1.96,3.75),(-1.96,3.29)])]      # salida de la pata 1 del DRV8876, puesta a mano
AG=[('VDD',(-1.96,3.29))]+[('GND',p) for p in((.1,3.05),(.7,3.05),(.1,3.62))]+[('VM',(-1.95+a,-4.3+b)) for a,b in((-.28,.28),(.28,.28),(.28,-.28))]+[('GND',(-.48,-4.3+b)) for b in(-.28,.28)]+[('VM',(u,-2.6)) for u in(2.5,3.2)]+[('GND',(u,.55)) for u in(1.7,2.9)]
for _r,(_x,_z) in AG:         # ningún agujero puesto a mano a menos de 0,1 mm de un pad de otra red, en las dos caras
    for _n,_p in P.items():
        for _k,_a,_b,_w,_h,_q in _p[6]: assert _q==_r or max(abs(_x-_a)-_w/2,0)**2+max(abs(_z-_b)-_h/2,0)**2>=(.225+.13)**2,(_r,_x,_z,_n,_q)
ANCHO={'OUT1':.3,'OUT2':.3,'SW':.3,'VDD':.15,'VM':.2,'GND':.2}
