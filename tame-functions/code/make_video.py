"""Render the tame functions video. Usage: python make_video.py OUT.mp4
Needs numpy, matplotlib and ffmpeg."""
import os,subprocess,sys
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
def fp(kind,size):
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),f'fam-{kind}.ttf')
    if os.path.exists(p):return fm.FontProperties(fname=p,size=size)
    return fm.FontProperties(family='DejaVu Sans',weight='bold' if kind=='bold' else 'normal',size=size*.88)
INK,SOFT,AX,WATER,HOT='#1b2a4a','#53617c','#aab6c9','#2f6fd0','#d9730d'
FPS=30
ease=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
fig=plt.figure(figsize=(16,9),dpi=100,facecolor='white')
KX,KY=np.arange(5.),np.array([3.,0,2,1,3])
XS=np.linspace(0,4,1601);FS=np.interp(XS,KX,KY)
def runs(x,m):
    d=np.diff(np.r_[0,m.astype(int),0]);return [(x[i],x[j-1]) for i,j in zip(np.where(d==1)[0],np.where(d==-1)[0])]
def head(t,s,cap):
    fig.text(.04,.925,t,fontproperties=fp('bold',42),color=INK,va='center')
    fig.text(.04,.865,s,fontproperties=fp('reg',27),color=SOFT,va='center')
    fig.text(.5,.055,cap,fontproperties=fp('bold',31),color=INK,ha='center',va='center')
def panel(xl,yl):
    a=fig.add_axes([.085,.17,.52,.62]);b=fig.add_axes([.68,.17,.28,.62],sharey=a)
    for q in(a,b):
        for s in('top','right','bottom'):q.spines[s].set_visible(False)
        q.spines['left'].set_color(AX);q.tick_params(colors=SOFT,length=0,pad=8);q.set_xticks([])
    a.set(xlim=xl,ylim=yl);b.set_xlim(0,1);b.tick_params(labelleft=False)
    return a,b
def ticks(a,v,l=None):
    a.set_yticks(v,l or [str(x).replace('-','\u2212') for x in v])
    for t in a.get_yticklabels():t.set_fontproperties(fp('reg',22))
def titles(n,pieces,color=INK):
    fig.text(.68,.815,'Pieces:',fontproperties=fp('reg',27),color=SOFT);fig.text(.755,.815,pieces,fontproperties=fp('bold',34) if pieces!='\u221e' else fm.FontProperties(family='DejaVu Sans',weight='bold',size=36),color=color)
def build(t):
    head('Build a function','Pick five heights, then join them with straight lines',
         'Two valleys with a hill between them' if t>4.6 else '')
    a=fig.add_axes([.07,.17,.89,.62]);a.set(xlim=(-.25,4.25),ylim=(-.55,3.6));a.set_xticks([])
    for s in('top','right','bottom'):a.spines[s].set_visible(False)
    a.spines['left'].set_color(AX);a.tick_params(colors=SOFT,length=0,pad=8);ticks(a,[0,1,2,3])
    e=4*ease((t-2.4)/2);m=XS<=e
    if t>2.4:a.plot(np.r_[XS[m],e],np.r_[FS[m],np.interp(e,KX,KY)],color=INK,lw=5,solid_joinstyle='round')
    for i in range(5):
        u=ease((t-.3-.4*i)/.3)
        if u>0:
            a.plot(KX[i],KY[i],'o',ms=20*u,color=INK,mec='white',mew=2)
            a.text(KX[i]+.09,KY[i]+(.2 if i in(0,2,4) else -.33),f'height {int(KY[i])}',fontproperties=fp('reg',24),color=SOFT,alpha=u,clip_on=False,ha='right' if i==4 else 'left')
KEY=[(0,-.45),(1.4,0),(3.4,0),(4.9,1),(6.9,1),(8.4,2),(10.8,2),(12.2,3.3),(14.6,3.3)]
def flood(t):
    lv=next((p[1]+(q[1]-p[1])*ease((t-p[0])/(q[0]-p[0])) for p,q in zip(KEY,KEY[1:]) if t<=q[0]),3.3)
    a,b=panel((-.1,4.1),(-.75,3.6));ticks(a,[0,1,2,3])
    R=runs(XS,FS<=lv+1e-6);n=len(R)
    cap=['','Level 0: the first valley appears','Level 1: a second valley appears','Two separate pieces','Level 2: the two pieces merge into one','No more changes, however high the water goes'][0 if t<1.4 else 1 if t<4.9 else 2 if t<7.2 else 3 if t<8.4 else 4 if t<11.2 else 5]
    head('Tame: finitely many changes','The blue strip marks the x values under water',cap)
    ch=(t>=1.4)+(t>=4.9)+(t>=8.4);titles(0,str(n))
    fig.text(.835,.815,f'Changes: {ch}',fontproperties=fp('reg',27),color=SOFT)
    w=FS<=lv;a.fill_between(XS,FS,lv,where=w,color=WATER,alpha=.22,lw=0)
    for q in(a,b):q.axhline(lv,color=WATER,lw=2.5)
    a.plot(XS,FS,color=INK,lw=5,solid_joinstyle='round')
    for l,r in R:a.plot([l-.012,r+.012],[-.55,-.55],color=WATER,lw=12,solid_capstyle='round')
    if lv>=0:
        b.plot([.3,.3],[0,lv],color=WATER,lw=12,solid_capstyle='butt');b.text(.36,.12,'born at 0',fontproperties=fp('reg',22),color=SOFT)
    if lv>=1:
        b.plot([.68,.68],[1,min(lv,2)],color=HOT,lw=12,solid_capstyle='butt');b.text(.74,1.1,'born at 1',fontproperties=fp('reg',22),color=SOFT)
        if ch==3:b.text(.74,1.78,'dies at 2',fontproperties=fp('reg',22),color=SOFT)
