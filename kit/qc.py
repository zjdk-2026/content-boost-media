import json, subprocess, sys, cv2, numpy as np
g = sys.argv[1]; D = f'/home/claude/{g}'
n = json.load(open(f'{D}/plan.json'))['name']; F = f'{D}/out/{n}/{n}.mp4'
m = json.load(open(f'{D}/out/{n}/{n}_meta.json'))
lo = subprocess.run(['ffmpeg', '-v', 'info', '-i', F, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
lv = [l.strip() for l in lo.splitlines() if l.strip().startswith(('I:', 'Peak:'))][-2:]
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', F, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768; fr = 160; k = len(x) // fr
E = 20 * np.log10(np.sqrt((x[:k * fr].reshape(k, fr) ** 2).mean(1)) + 1e-9)
q = E[:int(m['body'] * 100)] < -45; runs = []; st = None
for i, v in enumerate(list(q) + [False]):
    if v and st is None: st = i
    if not v and st is not None:
        if i - st >= 60: runs.append((st / 100, i / 100))
        st = None
short = [(round(a, 2), round(b - a, 2)) for a, b, s, z in m['timeline'] if b - a < 0.8]
dead = [p['text'] for p in m['pages'] if E[int(p['t0'] * 100):int(p['t1'] * 100) + 1].max() < -40]
print(g, round(m['total'], 1), 's |', ' '.join(lv), '| quiet>=0.6', runs, '| short shots', short, '| silent caption pages', dead)
ts = [0.5, 2.5] + list(np.linspace(4, m['body'] - 0.5, 10)) + [m['total'] - 1]
cap = cv2.VideoCapture(F); im = []
for t in ts:
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    f = cv2.resize(f, (216, 384)); cv2.putText(f, f'{t:.1f}', (4, 16), 0, 0.5, (0, 255, 255), 1); im.append(f)
cv2.imwrite(f'/home/claude/kit/chk/qc_{g}.jpg', np.vstack([np.hstack(im[:7]), np.hstack(im[7:14] + [np.zeros_like(im[0])] * (14 - len(im)))]))
