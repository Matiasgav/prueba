"""Vistas 3D rotuladas, desde conjunto.py: fig_conjunto.png (entero, y en corte a 10 mm), fig_placa3d.png (la placa en su lugar), fig_punta.png (balancín de abajo), fig_resorte.png (las dos puntas en L), fig_union.png (pared entre los dos alojamientos, bloque transparente) y fig_sensor.png.
Uso: xvfb-run -a python figuras3d.py [nombre ...]. fig_carcasa.png y fig_gancho.png son del chasis anterior, con la carcasa que quedó en pausa."""
import conjunto as K,vtk,sys,glob; from PIL import Image,ImageDraw,ImageFont
FU=(glob.glob('/usr/share/**/Roboto-Medium.*tf',recursive=True)+glob.glob('/usr/share/**/DejaVuSans.ttf',recursive=True))[0]; TIN=(30,35,40)
def actor(w,c,op=1.):
    v,t=K.cq.Compound.makeCompound(w.vals()).tessellate(.02,.15); P=vtk.vtkPoints(); [P.InsertNextPoint(*p.toTuple()) for p in v]; A=vtk.vtkCellArray()
    for q in t: A.InsertNextCell(3); [A.InsertCellPoint(i) for i in q]
    D=vtk.vtkPolyData(); D.SetPoints(P); D.SetPolys(A); n=vtk.vtkPolyDataNormals(); n.SetInputData(D); n.SplittingOn(); n.SetFeatureAngle(25); m=vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); a=vtk.vtkActor(); a.SetMapper(m); p=a.GetProperty(); p.SetColor(*c); p.SetAmbient(.28); p.SetDiffuse(.78); p.SetOpacity(op); return a
def vista(ps,dir_,foco,alto,tam,rot=(),letra=30):      # alto: mm que entran de abajo a arriba; rot: (texto, punto 3D, posición del texto en fracción de la imagen, ancla)
    W=vtk.vtkRenderWindow(); W.SetOffScreenRendering(1); W.SetSize(*tam); W.SetMultiSamples(8); R=vtk.vtkRenderer(); R.SetBackground(1,1,1); W.AddRenderer(R)
    for q in ps: R.AddActor(actor(*q))
    if any(len(q)>2 for q in ps): W.SetAlphaBitPlanes(1); W.SetMultiSamples(0); R.SetUseDepthPeeling(1); R.SetMaximumNumberOfPeels(60); R.SetOcclusionRatio(0.); R.UseFXAAOn()
    n=sum(x*x for x in dir_)**.5; k=R.GetActiveCamera(); k.SetFocalPoint(*foco); k.SetPosition(*(f+200*x/n for f,x in zip(foco,dir_))); k.SetViewUp(0,0,1); k.ParallelProjectionOn(); k.SetParallelScale(alto/2); R.ResetCameraClippingRange()
    W.Render(); f=vtk.vtkWindowToImageFilter(); f.SetInput(W); f.ReadFrontBufferOff(); f.Update(); from vtk.util.numpy_support import vtk_to_numpy; o=f.GetOutput(); g=Image.fromarray(vtk_to_numpy(o.GetPointData().GetScalars()).reshape(tam[1],tam[0],-1)[::-1,:,:3].copy())
    d=ImageDraw.Draw(g); F=ImageFont.truetype(FU,letra)
    for t,p,(x,y),anc in rot:
        c=vtk.vtkCoordinate(); c.SetCoordinateSystemToWorld(); c.SetValue(*p); u,v=c.GetComputedDoubleDisplayValue(R); v=tam[1]-v; x*=tam[0]; y*=tam[1]
        d.line([(x,y),(u,v)],fill=(255,255,255),width=6); d.line([(x,y),(u,v)],fill=TIN,width=2); d.ellipse([u-6,v-6,u+6,v+6],fill=TIN,outline=(255,255,255),width=2)
        e={'a':(0,-6,'ms'),'b':(0,6,'mt'),'i':(-8,0,'rm'),'d':(8,0,'lm')}[anc]; d.multiline_text((x+e[0],y+e[1]),t,fill=TIN,font=F,anchor=e[2] if '\n' not in t else {'mt':'ma','ms':'md','rm':'rm','lm':'lm'}[e[2]],align='center')
    return g
