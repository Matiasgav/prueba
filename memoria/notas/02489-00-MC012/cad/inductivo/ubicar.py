"""Ubica los componentes de potencia en lo que queda libre de la placa: recocido simulado que acorta las conexiones, con prioridad para las que la hoja pide cortas. Escribe placa/lugar_N.json (N: semilla); el mejor se copia a lugar.json."""
import math,random,json,sys,time,os; D=os.path.dirname(os.path.abspath(__file__)); L=D+'/placa/lugar.json'
import placa_datos as K
for n in K.LUGAR: K.P.pop(n,None)
S=.22; ZA=(19.3,27.45,.0,11.25); ZB=(20.75,27.2,.3,11.2); TOR=[(26.35,1.05),(-5.7,10.25)]
def caja(v): X=[(p[1]-p[3]/2,p[1]+p[3]/2,p[2]-p[4]/2,p[2]+p[4]/2) for p in v[6]]+[(v[1]-v[3],v[1]+v[3],v[2]-v[4],v[2]+v[4])]; return min(x[0] for x in X),max(x[1] for x in X),min(x[2] for x in X),max(x[3] for x in X)
FIJ=[caja(v) for v in K.P.values() if v[7]==6]+[(t[0]-1.2,t[0]+1.2,t[1]-1.2,t[1]+1.2) for t in TOR]+[(25.55,26.2,2.8,6.5)]; FB=[(TOR[0][0]-1.5,TOR[0][0]+1.5,TOR[0][1]-1.5,TOR[0][1]+1.5)]
PINES={}      # patas de los componentes fijos
for n,v in K.P.items():
    for k,x,z,w,h,r in v[6]: PINES.setdefault(r,[]).append((x,z))
