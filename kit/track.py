import cv2, numpy as np, json, sys
G = sys.argv[1]; D = f'/home/claude/{G}'; LEFT = len(sys.argv) > 2
det = cv2.FaceDetectorYN.create('/home/claude/models/yunet.onnx', '', (1920, 1080), 0.6, 0.3, 5000)
cap = cv2.VideoCapture(f'{D}/source.mp4'); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
tr = []
for fi in range(0, n, max(1, int(fps // 4))):
    cap.set(cv2.CAP_PROP_POS_FRAMES, fi); ok, fr = cap.read()
    if not ok: continue
    _, faces = det.detect(fr)
    if faces is None or not len(faces): continue
    faces = sorted(faces, key=lambda r: -r[2]*r[3])
    if LEFT:
        faces = [f for f in faces if f[0] + f[2] / 2 < 960]
        if not faces: continue
        f = faces[0]; tr.append([round(fi / fps, 2), float(f[0]+f[2]/2), float(f[1]+f[3]/2), float(f[3]), 1]); continue
    sp = 0
    if len(faces) > 1 and faces[1][2]*faces[1][3] > 0.5*faces[0][2]*faces[0][3]:
        f = min(faces[:2], key=lambda r: r[0]); sp = 1   # split view: guest is on the left
    else: f = faces[0]
    tr.append([round(fi / fps, 2), float(f[0]+f[2]/2), float(f[1]+f[3]/2), float(f[3]), sp])
a = np.array(tr)
# smooth only inside runs with no layout jump (a jump > 150 px or a split change starts a new run)
run = np.zeros(len(a), int)
for i in range(1, len(a)):
    run[i] = run[i-1] + (abs(a[i, 1] - a[i-1, 1]) > 150 or a[i, 4] != a[i-1, 4] or a[i, 0] - a[i-1, 0] > 0.6)
for c in (1, 2, 3):
    a[:, c] = [np.median(a[max(0, i-3):i+4][run[max(0, i-3):i+4] == run[i], c]) for i in range(len(a))]
json.dump(a.round(1).tolist(), open(f'{D}/track.json', 'w')); print(G, len(a), a[:, 3].min(), a[:, 3].max())