def junta(nombre,I,sep=20):
    q=Image.new('RGB',(max(x.width for x in I),sum(x.height+sep for x in I)-sep),'white'); y=0
    for x in I: q.paste(x,((q.width-x.width)//2,y)); y+=x.height+sep
    q.save(K.D+'/../figuras/'+nombre)
rgb=lambda q:q.toTuple()[:3]; pz=lambda P,ns,op=None:[(P[n][0],rgb(P[n][1]),*(() if op is None else (op,))) for n in ns]
sys.path.insert(1,K.D+'/inductivo'); from placa_datos import P as P_
quiero=lambda n:len(sys.argv)<2 or n in sys.argv[1:]
if __name__=='__main__':
    c={**K.conjunto(33.367,10),**K.palpador('retraido')}; g={**K.conjunto(-30.95,10),**K.palpador('10mm')}; todo=[k for k in c if k!='cuna']
    if quiero('conjunto'):
        a=vista(pz(c,todo),(.22,1,.42),(4.5,0,5.5),46,(2200,900),[('4 cables a la robot',( -48.9,6.4,9.2),(.97,.36),'a')][:0]+[('placa única',(12,5.5,11.3),(.40,.10),'a'),('solenoide',(-26,6.6,5.3),(.72,.93),'b'),('tapa trasera',(-47.5,3,12.5) if 0 else (-48.95,0,1.2),(.955,.80),'b'),('canal de los 4 cables',(-40,6.4,8.4),(.86,.12),'a'),('micrófono',(22.4,6.4,1.2),(.27,.93),'b'),('palpador',(45,7,8),(.10,.93),'b')])
        X=lambda w:w.intersect(K.caja(-70,80,0,12,-20,40)); q=[(X(g[n][0]) if n in('cuna','chasis','tapa','palp_brazo') else g[n][0],rgb(g[n][1])) for n in g if n not in('sensor','placa_sensor','tornillos')]+pz(g,('placa_sensor',))
        b=vista(q,(0,-1,.03),(4.5,0,.8),40,(2200,800),[('émbolo',(-42,0,5.3),(.075,.12),'a'),('solenoide',(-24,-6,5.3),(.27,.12),'a'),('balancín',(5,-4,-1.6),(.36,.60),'i'),('punta esférica',(9.6,-1,-7.4),(.44,.74),'i'),('cable plano',(28.6,-1,11.4),(.70,.10),'a'),('palpador',(38,-4,0),(.80,.10),'a'),('cuña, a 10 mm',(58,0,-13),(.95,.70),'a')])
        junta('fig_conjunto.png',[a,b])
    if quiero('punta'):
        junta('fig_punta.png',[vista(pz(g,('balancin',)),(.35,-1,-.55),(6,0,-1.5),21,(1500,900),[('media esfera de R 4,3:\nlo único que toca la cuña',(11.6,-1.6,-9.),(.30,.86),'b'),('arriba, cilindro:\nsuma peso al golpe',(15.6,-4,-4.6),(.86,.30),'a')],34)])
    if quiero('placa3d'):
        junta('fig_placa3d.png',[vista(pz(c,todo),(0,1,.0),(8.2,0,5.6),23,(2200,1140),[('cable plano\nal palpador',(26.6,6,5),(.10,.93),'b'),('manejo del solenoide',(P_['U3'][1],7,P_['U3'][2]),(.17,.09),'a'),('microcontrolador',(16.2,7,5.9),(.36,.93),'b'),('velocidad del balancín',(10.75,7,5.6),(.53,.93),'b'),('micrófono',(22.4,7,1.25),(.21,.93),'b'),('adaptador del micrófono',(5.5,7,9.2),(.50,.09),'a'),('CAN',(-1.6,7,8.9),(.64,.09),'a'),('protección de 28 V',(-5.95,7,11.2),(.775,.09),'a'),('4 cables y solenoide',(-9.4,6.2,8.8),(.90,.93),'b')],30)])
    if quiero('union'):
        q=pz(c,('cable_plano','microfono','placa_sensor','sensor','tornillos','balancin','palp_flexible'))+pz(c,('chasis',),.13)
        junta('fig_union.png',[vista(q,(1.3,1,.35),(27,0,5.),19,(1700,1000),[('cable plano,\n6 pistas',(28.1,-.5,10.4),(.42,.13),'a'),('soldado a la placa',(26.6,5.7,5),(.80,.88),'b'),('viene del palpador',(34,-.5,11.4),(.10,.12),'a')],34)])
    if quiero('microfono'):      # corte por el agujero del micrófono, mirando hacia atrás
        x0=K.OIDO[0]; X=lambda w:w.intersect(K.caja(-60,x0,-30,30,-30,40)); c3=K.conjunto(33.367,3); n=('chasis','placa_sensor','microfono','cuna'); q=[(X(c3[k][0]),rgb(c3[k][1])) for k in n if k!='chasis']+[(X(c3['chasis'][0]).intersect(K.caja(-60,x0-.02,-30,30,-30,40)),(.80,.83,.86)),(c3['chasis'][0].intersect(K.caja(x0-.02,x0,-30,30,-30,40)),(.46,.50,.55))]
        junta('fig_microfono.png',[vista(q,(1,.0,.04),(x0,1.2,.6),11.5,(1700,1100),[('micrófono',(x0,6.2,1.6),(.96,.24),'i'),('placa',(x0,5.1,3.9),(.55,.07),'i'),('agujero de 0,8 mm',(x0,5.1,1.25),(.36,.17),'i'),('boca abierta\nhacia la cuña',(x0,-1.5,.2),(.24,.42),'i'),('bloque de aluminio',(x0,-3.5,3.6),(.24,.07),'i'),('cuña',(x0,-1,-4.8),(.30,.76),'i')],34),vista(pz(c,[k for k in todo if k!='tornillos']),(.35,-.75,-1),(15,0,0),24,(1700,900),[('boca del micrófono',(22.6,0,-1.5),(.30,.12),'a') if 0 else ('boca del micrófono',(22.6,.5,0),(.62,.90),'b'),('impactador',(12,0,-1.),(.40,.92),'b')],34)])
    if quiero('resorte'):
        X=lambda w:w.intersect(K.caja(-7,1.6,-9,9,-3,2.6)); k=[(X(c['chasis'][0]),rgb(c['chasis'][1]),.22)]+pz(c,('resorte','eje'))
        junta('fig_resorte.png',[vista(k,(-.55,-.75,.75),(-1.3,0,.7),10.5,(1700,1050),[('L del chasis: queda detrás\nde una pared',(-3.86,2.9,.7),(.17,.80),'b'),('L del balancín: entra\nen un agujero del costado',(2.68,-3.0,1.76),(.80,.80),'b'),('eje',(0,5.5,.75),(.16,.10),'a')],34)])
    if quiero('sensor'): junta('fig_sensor.png',[vista(pz(c,('balancin','resorte','eje','placa_sensor','sensor','tornillos')),(.5,1,.35),(8,2,5.5),26,(1700,900))])
