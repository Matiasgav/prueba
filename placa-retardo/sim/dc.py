from gen import *
def one(a):
    T,v,(rt,rb),s,b,i=a
    net=f"* umbral\n.temp {T}\n"+models(s[0],s[1],s[2],b)+monitor(v,rt,rb)+f"""
VCF cf 0 PWL(0 0 1 0 101 12 102 12 402 3)
ITPL vdd 0 35n
.tran 20m 402 0 20m uic
.options reltol=1e-3 method=gear
.meas tran rel FIND v(cf) WHEN v(vdd)=1.8 RISE=1
.meas tran fal FIND v(cf) WHEN v(vdd)=2.8 FALL=1
.meas tran fal2 FIND v(cf) WHEN v(vdd)=0.5 FALL=1
.end
"""
    o=run(net,f"dc{i}"); return a[:5],meas(o,'rel'),meas(o,'fal'),meas(o,'fal2')
cs=list(itertools.product([-20,25,35],[3.2,3.3,3.4],[(1,1),(1.01,.99),(.99,1.01)],[(1,1,1),(3,3,3),(1/3,1/3,1/3)],[1,.6]))
with ThreadPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(one,[c+(i,) for i,c in enumerate(cs)]))
bad=[r for r in R if None in r[1:]]; print('fallas',len(bad),bad[:2])
R=[r for r in R if None not in r[1:]]
for k,n in ((1,'liberacion'),(2,'caida(2.8V)'),(3,'caida(0.5V)')):
    lo=min(R,key=lambda r:r[k]);hi=max(R,key=lambda r:r[k]);print(n,lo[k],lo[0],'|',hi[k],hi[0])
print('nominal',[r for r in R if r[0]==(25,3.3,(1,1),(1,1,1),1)])
print('H min',min(r[1]-r[2] for r in R))
