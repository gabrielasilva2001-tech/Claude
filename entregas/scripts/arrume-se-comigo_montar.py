import subprocess, sys, os
W='/tmp/claude-0/s/506582559237/scratchpad/grwm'
MODE=sys.argv[1] if len(sys.argv)>1 else 'draft'
B=[0.03,0.49,0.94,1.4,1.87,2.33,2.79,3.26,3.72,4.18,4.63,5.11,5.57,6.03,6.48,6.94,7.4,7.87,8.34,8.8,9.26,9.72,10.17,10.63,11.1,11.56,12.02,12.49,12.95,13.41,13.86,14.33,14.79,15.26,15.71,16.17,16.65,17.1,17.57,18.03,18.48,18.95,19.41,19.86,20.33,20.79,21.25,21.71,22.16,22.64,23.1,23.57,24.02,24.49,24.94,25.41,25.87,26.33,26.78,27.26,27.71,28.18,28.64,29.11,29.56]
END=30.0
# (music_start, clip, src_start, zoom)
# grade da batida: 130 BPM, fase 0.029 s
def g(n): return round(0.029+n*60/130.0,3)
S=[
 (0.00,'IMG_7491',14.30,1.00),   # liga pra mim
 (g(5),'IMG_7491',36.337,1.00),  # me diz se eu to afim
 (g(9),'IMG_7491',71.03,1.00),   # eu nunca digo nao (roupa na mao)
 (g(13),'IMG_7491',26.5,1.0),
 (g(14),'IMG_7491',41.0,1.12),
 (g(15),'IMG_7491',94.0,1.0),
 (g(16),'IMG_7491',62.3,1.12),
 (g(17),'IMG_7491',136.80,1.0),  # roupao cai
 (g(19),'IMG_7492',3,1.12),
 (g(20),'IMG_7492',5,1.0),
 (g(21),'IMG_7492',9,1.12),
 (g(22),'IMG_7492',13,1.0),
 (g(23),'IMG_7492',17,1.12),
 (g(24),'IMG_7492',21,1.0),
 (g(25),'IMG_7492',26,1.12),
 (g(26),'IMG_7492',31,1.0),
 (g(27),'IMG_7493',5,1.12),
 (g(28),'IMG_7493',15,1.0),
 (g(29),'IMG_7493',25,1.12),
 (g(30),'IMG_7493',35,1.0),
 (g(31),'IMG_7493',45,1.12),
 (g(32),'IMG_7493',55,1.0),
 (g(33),'IMG_7493',65,1.12),
 (g(34),'IMG_7493',75,1.0),
 (g(35),'IMG_7495',10,1.12),
 (g(36),'IMG_7495',60,1.0),
 (g(37),'IMG_7495',95,1.12),
 (g(38),'IMG_7495',180,1.0),
 (g(39),'IMG_7495',225,1.12),
 (g(40),'IMG_7495',305,1.0),
 (g(41),'IMG_7497',10,1.12),
 (g(42),'IMG_7497',55,1.0),
 (g(43),'IMG_7497',105,1.12),
 (g(44),'IMG_7497',148,1.0),
 (g(45),'IMG_7498',1,1.12),
 (g(46),'IMG_7498',6,1.0),
 (g(47),'IMG_7499',40,1.12),
 (g(48),'IMG_7499',46,1.0),
 (g(49),'IMG_7499',52,1.12),
 (g(50),'IMG_7501',31,1.0),
 (g(51),'IMG_7493',90.5,1.12),
 (g(52),'IMG_7493',91.5,1.0),
 (g(53),'IMG_7493',93.0,1.12),
 (g(54),'IMG_7493',94.0,1.0),
 (g(55),'IMG_7493',95.5,1.12),
 (g(56),'IMG_7493',97.0,1.0),
 (g(57),'IMG_7493',98.5,1.12),
 (g(58),'IMG_7493',99.5,1.0),
 (g(59),'IMG_7493',105.5,1.12),
 (g(60),'IMG_7493',106.5,1.0),
 (g(61),'IMG_7501',41.75,1.00),  # biquinho final
]
FPS='30000/1001'
FR=30000/1001
os.makedirs(f'{W}/seg_{MODE}',exist_ok=True)
parts=[]
for i,(t,c,s,z) in enumerate(S):
    t2=S[i+1][0] if i+1<len(S) else END
    nf=round(t2*FR)-round(t*FR)
    out=f'{W}/seg_{MODE}/{i:02d}.mp4'; parts.append(out)
    if MODE=='draft':
        src=f'{W}/px/{c}.mp4'; size='540:960'
    else:
        src=f'{W}/dl/brutos/{c}.mov'; size='1080:1920'
    Z=1.16   # zoom fixo, so o minimo p/ tirar o tapete da direita (sem zoom alternado)
    vf=(f"crop=w=iw/{Z}:h=ih/{Z}:x='min((iw-iw/{Z})/2,0.87*iw-iw/{Z})':y=(ih-ih/{Z})/2,"
        f"scale={size}:flags=lanczos:force_original_aspect_ratio=increase,crop={size},setsar=1,fps={FPS}")
    crf='8' if MODE=='final' else '20'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{s:.3f}','-i',src,'-frames:v',str(nf),'-an','-vf',vf,
        '-c:v','libx264','-preset','medium' if MODE=='final' else 'veryfast','-crf',crf,'-pix_fmt','yuv420p',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],check=True)
lst=f'{W}/seg_{MODE}/list.txt'
open(lst,'w').write(''.join(f"file '{p}'\n" for p in parts))
out=f'{W}/grwm_{MODE}.mp4'
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',lst,'-i',f'{W}/musica.mov',
  '-map','0:v','-map','1:a','-t',str(END),
  '-c:v','libx264','-profile:v','high','-level','4.2','-crf','16' if MODE=='final' else '22','-maxrate','25M','-bufsize','50M','-g','60',
  '-preset','slow' if MODE=='final' else 'veryfast','-pix_fmt','yuv420p',
  '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
  '-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',out],check=True)
print(out)
