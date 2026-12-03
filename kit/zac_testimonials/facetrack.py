import cv2,sys,json,numpy as np
src,out=sys.argv[1],sys.argv[2]
cap=cv2.VideoCapture(src); fps=cap.get(5); W=int(cap.get(3)); H=int(cap.get(4))
det=cv2.FaceDetectorYN.create('/tmp/yunet.onnx','',(W//2,H//2),0.6)
xs=[];i=0;step=int(round(fps/4))
while True:
    ok=cap.grab()
    if not ok: break
    if i%step==0:
        ok,f=cap.retrieve(); f=cv2.resize(f,(W//2,H//2))
        _,fa=det.detect(f)
        if fa is not None and len(fa):
            b=max(fa,key=lambda r:r[2]*r[3]); xs.append((i/fps,(b[0]+b[2]/2)*2/W,(b[1]+b[3]/2)*2/H))
        else: xs.append((i/fps,None,None))
    i+=1
json.dump(xs,open(out,'w')); v=[x for _,x,_ in xs if x]; print(len(xs),len(v),np.percentile(v,[5,50,95]).round(3))
