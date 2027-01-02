"""Draws the profile cards.

  python scripts/render_profile.py           redraw from data/profile.json
  python scripts/render_profile.py --fetch   get fresh contributions first (needs GITHUB_TOKEN)

Edit PR (projects), TOOLS and the colours in T below, then run it again.
"""
import json,math,os,sys,urllib.request
from pathlib import Path
from html import escape as X
from io import BytesIO
from fontTools.ttLib import TTFont
W=860
T={ # name: (title, light, dark) ; palette = panel, surface, ink, muted, line, accent
'ink':('Ink & Porcelain',('#E8EDF5','#F3F6FA','#14213A','#52607A','#CBD5E4','#2C5196'),('#101A2D','#131C2D','#EAF0FA','#9CABC4','#29374F','#9DBBEE')),
}
import uharfbuzz as hb
_c={}
def shape(f,txt,size,parts=False):
    if f not in _c:
        t=TTFont(FILES[f][0]);t.flavor=None;b=BytesIO();t.save(b);_c[f]=hb.Font(hb.Face(b.getvalue()))
    ft=_c[f];u=hb.Buffer();u.add_str(txt);u.guess_segment_properties();hb.shape(ft,u);k=size/ft.face.upem;x=0;o=[]
    for g,p in zip(u.glyph_infos,u.glyph_positions):
        d=[]
        for c,pts in ft.get_glyph_shape(g.codepoint) if hasattr(ft,'get_glyph_shape') else glyph(ft,g.codepoint):
            d.append(c+' '.join(f'{(x+p.x_offset+q)*k:.2f}' if i%2==0 else f'{-q*k:.2f}' for i,q in enumerate(pts)))
        o.append(''.join(d));x+=p.x_advance
    return (o if parts else ''.join(o)),x*k
def glyph(ft,gid):
    r=[];fn=hb.DrawFuncs()
    fn.set_move_to_func(lambda *a:r.append(('M',a[:2])));fn.set_line_to_func(lambda *a:r.append(('L',a[:2])))
    fn.set_quadratic_to_func(lambda *a:r.append(('Q',a[:4])));fn.set_cubic_to_func(lambda *a:r.append(('C',a[:6])));fn.set_close_path_func(lambda *a:r.append(('Z',())))
    ft.draw_glyph(gid,fn,None);return r
