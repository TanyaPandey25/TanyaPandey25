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
def shape(f,txt,size):
    if f not in _c:
        t=TTFont(FILES[f][0]);t.flavor=None;b=BytesIO();t.save(b);_c[f]=hb.Font(hb.Face(b.getvalue()))
    ft=_c[f];u=hb.Buffer();u.add_str(txt);u.guess_segment_properties();hb.shape(ft,u);k=size/ft.face.upem;x=0;o=[]
    for g,p in zip(u.glyph_infos,u.glyph_positions):
        d=[]
        for c,pts in ft.get_glyph_shape(g.codepoint) if hasattr(ft,'get_glyph_shape') else glyph(ft,g.codepoint):
            d.append(c+' '.join(f'{(x+p.x_offset+q)*k:.2f}' if i%2==0 else f'{-q*k:.2f}' for i,q in enumerate(pts)))
        o.append(''.join(d));x+=p.x_advance
    return ''.join(o),x*k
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
def lens(cx,cy,r,c,sw=1.2):
    return f'<g fill="none" stroke="{c}" stroke-width="{sw}">'+''.join(f'<circle cx="{cx}" cy="{cy}" r="{r*k:.1f}"/>' for k in (1,.72,.44,.16))+'</g>'
def globe(cx,cy,r,c,sw=1.2):
    o=f'<g fill="none" stroke="{c}" stroke-width="{sw}"><circle cx="{cx}" cy="{cy}" r="{r}"/><path d="M{cx} {cy-r}V{cy+r}"/>'
    o+=''.join(f'<ellipse cx="{cx}" cy="{cy}" rx="{r*k:.1f}" ry="{r}"/>' for k in (.38,.74))
    for k in (-.5,0,.5):
        d=r*math.sqrt(1-k*k);o+=f'<path d="M{cx-d:.1f} {cy+k*r:.1f}H{cx+d:.1f}"/>'
    return o+'</g>'
