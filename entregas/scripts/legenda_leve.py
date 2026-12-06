# Legenda leve (nao e o letrao): minusculas, Poppins SemiBold branca com sombra suave, sobe e aparece linha a linha
import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT=sys.argv[1]; L=sys.argv[2].split('|'); DUR=float(sys.argv[3]); os.makedirs(OUT,exist_ok=True)
F=ImageFont.truetype('/home/user/Claude/.claude/skills/edicao-tiktok/fonts/Poppins-SemiBold.ttf',74)
W,H=1080,1920; FR=30000/1001; Y0=300; LH=96
def line(txt):
    b=F.getbbox(txt); w=b[2]-b[0]+60; h=b[3]-b[1]+60
    im=Image.new('RGBA',(w,h),(0,0,0,0)); sh=Image.new('RGBA',(w,h),(0,0,0,0))
    ImageDraw.Draw(sh).text((30-b[0],34-b[1]),txt,font=F,fill=(0,0,0,150)); sh=sh.filter(ImageFilter.GaussianBlur(6))
    im.alpha_composite(sh); ImageDraw.Draw(im).text((30-b[0],30-b[1]),txt,font=F,fill=(255,255,255,255)); return im
IM=[line(t) for t in L]
for fi in range(round(DUR*FR)):
    t=fi/FR; fr=Image.new('RGBA',(W,H),(0,0,0,0))
    for k,im in enumerate(IM):
        u=max(0,min(1,(t-0.35-k*0.35)/0.45)); e=1-(1-u)**3
        out=max(0,min(1,(DUR-t)/0.3)); a=e*out
        if a<=0: continue
        x=(W-im.width)//2; y=int(Y0+k*LH+24*(1-e))
        im2=im.copy(); im2.putalpha(im2.getchannel('A').point(lambda v:int(v*a)))
        fr.alpha_composite(im2,(x,y))
    fr.save(f'{OUT}/t_{fi:04d}.png')
