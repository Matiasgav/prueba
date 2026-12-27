from full import *
# limites de linea: minimo que dispara y maximo que carga, en esquinas
def fires(v,kw,i,k):
    t,r,o=go((f"lim{i}_{k}",dict(kw,src=f"VBAT bat 0 PWL(0 0 10u {v})"))); return r['tfire'] is not None,r
def lim(a):
    name,kw,lo,hi,want,i=a   # bisección
    for k in range(8):
        m=(lo+hi)/2; f,_=fires(m,kw,i,0)
        if f==want: hi=m
        else: lo=m
    return name,round((lo+hi)/2,2)
hot=dict(T=35,vref=3.4,rt=1.01,rb=.99,s=(3,3,3),b=1.4,tt=65); cold=dict(T=-20,vref=3.2,rt=.99,rb=1.01,s=(1/3,1/3,1/3),b=.6,tt=65)
J=[('USUB nominal 8.9uA',dict(tt=65),7,11,True),('USUB max caliente 8.9uA',hot,7,11,True),('USUB max caliente 15uA',dict(hot,ibase=12.5e-6),7,11,True),
('USUB min frio',cold,7,11,True),('USUB fria Vref alta 15uA',dict(cold,vref=3.4,rt=1.01,rb=.99,ibase=12.5e-6),7,11,True),
('UOV nominal',dict(tt=30),19,27,False),('UOV min frio',dict(tt=30,T=-20,bv=20.8),19,27,False),('UOV max caliente',dict(tt=30,T=35,bv=23.3),19,27,False),('UOV min 25C',dict(tt=30,bv=20.8),19,27,False)]
with ThreadPoolExecutor(4) as x:
    for r in x.map(lim,[j+(i,) for i,j in enumerate(J)]): print(*r)
