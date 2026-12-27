from full import *
import random,json
N=int(sys.argv[1]);seed=int(sys.argv[2]);mode=sys.argv[3]
def src(r):
    k=r.choice(['full','cut','ramp','sag','double','bounce'])
    v=r.uniform(6,11) if r.random()<.6 else r.uniform(0,40)
    if mode=='oper': k='full'; v=r.uniform(10,21.25)
    s=lambda p:"VBAT bat 0 PWL("+' '.join(f"{t:.7g} {x:.5g}" for t,x in p)+")"
    if k=='full': return k,v,s([(0,0),(1e-5,v)]),.3
    if k=='cut': return k,v,s([(0,0),(1e-5,v)]),10**r.uniform(-3.3,-.5)
    if k=='ramp': 
        t=10**r.uniform(-3,.7); return k,v,s([(0,0),(t,v)]),max(.3,t+.05)
    if k=='sag': v2=v*r.uniform(.5,1);return k,v,s([(0,0),(1e-5,v),(.3,v2)]),.3
    if k=='double':
        a=10**r.uniform(-3,-1);g=10**r.uniform(-3,.8);b=10**r.uniform(-3,-.5)
        return k,v,s([(0,0),(1e-5,v),(a,v),(a+1e-5,0),(a+g,0),(a+g+1e-5,v),(a+g+b,v),(a+g+b+1e-5,0)]),a+g+b+.01
    p=[(0,0)];t=0
    for _ in range(6):
        a=10**r.uniform(-4,-2.2);p+=[(t+1e-5,v),(t+a,v),(t+a+1e-5,0),(t+a+.002,0)];t+=a+.002
    return k,v,s(p),t+.01
def mk(i):
    r=random.Random(seed*100003+i);k,v,sr,ton=src(r)
    if v<0.5: v=.5
    e=lambda a,b:r.choice([a,b,r.uniform(a,b)])
    kw=dict(src=sr,ton=ton,T=e(-20,35),vref=e(3.168,3.432),rt=e(.99,1.01),rb=e(.99,1.01),s=tuple(3**e(-1,1) for _ in range(3)),b=e(.6,1.4),tt=e(30,65),bv=e(20.9,23.1),cf=e(676e-6,1128e-6),esr=e(.05,.8),ibase=e(3e-6,6.4e-6),mvto=e(-1,-3))
    kw['tend']=kw['tt']*1.02+ton+4
    return (f"mc_{mode}{seed}_{i}",kw),k,v
A=[mk(i) for i in range(N)]
def g(a):
    (tag,kw),k,v=a; t,r,o=go((tag,kw)); os.remove(tag+'.cir'); return k,v,kw,r,o
with ThreadPoolExecutor(2) as ex: R=list(ex.map(g,A))
ab=[x for x in R if 'aborted' in x[4] or x[3]['vpk'] is None]
ok=[x for x in R if x not in ab]
F=[x for x in ok if x[3]['tfire']]
bad=[x for x in F if x[3]['e']<3.7]
part=[x for x in ok if not x[3]['tfire'] and x[3]['vpk']>3]
print(mode,'N',N,'abort',len(ab),'dispara',len(F),'dispara debil',len(bad),'no dispara',len(ok)-len(F),'(de ellos con C_F>3V:',len(part),')')
if F:
    print('E min',min(x[3]['e'] for x in F),'Vfire min',min(x[3]['vfire'] or 99 for x in F),'t min',min(x[3]['tfire']-x[2]['tt'] for x in F),'t max extra',max(x[3]['tfire']-x[2]['tt']-x[2]['ton'] for x in F))
print('vddmax',max(x[3]['vddmax'] for x in ok),'VSGmax',max(x[3]['vsgm'] or 0 for x in ok),'Vn-ldo max',max(x[3]['nmax'] or 0 for x in ok),'VCF max',max(x[3]['vpk'] for x in ok))
for x in bad[:6]: print('DEBIL',x[0],round(x[1],2),x[3],{k:v for k,v in x[2].items() if k!='src'})
if mode=='oper':
    nf=[x for x in ok if not x[3]['tfire']];print('NO OPERATIVO',len(nf))
    for x in nf[:6]: print(round(x[1],2),x[3],{k:v for k,v in x[2].items() if k!='src'})