ROOT=Path(__file__).resolve().parent.parent
FILES={'M':(ROOT/'fonts'/'marcellus-latin-400-normal.woff2',),'F':(ROOT/'fonts'/'figtree-latin-400-normal.woff2',),'G':(ROOT/'fonts'/'figtree-latin-500-normal.woff2',)}
class S:
    def __init__(s,w,h,label): s.w,s.h,s.l,s.b=w,h,label,[]; s.css=''
    def a(s,x): s.b.append(x)
    def t(s,x,y,txt,size,fill,f='F',anchor='start'):
        d,w=shape(f,txt,size)
        if anchor=='end': x-=w
        s.a(f'<path transform="translate({x:.2f} {y})" fill="{fill}" d="{d}"/>')
    def out(s,p):
        open(p,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{X(s.l)}"><title>{X(s.l)}</title><style>{s.css}</style>{"".join(s.b)}</svg>\n')
RM='@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
EASE='cubic-bezier(.37,0,.63,1)'
GLYPH='@keyframes rip{0%{transform:scale(.12);opacity:0}25%{opacity:1}100%{transform:scale(1);opacity:0}}@keyframes mer{from{transform:scaleX(1)}to{transform:scaleX(-1)}}@keyframes rot{to{transform:rotate(360deg)}}'
def at(cx,cy,an): return f'style="transform-origin:{cx}px {cy}px;animation:{an}"'
def lens(cx,cy,r,c,sw=1.2):
    o=f'<g fill="none" stroke="{c}" stroke-width="{sw}">'+''.join(f'<circle cx="{cx}" cy="{cy}" r="{r*k:.1f}"/>' for k in (1,.72,.44))
    o+=''.join(f'<circle cx="{cx}" cy="{cy}" r="{r}" opacity="0" stroke-width="{sw*1.7}" vector-effect="non-scaling-stroke" {at(cx,cy,f"rip 4.5s ease-out {-i*1.5}s infinite")}/>' for i in range(3))
    return o+f'<circle cx="{cx}" cy="{cy}" r="{r*.12:.1f}" fill="{c}"/></g>'
def globe(cx,cy,r,c,sw=1.2):
    o=f'<g fill="none" stroke="{c}" stroke-width="{sw}"><circle cx="{cx}" cy="{cy}" r="{r}"/>'
    o+=''.join(f'<circle cx="{cx}" cy="{cy}" r="{r}" vector-effect="non-scaling-stroke" transform="translate({cx} 0) scale({math.cos(math.pi*i/4+.3):.2f} 1) translate({-cx} 0)" {at(cx,cy,f"mer 9s {EASE} {-i*9/4:.2f}s infinite alternate")}/>' for i in range(4))
    for k in (-.5,0,.5):
        d=r*math.sqrt(1-k*k);o+=f'<path d="M{cx-d:.1f} {cy+k*r:.1f}H{cx+d:.1f}"/>'
    return o+'</g>'
def dial(cx,cy,r,c,sw=1.2,n=60,t=10):
    o=f'<g stroke="{c}" stroke-width="{sw}" stroke-linecap="round" fill="none"><circle cx="{cx}" cy="{cy}" r="{r}"/>'
    for i in range(n):
        a=2*math.pi*i/n;q=.8 if i%(n//12)==0 else .9
        o+=f'<path d="M{cx+r*.95*math.sin(a):.1f} {cy-r*.95*math.cos(a):.1f}L{cx+r*q*math.sin(a):.1f} {cy-r*q*math.cos(a):.1f}"/>'
    o+=f'<path d="M{cx} {cy}L{cx-r*.38:.1f} {cy-r*.25:.1f}" {at(cx,cy,f"rot {t*12}s linear infinite")}/><path stroke-width="{sw*1.5}" d="M{cx} {cy}V{cy-r*.68:.1f}" {at(cx,cy,f"rot {t}s linear infinite")}/>'
    return o+f'<circle cx="{cx}" cy="{cy}" r="{r*.05:.1f}" fill="{c}"/></g>'
PR=[('civic-lens','Civic-Lens',['A campus platform for reporting issues','and seeing them through to resolution.'],'React, Vite, Express, MongoDB',lens,'https://github.com/TanyaPandey25/Civic-Lens'),
('ecosphere-ar','EcoSphere-AR',['An augmented-reality experience that brings','species discovery into the real world.'],'Unity, C#, AR Foundation, ARCore',globe,'https://github.com/TanyaPandey25/EcoSphere-AR'),
('deadline-decoder','Deadline Decoder',['Turns college notices into clear tasks,','deadlines and submission steps.'],'React, FastAPI, Gemma',lambda a,b,r,c:dial(a,b,r,c,n=12,t=6),'https://github.com/TanyaPandey25/deadline-decoder')]
# label, tools, what they were used for
TOOLS=[('Frontend','React, Vite, JavaScript, HTML5, CSS3','Interfaces for Civic-Lens, Deadline Decoder and Quiz Game.'),
('Backend','Node.js, Express, FastAPI','APIs that connect those interfaces to data and AI.'),
('AI','Python, Gemma','Reads college notices and pulls out the tasks in Deadline Decoder.'),
('XR','Unity, C#, AR Foundation, ARCore','Image tracking and 3D content for EcoSphere-AR.'),
('Data and cloud','MongoDB, SQL, Google Cloud','Databases and cloud services. MongoDB stores Civic-Lens reports.'),
('Foundations','Java, C, C++, Git, GitHub','Core programming and version control.')]
TICK=[['React','Python','Unity','FastAPI','MongoDB','JavaScript','C++','Google Cloud','Vite'],['Node.js','Java','AR Foundation','Express','C#','Gemma','SQL','Git','HTML5','CSS3']]
def heading(n,l,P,c):
    panel,surf,ink,mut,line,acc=c
    s=S(W,64,l);s.t(0,46,l,30,ink,'M');x=shape('M',l,30)[1]+24
    s.css='@keyframes run{from{transform:translateX(-160px)}to{transform:translateX(900px)}}'+RM
    s.a(f'<defs><linearGradient id="g"><stop offset="0" stop-color="{acc}" stop-opacity="0"/><stop offset="1" stop-color="{acc}"/></linearGradient><clipPath id="c"><path d="M{x:.0f} 30H{W}V46H{x:.0f}z"/></clipPath></defs><path d="M{x:.0f} 38H{W}" stroke="{line}"/><g clip-path="url(#c)"><rect x="0" y="37" width="150" height="2" fill="url(#g)" opacity="1" style="transform:translateX(-160px);animation:run 5s {EASE} infinite"/></g>')
    s.out(P(n))
def hero(P,c):
    panel,surf,ink,mut,line,acc=c
    s=S(W,300,'Tanya Pandey, computer science undergrad. Building for the web, AI and augmented reality.')
    s.css=GLYPH+'@keyframes up{from{transform:translateY(74px)}to{transform:none}}@keyframes in{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}@keyframes shine{0%,35%{transform:translateX(-200px)}75%,100%{transform:translateX(560px)}}@keyframes flow{to{transform:translateX(-430px)}}@keyframes roll{0%{opacity:0;transform:translateY(16px)}5%,30%{opacity:1;transform:none}35%,100%{opacity:0;transform:translateY(-16px)}}@keyframes draw{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}'+RM
    d,_=shape('M','Tanya Pandey',62,True)
    s.a(f'<defs><clipPath id="p"><rect width="{W}" height="300" rx="14"/></clipPath><clipPath id="nm"><rect x="40" y="88" width="420" height="78"/></clipPath><clipPath id="tx"><path transform="translate(48 146)" d="{"".join(d)}"/></clipPath><linearGradient id="sh"><stop offset="0" stop-color="{acc}" stop-opacity="0"/><stop offset=".5" stop-color="{acc}"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></linearGradient></defs>')
    s.a(f'<g clip-path="url(#p)"><rect width="{W}" height="300" fill="{panel}"/>')
    for i in range(5):
        y=246+i*11;am=15-i*1.5
        q=f'M0 {y}'+''.join(f'q107.5 {-2*am if k%2==0 else 2*am} 215 0' for k in range(6))
        s.a(f'<path d="{q}" fill="none" stroke="{acc}" stroke-width="1" opacity="{.34-.05*i:.2f}" style="animation:flow {11+i*3}s linear {-i*2}s infinite"/>')
    s.a(f'<g opacity=".72" style="animation:in 1.2s ease-out both">{lens(636,118,78,acc,1)}{globe(746,118,78,acc,1)}{dial(690,196,78,acc,1,60,12)}</g>')
    for cx,cy,t,rv in ((636,118,9,''),(746,118,13,' reverse'),(690,196,17,'')):
        s.a(f'<g {at(cx,cy,f"rot {t}s linear infinite{rv}")}><circle cx="{cx}" cy="{cy-78}" r="4.500" fill="{acc}"/><circle cx="{cx}" cy="{cy-78}" r="9" fill="{acc}" opacity=".22"/></g>')
    s.a('<g clip-path="url(#nm)">'+''.join(f'<g style="animation:up .9s cubic-bezier(.16,1,.3,1) {i*.05:.2f}s both"><path transform="translate(48 146)" fill="{ink}" d="{g}"/></g>' for i,g in enumerate(d) if g)+'</g>')
    s.a(f'<g clip-path="url(#tx)"><rect x="0" y="80" width="170" height="90" fill="url(#sh)" style="transform:translateX(-200px);animation:shine 7s ease-in-out 1.5s infinite both"/></g>')
    s.a('<g style="animation:in .8s ease-out .5s both">');s.t(50,186,'Computer science undergrad',20,ink,'G');s.a('</g>')
    for i,x in enumerate(('Building full-stack web apps.','Building AI tools that save time.','Building augmented reality.')):
        s.a(f'<g opacity="{1 if i==0 else 0}" style="animation:roll 10.5s ease-in-out {i*3.5}s infinite both">');s.t(50,216,x,17,mut);s.a('</g>')
    s.a('</g>');s.out(P('hero'))
# project cards: gradient start and end, text, description, border, gold accent
CARD={'light':('#26406F','#182A4C','#FFFFFF','#D5DEEE','#182A4C','#E6C27A'),'dark':('#2F4A7C','#20345B','#FFFFFF','#D3DDEF','#45629A','#EBCB86')}
def project(i,n,l,d,st,g,P,mode):
    c1,c2,ink,mut,line,acc=CARD[mode]
    s=S(W,136,f'{l}: {" ".join(d)} Built with {st}.')
    s.css=GLYPH+f'@keyframes edge{{to{{stroke-dashoffset:-100}}}}@keyframes nud{{0%,70%,100%{{transform:none}}85%{{transform:translate(5px,-5px)}}}}@keyframes gl{{from{{transform:translateX(-300px)}}45%,to{{transform:translateX(1000px)}}}}'+RM
    s.a(f'<defs><linearGradient id="cd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient><linearGradient id="s"><stop offset="0" stop-color="{acc}" stop-opacity="0"/><stop offset=".5" stop-color="{acc}" stop-opacity=".13"/><stop offset="1" stop-color="{acc}" stop-opacity="0"/></linearGradient><clipPath id="k"><rect width="{W}" height="136" rx="14"/></clipPath></defs>')
    r=f'<rect x="1" y="1" width="{W-2}" height="134" rx="13.5" pathLength="100"'
    s.a(f'{r} fill="url(#cd)" stroke="{line}"/><g clip-path="url(#k)"><path d="M60 0H240L180 136H0z" fill="url(#s)" style="transform:translateX(-300px);animation:gl 8s ease-in-out {i*1.1:.1f}s infinite both"/></g>')
    s.a(f'{r} fill="none" stroke="{acc}" stroke-width="2" stroke-linecap="round" stroke-dasharray="14 86" style="animation:edge 8s linear {-i*2.7:.1f}s infinite"/>')
    s.a(g(70,68,36,acc));s.t(138,64,l,28,ink,'M');s.t(138,94,st,15,acc,'G')
    s.t(430,61,d[0],17,mut);s.t(430,86,d[1],17,mut)
    s.a(f'<path d="M808 74l12-12m-10 0h10v10" fill="none" stroke="{acc}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" style="animation:nud 2.6s ease-in-out {i*.4:.1f}s infinite"/>');s.out(P('project-'+n))
# celadon pills: fill, border, text
PILL={'light':('#CFE1D8','#A9C8BA','#173A31'),'dark':('#A9CBBD','#C6DFD4','#0F2A23')}
def stack(P,c,mode):
    panel,surf,ink,mut,line,acc=c
    top=132;rh=72;H=top+rh*len(TOOLS)+4
    s=S(W,H,'Tech stack. '+' '.join(f'{a}: {b}. {d}' for a,b,d in TOOLS))
    cyc=len(TOOLS)*2
    s.css=f'@keyframes on{{0%,{100/len(TOOLS)+4:.1f}%,100%{{opacity:0}}4%,{100/len(TOOLS):.1f}%{{opacity:1}}}}@keyframes fill{{from{{transform:scaleX(0)}}{100/len(TOOLS):.1f}%,to{{transform:scaleX(1)}}}}'
    s.a(f'<defs><linearGradient id="f"><stop offset="0" stop-color="#000"/><stop offset=".09" stop-color="#fff"/><stop offset=".91" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient><mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="110"><rect width="{W}" height="110" fill="url(#f)"/></mask></defs><g mask="url(#m)">')
    for r,names in enumerate(TICK):
        y=4+r*52;x=0;row=[]
        for n in names:
            w=shape('G',n,16)[1]+40;row.append((x,w,n));x+=w+10
        L=x;s.css+=f'@keyframes m{r}{{from{{transform:translateX({0 if r==0 else -L:.1f}px)}}to{{transform:translateX({-L if r==0 else 0:.1f}px)}}}}'
        s.a(f'<g style="animation:m{r} {L/34:.0f}s linear infinite">')
        s.a(f'<g id="r{r}">')
        for X0,w,n in row:
            s.a(f'<rect x="{X0+.75:.1f}" y="{y+.75}" width="{w-1.5:.1f}" height="38.5" rx="19.25" fill="{PILL[mode][0]}" stroke="{PILL[mode][1]}" stroke-width="1.5"/>');s.t(X0+20,y+26,n,16,PILL[mode][2],'G')
        s.a(f'</g><use href="#r{r}" x="{L:.1f}"/><use href="#r{r}" x="{2*L:.1f}"/></g>')
    s.a('</g>');s.css+=RM
    for i,(a,b,d) in enumerate(TOOLS):
        y=top+i*rh;dl=i*2
        s.a(f'<rect x="0" y="{y}" width="{W}" height="{rh}" fill="{surf}" opacity="0" style="animation:on {cyc}s linear {dl}s infinite both"/><path d="M0 {y+rh}H{W}" stroke="{line}"/>')
        s.a(f'<g opacity="0" style="animation:on {cyc}s linear {dl}s infinite both"><rect x="0" y="{y+rh-1.5}" width="{W}" height="2.500" fill="{acc}" style="transform-origin:0 0;animation:fill {cyc}s linear {dl}s infinite both"/></g>')
        s.t(16,y+32,a,17,acc,'G');s.t(200,y+32,b,18,ink,'G');s.t(200,y+56,d,16,mut)
    s.out(P('tools'))
def mix(a,b,t):
    f=lambda h:[int(h[i:i+2],16) for i in (1,3,5)]
    return '#'+''.join(f'{round(x+(y-x)*t):02x}' for x,y in zip(f(a),f(b)))
# porcelain and gold: panel top, panel bottom, tile, tile gloss, gold text, then (highlight, body, shade) for 4 levels
GOLD={'light':('#FFFFFF','#F6F1E7','#E6EAF1','#FFFFFF','#8A6118',[('#F8EBCB','#EBD3A0','#DDBE7F'),('#F5DFA8','#DDB562','#C4963E'),('#F0CE80','#C8932F','#A37019'),('#EBC068','#A8701A','#7C4D0B')]),
'dark':('#172236','#0F1727','#28364F','#41526F','#EBCB86',[('#A08349','#7C6330','#5E4A22'),('#D2AC5E','#AD8539','#866425'),('#F3D692','#D8AC51','#AE8230'),('#FFF6DC','#FBDD94','#D9A94A')])}
def grid(P,c,data,mode):
    from datetime import date
    import random
    panel,surf,ink,mut,line,acc=c
    top,bot,tile,gloss,gt,lv=GOLD[mode]
    wk=data['weeks'];tot=data['total_contributions'];days=[d for w in wk for d in w];mx=max([d['count'] for d in days]+[1]);act=sum(d['count']>0 for d in days)
    H=256;n=len(wk);X0=28;st=(W-2*X0+2.6)/n;cs=st-2.6;Y0=108;cyc=9;trav=4.5
    s=S(W,H,f'{tot} GitHub contributions on {act} days in the past year, as a calendar of porcelain and gold tiles')
    s.css=f'@keyframes beam{{0%{{transform:translateX(-130px)}}{trav/cyc*100:.0f}%,100%{{transform:translateX({W}px)}}}}@keyframes lit{{0%,14%,100%{{opacity:0}}4%{{opacity:.55}}}}@keyframes pop{{0%,16%,100%{{transform:none}}5%{{transform:scale(1.3)}}}}@keyframes star{{0%,22%,100%{{transform:scale(0) rotate(0)}}8%{{transform:scale(1) rotate(45deg)}}}}@keyframes ring{{0%{{transform:scale(1);opacity:.9}}70%,100%{{transform:scale(2.6);opacity:0}}}}@keyframes vein{{0%{{stroke-dashoffset:100}}35%,80%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:-100}}}}@keyframes edge{{to{{stroke-dashoffset:-100}}}}'+RM
    g=''.join(f'<linearGradient id="g{i}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset="1" stop-color="{d}"/></linearGradient>' for i,(a,b,d) in enumerate(lv))
    hi,md=lv[3][0] if mode=='dark' else '#FFF3CF',lv[2][1]
    s.a(f'<defs>{g}<linearGradient id="pn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{bot}"/></linearGradient><linearGradient id="t" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{gloss}"/><stop offset=".55" stop-color="{tile}"/></linearGradient><linearGradient id="b"><stop offset="0" stop-color="{md}" stop-opacity="0"/><stop offset=".8" stop-color="{md}" stop-opacity=".17"/><stop offset="1" stop-color="{md}" stop-opacity="0"/></linearGradient><clipPath id="k"><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14"/></clipPath></defs>')
    r=f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" pathLength="100"'
    s.a(f'{r} fill="url(#pn)" stroke="{lv[1][1]}" stroke-opacity=".6"/><g clip-path="url(#k)">')
    # gold seams, like mended porcelain, running behind the tiles
    rnd=random.Random(11)
    fork=None
    for j,v in enumerate(((330,0,17,19,18),None)):
        x,y,dx,dy,m=v or (*fork,21,5,10)
        q=f'M{x:.1f} {y:.1f}'
        for z in range(m):
            x+=dx*rnd.uniform(.3,1.7);y+=dy*rnd.uniform(-.5,2.2);q+=f'L{x:.1f} {y:.1f}'
            if z==1 and j==0: fork=(x,y)
        s.a(f'<path d="{q}" pathLength="100" fill="none" stroke="{lv[1][1]}" stroke-width="{1.5 if j==0 else 1.1}" stroke-linejoin="round" stroke-dasharray="100" opacity=".7" style="animation:vein 16s ease-in-out {j*1.2}s infinite both"/>')
    s.a('</g>')
    s.t(X0,46,f'{tot} contributions',26,ink,'M');s.t(X0,73,f'{act} active days in the past year',16,mut)
    best=max(days,key=lambda d:d['count']);bd=date.fromisoformat(best['date'])
    if best['count']: s.t(W-X0,44,f'Best day: {best["count"]} on {bd.day} {bd.strftime("%b")}',16,gt,'G','end')
    lx=W-X0-shape('F','More',14)[1]-10-5*17
    s.t(round(lx-8,1),73,'Less',14,mut,'F','end')
    for i in range(5): s.a(f'<rect x="{lx+i*17:.1f}" y="61" width="13" height="13" rx="3" fill="url(#{"t" if i==0 else "g%d"%(i-1)})"/>')
    s.t(W-X0,73,'More',14,mut,'F','end')
    last=None;px=-99;gold='';stars=''
    for i,w in enumerate(wk):
        x=X0+i*st;dl=(x+60)/(W+130)*trav;flat=''
        for d in w:
            dt=date.fromisoformat(d['date']);y=Y0+((dt.weekday()+1)%7)*st;cx,cy=x+cs/2,y+cs/2
            if not d['count']:
                flat+=f'<rect x="{x:.1f}" y="{y:.1f}" width="{cs:.1f}" height="{cs:.1f}" rx="3"'+' fill="url(#t)"/>';continue
            k=min(3,int(4*(d['count']/mx)**.7-1e-9));o=f'transform-origin:{cx:.1f}px {cy:.1f}px;'
            if d is best: gold+=f'<rect x="{x:.1f}" y="{y:.1f}" width="{cs:.1f}" height="{cs:.1f}" rx="3" fill="none" stroke="{lv[2][1]}" stroke-width="1.5" style="{o}animation:ring 2.4s ease-out infinite"/>'
            gold+=f'<g style="{o}animation:pop {cyc}s ease-in-out {dl:.2f}s infinite"><rect x="{x:.1f}" y="{y:.1f}" width="{cs:.1f}" height="{cs:.1f}" rx="3" fill="url(#g{k})"/></g>'
            R=6+k*2.5;a=R*.16
            stars+=f'<path d="M{cx:.1f} {cy-R:.1f}L{cx+a:.1f} {cy-a:.1f} {cx+R:.1f} {cy:.1f} {cx+a:.1f} {cy+a:.1f} {cx:.1f} {cy+R:.1f} {cx-a:.1f} {cy+a:.1f} {cx-R:.1f} {cy:.1f} {cx-a:.1f} {cy-a:.1f}z" fill="{hi}" stroke="{md}" stroke-width=".6" transform="translate({cx:.1f} {cy:.1f}) scale(0) translate({-cx:.1f} {-cy:.1f})" style="{o}animation:star {cyc}s ease-in-out {dl+.1:.2f}s infinite both"/>'
        s.a(flat);s.a(f'<g opacity="0" style="animation:lit {cyc}s ease-in-out {dl:.2f}s infinite">'+flat.replace('url(#t)',lv[1][1])+'</g>')
        m=date.fromisoformat(w[0]['date']).strftime('%b')
        if m!=last and x-px>34 and i<n-1 and (i or m==date.fromisoformat(w[-1]['date']).strftime('%b')): s.t(round(x,1),Y0+7*st+20,m,14,mut);px=x
        last=m
    s.a(gold)
    s.a(f'<g clip-path="url(#k)"><path d="M50 0H150L100 {H}H0z" fill="url(#b)" style="transform:translateX(-130px);animation:beam {cyc}s linear infinite"/></g>{stars}')
    s.a(f'{r} fill="none" stroke="{lv[2][1]}" stroke-width="2" stroke-linecap="round" stroke-dasharray="12 88" style="animation:edge 10s linear infinite"/>')
    s.out(P('year'))
def build(theme,mode,out,data):
    c=T[theme][1 if mode=='light' else 2];panel,surf,ink,mut,line,acc=c
    os.makedirs(out,exist_ok=True); P=lambda n:f'{out}/{n}-{mode}.svg'
    hero(P,c)
    for n,l in (('linkedin','LinkedIn'),('email','Email')):
        w=124 if n=='linkedin' else 98
        s=S(w,40,l);s.css='@keyframes nud{0%,70%,100%{transform:none}85%{transform:translate(3px,-3px)}}'+RM
        s.a(f'<rect x=".75" y=".75" width="{w-1.5}" height="38.5" rx="19.25" fill="{surf}" stroke="{line}" stroke-width="1.5"/>')
        s.t(20,25.5,l,15.5,ink,'G');x=w-29;s.a(f'<path d="M{x} 24.5l8-8m-6.500 0h6.500v6.500" fill="none" stroke="{acc}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" style="animation:nud 2.6s ease-in-out infinite"/>');s.out(P(n))
    for n,l in (('h-projects','Projects'),('h-tools','Tech stack'),('h-year','Contributions')): heading(n,l,P,c if n!='h-year' else (*c[:5],GOLD[mode][5][2][1]))
    for i,(n,l,d,st,g,_) in enumerate(PR): project(i,n,l,d,st,g,P,mode)
    stack(P,c,mode);grid(P,c,data,mode)
def readme(d='cards',ext=''):
    def pic(n,alt,w='100%'): return f'<picture><source media="(prefers-color-scheme: dark)" srcset="{d}/{n}-dark.svg"><img src="{d}/{n}-light.svg" alt="{X(alt)}" width="{w}"></picture>'
    L=[pic('hero','Tanya Pandey, computer science undergrad'),
    f'<a href="https://www.linkedin.com/in/tanyapandey-dev/">{pic("linkedin","LinkedIn","124")}</a>&nbsp; <a href="mailto:pandeytanya2010@gmail.com">{pic("email","Email","98")}</a>',pic('h-projects','Projects')]
    L+=[f'<a href="{u}">{pic("project-"+n,l+": "+" ".join(t)+" Built with "+st+".")}</a>' for n,l,t,st,_,u in PR]
    L+=[pic('h-tools','Tech stack'),pic('tools','Tech stack. '+' '.join(f'{a}: {b}. {d}' for a,b,d in TOOLS)),pic('h-year','Contributions'),pic('year','GitHub contributions in the past year, as an animated calendar of porcelain and gold tiles')]
    return '\n\n'.join(L)+'\n'
def fetch():
    q='query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
    r=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':q,'variables':{'l':'TanyaPandey25'}}).encode(),{'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Content-Type':'application/json'})
    j=json.load(urllib.request.urlopen(r,timeout=30))
    if j.get('errors'): sys.exit(str(j['errors']))
    c=j['data']['user']['contributionsCollection']['contributionCalendar']
    return {'total_contributions':c['totalContributions'],'weeks':[[{'date':d['date'],'count':d['contributionCount']} for d in w['contributionDays']] for w in c['weeks']]}
if __name__=='__main__':
    f=ROOT/'data'/'profile.json'
    if '--fetch' in sys.argv: f.write_text(json.dumps(fetch())+'\n')
    data=json.loads(f.read_text())
    for m in ('light','dark'): build('ink',m,str(ROOT/'cards'/'ink'),data)
    (ROOT/'README.md').write_text(readme('cards/ink'))
