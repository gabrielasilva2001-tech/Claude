# Tutorial de penteado (sem musica; ela coloca depois). Exclui IMG_7496 (trancas grandes = erro).
import subprocess, sys, os
W='/tmp/claude-0/s/506582559237/scratchpad/grwm'; MODE=sys.argv[1]
TIT='/tmp/claude-0/s/506582559237/scratchpad/titulo_tut'
FPS='30000/1001'; FR=30000/1001
# (clip, inicio, fim, velocidade, zoom)   zoom 1.16 = quadro inteiro (sem tapete); 1.6 = mais perto do cabelo
S=[('IMG_7497',163.5,167.0,1,1.16),   # gancho: resultado de costas + titulo
   ('IMG_7495',3,55,10,1.6),          # escova e divide
   ('IMG_7495',58,78,6,1.6),          # separa a parte de cima
   ('IMG_7495',84,120,6,1.6),         # prende o rabo alto
   ('IMG_7495',124,145.5,6,1.6),        # produto
   ('IMG_7495',175,192,6,1.6),
   ('IMG_7495',198,206,8,1.6),        # elasticos (pula quando ela sai do quadro)
   ('IMG_7495',211,265,10,1.6),
   ('IMG_7495',274,284,8,1.6),
   ('IMG_7495',295,313,8,1.6),
   ('IMG_7495',323,334,6,1.6),        # pente
   ('IMG_7497',0,28,6,1.6),           # trancinha 1
   ('IMG_7497',62,134,9,1.6),         # trancinha 2
   ('IMG_7497',134,146,4,1.6),        # finaliza
   ('IMG_7497',149.0,154.0,1,1.16)]   # resultado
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
S=[x for seg in S for x in limpa(*seg)]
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
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{a:.3f}','-t',f'{b-a+1:.3f}','-i',src,'-frames:v',str(nf),'-an','-vf',vf,
        '-c:v','libx264','-preset','medium' if MODE=='final' else 'veryfast','-crf','8' if MODE=='final' else '20','-pix_fmt','yuv420p',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],check=True)
lst=f'{W}/tut_{MODE}/list.txt'; open(lst,'w').write(''.join(f"file '{p}'\n" for p in parts))
out=f'{W}/tutorial_{MODE}.mp4'
ov='[0:v][1:v]overlay=eof_action=pass[v]' if MODE=='final' else '[1:v]scale=540:960[t];[0:v][t]overlay=eof_action=pass[v]'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-framerate',FPS,'-i',f'{TIT}/t_%04d.png',
  '-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-filter_complex',ov,'-map','[v]','-map','2:a','-t',f'{t:.3f}',
  '-c:v','libx264','-profile:v','high','-level','4.2','-crf','16' if MODE=='final' else '22','-maxrate','25M','-bufsize','50M','-g','60',
  '-preset','slow' if MODE=='final' else 'veryfast','-pix_fmt','yuv420p',
  '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
  '-c:a','aac','-b:a','128k','-movflags','+faststart',out],check=True)
print(out, round(t,2))
