"""Plano de fabricación del resorte de torsión (figuras/plano_resorte.pdf) y mandril de bobinado estimado: recuperación elástica de un alambre redondo
totalmente plastificado, 1/Dfinal = 1/Dbobinado - 6,79·Sy/(E·d) (curvatura). Sy del alambre estirado, 0,75 Sut (supuesto)."""
import json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, resorte as S
R,d,L,o=S.R,S.d,S.LP,S.RO; o2={}
for n,E,Sut in(('inoxidable 302',193e3,1867/d**.146),('piano',196.5e3,2211/d**.145)):
    q=1-0; Db=1/(1/S.D+2*3.395*.75*Sut/(E*d)/2); k=E*d**4/(64*S.D*S.NA); o2[n]=dict(mandril=Db-d,vueltas=S.NC*S.D/Db,k=k,par_reposo=k*S.giro(S.Q0),par_10=k*S.giro(S.Q10),pct=S.par(S.Q10)*k/S.k*32*(4*(S.D/d)**2-S.D/d-1)/(4*S.D/d*(S.D/d-1))/np.pi/d**3/Sut*100)
o2={n:{a:round(float(b),2) for a,b in v.items()} for n,v in o2.items()}; json.dump(o2,open('plano_resorte.json','w'),indent=1,ensure_ascii=False); print(o2)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9.5}); f=plt.figure(figsize=(8.27,5.6)); a=f.add_axes([.02,.06,.53,.86]); b=f.add_axes([.55,.06,.44,.86]); W=72*8.27*.53/10.6; lw=d*W
K='#1e2328'; al=dict(color='#c1121f',lw=lw,solid_capstyle='round')
def dim(ax,p,q,t,off=(0,0),ha='center',ext=None):
    for e in ext or(): ax.plot(*zip(*e),color='#6b7280',lw=.6)
    ax.annotate('',p,q,arrowprops=dict(arrowstyle='<|-|>',lw=.8,color=K,shrinkA=0,shrinkB=0,mutation_scale=8)); ax.text((p[0]+q[0])/2+off[0],(p[1]+q[1])/2+off[1],t,ha=ha,va='center',color=K)
def ld(ax,p,q,t,ha='left'): ax.annotate(t,p,q,ha=ha,va='center',color=K,arrowprops=dict(arrowstyle='-',lw=.8,color=K))
T=np.linspace(0,2*np.pi,200)
for c,r in(((0,0),R),((L,R-o),o),((R-o,L),o)): a.plot(c[0]+r*np.cos(T),c[1]+r*np.sin(T),**al)
a.plot([0,L],[R,R],**al); a.plot([R,R],[0,L],**al)
for c,l in(((0,0),1.75),((L,R-o),1.2),((R-o,L),1.2)): a.plot([c[0]-l,c[0]+l],[c[1]]*2,color='#6b7280',lw=.5,ls='-.'); a.plot([c[0]]*2,[c[1]-l,c[1]+l],color='#6b7280',lw=.5,ls='-.')
dim(a,(0,-2.3),(L,-2.3),f'{L:.1f}'.replace('.',','),(0,-.28),ext=[((0,-1.8),(0,-2.5)),((L,-.9),(L,-2.5))]); dim(a,(-2.3,0),(-2.3,L),f'{L:.1f}'.replace('.',','),(-.4,0),ext=[((-1.8,0),(-2.5,0)),((-.9,L),(-2.5,L))])
t=np.linspace(0,np.pi/2,40); a.plot(R+1.0*np.cos(t),R+1.0*np.sin(t),color=K,lw=.8); a.text(R+.95,R+.95,'90° ±5°')
ld(a,(L+.55*o/.75*.8,R-o-.45),(3.3,-1.2),'2 ojales cerrados,\nØ1,2 por dentro'); ld(a,(-R*.7,-R*.7),(-2.9,-3.1),'Ø ext. 2,62 ±0,1'); a.text(-3.2,5.0,'De frente, sin carga',weight='bold')
a.set_xlim(-3.3,7.3); a.set_ylim(-3.6,5.4); a.set_aspect('equal'); a.axis('off')
n=10; h=10.75*d
for i in range(n): b.plot([-R,R],[i*d*1.05,(i+1)*d*1.05],color='#c1121f',lw=lw,solid_capstyle='round')
b.plot([0,L+o],[0,0],**al); b.plot([R,R],[h,h],**al); b.plot([R-2*o,R],[h,h],**al)
dim(b,(-2.1,-d/2),(-2.1,h+d/2-.1),'3,2\nmáx. 3,5',(-.85,0),ext=[((-1.3,-d/2),(-2.3,-d/2)),((-1.3,h+d/2-.1),(-2.3,h+d/2-.1))]); b.text(-2.9,4.5,'De costado',weight='bold'); b.text(-2.9,-1.0,'Un ojal en cada extremo del rollo',color=K)
b.text(-2.9,-3.35,'Alambre Ø0,30 mm, cuerda de piano (ASTM A228).\nAlternativa: inoxidable AISI 302 (1.4310)\n9,75 espiras juntas, sentido indistinto\nDesarrollo: unos 87 mm, más sobrante',va='bottom',color=K,linespacing=1.5)
b.set_xlim(-3.1,5.7); b.set_ylim(-3.6,5.4); b.set_aspect('equal'); b.axis('off')
f.text(.03,.87,'Resorte de retorno del balancín — medidas en mm',weight='bold',fontsize=12); print('desarrollo',np.pi*S.D*S.NC+2*(L+2*np.pi*o))
f.savefig('figuras/plano_resorte.pdf',bbox_inches='tight',pad_inches=.05); f.savefig('/tmp/claude-0/s/542269392932/scratchpad/plano.png',dpi=130)
