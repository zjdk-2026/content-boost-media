from tour8 import *
import tour8
NAME='TJ'; SRC='TJ.mp4'; OUT='ZAC_Testimonial_Jason_ComfortableExperience_KARL.mp4'
tour8.CFG.update(card_top=230, day=0, hook=("","","",""))
CAP_Y=1640
AY=0.42
HOOK=('', '', '')
SCRIPT=("Even though I've been on stage a lot, I haven't been on many podcasts. And you made it very easy to understand what to expect, how this was going to work. Your communication was very clear, so I always knew when we were getting together. So it was just, it was a very comfortable experience for me working with you. I would definitely recommend you to some of my other speaker friends to join your podcast.")
COLD=[]
MAIN=[[26.70,35.95],[38.05,52.10],[53.90,58.35],[58.90,61.30]]
KW=['stage','easy','clear','comfortable','recommend']; TOPIC=['comfortable']
PAUSE_KEEP=0.30
KHOOK={'lines':(),'tag':'','end':3.4,'y':200}
def scenes(T,tl):
    import karlcap
    tr=T('recommend')
    return [karlcap.kcard3(0.0,3.6,'JASON MILEN, SPEAKER',[('“A VERY COMFORTABLE',None),('EXPERIENCE”',None)],size=90,y=175,stagger=0.35),
            karlcap.kcard3(T('would',after=tr-2)-0.08,T('friends',end=True)+1.2,'TO MY SPEAKER FRIENDS',[('“I WOULD DEFINITELY',T('would',after=tr-2)),('RECOMMEND YOU”',tr)],size=96,y=175)]
