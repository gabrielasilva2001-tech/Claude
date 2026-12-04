import sys, numpy as np, subprocess, torch
from df.enhance import init_df, enhance
model, st, _ = init_df("/home/user/work/dfmodel/DeepFilterNet3")
sr = st.sr()
src, dst = sys.argv[1], sys.argv[2]
raw = subprocess.run(['ffmpeg','-v','error','-i',src,'-vn','-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout
x = torch.from_numpy(np.frombuffer(raw, dtype=np.float32).copy()).unsqueeze(0)
out = []
CH = sr * 30
for i in range(0, x.shape[1], CH):
    out.append(enhance(model, st, x[:, i:i+CH]))
y = torch.cat(out, 1).squeeze(0).numpy()
subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-c:a','pcm_s16le',dst], input=y.astype(np.float32).tobytes(), check=True)
print("ok", sr, len(y)/sr)
