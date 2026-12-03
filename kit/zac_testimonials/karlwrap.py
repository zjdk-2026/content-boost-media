import sys, importlib
sys.path.insert(0,'/home/claude/reels/tools')
import render
cfg = importlib.import_module(sys.argv[1])
import karlcap
karlcap.HOOK.update(cfg.KHOOK)
cfg.CAPTIONS = True
cfg.CAP_Y = int(sys.argv[3])
mode = sys.argv[2]
if mode == 'preview':
    ts=[float(x) for x in sys.argv[4].split(',')]
    render.run(cfg, ts, render.WORK + cfg.NAME + '_karl_preview.png')
else:
    render.run(cfg, None, render.WORK + cfg.OUT.replace('.mp4','_CAP1080.mp4'))
