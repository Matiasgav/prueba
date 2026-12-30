"""Plano de fabricación del resorte de torsión (figuras/plano_resorte.pdf) y mandril de bobinado estimado: recuperación elástica de un alambre redondo
totalmente plastificado, 1/Dfinal = 1/Dbobinado - 6,79·Sy/(E·d) (curvatura). Sy del alambre estirado, 0,75 Sut (supuesto)."""
import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, resorte as S
R,d,L=S.R,S.d,S.LP; LA=S.LA; P1=1.6; LF=S.LF; P2=S.TC; o2={}
for n,E,Sut in(('inoxidable 302',193e3,1867/d**.146),('piano',196.5e3,2211/d**.145)):
    q=1-0; Db=1/(1/S.D+2*3.395*.75*Sut/(E*d)/2); k=E*d**4/(64*S.D*S.NA); o2[n]=dict(mandril=Db-d,vueltas=S.NC*S.D/Db,k=k,par_reposo=k*S.giro(S.Q0),par_10=k*S.giro(S.Q10),pct=S.par(S.Q10)*k/S.k*32*(4*(S.D/d)**2-S.D/d-1)/(4*S.D/d*(S.D/d-1))/np.pi/d**3/Sut*100)
o2={n:{a:round(float(b),2) for a,b in v.items()} for n,v in o2.items()}; json.dump(o2,open('plano_resorte.json','w'),indent=1,ensure_ascii=False); print(o2)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9.5}); f=plt.figure(figsize=(8.27,5.6)); a=f.add_axes([.02,.06,.53,.86]); b=f.add_axes([.55,.06,.44,.86]); W=72*8.27*.53/10.6; lw=d*W
K='#1e2328'; al=dict(color='#c1121f',lw=lw,solid_capstyle='round')
def dim(ax,p,q,t,off=(0,0),ha='center',ext=None):
    for e in ext or(): ax.plot(*zip(*e),color='#6b7280',lw=.6)
    ax.annotate('',p,q,arrowprops=dict(arrowstyle='<|-|>',lw=.8,color=K,shrinkA=0,shrinkB=0,mutation_scale=8)); ax.text((p[0]+q[0])/2+off[0],(p[1]+q[1])/2+off[1],t,ha=ha,va='center',color=K)
def ld(ax,p,q,t,ha='left'): ax.annotate(t,p,q,ha=ha,va='center',color=K,arrowprops=dict(arrowstyle='-',lw=.8,color=K))
T=np.linspace(0,2*np.pi,200); rt=lambda t,r:(r*np.cos(t),r*np.sin(t)); cm=lambda v,n=1:f'{v:.{n}f}'.replace('.',',')
a.plot(R*np.cos(T),R*np.sin(T),**al); A1=(0,R); E1=(L,R); t2=LA-np.pi/2; A2=rt(t2,R); E2=(A2[0]+LF*np.cos(LA),A2[1]+LF*np.sin(LA))
for u,v in((A1,E1),(A2,E2)): a.plot([u[0],v[0]],[u[1],v[1]],**al)
[a.plot(*e,'o',ms=lw*1.25,color=K,zorder=5) for e in(E1,E2)]
a.plot([-1.75,1.75],[0,0],color='#6b7280',lw=.5,ls='-.'); a.plot([0,0],[-1.75,1.75],color='#6b7280',lw=.5,ls='-.')
dim(a,(0,-2.2),(L,-2.2),cm(L),(0,-.28),ext=[((0,-1.8),(0,-2.4)),((L,.95),(L,-2.4))]); dim(a,(0,0),E1,cm(S.RP),(.35,-.3))
t=np.linspace(0,LA,60); c=(A2[0]+np.cos(LA)*(R-A2[1])/np.sin(LA),R); a.plot(c[0]+1.15*np.cos(t),c[1]+1.15*np.sin(t),color=K,lw=.8); a.text(c[0]+1.0,c[1]+.95,f'{np.degrees(LA):.0f}° ±5°')
ld(a,E2,(E2[0]+1.1,E2[1]+.55),f'punta B, a {LF:.2f} mm'.replace('.',',')); ld(a,E1,(E1[0]+.5,E1[1]+.9),'punta A'); ld(a,(-R*.7,-R*.7),(-2.9,-2.9),'Ø ext. 2,62 ±0,1'); a.text(-3.2,5.0,'De frente, del lado de la punta A, sin carga',weight='bold')
a.set_xlim(-3.3,7.3); a.set_ylim(-3.6,5.4); a.set_aspect('equal'); a.axis('off')
n=10; h=10*d*1.05
for i in range(n): b.plot([R,-R],[i*d*1.05,(i+1)*d*1.05],color='#c1121f',lw=lw,solid_capstyle='round')
b.plot([0,L,L],[0,0,-P1],**al); b.plot([0,-LF,-LF],[h,h,h+P2],**al)
dim(b,(1.75,0),(1.75,h),cm(3.2)+'\nmáx. 3,5',(.85,0),ext=[((1.3,0),(1.95,0)),((1.3,h),(1.95,h))]); dim(b,(3.5,0),(3.5,-P1),cm(P1),(.4,0),ext=[((3.1,0),(3.7,0)),((3.1,-P1),(3.7,-P1))])
dim(b,(-3.0,h),(-3.0,h+P2),cm(P2),(.45,0),ext=[((-3.6,h+P2),(-2.8,h+P2))]); b.text(L-.6,-P1+.1,'A',color=K,weight='bold'); b.text(-LF-.55,h+P2-.2,'B',color=K,weight='bold'); b.text(-3.6,h+3.9,'De costado',weight='bold'); b.text(-3.6,h+2.2,'Las dos puntas a 90°, en L hacia afuera.\nRadio de doblado: 0,5 mm',color=K,linespacing=1.5)
f.text(.03,.01,'Alambre de resorte Ø0,30 mm, cuerda de piano (ASTM A228). 9,8 espiras juntas, arrolladas a izquierda.\nDesarrollo: unos 82 mm, más sobrante.',color=K,fontsize=9)
b.set_xlim(-4.6,4.6); b.set_ylim(-2.6,8.2); b.set_aspect('equal'); b.axis('off')
f.text(.03,.955,'Resorte de retorno del balancín — medidas en mm',weight='bold',fontsize=12); print('desarrollo',np.pi*S.D*S.NC+L+P1+LF+P2)
f.savefig('figuras/plano_resorte.pdf',bbox_inches='tight',pad_inches=.05); f.savefig('/tmp/claude-0/s/542269392932/scratchpad/plano.png',dpi=130)
