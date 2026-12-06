# Titulo "GRWM CORRIDA" estilo template CapCut: letras amarelo-manteiga pulando uma a uma + estrelas
import math, random, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT=sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/s/506582559237/scratchpad/titulo'
T1=sys.argv[2] if len(sys.argv)>2 else 'GRWM'
T2=sys.argv[3] if len(sys.argv)>3 else 'CORRIDA'
os.makedirs(OUT,exist_ok=True)
FONT='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
W,H=1080,1920; FR=30000/1001; DUR=float(sys.argv[4]) if len(sys.argv)>4 else 2.337   # some no corte da batida g5
YEL=(255,246,181,255); SH=(60,40,15,150)
random.seed(7)
def ease_back(x):
    x=max(0,min(1,x)); c=2.2
    return 1+(c+1)*(x-1)**3+c*(x-1)**2
def ease_out(x):
    x=max(0,min(1,x)); return 1-(1-x)**3
def letter_img(ch,size):
    f=ImageFont.truetype(FONT,size)
    b=f.getbbox(ch); w=b[2]-b[0]+40; h=b[3]-b[1]+50
    im=Image.new('RGBA',(w,h),(0,0,0,0))
    sh=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(sh).text((20-b[0]+5,20-b[1]+8),ch,font=f,fill=SH)
    sh=sh.filter(ImageFilter.GaussianBlur(3)); im.alpha_composite(sh)
    ImageDraw.Draw(im).text((20-b[0],20-b[1]),ch,font=f,fill=YEL)
    return im
def layout(word,size,cx,cy,arc,rot0):
    f=ImageFont.truetype(FONT,size); tr=-int(size*0.06)
    ws=[f.getlength(c)+tr for c in word]; tot=sum(ws)-tr; x=cx-tot/2; L=[]
    for i,c in enumerate(word):
        u=(i/(len(word)-1))-0.5
        L.append(dict(ch=c,x=x+ws[i]/2,y=cy+arc*(u*u*4-1)*(-1 if arc<0 else 1)+u*rot0,size=size,rot=random.uniform(-4,4)))
        x+=ws[i]
    return L
def fit(w,sz):
    f=ImageFont.truetype(FONT,sz)
    while sum(f.getlength(c)*0.94 for c in w)>930: sz-=4; f=ImageFont.truetype(FONT,sz)
    return sz
L1=layout(T1,fit(T1,250),565,330,0,-34)     # GRWM sobe levemente para a direita
L2=layout(T2,fit(T2,228),540,525,0,44)   # CORRIDA desce levemente
# ordem de entrada alternando as linhas, como no template
order=[];a=list(L1);b=list(L2)
while a or b:
    if b: order.append(b.pop(0))
    if a: order.append(a.pop(0))
for k,l in enumerate(order):
    l['t0']=0.05+k*0.065; l['img']=letter_img(l['ch'],l['size'])
    l['r0']=random.uniform(-35,35); l['dx']=random.uniform(-60,60); l['dy']=random.uniform(-50,50)
def star(n,r,col,rot=0):
    s=int(r*2.6); im=Image.new('RGBA',(s,s),(0,0,0,0)); d=ImageDraw.Draw(im); c=s/2; pts=[]
    for i in range(2*n):
        rr=r if i%2==0 else r*0.45; a=math.pi*i/n-math.pi/2+math.radians(rot)
        pts.append((c+rr*math.cos(a),c+rr*math.sin(a)))
    d.polygon(pts,fill=col); return im
STARS=[dict(img=star(5,58,(250,205,60,255)),t0=0.05,x0=20,y0=380,x1=62,y1=430,spin=200),   # amarela a esquerda
       dict(img=star(5,44,(255,150,200,255)),t0=0.55,x0=450,y0=170,x1=450,y1=160,spin=90),   # rosa em cima
       dict(img=star(5,24,(255,255,255,255)),t0=0.40,x0=740,y0=205,x1=730,y1=215,spin=120),  # branca pequena
       dict(img=star(5,34,(250,205,60,255)),t0=0.75,x0=985,y0=230,x1=975,y1=225,spin=150)]   # amarela a direita
def swoosh(t):  # risco azul que passa pela direita
    im=Image.new('RGBA',(W,H),(0,0,0,0)); u=(t-0.25)/0.55
    if not 0<=u<=1: return im
    d=ImageDraw.Draw(im); al=int(255*min(1,(1-u)*3))
    for j in range(14):
        v=u-j*0.02
        if v<0: break
        x=980-200*v; y=640-420*v+60*math.sin(v*6)
        rr=16-j; d.ellipse((x-rr,y-rr*0.5,x+rr,y+rr*0.5),fill=(110,225,240,int(al*(1-j/14))))
    return im
N=round(DUR*FR)
for fi in range(N):
    t=fi/FR; fr=Image.new('RGBA',(W,H),(0,0,0,0))
    fr.alpha_composite(swoosh(t))
    breathe=1+0.015*math.sin(t*5)
    for l in order:
        u=(t-l['t0'])/0.28
        if u<=0: continue
        sc=ease_back(u)*breathe; e=ease_out(u)
        im=l['img'].rotate(l['r0']*(1-e)+l['rot'],resample=Image.BICUBIC,expand=True)
        w=max(1,int(im.width*sc)); h=max(1,int(im.height*sc)); im=im.resize((w,h),Image.LANCZOS)
        x=l['x']+l['dx']*(1-e); y=l['y']+l['dy']*(1-e)
        fr.alpha_composite(im,(int(x-w/2),int(y-h/2)))
    for s in STARS:
        u=(t-s['t0'])/0.35
        if u<=0: continue
        sc=ease_back(u); x=s['x0']+(s['x1']-s['x0'])*ease_out(u); y=s['y0']+(s['y1']-s['y0'])*ease_out(u)
        tw=1+0.08*math.sin(t*9+s['x0'])
        im=s['img'].rotate(s['spin']*(1-ease_out(u))+8*math.sin(t*3),resample=Image.BICUBIC,expand=True)
        w=max(1,int(im.width*sc*tw)); h=max(1,int(im.height*sc*tw)); im=im.resize((w,h),Image.LANCZOS)
        fr.alpha_composite(im,(int(x-w/2),int(y-h/2)))
    fr.save(f'{OUT}/t_{fi:04d}.png')
print(N)