# local minima of sin(u)/u solve tan u = u
U=[]
for n in range(1,200):
    u=2*np.pi*n-np.pi/2
    for _ in range(50):u=2*np.pi*n-np.pi+ (np.arctan(u))
    U.append(u)
MIN=np.sin(U)/np.array(U)
def wild(t):
    h=.27*(.0022/.27)**(min(1,max(0,(t-3)/15))) ;W=min(.36,3*h)
    done=t>=19.6;lv=-h*(1-ease((t-18.2)/1.4))
    a,b=panel((0,W),(-.8*W,.7*W))
    u0,u1=1/W,1/np.sqrt(3*W/(832*2*np.pi));uu=np.linspace(u0,max(u1,u0+1),12000);x=1/uu[::-1];f=x*np.sin(1/x)
    edge=x[0];n=0 if done else int((MIN<=lv).sum()) if lv<-.01 else int((1/-lv+np.pi/2)/(2*np.pi))
    if t<3:cap='Every valley is shallower than the one to its right'
    elif t<8:cap='Each new valley under water is a new piece'
    elif not done:cap='Zoom in as the water nears 0: there are always more valleys'
    else:cap='At level 0 there are infinitely many pieces'
    head('Not tame: infinitely many changes','The function x\u00b7sin(1/x), close to x = 0',cap)
    titles(0,'\u221e' if done else str(n),HOT if done else INK)
    fig.text(.835,.815,'Changes:' if done else f'Changes: {n}',fontproperties=fp('reg',27),color=SOFT)
    if done:fig.text(.935,.815,'\u221e',fontproperties=fm.FontProperties(family='DejaVu Sans',size=30),color=SOFT)
    d=lambda v:f'{v:.3f}' if v<.05 else f'{v:.2f}'
    ticks(a,[lv,0] if lv<-.35*h else [0],['\u2212'+d(-lv),'0'] if lv<-.35*h else ['0'])
    show=ease(t/2)
    a.fill([0,edge,edge],[0,edge,-edge],color=INK,lw=0,alpha=1 if show>.98 else 0)
    m=x>=W*(1-show);a.plot(x[m],f[m],color=INK,lw=3.2 if W>.05 else 2)
    a.axhline(0,color=AX,lw=1.5,zorder=0)
    if t>=2.4:
        a.fill_between(x,f,lv,where=f<=lv,color=WATER,alpha=.35,lw=0)
        for q in(a,b):q.axhline(lv,color=WATER,lw=2.5)
        for l,r in runs(x,f<=lv):a.plot([l,r],[-.7*W]*2,color=WATER,lw=12,solid_capstyle='butt')
        for i in range(199 if done else min(n,199)):b.plot([1-.93*.93**i]*2,[max(MIN[i],-.8*W),lv],color=WATER if i%2==0 else HOT,lw=max(1.2,10*.93**i),solid_capstyle='butt')
def recap(t):
    fig.text(.5,.9,'How often does the topology change?',fontproperties=fp('bold',44),color=INK,ha='center',va='center')
    for x0,ti,s,k in((.07,'Tame','3 changes, never more than 2 pieces',0),(.55,'Not tame','Changes pile up without end at level 0',1)):
        a=fig.add_axes([x0,.3,.38,.45]);a.axis('off')
        if k:
            u=np.linspace(1/.36,400,30000);x=1/u;a.plot(x,x*np.sin(u),color=INK,lw=2.5)
            for v in MIN[:60]:a.axhline(v,color=HOT,lw=1.6,alpha=.8,zorder=0)
            a.set(xlim=(0,.36),ylim=(-.25,.2))
        else:
            a.plot(XS,FS,color=INK,lw=4.5)
            for v in(0,1,2):a.axhline(v,color=HOT,lw=2,alpha=.8,zorder=0)
            a.set(xlim=(0,4),ylim=(-.3,3.2))
        fig.text(x0+.19,.225,ti,fontproperties=fp('bold',38),color=INK,ha='center',va='center')
        fig.text(x0+.19,.165,s,fontproperties=fp('reg',26),color=SOFT,ha='center',va='center')
    fig.text(.5,.07,'Orange lines: levels where a piece appears or merges',fontproperties=fp('reg',25),color=SOFT,ha='center',va='center')
SC=[(build,6),(flood,14.6),(wild,22),(recap,6)]
def frame(T):
    fig.clear()
    for f,d in SC:
        if T<d or f is recap:f(min(T,d));break
        T-=d
    fig.canvas.draw()
if __name__=='__main__':
    tot=sum(d for _,d in SC)
    out=sys.argv[1];tmp=out[:-4]+'.part.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgba','-s','1600x900','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',tmp],stdin=subprocess.PIPE)
    for i in range(int(tot*FPS)):
        frame(i/FPS);p.stdin.write(fig.canvas.buffer_rgba())
    p.stdin.close()
    if p.wait()==0:os.replace(tmp,out)
