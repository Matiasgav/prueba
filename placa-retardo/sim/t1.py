from full import *
dc=lambda v:f"VBAT bat 0 PWL(0 0 10u {v})"
J=[(f"dc{v}",dict(src=dc(v))) for v in (5,7,8,8.5,9,9.3,9.6,10,12.6,16,21.25,22,23,24,30,40)]
J+=[(f"cut{w}",dict(src=dc(10),ton=w*1e-3)) for w in (2,4,6,8,10,12,15,20,40)]
J+=[(f"ramp{t}",dict(src=f"VBAT bat 0 PWL(0 0 {t}m 40)",ton=max(.3,t*1e-3))) for t in (3,10,30,100,300,3000)]
with ThreadPoolExecutor(4) as ex: R=list(ex.map(go,J))
for t,r,o in R: print(t,' '.join(f"{k}={'--' if v is None else format(v,'.4g')}" for k,v in r.items()), 'ABORT' if 'aborted' in o or 'too small' in o else '')
