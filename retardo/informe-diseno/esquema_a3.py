"""Genera el esquemático de la versión A3 a partir del esquemático recomendado del
informe interactivo (../probabilidad-fallos.html), con los cambios de A3:
un solo C_F híbrido de 470 µF, R_bleed de 10 MΩ, R8 100 kΩ con zener de 10 V entre gate
y source de Q1, un solo resistor de tiempo R_T (16,8 kΩ = 30 s; 20,5 kΩ = 50 s) y el lazo
de armado J5 sobre ARM_T1. Escribe figuras/esquema_A3.html; render_esquema.js lo pasa a PNG."""
import os
HERE=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(HERE,'..','probabilidad-fallos.html'),encoding='utf-8').read()
i=s.index('<div class="sec-head"><h2 id="h8s">'); a=s.index('<svg',i); b=s.index('</svg>',a)+6
svg=s[a:b]
def rep(x,y,n=1):
    global svg
    assert svg.count(x)==n,(x,svg.count(x)); svg=svg.replace(x,y)
rep('viewBox="0 0 1190 790"','viewBox="0 0 1340 800" id="esqA3"')
rep('<text x="438" y="240" class="val">2 × 330 µF híbr.</text>','<text x="438" y="240" class="val">470 µF 25 V híbrido</text>')
rep('<text x="612" y="240" class="val">4,7 MΩ</text>','<text x="612" y="240" class="val">10 MΩ</text>')
rep('<text x="912" y="184" text-anchor="end" class="lbl new-t">R8 68 kΩ</text>','<text x="912" y="184" text-anchor="end" class="lbl new-t">R8 100 kΩ</text><text x="912" y="198" text-anchor="end" class="sm new-t">∥ DZ 10 V (G–S)</text>')
c0=svg.index('<!-- cadena de ajuste -->'); c1=svg.index('<g class="dot"><circle cx="760" cy="700"')
svg=svg[:c0]+'''<!-- resistor de tiempo -->
        <path class="w" d="M700 650V700M760 700H780"/><use href="#res" transform="translate(700 700)" class="new"/><use href="#gnd" transform="translate(780 700)"/>
        <text x="730" y="726" text-anchor="middle" class="sm new-t">R_T 0,1 %, 25 ppm/°C</text>
        <text x="760" y="744" text-anchor="middle" class="sm">16,8 kΩ = 30 s (tobera) · 20,5 kΩ = 50 s (garganta)</text>
        '''+svg[c1:]
rep('<circle cx="760" cy="700" r="2.6"/><circle cx="820" cy="700" r="2.6"/><circle cx="880" cy="700" r="2.6"/><circle cx="940" cy="700" r="2.6"/>','')
lazo='''<!-- lazo de armado -->
        <path class="w" d="M1166 708H1190M1250 708H1262"/><use href="#res" transform="translate(1190 708)" class="new"/>
        <text x="1220" y="698" text-anchor="middle" class="sm new-t">R_L 100 Ω</text>
        <circle cx="1266" cy="708" r="4" fill="var(--paper)" stroke="currentColor" stroke-width="1.6"/><circle cx="1266" cy="758" r="4" fill="var(--paper)" stroke="currentColor" stroke-width="1.6"/>
        <path d="M1270 708H1318V758H1270" fill="none" stroke="#b3261e" stroke-width="1.8" stroke-dasharray="5 4"/>
        <path class="w" d="M1262 758H1240"/><use href="#gnd" transform="translate(1240 758)"/>
        <text x="1300" y="690" text-anchor="middle" class="lbl" style="fill:#b3261e">LAZO J5</text>
        <text x="1330" y="784" text-anchor="end" class="sm" style="fill:#b3261e">lo corta la llama</text>
      </svg>'''
svg=svg[:-len('</svg>')]+lazo
page=s.replace(s[a:b],svg)
k=page.index('Entrada con polaridad indistinta</h3>'); a2=page.index('<svg',k)
page=page[:a2+4]+' id="esqIN"'+page[a2+4:]
open(os.path.join(HERE,'figuras','esquema_A3.html'),'w',encoding='utf-8').write(page)
print('ok')
