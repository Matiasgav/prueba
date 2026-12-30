"""Curvas de empuje Ledex STA tamaño 50 (195205) y 51 (195203): trazos vectoriales de fuentes/ledex_tubular_push_50_51.pdf, calibrados con la grilla. oz -> N."""
import os,json,numpy as np,pymupdf
D=os.path.dirname(os.path.abspath(__file__)); d=pymupdf.open(D+'/../fuentes/ledex_tubular_push_50_51.pdf'); col=lambda c:'verde' if c[1]>.4 and c[0]<.1 and c[2]<.4 else 'azul' if c[2]>.6 else None
def pts(g):
    P=[]
    for it in g['items']:
        t=np.linspace(0,1,60)[:,None]
        if it[0]=='c': a,b,c,e=[np.array([p.x,p.y]) for p in it[1:5]]; P.append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*e)
        elif it[0]=='l': a,b=[np.array([p.x,p.y]) for p in it[1:3]]; P.append(a+(b-a)*t)
    P=np.vstack(P); return P[np.argsort(P[:,0])]
def grilla(p,x0,x1,y0,y1):
    H,V=[],[]
    for g in p.get_drawings():
        for it in g['items']:
            if it[0]=='l': a,b=it[1:3]; L=[(a.x,a.y,b.x,b.y)]
            elif it[0]=='re': r=it[1]; L=[(r.x0,r.y0,r.x1,r.y0),(r.x0,r.y1,r.x1,r.y1),(r.x0,r.y0,r.x0,r.y1),(r.x1,r.y0,r.x1,r.y1)]
            else: L=[]
            for a,b,c,e in L:
                if x0<=min(a,c) and max(a,c)<=x1 and y0<=min(b,e) and max(b,e)<=y1:
                    if abs(b-e)<.2 and abs(a-c)>30: H.append(b)
                    if abs(a-c)<.2 and abs(b-e)>30: V.append(a)
    return min(V),max(V),min(H),max(H)
if __name__=='__main__':
    out={}
    for nom,pg,caja,xm,ym,w in(('51 plano',3,(60,300,95,265),.25,32,('40 W','16 W')),('51 cónico 60°',3,(60,300,318,485),.5,32,('40 W','16 W')),('50',1,(80,275,95,262),None,None,('30 W','12 W'))):
        p=d[pg]; x0,x1,y0,y1=grilla(p,*caja); print(nom,'grilla',[round(v,1) for v in(x0,x1,y0,y1)])
        if xm is None:
            print([(w[4],round((w[0]+w[2])/2,1),round((w[1]+w[3])/2,1)) for w in p.get_text('words') if w[0]<285 and 90<w[1]<285]); continue
        for g in p.get_drawings():
            r=g['rect']; c=g.get('color') and col(g['color'])
            if c and r.x0<100 and r.width>150 and caja[2]<r.y0 and r.y1<caja[3]:
                P=pts(g); x=(P[:,0]-x0)/(x1-x0)*xm*25.4; F=(y1-P[:,1])/(y1-y0)*ym*.27801
                k=nom+' '+w[0 if c=='verde' else 1]; out[k]=[[round(float(a),3),round(float(b),3)] for a,b in zip(x[::3],F[::3])]; print(k,[(g_,round(float(np.interp(g_,x,F)),2)) for g_ in(.5,1,2,2.54,3.5,4.5,6)],'x min',round(x.min(),2))
    json.dump(out,open(D+'/curvas_tubulares.json','w')); print('tabla del catálogo, 51 cónico 40 W a 2,54 mm: 0,91 lb =',round(.91*4.448,2),'N; 16 W: 0,47 lb =',round(.47*4.448,2))
