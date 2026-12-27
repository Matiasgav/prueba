from full import *
cs=float(sys.argv[1])*1e-9
kw0=dict(src="VBAT bat 0 PWL(0 0 10u 8.75)",T=-20,cs=cs,step='1m',vref=3.2,rt=.99,rb=1.01,s=(1/3,1/3,1/3),b=.6,ton=.06)
def net(tt,tend,step,ex=''):
    n=full(**kw0,tt=tt,tend=tend,extra=ex).replace('.tran 5m %s 0 1m uic'%tend,'.tran 1m %s 0 %s uic'%(tend,step))
    return re.sub(r'BLK cfp 0 I=.*','BLK cfp 0 I=time>.4 ? (V(cfp)>6.75 ? 0.6m : 40u) : 0',n)
pre="\n".join(f".meas tran {k} WHEN v(vdd)={v} FALL=LAST\n.meas tran v{k} FIND v(cf) WHEN v(vdd)={v} FALL=LAST" for k,v in(('a',3.1),('b',2.9)))
o=run(net(500,14,'1m',pre),f"q{cs*1e9:.0f}"); tr,vt,ta=meas(o,'b'),meas(o,'vb'),meas(o,'a')
print(f"Cs={cs*1e9:.0f}n corte t={tr} V={vt} 3.1->2.9V: {tr-ta if tr and ta else None}")
def f(d):
    tt=tr+d-.012; o=run(net(tt,tr+d+.06,'20u',"\n.meas tran vgm MAX v(gd)"),f"q{cs*1e9:.0f}_{d}")
    return d,meas(o,'tfire'),meas(o,'vfire'),meas(o,'e'),meas(o,'vgm')
D=[-1,-.03,-.01,0,.01,.02]
with ThreadPoolExecutor(2) as x:
    for r in x.map(f,D): print('  d=%+.3f fire=%s V=%s E=%s Vgate=%s'%r)
