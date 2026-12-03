import sys,subprocess,importlib
from PIL import Image
sys.path.insert(0,'/home/claude/reels/tools')
k,t=sys.argv[1],sys.argv[2]; c=importlib.import_module('reel_'+k); W='/home/claude/reels/work/'
subprocess.run(['ffmpeg','-v','error','-y','-ss',t,'-i','/home/claude/reels/src/'+c.SRC,'-frames:v','1',W+k+'_src.png'],check=True)
im=Image.open(W+k+'_src.png').convert('RGB')
if getattr(c,'WINDOW',None):
    x,y,w,h=c.WINDOW; bg=Image.new('RGB',(1080,1920),(22,22,22)); bg.paste(im.resize((w,h)),(x,y)); im=bg
else: im=im.resize((1080,1920))
im.save(W+k+'_clean.png')
