# Tutorial de penteado (sem musica; ela coloca depois). Exclui IMG_7496 (trancas grandes = erro).
import subprocess, sys, os
W='/tmp/claude-0/s/506582559237/scratchpad/grwm'; MODE=sys.argv[1]
TIT='/tmp/claude-0/s/506582559237/scratchpad/titulo_tut'
FPS='30000/1001'; FR=30000/1001
# (clip, inicio, fim, velocidade, zoom)   zoom 1.16 = quadro inteiro (sem tapete); 1.6 = mais perto do cabelo
# v2: sem acelerar e sem titulo -- so cortes de 1,8 s nos movimentos (penteando, prendendo, trancando)
import json as _j
C=_j.load(open('/tmp/claude-0/s/506582559237/scratchpad/cand.json'))
C=[x for x in C if (x[0],x[1]) not in (('IMG_7495',84.0),('IMG_7495',27.0),('IMG_7497',136.0),('IMG_7495',108.0))]  # 108 = 2a vez puxando o rabo
C=C[:1]+[['IMG_7495',12.3,2.7],['IMG_7495',38.0,2.2]]+C[1:]   # puxa a frente de um lado e do outro (cabelo solto) e joga a franja pra frente  # 84 sem acao, 27 = 2a vez partindo no meio, 136 = conversando com a cachorra
S=[('IMG_7497',164.6,168.9,1,1.6)]+[(c,t,t+(L if L>2.5 and t<20 else min(L,2.2)),1,1.6) for c,t,L in C]+[('IMG_7497',147.0,150.0,1,1.16)]
LEG=os.environ.get('LEG')
# tira os quadros em que ela sai do quadro ou chega perto demais (camiseta preta some do meio do quadro)
import json
DARK=json.load(open('/tmp/claude-0/s/506582559237/scratchpad/dark.json'))
def limpa(c,a,b,k,Z):
    if Z<1.3 or c not in DARK: return [(c,a,b,k,Z)]
    d=DARK[c]; bad=set()
    for i,v in enumerate(d):
        if v<0.065: bad.update({i-1,i,i+1})
    out=[]; s0=None; i=int(a*4)
    while i<=int(b*4):
        ok=i not in bad
        if ok and s0 is None: s0=i
        if (not ok or i==int(b*4)) and s0 is not None:
            e=i if not ok else i+1
            if (e-s0)/4>=0.5: out.append((c,max(a,s0/4),min(b,e/4),k,Z))
            s0=None
        i+=1
    return out

print(len(S),'trechos')
os.makedirs(f'{W}/tut_{MODE}',exist_ok=True); parts=[]; t=0.0
for i,(c,a,b,k,Z) in enumerate(S):
    dur=(b-a)/k; nf=round((t+dur)*FR)-round(t*FR); t+=dur
    out=f'{W}/tut_{MODE}/{i:03d}.mp4'; parts.append(out)
    if MODE=='draft': src=f'{W}/px/{c}.mp4'; size='540:960'; nail=''
    else: src=f'{W}/dl/brutos/{c}.mov'; size='1080:1920'; nail='delogo=x=591:y=939:w=42:h=52,'  # prego (coord. do 4K)
    if Z<1.3: xo=f"min((iw-iw/{Z})/2,0.87*iw-iw/{Z})"; yo=f"(ih-ih/{Z})/2"
    else: xo=f"(iw-iw/{Z})/2"; yo="ih*0.11"
    vf=(f"{nail}setpts=(PTS-STARTPTS)/{k},crop=w=iw/{Z}:h=ih/{Z}:x='{xo}':y='{yo}',"
        f"scale={size}:flags=lanczos,setsar=1,fps={FPS}")
    if os.environ.get('SKIPSEG') and os.path.exists(out): continue
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.3f}','-t',f'{b-a+1:.3f}','-i',src,'-frames:v',str(nf),'-an','-vf',vf,
        '-c:v','libx264','-preset','medium' if MODE=='final' else 'veryfast','-crf','8' if MODE=='final' else '20','-pix_fmt','yuv420p',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],check=True)
lst=f'{W}/tut_{MODE}/list.txt'; open(lst,'w').write(''.join(f"file '{p}'\n" for p in parts))
out=f'{W}/tutorial_{MODE}'+('_leg' if LEG else '')+'.mp4'
ov='[0:v][2:v]overlay=eof_action=pass[v]' if LEG else '[0:v]null[v]'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-f','lavfi','-i','anullsrc=r=48000:cl=stereo']+(['-framerate',FPS,'-i',LEG+'/t_%04d.png'] if LEG else [])+['-filter_complex',ov,'-map','[v]','-map','1:a','-t',f'{t:.3f}',
  '-c:v','libx264','-profile:v','high','-level','4.2','-crf','16' if MODE=='final' else '22','-maxrate','25M','-bufsize','50M','-g','60',
  '-preset','slow' if MODE=='final' else 'veryfast','-pix_fmt','yuv420p',
  '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
  '-c:a','aac','-b:a','128k','-movflags','+faststart',out],check=True)
print(out, round(t,2))
