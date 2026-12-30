"""Lugar de los componentes en la cara de atrás (x, z del conjunto). Controla que no se pisen, que entren en la placa y que no tapen las bobinas."""
import itertools,math; from shapely.geometry import box,Point
c4=lambda x,z,v=1:box(x-.45,z-.7,x+.45,z+.7) if v else box(x-.7,z-.45,x+.7,z+.45)      # 0402 con su contorno de armado: 0,9 x 1,4
R={'IPS2550':box(8.45,1.95,13.45,9.05)}
der=['CVDD','COut1','COut2','COut3','COut4','CVA','RSDA','RSCL','RADR','CRx1','CRx2','CRx3','CRx4']
R|={n:c4(14.05+.95*(i%3),2.2+1.5*(i//3)) for i,n in enumerate(der)}
R|={n:c4(7.65,z,0) for n,z in(('CTx1',1.95),('RTx1',2.95),('RTx2',3.95),('CTx2',4.95))}
R|={'cable '+n:box(6.75,6.0+.6*i-.22,8.2,6.0+.6*i+.22) for i,n in enumerate(('VDD','GND','SIN','SINN','COS','COSN'))}
pl=box(5,1.3,16.6,9.7); ab=Point(0,0).buffer(6.45,64)
if __name__=='__main__':
    m=[(a,b) for a,b in itertools.combinations(R,2) if R[a].intersects(R[b])]; print(len(R),'piezas; se pisan:',m or 'ninguna','; fuera de la placa:',[n for n,r in R.items() if not pl.buffer(-.15).contains(r)] or 'ninguna','; sobre las bobinas:',[n for n,r in R.items() if r.intersects(ab)] or 'ninguna')
