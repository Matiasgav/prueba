from gen import *
import gen
def full(src,T=25,vref=3.3,rt=1,rb=1,s=(1,1,1),b=1,tt=65,bv=22,cf=676e-6,esr=.3,ibase=6.4e-6,cs=10e-9,tend=None,extra='',ton=0.3,step='5m',mvto=-2.0,rbo=3300):
    m=dict(gen.MON); m['Cs']=cs
    tend=tend or tt+3
    return f"""* completa
.temp {T}
{models(*s,b)}
.model PM PMOS(LEVEL=1 VTO={mvto} KP=4 LAMBDA=0.01 CGSO=0 CGDO=0)
.model DBODY D(IS=1e-12 N=1.1 RS=.05 BV=60)
.model DZ D(IS=1e-14 N=1 BV={bv+0.018*(T-25)} IBV=5m NBV=3 RS=15)
.model SWL SW(RON=.1 ROFF=1e10 VT=.5 VH=.1)
{src}
SL bat lp cn 0 SWL
VCN cn 0 PWL(0 1 {ton} 1 {ton+1e-6} 0)
D1 lp vr DBR
D3 0 lm DBR
D1b lm vr DBR
D3b 0 lp DBR
RLM lm 0b .001
VB0 0b 0 DC 0
CVR vr 0 1n
* llave de entrada y sobretension
M1 d g vr vr PM W=1 L=1
DB d vr DBODY
CGS vr g 450p
CGD g d 40p
RGS vr g 10meg
RG g 0 10meg
QOV g bz vr PNP856
RBO vr bz {rbo}
DZ1 z bz DZ
RZ z 0 10k
RSER d cfp 4.7
RESR cfp cq {esr}
CF cq 0 {cf}
BLK cfp 0 I={ibase}*min(1,max(0,V(cfp)))
VCFS cfp cf 0
{monitor(vref,rt,rb,m)}
RBL ldo 0 10meg
BM1 mvsg 0 V=V(vr)-V(g)
BM2 mn 0 V=V(n)-V(ldo)
* temporizador conductual
BT 0 tm I=1u/{tt}*0.5*(1+tanh((V(vdd)-1.7)*40)) - V(tm)*1m*0.5*(1-tanh((V(vdd)-1.65)*40))
CT tm 0 1u
RT0 tm 0 1e12
BTP vdd 0 I=35n*min(1,max(0,V(vdd)))+200u*0.25*(1+tanh((V(vdd)-1.7)*40))*(1-tanh((V(tm)-{0.12/tt})*{tt}*200))
BW wk 0 V=0.5*(1+tanh((V(tm)-1)*{tt}*2e4))*0.5*(1-tanh((V(tm)-{1+0.02/tt})*{tt}*2e4))
BG vdd gd I=V(wk)*(V(vdd)-V(gd))/1k
RGO gd 0 1meg
BGO gd 0 I=(1-V(wk))*V(gd)/1k
CG gd 0 2n
BD cfp 0 I=V(cfp)/{2.73-esr}*0.5*(1+tanh((V(gd)-2.2)*20))
BE 0 en I=1000*(V(cfp)/{2.73-esr}*0.5*(1+tanh((V(gd)-2.2)*20)))^2*0.5*(1+tanh((V(cfp)-2.75)*50))
CE en 0 1
RE en 0 1e12
.options reltol=1e-3 abstol=1e-9 vntol=1e-5 chgtol=1e-12 method=gear gmin=1e-14 itl4=50
.tran 5m {tend} 0 {step} uic
.meas tran vpk MAX v(cf)
.meas tran v1 FIND v(cf) AT={ton+0.5}
.meas tran tfire WHEN v(wk)=0.5 RISE=1
.meas tran vfire FIND v(cf) WHEN v(tm)=0.9995 RISE=1
.meas tran e MAX v(en)
.meas tran vddmax MAX v(vdd)
.meas tran vrel FIND v(cf) WHEN v(vdd)=1.8 RISE=1
.meas tran vsgm MAX v(mvsg)
.meas tran nmax MAX v(mn)
{extra}
.end
"""
K=['vpk','v1','tfire','vfire','e','vddmax','vsgm','nmax']
def go(a):
    tag,kw=a
    try: o=run(full(**kw),tag)
    except subprocess.TimeoutExpired: o='TIMEOUT aborted'
    return tag,{k:meas(o,k) for k in K},o
