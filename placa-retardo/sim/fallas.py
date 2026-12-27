from full import *
names=['RT','RB','RH','CS','QA','QK','QS','RBE','RBL','RV','RGS','RG','QOV','RBO','DZ1','RZ']
base=full(src="VBAT bat 0 PWL(0 0 10u 12.6)",tt=40)
def mod(n,mode,v):
    out=[]
    s=base.replace('10u 12.6','10u %g'%v)
    for l in s.split('\n'):
        if l.startswith(n+' '):
            p=l.split()
            if mode=='abierto': continue
            if n[0]=='Q': l=f"R{n}s {p[1]} {p[3]} 1"   # corto C-E
            else: l=f"R{n}s {p[1]} {p[2]} 1"
        out.append(l)
    return '\n'.join(out)
def g(a):
    n,m,v=a; o=run(mod(n,m,v),f"fa_{n}_{m}_{v}"); return a,meas(o,'tfire'),meas(o,'e'),meas(o,'vddmax'),meas(o,'vpk'),meas(o,'nmax')
J=[(n,m,v) for n in names for m in('abierto','corto') for v in (7.5,12.6,21.25,30)]
with ThreadPoolExecutor(4) as x: R={r[0]:r[1:] for r in x.map(g,J)}
f=lambda r:('--' if r[0] is None and r[3] is not None else 'ERR' if r[3] is None else f"E{r[1]:.0f}")+f" vdd{(r[2] or 0):.1f} cf{(r[3] or 0):.0f} n{(r[4] or 0):.1f}"
for n in names:
    for m in('abierto','corto'): print(f"{n:4}{m:8}",' | '.join(f"{v}V:{f(R[(n,m,v)])}" for v in (7.5,12.6,21.25,30)))
