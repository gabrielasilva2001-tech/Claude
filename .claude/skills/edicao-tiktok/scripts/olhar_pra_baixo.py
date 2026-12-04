import json, subprocess, numpy as np, sys, math
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
opt = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='/home/user/work/face_landmarker.task'),
        output_face_blendshapes=True, output_facial_transformation_matrixes=True, running_mode=vision.RunningMode.IMAGE, num_faces=1)
det = vision.FaceLandmarker.create_from_options(opt)
ranges = json.load(open(sys.argv[1]))
W, H, FPS = 900, 900, 10
out = []
for a, b, i in ranges:
    raw = subprocess.run(['ffmpeg','-v','error','-ss',f'{a:.3f}','-i','/home/user/work/raw/IMG_7410.mov','-t',f'{b-a:.3f}',
        '-vf',f'fps={FPS},crop=1100:1100:iw*0.42-550:ih*0.39-550,scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    n = len(raw)//(W*H*3)
    for k in range(n):
        fr = np.frombuffer(raw[k*W*H*3:(k+1)*W*H*3],dtype=np.uint8).reshape(H,W,3)
        r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(fr)))
        t = a + k/FPS
        if not r.face_blendshapes: out.append((t,i,None)); continue
        bs = {c.category_name: c.score for c in r.face_blendshapes[0]}
        M = np.array(r.facial_transformation_matrixes[0])
        pitch = math.degrees(math.atan2(-M[1,2], M[2,2]))
        out.append((t, i, dict(down=(bs['eyeLookDownLeft']+bs['eyeLookDownRight'])/2, blink=(bs['eyeBlinkLeft']+bs['eyeBlinkRight'])/2,
                               up=(bs['eyeLookUpLeft']+bs['eyeLookUpRight'])/2, pitch=pitch)))
json.dump(out, open(sys.argv[2],'w'))
print("frames", len(out))
