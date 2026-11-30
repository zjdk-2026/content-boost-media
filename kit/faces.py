import cv2, numpy as np, json, sys
G = sys.argv[1]; D = f'/home/claude/{G}'
det = cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx', '', (960, 1080), 0.6, 0.3, 5000)
cap = cv2.VideoCapture(f'{D}/source.mp4'); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
fk, fz = [], []
for fi in range(0, n, int(fps)):
    cap.set(cv2.CAP_PROP_POS_FRAMES, fi); ok, fr = cap.read()
    if not ok: continue
    for side, st in ((0, fk), (1, fz)):
        _, faces = det.detect(np.ascontiguousarray(fr[:, side*960:(side+1)*960]))
        if faces is not None and len(faces):
            f = max(faces, key=lambda r: r[2]*r[3]); st.append([f[0]+f[2]/2, f[1]+f[3]/2, f[3]])
med = lambda a: [int(v) for v in np.median(np.array(a), 0)] if a else [480, 450, 400]
out = {'kaz': med(fk), 'zac': med(fz)}
json.dump(out, open(f'{D}/faces.json', 'w')); json.dump([], open(f'{D}/zac_gaze.json', 'w'))
print(G, out, 'guest cx %', round(out['kaz'][0]/9.6, 1), 'samples', len(fk), len(fz))
