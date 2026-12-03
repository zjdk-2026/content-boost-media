import cv2,sys,json,numpy as np,subprocess
src,fj,out=sys.argv[1:4]
xs=json.load(open(fj)); t=np.array([a for a,_,_ in xs]); x=np.array([b if b else np.nan for _,b,_ in xs])
x=np.where(np.isnan(x),np.nanmedian(x),x)
# 2 s rolling median then heavy EMA => slow follow
import os; A_=float(os.environ.get('EMA','0.92')); k=8; xm=np.array([np.median(x[max(0,i-k):i+k+1]) for i in range(len(x))])
s=xm.copy()
for i in range(1,len(s)): s[i]=s[i-1]*A_+xm[i]*(1-A_)
cap=cv2.VideoCapture(src); fps=cap.get(5); W=int(cap.get(3)); H=int(cap.get(4))
cw=int(round(H*9/16))//2*2
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'1080x1920','-r',str(fps),'-i','-','-i',src,'-map','0:v','-map','1:a','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt470bg','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','copy',out],stdin=subprocess.PIPE)
i=0
while True:
    ok,f=cap.read()
    if not ok: break
    c=np.interp(i/fps,t,s)*W; x0=int(min(max(c-cw/2,0),W-cw))
    p.stdin.write(cv2.resize(f[:,x0:x0+cw],(1080,1920),interpolation=cv2.INTER_LANCZOS4).tobytes()); i+=1
p.stdin.close(); p.wait(); print('frames',i)
