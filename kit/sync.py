import subprocess,numpy as np,json,glob,sys,cv2
g=sys.argv[1]; j=json.load(open(glob.glob(f'/home/claude/{g}/BMP_*_BM01_*.json')[0])); segs=j['segments']
F=f"{j['out_dir']}/{j['name']}.mp4"
def pcm(F,ss=None,t=None):
    c=['ffmpeg','-v','error']+(['-ss',str(ss)] if ss is not None else [])+['-i',F]+(['-t',str(t)] if t else [])+['-ac','1','-ar','8000','-f','s16le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.int16).astype(np.float32)
r=pcm(F); res=[]
idx=sorted(set([1,len(segs)//2,len(segs)-2]))
for i in idx:
    s=segs[i]; cum=sum((x['b']-x['a'])/1000 for x in segs[:i]); d=(s['b']-s['a'])/1000
    src=pcm(j['source'],s['a']/1000+0.05,max(d-0.1,0.2)); best=(-1,0)
    for off in range(-2400,2401,8):
        st=int((cum+0.05)*8000)+off; seg=r[st:st+len(src)]
        if len(seg)<len(src) or st<0: continue
        c=np.dot(seg,src)/(np.linalg.norm(seg)*np.linalg.norm(src)+1e-9)
        if c>best[0]: best=(c,off/8)
    # video: assembled frame at segment middle vs source frame
    asm=cv2.VideoCapture(f"{j['out_dir']}/assembled.mov"); fm=int(round((cum+d/2)*24)); asm.set(1,fm); ok,fa=asm.read()
    sc=cv2.VideoCapture(j['source']); errs=[]
    for k in range(-4,5):
        sc.set(cv2.CAP_PROP_POS_MSEC,(s['a']/1000+fm/24-cum+k/24)*1000); ok2,fs=sc.read()
        errs.append(np.abs(cv2.resize(fa,(160,90)).astype(int)-cv2.resize(fs,(160,90)).astype(int)).mean())
    res.append((i,'audio_ms',best[1],round(best[0],2),'video_frames',int(np.argmin(errs))-4))
print(g,res)
