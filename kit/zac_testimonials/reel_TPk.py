from tour8 import *
import tour8
NAME='TP'; SRC='TP.mp4'; OUT='ZAC_Testimonial_Peter_PutsItToDust_KARL.mp4'
tour8.CFG.update(card_top=230, day=0, hook=("IT PUTS MY OWN","PROCESS","TO DUST.","PETER LAUGHTER, GUEST"))
CAP_Y=1640
AY=0.42
HOOK=('', '', '')
SCRIPT=("Zac, I have to say that your podcast process, prep process is amazing. I have my own process, and this puts it to dust, and I will definitely be using your process to prepare for all podcasts that I'm on going forward, 'cause it's just so complete. You've really thought of absolutely everything that is needed to really create a great experience and show the best of myself. So I'm very grateful for just how thoughtful your process has been.")
COLD=[]
MAIN=[[20.50,44.55],[45.30,46.75],[47.05,49.72]]
KW=['amazing','dust','complete','everything','thoughtful']; TOPIC=['dust']
PAUSE_KEEP=0.30
KHOOK={'lines':(),'tag':'','end':3.4,'y':200}
def scenes(T,tl):
    import karlcap
    ta=T('absolutely'); te=T('everything')
    return [karlcap.kcard3(0.0,3.6,'I HAVE MY OWN PROCESS AND',[('\u201cTHIS PUTS IT',None),('TO DUST\u201d',None)],size=110,tag='PETER LAUGHTER, GUEST',stagger=0.35),
            karlcap.kcard3(ta-0.08,te+1.9,"YOU'VE REALLY THOUGHT OF",[('\u201cABSOLUTELY',ta),('EVERYTHING\u201d',te)])]
PROTECT=((48.9,49.72),)