FUERA={'U4','D1','C19'}; mov=[n for n in K.POT if n not in('U4','D1','C19')]
CER=[('C17',0,'U3','9'),('C16',1,'U3','10'),('C16',0,'U3','9'),('C15',0,'U3','11'),('C15',1,'U3','12'),('C12',0,'U5','4'),('C12',1,'U5','9'),('C13',0,'U5','5'),('C13',1,'U5','6'),('C14',1,'U5','1'),('C14',0,'U5','9'),('L1',0,'U5','5'),('R10',1,'U5','8'),('R11',1,'U5','8'),('C11',0,'L1','2'),('C10',0,'U3','9'),('C10',1,'U3','7'),('R12',0,'U3','4'),('C10',0,'U5','3'),('C18',0,'U6','6'),('R13',1,'U6','6'),('R13',0,'U6','1')]      # (componente, pata, vecino, pata)
PES={'GND':0,'VM':.1,'VDD':.15,'IN1':1,'EN':.5,'IREF':.5,'IS':.5}
def haz(n,x,z,c,g): v,a,b,al,Q=K.POT[n]; K.pon(n,v,x,z,a,b,al,Q,c,g); return K.P.pop(n)
IC={'U3','U5','U6'}
def choque(a,b,S=S): x=min(a[1],b[1])-max(a[0],b[0])+S; z=min(a[3],b[3])-max(a[2],b[2])+S; return x*z if x>0 and z>0 else 0
def corre(s,seg):
    R=random.Random(s); alto={'L1','C10','C11'}; est={}; V={}; BX={}
    def dom(c,n): return ZB if c=='B' else ZA
    for n in mov: c='B' if n in alto or R.random()<.3 else 'A'; z=dom(c,n); est[n]=[R.uniform(z[0]+1,z[1]-1),R.uniform(z[2]+1,z[3]-1),c,R.randrange(4)]; V[n]=haz(n,*est[n]); BX[n]=caja(V[n])
    def sol(n):
        b=BX[n]; c=est[n][2]; z=dom(c,n); k=.6 if n in IC else 0; z=(z[0]+k,z[1]-k,z[2]+k,z[3]-k); f=sum(max(0,t) for t in(z[0]-b[0],b[1]-z[1],z[2]-b[2],b[3]-z[3]))*9
        return f+sum(choque(b,q) for q in(FIJ if c=='A' else FB))+sum(choque(b,BX[m],.45 if (m in IC or n in IC) else S) for m in mov if m!=n and est[m][2]==c)+sum((1. if (m in IC and n in alto) or (n in IC and m in alto) else .25)*choque(b,BX[m],0) for m in mov if m!=n and est[m][2]!=c)
    def largo():
        t=0
        for a,i,b,k in CER: p=V[a][6][i]; q=V[b][6][int(k)-1]; t+=1.5*math.hypot(p[1]-q[1],p[2]-q[2])+(1. if est[a][2]!=est[b][2] else 0)
        for k,q in((5,19.6),(7,19.6)): p=V['U3'][6][k]; t+=.4*(max(0,q-p[1])+abs(p[2]-10.5))      # patas OUT1 y OUT2, cerca de donde llegan las pistas del solenoide
        N={}
        for n in mov:
            for k,x,z,w,h,r in V[n][6]:
                if PES.get(r,0): N.setdefault(r,[]).append((x,z))
        for r,p in N.items(): p=p+PINES.get(r,[])[:3] if r in('EN','IREF','IS') else p; t+=PES[r]*(max(x for x,_ in p)-min(x for x,_ in p)+max(z for _,z in p)-min(z for _,z in p))
        return t
    def duro(): return sum(max(0,z[0]-b[0],b[1]-z[1],z[2]-b[2],b[3]-z[3]) for n in mov for b,z in((BX[n],dom(est[n][2],n)),))+sum(choque(BX[n],q) for n in mov for q in(FIJ if est[n][2]=='A' else FB))+sum(choque(BX[n],BX[m]) for n in mov for m in mov if m<n and est[m][2]==est[n][2])
    tot=lambda: sum(sol(n) for n in mov)/1.; A=tot(); B=largo(); t0=time.time(); best=None
    while (f:=(time.time()-t0)/seg)<1:
        T=6*(.004**f); lam=2+30*f; n=R.choice(mov); ant=list(est[n]); av,ab=V[n],BX[n]; m=None; s0=sol(n)
        u=R.random()
        if u<.6: k=.1+3*(1-f)*R.random(); est[n][0]+=R.gauss(0,k); est[n][1]+=R.gauss(0,k)
        elif u<.75: est[n][3]=(est[n][3]+R.randint(1,3))%4
        elif u<.87 and n not in alto: est[n][2]='AB'[est[n][2]=='A']; z=dom(est[n][2],n); est[n][0]=R.uniform(z[0]+1,z[1]-1); est[n][1]=R.uniform(z[2]+1,z[3]-1)
        else: z=dom(est[n][2],n); est[n][0]=R.uniform(z[0]+1,z[1]-1); est[n][1]=R.uniform(z[2]+1,z[3]-1)
        est[n][0]=round(est[n][0],2); est[n][1]=round(est[n][1],2); V[n]=haz(n,*est[n]); BX[n]=caja(V[n]); s1=sol(n); b=largo(); dE=lam*(s1-s0)+b-B
        if dE<0 or R.random()<math.exp(-dE/T): B=b
        else: est[n]=ant; V[n]=av; BX[n]=ab
        if f>.5 and dE<0:
            A=tot()
            if duro()<1e-9 and (best is None or B+4*A<best[0]): best=(B+4*A,{k:list(v) for k,v in est.items()})
    return best or (999+tot(),est)
if __name__=='__main__':
    s=int(sys.argv[1]); b,e=corre(s,float(sys.argv[2])); e.update(U4=[5.75,9.75,'A',0],D1=[-1.15,10.4,'A',0],C19=[2.85,10.1,'A',1]); print(s,round(b,1),e if b<999 else 'no entra'); json.dump(dict(b=b,l=e),open(D+f'/placa/lugar_{s}.json','w'))
