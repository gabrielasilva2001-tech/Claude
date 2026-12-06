import subprocess, sys, os
W='/tmp/claude-0/s/506582559237/scratchpad/grwm'
MODE=sys.argv[1] if len(sys.argv)>1 else 'draft'
B=[0.03,0.49,0.94,1.4,1.87,2.33,2.79,3.26,3.72,4.18,4.63,5.11,5.57,6.03,6.48,6.94,7.4,7.87,8.34,8.8,9.26,9.72,10.17,10.63,11.1,11.56,12.02,12.49,12.95,13.41,13.86,14.33,14.79,15.26,15.71,16.17,16.65,17.1,17.57,18.03,18.48,18.95,19.41,19.86,20.33,20.79,21.25,21.71,22.16,22.64,23.1,23.57,24.02,24.49,24.94,25.41,25.87,26.33,26.78,27.26,27.71,28.18,28.64,29.11,29.56]
END=30.0
# (music_start, clip, src_start, zoom)
S=[
 (0.00,'IMG_7491',14.30,1.00),   # liga pra mim (celular)
 (2.56,'IMG_7491',36.56,1.00),   # me diz se eu to afim
 (4.25,'IMG_7491',84.47,1.00),   # eu nunca digo nao, e meu pente certo (sai do video)
 (7.40,'IMG_7491',124.6,1.10),   # mao segurando o roupao
 (8.20,'IMG_7491',125.4,1.00),
 (9.47,'IMG_7491',135.42,1.15),  # roupao cai no 'chao'
 (10.63,'IMG_7491',136.58,1.00),
 (11.89,'IMG_7492',3.0,1.10),    # ja vestida
 (13.73,'IMG_7492',18.0,1.00),
 (15.05,'IMG_7493',8.0,1.12),    # tenis
 (16.16,'IMG_7493',70.0,1.00),
 (17.44,'IMG_7495',5.0,1.12),    # cabelo
 (18.69,'IMG_7495',95.0,1.00),
 (19.86,'IMG_7495',180.0,1.12),
 (21.13,'IMG_7495',270.0,1.00),
 (22.34,'IMG_7497',10.0,1.12),   # trancinhas
 (23.56,'IMG_7497',150.0,1.00),
 (24.23,'IMG_7498',3.0,1.12),    # make
 (25.29,'IMG_7499',45.0,1.00),
 (26.09,'IMG_7501',15.0,1.12),
 (27.25,'IMG_7493',90.5,1.00),   # danca
 (28.39,'IMG_7501',42.05,1.00),  # biquinho final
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
    vf=(f"crop=iw/{z}:ih/{z}:(iw-iw/{z})/2:(ih-ih/{z})/2,scale={size}:flags=lanczos:force_original_aspect_ratio=increase,crop={size},setsar=1,fps={FPS}")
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
