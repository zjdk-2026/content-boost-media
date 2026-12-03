from tour8 import *
import tour8
NAME='TK'; SRC='TK.mp4'; OUT='ZAC_Testimonial_Kean_PodcastPrep_KARL.mp4'
tour8.CFG.update(card_top=230, day=0, hook=("HOW DID THE","PODCAST PREP","FEEL?","KEAN BUCKLEY, GUEST"))
CAP_Y=1640
AY=0.42
HOOK=('', '', '')
SCRIPT=("We've just gone through a bit of prep for the podcast. How was it for you? Was this helpful? And if so, how? "
 "Yeah. Immeasurably so. Like some things are just stronger than we know at the time. I feel informed. These are the words I wrote: informed, improved and grounded by it. And I know that I'm only really touching the tip of what you've seen, and I love the way you've put your process together. And I look forward to diving deeper, because I know when I get more grounded, I get more results. So very good. I'll highly recommend it to people, and I'm looking forward to our podcast.")
COLD=[]
MAIN=[[2.2,9.45],[10.85,34.12]]
KW=['helpful','informed','improved','grounded','recommend']; TOPIC=['grounded']
PAUSE_KEEP=0.30
KHOOK={'lines':(),'tag':'','end':3.4,'y':200}
def scenes(T,tl):
    import karlcap
    t0=T('informed',nth=1)
    return [karlcap.kcard3(0.0,3.6,'KEAN BUCKLEY, GUEST',[('HOW DID THE',None),('PODCAST PREP FEEL?',None)],size=100,stagger=0.35),
            karlcap.kcard3(t0-0.08,T('grounded',end=True,after=t0)+1.2,'THE WORDS I WROTE',[('\u201cINFORMED',t0),('IMPROVED AND',T('improved',after=t0)),('GROUNDED\u201d',T('grounded',after=t0))])]
