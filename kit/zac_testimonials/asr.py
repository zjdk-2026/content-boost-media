import sys, json, numpy as np, soundfile as sf, sherpa_onnx
T = '/home/claude/reels/tools/'
Z = T + 'sherpa-onnx-zipformer-en-2023-06-26/'
W = T + 'sherpa-onnx-whisper-base.en/'

def zip_rec():
    import glob
    enc = [f for f in glob.glob(Z + 'encoder*.onnx') if 'int8' in f][0]
    dec = [f for f in glob.glob(Z + 'decoder*.onnx') if 'int8' not in f][0]
    joi = [f for f in glob.glob(Z + 'joiner*.onnx') if 'int8' in f][0]
    return sherpa_onnx.OfflineRecognizer.from_transducer(encoder=enc, decoder=dec, joiner=joi, tokens=Z + 'tokens.txt', num_threads=4, decoding_method='greedy_search')

def whisper_rec():
    import glob
    enc = [f for f in glob.glob(W + '*encoder*.onnx') if 'int8' in f][0]
    dec = [f for f in glob.glob(W + '*decoder*.onnx') if 'int8' in f][0]
    tok = glob.glob(W + '*tokens.txt')[0]
    return sherpa_onnx.OfflineRecognizer.from_whisper(encoder=enc, decoder=dec, tokens=tok, language='en', task='transcribe', num_threads=4)

def words(path):
    a, sr = sf.read(path, dtype='float32')
    rec = zip_rec()
    out = []
    step, win = 18.0, 20.0
    t = 0.0
    while t < len(a) / sr:
        seg = a[int(t * sr):int((t + win) * sr)]
        s = rec.create_stream(); s.accept_waveform(sr, seg); rec.decode_stream(s)
        r = s.result
        cur = None
        for tok, ts in zip(r.tokens, r.timestamps):
            gt = t + ts
            if tok.startswith(' ') or tok.startswith('▁') or cur is None:
                if cur: out.append(cur)
                cur = [tok.strip(' ▁'), gt, gt + 0.2]
            else:
                cur[0] += tok; cur[2] = gt + 0.2
        if cur: out.append(cur)
        t += step
    # dedupe overlap: keep words in order of time, drop those within overlap duplicated
    out.sort(key=lambda w: w[1])
    ded = []
    for w in out:
        if ded and w[1] - ded[-1][1] < 0.12 and w[0] == ded[-1][0]:
            continue
        ded.append(w)
    # fix ends: end = next start (capped)
    for i in range(len(ded) - 1):
        ded[i][2] = min(ded[i][2], ded[i + 1][1]) if ded[i + 1][1] > ded[i][1] else ded[i][2]
    return ded

def whisper_text(path, chunk=10.0, start=0.0, end=None):
    a, sr = sf.read(path, dtype='float32')
    rec = whisper_rec()
    end = end or len(a) / sr
    txt = []
    t = start
    while t < end - 0.05:
        seg = a[int(t * sr):int(min(t + chunk, end) * sr)]
        s = rec.create_stream(); s.accept_waveform(sr, seg); rec.decode_stream(s)
        txt.append(s.result.text.strip())
        t += chunk
    return ' '.join(txt)

if __name__ == '__main__':
    mode, path = sys.argv[1], sys.argv[2]
    if mode == 'words':
        print(json.dumps(words(path)))
    else:
        print(whisper_text(path))
