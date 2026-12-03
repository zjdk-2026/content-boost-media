from tour8 import *
import tour8
NAME='TN'; SRC='TN.mp4'; OUT='ZAC_Testimonial_John_MasterOfTheCraft_KARL.mp4'
tour8.CFG.update(card_top=230, day=0, hook=("","","",""))
CAP_Y=1640
AY=0.42
HOOK=('', '', '')
SCRIPT=("I think it's very, very well thought out. I think that's the best way to say that. I've been on many podcasts before, and you know, other ones have been good, but this one has been, you're, you're definitely a master of the craft and how to actually, you know, build everything out with the right pillars and actually, you know, build out a hook. Because "
 "most people, it's just we hop on and, you know, they're just reading off, reading off a list of questions and it's kind of just, you know, very, very dull, versus this is like there's a lot of structure to it, especially to get the viewers continually watching it, which is the best. "
 "I think the biggest thing too is like you actually listen to what I was saying. This was more, more smooth, and you added to what I was saying previously.")
COLD=[]
MAIN=[[24.30,28.75],[28.95,44.95],[54.78,72.45],[96.05,100.92],[112.72,118.60]]
KW=['thought','master','craft','pillars','hook','structure','listen','smooth']; TOPIC=['listen']
PAUSE_KEEP=0.30
KHOOK={'lines':(),'tag':'','end':3.4,'y':200}
def scenes(T,tl):
    import karlcap
    tl2=T('listen')
    tb=T('biggest')
    return [karlcap.kcard3(0.0,3.6,'JOHN MAGNOR, GUEST',[('“YOU’RE DEFINITELY A',None),('MASTER OF THE CRAFT”',None)],size=100,stagger=0.35),
            karlcap.kcard3(tb-0.08,T('saying',end=True,after=tl2)+1.0,'THE BIGGEST THING',[('“YOU ACTUALLY',T('actually',after=tb)),('LISTEN”',tl2)])]
