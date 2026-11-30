import cv2,json,subprocess,sys,glob,os
g=sys.argv[1]; js=glob.glob(f'/home/claude/{g}/BMP_*_BM01_*.json')[0]; j=json.load(open(js)); name=j['name']
od=j['out_dir']; mp4=f'{od}/{name}.mp4'
assert os.path.getmtime(mp4)>os.path.getmtime(js), 'stale'
assert 'rendered' in open(f'/home/claude/{g}/render.log').read()
d=sum((s['b']-s['a'])/1000 for s in j['segments']); f=0
for i in range(len(j['segments'])):
    f+=int(subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','csv=p=0',f'{od}/seg{i:02d}.mov'],capture_output=True,text=True).stdout.strip())
yn=cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx','',(180,320),0.5)
cards=[(c['t'],c['t']+c['dur']) for c in j['cards']]
cap=cv2.VideoCapture(mp4); fr=0; bad=[]
while True:
    ok,im=cap.read()
    if not ok or fr/24>=d-0.05: break
    t=fr/24; fr+=1
    if any(a-0.05<=t<b+0.05 for a,b in cards): continue
    _,dd=yn.detect(cv2.resize(im,(180,320)))
    okf = dd is not None and len(dd) and 0.3<(max(dd,key=lambda z:z[2]*z[3])[0]+max(dd,key=lambda z:z[2]*z[3])[2]/2)/180<0.7
    if not okf: bad.append(round(t,2))
print(g, 'drift', round(f/24-d,3), 'noface', len(bad), bad[:12])
