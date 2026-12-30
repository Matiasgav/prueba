"""Resorte de torsión del palpador: fuerza en la punta según la altura de la cuña y tensión del alambre (Shigley 8.ª ed., sección 10-12: ec. 10-43, 10-44, 10-48 y 10-51; tablas 10-4 y 10-5)."""
import math,json,os,sys,numpy as np,perfil as F
d=.90; D=5.0; E=196.5e3; T10=50.; NV=8.3      # alambre de piano, diámetro medio, par con la cuña a 10 mm, vueltas con la cuña a 10 mm
def datos(d=d,D=D,T10=T10,lA=5.,lB=5.5):
    Na=NV+(lA+lB)/(3*math.pi*D); k=E*d**4/(10.8*D*Na)/(2*math.pi); C=D/d; Ki=(4*C*C-C-1)/(4*C*(C-1)); Sut=2211/d**.145
    par=lambda t:T10+k*(F.giro(10)-t); sig=lambda T:Ki*32*T/(math.pi*d**3); return dict(k=k,Na=Na,Ki=Ki,Sut=Sut,par=par,sig=sig)
def fuerza(h,R=None):         # fuerza vertical sobre la cuña a h mm de la cara, sin rozamiento
    R=R or datos(); t=F.giro(h); return R['par'](t)/abs(F.rot(F.CT,t)[0])
if __name__=='__main__':
    R=datos(); print('k %.1f N mm/rad = %.2f N mm/grado, Na %.2f, Ki %.3f, Sut %.0f MPa'%(R['k'],R['k']*math.pi/180,R['Na'],R['Ki'],R['Sut'])); print('ángulo de armado con la cuña a 10 mm: %.1f grados'%math.degrees(T10/R['k']))
    for h in(0,3,5,8,10,11): T=R['par'](F.giro(h)); print(f'cuña a {h:2d} mm: par {T:.1f} N mm, fuerza {fuerza(h):.2f} N, tensión {R["sig"](T):.0f} MPa = {R["sig"](T)/R["Sut"]*100:.0f} % de Sut')
    T=R['par'](F.TR); print(f'retraído: par {T:.1f} N mm, tensión {R["sig"](T):.0f} MPa = {R["sig"](T)/R["Sut"]*100:.0f} %')
    # fatiga: ciclo completo entre tope y retraído. Gerber con Sr = 0,50 Sut a 1e6 ciclos y 0,53 a 1e5 (tabla 10-10, sin granallar)
    a,b=R['sig'](R['par'](F.TB)),R['sig'](R['par'](F.TR)); sa,sm=(b-a)/2,(b+a)/2; print(f'ciclo {a:.0f} a {b:.0f} MPa')
    for N,fr in((1e5,.53),(1e6,.50)):
        Sr=fr*R['Sut']; Se=(Sr/2)/(1-(Sr/2/R['Sut'])**2); r=sa/sm; Sa=r*r*R['Sut']**2/(2*Se)*(-1+math.sqrt(1+(2*Se/(r*R['Sut']))**2)); print(f'  {N:.0e} ciclos: coeficiente {Sa/sa:.2f}')
    print('diámetro interior libre mínimo al enrollarse: %.2f mm sobre perno de 2'%(D*R['Na']/(R['Na']+(F.giro(10)-F.TR)/(2*math.pi)+T10/R['k']/2/math.pi)-d))
