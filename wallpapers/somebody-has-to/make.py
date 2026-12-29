"""Somebody Has To, a sketch: one hill, one ball of light, one small person. python3 make.py -> hill-day.png, hill-night.png"""
import sys,math,numpy as np
from PIL import Image, ImageDraw
import pathlib; S=str(pathlib.Path(__file__).resolve().parent)+"/"; W,H=1082,2342; K=2; F4=np.float32
ease=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1)); hx=lambda c:np.array([int(c[i:i+2],16) for i in (1,3,5)],F4)/255
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(F4); srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.clip(v,1e-6,None)**(1/2.4)-.055); L=lambda c:lin(hx(c))
def blur(a,s):
    p=int(3*s)+1; q=np.pad(a,p,mode="edge"); h,w=q.shape; f=np.exp(-2*(math.pi*s)**2*(np.fft.fftfreq(h)[:,None]**2+np.fft.rfftfreq(w)[None]**2)); return np.fft.irfft2(np.fft.rfft2(q)*f,s=(h,w))[p:-p,p:-p].astype(F4)
def noise(h,w,s,seed):
    f=max(1,int(s/4)); a=blur(np.random.default_rng(seed).normal(0,1,(h//f+8,w//f+8)).astype(F4),s/f); a/=a.std(); return np.asarray(Image.fromarray(a).resize((w+8*f,h+8*f),Image.BICUBIC))[:h,:w]
R=121.; BX=628.
ridge=lambda x: 968-96*np.sin(np.clip((np.asarray(x,float)+190)/1720,0,1)*math.pi)**1.25+3*np.sin(np.asarray(x)/90.)+1.6*np.sin(np.asarray(x)/31.+1)
STAND=13.; BY=float(ridge(BX))+STAND-R+5
P=dict(day=dict(top="#184557",mid="#2F6F7D",low="#C98F62",sun=("#FFF6D2","#FFD268","#F58A24","#D2541A"),glow=(1.,.60,.24),lit="#E3C860",grass="#5C8A3E",deep="#37703F",ink="#141A2B",power=1.0),
       night=dict(top="#0A1026",mid="#121C3C",low="#2B3C66",sun=("#FBF7E6","#EFEBDA","#D5DAE0","#B4C1D8"),glow=(.60,.72,1.),lit="#A9C0D6",grass="#223C52",deep="#091424",ink="#0B1020",power=.62))
def ball(night,p):
    n=int(2*(R+4)*K); y,x=(np.mgrid[0:n,0:n]+.5)/K-(R+4); r=np.hypot(x,y)/R; z=np.sqrt(np.clip(1-r*r,0,1)); a=np.clip((1-r)*R*K+.5,0,1); q=[noise(n,n,s*K,3+i) for i,s in enumerate((34,13,5,2))]; c=[lin(hx(v)) for v in p["sun"]]
    u=np.clip((1-z)*1.05+(.10*q[0]+.06*q[1]+.03*q[2] if not night else .02*q[2]),0,1)[...,None]; C=np.where(u<.35,c[0]+(c[1]-c[0])*(u/.35),np.where(u<.75,c[1]+(c[2]-c[1])*((u-.35)/.40),c[2]+(c[3]-c[2])*((u-.75)/.25)))
    if night:
        lon=np.arctan2(x/R,z+1e-3); g=np.random.default_rng(12); sea=ease((noise(n,n,27*K,31)+.75*noise(n,n,9*K,32)+.35*noise(n,n,3*K,33)+.1)/2.4); C=C*(1-.42*sea*(.5+.5*z)+.035*q[2]*z+.03*q[3]*z)[...,None]*np.array([1.,1.01,1.03])
        for _ in range(70):
            t,f=g.uniform(0,6.28),math.sqrt(g.uniform(0,.88)); cx,cy=math.cos(t)*f,math.sin(t)*f; m=math.sqrt(1-f*f); s=g.uniform(.012,.045)*(1 if _>4 else 1.7); ux,uy=(cx/f,cy/f); du=((x/R-cx)*ux+(y/R-cy)*uy)/max(m,.25); dv=-(x/R-cx)*uy+(y/R-cy)*ux; d=np.hypot(du,dv)/s; C=C*(1-.11*np.exp(-(d/.75)**2)+.10*np.exp(-((d-1.)/.30)**2)*(du<0))[...,None]
    else: C=C*(1+.05*q[1]*z+.05*q[3]*.6)[...,None]
    return C.astype(F4),a.astype(F4)
def person(night,p):
    """Round limbs, one ink. Each limb a rod with its own height, so the light of the ball runs along it."""
    n=300; k=4; y,x=(np.mgrid[0:n*k,0:n*k]+.5)/k; y,x=y.astype(F4),x.astype(F4); Z=np.full_like(x,-99.); NX=np.zeros_like(x); NY=np.zeros_like(x); who=np.zeros(x.shape,np.uint8)
    def rod(a,b,ra,rb,z=0.,w=1):
        d=np.array(b,float)-a; l=d@d+1e-6; t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/l,0,1); r=ra+(rb-ra)*t; ex,ey=x-a[0]-t*d[0],y-a[1]-t*d[1]; q=r*r-ex*ex-ey*ey; h=np.sqrt(np.clip(q,0,None))+z; on=(q>0)&(h>Z); Z[on]=h[on]; NX[on]=(ex/r)[on]; NY[on]=(ey/r)[on]; who[on]=w
    def bend(P,ra,rb,z=0.,w=1):
        P=np.array(P,float); t=np.linspace(0,1,13)[:,None]; Q=(1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2]; r=np.linspace(ra,rb,13); [rod(Q[i],Q[i+1],r[i],r[i+1],z,w) for i in range(12)]
    if not night:            # feet at y 250; pushing with a spring in the step, one leg swinging up behind
        bend([(146,186),(120,214),(92,196)],8,6,-6); rod((92,196),(80,190),6.4,5,-6)                                   # the far leg, lifted
        bend([(150,186),(176,210),(154,243)],8.6,6.4,4); rod((154,244),(169,246),6.2,5.4,4)
        bend([(148,184),(156,158),(176,134)],10.5,11.5,0)                                                              # the back, one long curve
        bend([(178,136),(200,146),(222,128)],6.2,5.,-5); bend([(176,138),(202,158),(225,150)],6.6,5.4,6); rod((222,128),(226,122),5,4.4,-5); rod((225,150),(230,145),5.4,4.8,6)
        rod((190,106),(191.5,105),17,17,2); bend([(170,128),(180,132),(193,124)],6.6,6.,8,2); bend([(170,128),(140,112),(112,124)],5.6,4.2,3,2); bend([(170,130),(146,130),(124,146)],5.,3.6,2,2)
    else:                    # sitting, leaning back on the moon, hands behind the head, one knee up
        bend([(168,234),(196,212),(190,176)],11.5,11.,0); bend([(170,234),(146,176),(122,198)],8.6,7.2,-6); rod((122,198),(108,240),7,6.2,-6); rod((108,241),(93,241),6.,5.2,-6); bend([(168,237),(130,226),(100,231)],8.8,7.,5); rod((100,231),(64,239),7.,6.,5); rod((62,238),(58,224),6.,5.2,5)
        rod((183,146),(184,145),17,17,2); bend([(192,178),(236,166),(203,144)],6.4,5.2,-6); bend([(188,180),(214,196),(205,152)],6.4,5.,3); bend([(178,166),(188,172),(201,167)],6.6,6.,8,2); bend([(182,170),(166,190),(170,210)],5.6,4.2,9,2)
    nz=np.sqrt(np.clip(1-NX**2-NY**2,0,1)); a=(Z>-90).astype(F4); lx=np.where(x>0,1,1)*.86; near=1/(1+((x-(300 if not night else 235))/150.)**2)
    lit=np.clip(NX*(.95 if not night else .25)+NY*(-.10)+nz*(-.18 if not night else -.42)+(.26 if not night else .52)*(1-nz),0,1)**1.4*near; sky=np.clip(-NY*.7+nz*.35,0,1); ink=np.where((who==2)[...,None],L("#D8432F"),L(p["ink"])); g=np.array(p["glow"],F4)
    C=ink*(.55+.9*sky)[...,None]+lit[...,None]*g*np.where((who==2)[...,None],np.array([1.,.22,.12]),np.array([.80,.55,.40]) if not night else np.array([.62,.62,.62]))*2.1; f=lambda v: np.asarray(Image.fromarray(v.astype(F4)).resize((n*K//1,n*K//1),Image.BOX if k%K==0 else Image.LANCZOS)); A=f(a); return np.dstack([f(C[...,i]*a) for i in range(3)]),A
SIZE=.62                                                                                   # of the person: 1 is 180 dots
def paint(name):
    night=name=="night"; p=P[name]; h,w=H*K,W*K; y,x=(np.mgrid[0:h,0:w]+.5)/K; y,x=y.astype(F4),x.astype(F4); g=np.array(p["glow"],F4); rd=ridge(np.arange(w)/K+.25).astype(F4); d=np.hypot(x-BX,y-BY)
    # ---- the sky: deep above, light only round the ball
    t=y/H; C=L(p["top"])+(L(p["mid"])-L(p["top"]))*ease((t-.10)/.22)[...,None]; C=C+(L(p["low"])-C)*(ease((t-.27)/.15)*(.62 if not night else .75))[...,None]; gate=ease((y-530)/330.)**.8; dd=np.clip(np.hypot((x-BX)*.86,y-BY)-R,0,None)*1.1; hal=(1.0*np.exp(-dd/38)+.62*np.exp(-dd/100)+.26*np.exp(-dd/250))*gate*p["power"]
    air=noise(h,w,46*K,5)*.5+noise(h,w,17*K,6)*.3; streak=np.asarray(Image.fromarray(noise(h,w//7,9*K,8)).resize((w,h),Image.BICUBIC)); C=C*(1+.035*air+.05*streak*ease((t-.2)/.1))[...,None]; C=C+(hal*(1+.05*streak))[...,None]*g*(.80 if not night else .46); C=np.clip(C,0,1.2)
    # ---- the grass, blade by blade, from the ridge to the front; the ball and the person stand in it
    G=np.random.default_rng(4); land=y>rd[None]; dg=(y-rd[None]); eg=dg*2.4; Ig=np.exp(-np.sqrt(((x-BX)/205.)**2+((eg-STAND*2.4)/215.)**2)*1.35)*1.25+.32*np.exp(-np.sqrt(((x-BX)/520.)**2+(eg/520.)**2)*1.5); fg=ease(dg/520.)[...,None]; und=(L(p['grass'])*(1-fg)+L(p['deep'])*fg)*(.62 if night else .80)+(L(p['lit'])*g*.62)*(Ig*p['power'])[...,None]; C=np.where(land[...,None],und,C); im=Image.fromarray(np.uint8(np.clip(srgb(C),0,1)*255+.5)); dr=ImageDraw.Draw(im,"RGBA"); N=230000; u=G.uniform(0,1,N)**1.7; X=G.uniform(-20,W+20,N); D=-1+u*(H-868+30); O=np.argsort(D); X,D=X[O],D[O]; Y=ridge(X)+D
    deep=D*2.4; r2=((X-BX)/205.)**2+((deep-STAND*2.4)/215.)**2; I=np.exp(-np.sqrt(r2)*1.35)*1.25+.32*np.exp(-np.sqrt(((X-BX)/520.)**2+(deep/520.)**2)*1.5)
    # shadows: of the person, long, away from the ball, softer as it goes; of the ball itself only right under it
    fx=(BX-R-26) if not night else BX-52; fy=STAND*2.4+(2 if not night else 20); far=(fx-X); wide=9+np.clip(far,0,None)*.13; line=(deep-fy)-(np.clip(far,0,None)*.20 if not night else np.clip(far,0,None)*.75); sh=np.exp(-(line/wide)**2)*ease((far+12)/16)*(1-ease((far-190)/260)); I=I*(1-.86*sh)
    track=np.exp(-((deep-STAND*2.4-np.clip(BX-X,0,None)**1.25*.10)/(26+.10*np.clip(BX-X,0,None)))**2)*ease((BX-60-X)/60)*(1-ease((BX-X-250)/420))                          # where the ball has rolled the grass lies flat
    lit,mid,low=L(p["lit"]),L(p["grass"]),L(p["deep"]); front=ease(D/520.); base=mid*(1-front)[:,None]+low*front[:,None]; pat=.5+.5*np.sin(X/140.+D/75.+1.4*np.sin(X/310.-D/160.)); vary=G.uniform(.55,1.30,N)*(1+.16*np.sin(X/23.+2*np.sin(D/14.)))*(1+.14*np.sin(X/61.-D/27.)); tuft=1+.55*(np.sin(X/37.+1.7*np.sin(D/21.))>.55)*G.uniform(0,1,N); col=base*(((.72+.34*pat)*vary if night else (.86+.20*pat)*(1+(vary-1)*.60)))[:,None]+(lit*g*1.15)*(I*p["power"]*1.25*G.uniform(.55,1.35,N))[:,None]; hgt=(5.5+D*.030+3*G.uniform(0,1,N))*(1-.55*track)*tuft; col=col*(1+.75*track*np.minimum(I*3,1))[:,None]; rim=(D<4); col[rim]+=(g*lit)[None]*(np.exp(-np.abs(X[rim]-BX)/230.)*.55*p["power"])[:,None]
    lean=G.normal(.10,.30,N)+.10*np.sin(X/85.); wd=1.+D*.0022
    B_=np.uint8(np.clip(srgb(np.clip(col,0,1)),0,1)*255+.5)
    def blades(a,b,dr):
        for i in range(a,b):
            l=hgt[i]; q=lean[i]; x0,y0=X[i],Y[i]; w0=wd[i]*.8; dr.polygon([((x0-w0)*K,y0*K),((x0-w0*.6+q*l*.35)*K,(y0-l*.55)*K),((x0+q*l)*K,(y0-l)*K),((x0+w0*.6+q*l*.35)*K,(y0-l*.55)*K),((x0+w0)*K,y0*K)],fill=(*B_[i].tolist(),255))
    def lay(im,C,A,x0,y0):
        a=np.asarray(im,F4)/255; h_,w_=A.shape; v=lin(a[y0:y0+h_,x0:x0+w_]); a=a.copy(); a[y0:y0+h_,x0:x0+w_]=np.clip(srgb(np.clip(v*(1-A[...,None])+C,0,1)),0,1); return Image.fromarray(np.uint8(a*255+.5))
    i1=int(np.searchsorted(D,STAND-2)); blades(0,i1,dr); bc,ba=ball(night,p); im=lay(im,bc*ba[...,None],ba,round((BX-R-4)*K),round((BY-R-4)*K))
    i2=int(np.searchsorted(D,STAND+(0 if not night else 7))); blades(i1,i2,ImageDraw.Draw(im,"RGBA"))
    pc,pa=person(night,p); z=round(300*K*SIZE); f=lambda v: np.asarray(Image.fromarray(v).resize((z,z),Image.LANCZOS)); pc=np.dstack([f(pc[...,i]) for i in range(3)]).clip(0,None); pa=f(pa).clip(0,1)
    hand=(228,136) if not night else (196,170); at=(BX-R*.965,BY+R*.12) if not night else (BX-24,float(ridge(BX-24))+STAND+11-(250-170)*SIZE)
    if not night: fy_=float(ridge(BX-R-40))+STAND+1-(250-136)*SIZE; at=(BX-math.sqrt(R*R-min(R*R-1,(fy_-BY)**2))-1.5,fy_)
    im=lay(im,pc,pa,round((at[0]-hand[0]*SIZE)*K),round((at[1]-hand[1]*SIZE)*K)); blades(i2,N,ImageDraw.Draw(im,"RGBA"))
    # ---- light spreads a little, also over the grass in front
    a=lin(np.asarray(im,F4)/255); core=np.where((np.hypot(x-BX,y-BY)<R)[...,None],a,0); s=6; sm=np.stack([np.asarray(Image.fromarray(core[...,i]).resize((w//s,h//s),Image.BOX)) for i in range(3)],-1); bl=sum(np.stack([blur(sm[...,i],q*K/s) for i in range(3)],-1)*m for q,m in ((10,.30),(34,.30))); bl=np.stack([np.asarray(Image.fromarray(bl[...,i]).resize((w,h),Image.BICUBIC)) for i in range(3)],-1); a=a+bl*(gate*p["power"]*np.where(d<R,.25,1))[...,None]
    out=np.clip(srgb(np.clip(a,0,1)),0,1); out=np.asarray(Image.fromarray(np.uint8(out*255+.5)).resize((W,H),Image.LANCZOS),F4); out+=np.random.default_rng(2).normal(0,1.7,(H,W,1)); Image.fromarray(np.uint8(np.clip(out,0,255)+.5)).save(S+f"hill-{name}.png")
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as q: list(q.map(paint,("day","night")))
    a=[Image.open(S+f"hill-{n}.png") for n in ("day","night")]; o=Image.new("RGB",(1090,1172)); [o.paste(q.resize((541,1171),1),(i*549,0)) for i,q in enumerate(a)]; o.save(S+"hill.png"); o=Image.new("RGB",(1300,1300)); [o.paste(q.crop((300,600,950,925)).resize((1300,650),1),(0,i*650)) for i,q in enumerate(a)]; o.save(S+"hill-near.png")
    for n,q in zip(("day","night"),a): v=lin(np.asarray(q,F4)/255)@np.array([.2126,.7152,.0722]); c=1.05/(v+.05); print(n,"clock %.2f names %.2f icons L %.3f"%(np.percentile(c[60:562,90:990],1),np.percentile(c[1600:1960],1),v[1440:1960].mean()))
