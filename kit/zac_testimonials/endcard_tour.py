import sys, subprocess, numpy as np, soundfile as sf
sys.path.insert(0,'/home/claude/reels/tools')
import importlib
from PIL import Image
name=sys.argv[1]; day=int(sys.argv[2]); src=sys.argv[3]; out=sys.argv[4]
import tour8; tour8.CFG['day']=day
W='/home/claude/reels/work/'
d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]).decode())
subprocess.run(['ffmpeg','-v','error','-y','-sseof','-0.05','-i',src,'-frames:v','1',W+name+'_last.png'],check=True)
import os
last=Image.open(os.environ['CLEANLAST']).convert('RGB').resize((1080,1920)) if os.environ.get('CLEANLAST') else Image.open(W+name+'_last.png').convert('RGB')
frs=(tour8.end_card_challenge(last, secs=2.8, keyword=os.environ.get('KEYWORD','BOOKED')) if os.environ.get('ECARD')=='challenge' else tour8.end_card_frames(last, secs=2.8, keyword=os.environ.get('KEYWORD','BOOKED')))
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',W+name+'_end_v.mp4'],stdin=subprocess.PIPE)
for f in frs: enc.stdin.write(f.tobytes())
enc.stdin.close(); enc.wait()
sr=48000; n=int(2.8*sr)
rng=np.random.default_rng(1); x=rng.normal(0,1,n).astype(np.float32)
x=np.convolve(x,np.ones(40)/40,'same'); x=x/np.sqrt(np.mean(x**2))*10**(-55/20)
pop=tour8.core.sfx('pop')*0.12; i=int(0.15*sr); x[i:i+len(pop)]+=pop[:n-i]
pk=tour8.core.sfx('tick')*0.10; i=int(0.9*sr); x[i:i+len(pk)]+=pk
fade=int(0.5*sr); x[-fade:]*=np.linspace(1,0,fade)
sf.write(W+name+'_end_a.wav',np.stack([x,x],1),sr)
subprocess.run(['ffmpeg','-v','error','-y','-i',W+name+'_end_v.mp4','-i',W+name+'_end_a.wav','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2',W+name+'_end.mp4'],check=True)
# normalise main audio params then concat
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','2',W+name+'_body.mp4'],check=True)
open(W+name+'_list.txt','w').write(f"file '{W+name}_body.mp4'\nfile '{W+name}_end.mp4'\n")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',W+name+'_list.txt','-c','copy','-movflags','+faststart',out],check=True)
print('DONE',out)
