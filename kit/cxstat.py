import cv2,json,glob,sys,numpy as np
yn=cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx','',(180,320),0.5)
for g in sys.argv[1:]:
    j=json.load(open(glob.glob(f'/home/claude/{g}/BMP_*_BM01_*.json')[0])); mp4=f"{j['out_dir']}/{j['name']}.mp4"
    d=sum((s['b']-s['a'])/1000 for s in j['segments']); cards=[(c['t'],c['t']+c['dur']) for c in j['cards']]
    cap=cv2.VideoCapture(mp4); fr=0; xs=[]; off=[]
    while True:
        ok,im=cap.read()
        if not ok or fr/24>=d-0.05: break
        t=fr/24; fr+=1
        if fr%6 or any(a-0.05<=t<b+0.05 for a,b in cards): continue
        _,dd=yn.detect(cv2.resize(im,(180,320)))
        if dd is None or not len(dd): continue
        b=max(dd,key=lambda z:z[2]*z[3]); cx=(b[0]+b[2]/2)/180; xs.append(cx)
        if not .40<=cx<=.60: off.append(round(t,1))
    xs=np.array(xs); print(g,'median',round(np.median(xs),3),'p10',round(np.percentile(xs,10),3),'p90',round(np.percentile(xs,90),3),'off40-60',len(off),'/',len(xs),off[:15])
