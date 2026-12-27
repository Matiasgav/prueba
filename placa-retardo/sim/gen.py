import subprocess,itertools,re,os,sys
from concurrent.futures import ThreadPoolExecutor
MON=dict(Rt=3.9e6,Rb=3.0e6,Rh=10e6,Cs=10e-9,Rv=3.3e3,Rbe=1e6)
def models(isn=1,isp=1,isd=1,bf=1):
    return f"""
.model NPN846 NPN(IS={2e-14*isn} BF={300*bf} VAF=80 XTB=1.5 EG=1.11 ISE=1e-15 NE=1.6 CJE=11p CJC=4p TF=.5n)
.model PNP856 PNP(IS={2.2e-14*isp} BF={280*bf} VAF=50 XTB=1.5 EG=1.11 ISE=1e-15 NE=1.6 CJE=12p CJC=6p TF=.6n)
.model D116 D(IS={1e-14*isd} N=1.05 RS=1 BV=75 EG=1.11 CJO=2p)
.model DBR D(IS=5e-10 N=1.7 RS=.05 CJO=15p EG=1.11)
"""
def monitor(vref=3.3,rt=1,rb=1,m=MON):
    return f"""
RD2 cf a 100
D2 a loc D116
CLOC loc 0 6u
* LDO: sigue a la entrada, no absorbe corriente
BLDO loc ldo I=max(0,min(0.05,(min({vref},V(loc)-0.02)-V(ldo))*0.05))
IQ loc 0 DC 0
BQ loc 0 I=2.5u*min(1,max(0,V(loc)/2))
CLDO ldo 0 1u
RV ldo vdd {m['Rv']}
CV vdd 0 100n
RT loc n {m['Rt']*rt}
RB n 0 {m['Rb']*rb}
RH n vdd {m['Rh']}
CS n 0 {m['Cs']}
QA x n ldo PNP856
QK 0 ldo n PNP856
QS vdd x 0 NPN846
RBE x 0 {m['Rbe']}
"""
def run(net,tag):
    f=f"{tag}.cir"; open(f,'w').write(net)
    r=subprocess.run(['ngspice','-b',f],capture_output=True,text=True,timeout=20)
    return r.stdout+r.stderr
def meas(o,k):
    m=re.search(rf'^{k}\s*=\s*([-\d.eE+]+)',o,re.M); return float(m.group(1)) if m else None