def dial(cx,cy,r,c,sw=1.2,n=60,cls=''):
    o=f'<g stroke="{c}" stroke-width="{sw}" stroke-linecap="round" fill="none"><circle cx="{cx}" cy="{cy}" r="{r}"/>'
    for i in range(n):
        a=2*math.pi*i/n;q=.8 if i%(n//12)==0 else .9
        o+=f'<path d="M{cx+r*.95*math.sin(a):.1f} {cy-r*.95*math.cos(a):.1f}L{cx+r*q*math.sin(a):.1f} {cy-r*q*math.cos(a):.1f}"/>'
    return o+f'<path d="M{cx} {cy}L{cx-r*.38:.1f} {cy-r*.25:.1f}"/><path class="{cls}" d="M{cx} {cy}V{cy-r*.68:.1f}"/></g>'
PR=[('civic-lens','Civic-Lens',['A campus platform for reporting issues','and seeing them through to resolution.'],'React, Vite, Express, MongoDB',lens,'https://github.com/TanyaPandey25/Civic-Lens'),
('ecosphere-ar','EcoSphere-AR',['An augmented-reality experience that brings','species discovery into the real world.'],'Unity, C#, AR Foundation, ARCore',globe,'https://github.com/TanyaPandey25/EcoSphere-AR'),
('deadline-decoder','Deadline Decoder',['Turns college notices into clear tasks,','deadlines and submission steps.'],'React, FastAPI, Gemma',lambda a,b,r,c:dial(a,b,r,c,n=12),'https://github.com/TanyaPandey25/deadline-decoder')]
TOOLS=[('Languages','Java, C, C++, C#, Python, JavaScript, SQL'),('Web','React, Vite, Node.js, Express, FastAPI, HTML5, CSS3'),('Data and cloud','MongoDB, Google Cloud'),('XR','Unity, AR Foundation'),('Workflow','Git, GitHub, VS Code, IntelliJ IDEA')]
def build(theme,mode,out,data):
    panel,surf,ink,mut,line,acc=T[theme][1 if mode=='light' else 2]
    os.makedirs(out,exist_ok=True); P=lambda n:f'{out}/{n}-{mode}.svg'
    s=S(W,300,'Tanya Pandey, computer science undergrad')
    s.css='.h{transform-origin:690px 196px;animation:r 60s linear infinite}@keyframes r{to{transform:rotate(360deg)}}@media(prefers-reduced-motion:reduce){.h{animation:none}}'
    s.a(f'<rect width="{W}" height="300" rx="14" fill="{panel}"/>')
    s.a(f'<g opacity=".62">{lens(636,118,78,acc,1)}{globe(746,118,78,acc,1)}{dial(690,196,78,acc,1,60,"h")}</g>')
    s.t(48,146,'Tanya Pandey',62,ink,'M'); s.t(50,186,'Computer science undergrad',20,ink,'G')
    s.t(50,216,'Building for the web, AI and augmented reality.',17,mut); s.out(P('hero'))
    for n,l in (('linkedin','LinkedIn'),('email','Email')):
        w=124 if n=='linkedin' else 98
        s=S(w,40,l);s.a(f'<rect x=".75" y=".75" width="{w-1.5}" height="38.5" rx="19.25" fill="{surf}" stroke="{line}" stroke-width="1.5"/>')
        s.t(20,25.5,l,15.5,ink,'G');x=w-29;s.a(f'<path d="M{x} 24.5l8-8m-6.500 0h6.500v6.500" fill="none" stroke="{acc}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>');s.out(P(n))
    for n,l in (('h-projects','Projects'),('h-tools','Tools')):
        s=S(W,64,l);s.t(0,46,l,30,ink,'M');s.out(P(n))
    for n,l,d,st,g,_ in PR:
        s=S(W,136,f'{l}: {" ".join(d)} Built with {st}.')
        s.a(f'<rect x=".5" y=".5" width="{W-1}" height="135" rx="14" fill="{surf}" stroke="{line}"/>')
        s.a(g(70,68,36,acc));s.t(138,64,l,28,ink,'M');s.t(138,94,st,15,acc,'G')
        s.t(430,61,d[0],17,ink);s.t(430,86,d[1],17,ink)
        s.a(f'<path d="M808 74l12-12m-10 0h10v10" fill="none" stroke="{acc}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>');s.out(P('project-'+n))
    H=len(TOOLS)*46+2;s=S(W,H,'Tools. '+' '.join(f'{a}: {b}.' for a,b in TOOLS))
    for i,(a,b) in enumerate(TOOLS):
        y=i*46+1;s.a(f'<path d="M0 {y}H{W}" stroke="{line}"/>');s.t(0,y+29,a,16,acc,'G');s.t(200,y+29,b,17,ink)
    s.out(P('tools'))
    wk=data['weeks'];c=[sum(d['count'] for d in w) for w in wk];tot=data['total_contributions'];mx=max(c+[1])
    s=S(W,214,f'{tot} GitHub contributions in the past year, shown by week')
    s.t(0,46,'Past year',30,ink,'M');s.t(W,44,f'{tot} contributions',16,mut,'F','end')
    st=(W-6)/(len(c)-1);base=178;last=None;lx=-99
    for i,v in enumerate(c):
        x=3+i*st
        s.a(f'<path d="M{x:.1f} {base}v-{max(1,round(96*v/mx,1)) if v else .01}" stroke="{acc if v else line}" stroke-width="6" stroke-linecap="round"/>')
        from datetime import date
        d0=date.fromisoformat(wk[i][0]['date']);m=d0.strftime('%b')
        if m!=last and (i>0 or d0.day<8) and x-lx>40 and x<W-24: s.t(round(x-3,1),206,m,14,mut);lx=x
        last=m
    s.out(P('year'))
def readme(d='cards',ext=''):
    def pic(n,alt,w='100%'): return f'<picture><source media="(prefers-color-scheme: dark)" srcset="{d}/{n}-dark.svg"><img src="{d}/{n}-light.svg" alt="{X(alt)}" width="{w}"></picture>'
    L=[pic('hero','Tanya Pandey, computer science undergrad'),
    f'<a href="https://www.linkedin.com/in/tanyapandey-dev/">{pic("linkedin","LinkedIn","124")}</a>&nbsp; <a href="mailto:pandeytanya2010@gmail.com">{pic("email","Email","98")}</a>',pic('h-projects','Projects')]
    L+=[f'<a href="{u}">{pic("project-"+n,l+": "+" ".join(t)+" Built with "+st+".")}</a>' for n,l,t,st,_,u in PR]
    L+=[pic('h-tools','Tools'),pic('tools','Tools. '+' '.join(f'{a}: {b}.' for a,b in TOOLS)),pic('year','GitHub contributions in the past year, shown by week')]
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
