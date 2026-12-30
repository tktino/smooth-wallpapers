"""Somebody Has To: one hill, one ball of light, one small person of felt. By day the sun is pushed up, by night the moon has its rest.
python3 make.py folder [tall] [wide]   All numbers are in the units of the tall picture; the wide one sees more of the same hill."""
import sys,math,numpy as np
from PIL import Image, ImageDraw
VIEWS=dict(tall=(1082,2342,1.,0.,0.),wide=(2200,1400,1.22,628-1190/1.22,874-712/1.22)); K=2; F4=np.float32
ease=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1)); hx=lambda c:np.array([int(c[i:i+2],16) for i in (1,3,5)],F4)/255
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(F4); srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.clip(v,1e-6,None)**(1/2.4)-.055); L=lambda c:lin(hx(c))
def blur(a,s):
    p=int(3*s)+1; q=np.pad(a,p,mode="edge"); h,w=q.shape; f=np.exp(-2*(math.pi*s)**2*(np.fft.fftfreq(h)[:,None]**2+np.fft.rfftfreq(w)[None]**2)); return np.fft.irfft2(np.fft.rfft2(q)*f,s=(h,w))[p:-p,p:-p].astype(F4)
def noise(h,w,s,seed):
    f=max(1,int(s/4)); a=blur(np.random.default_rng(seed).normal(0,1,(h//f+8,w//f+8)).astype(F4),s/f); a/=a.std(); return np.asarray(Image.fromarray(a).resize((w+8*f,h+8*f),Image.BICUBIC))[:h,:w]
R=121.; BX=628.
ridge=lambda x: 874+240*(1-1/(1+((np.asarray(x,float)-760)/900)**2))+3*np.sin(np.asarray(x)/90.)+1.6*np.sin(np.asarray(x)/31.+1)
STAND=13.; BY=float(ridge(BX))+STAND-R+5
P=dict(day=dict(top="#184557",mid="#2F6F7D",low="#C98F62",sun=("#FFF6D2","#FFD268","#F58A24","#D2541A"),glow=(1.,.60,.24),lit="#E3C860",grass="#437A3C",deep="#245233",ink="#2B3354",power=1.0),
       night=dict(top="#0A1026",mid="#121C3C",low="#2B3C66",sun=("#FBF7E6","#EFEBDA","#D5DAE0","#B4C1D8"),glow=(.60,.72,1.),lit="#A9C0D6",grass="#223C52",deep="#091424",ink="#222B4A",power=.62))
def ball(night,p,K):
    n=int(2*(R+4)*K); y,x=(np.mgrid[0:n,0:n]+.5)/K-(R+4); r=np.hypot(x,y)/R; z=np.sqrt(np.clip(1-r*r,0,1)); a=np.clip((1-r)*R*K+.5,0,1); q=[noise(n,n,s*K,3+i) for i,s in enumerate((34,13,5,2) if night else (58,30,5,2))]; c=[lin(hx(v)) for v in p["sun"]]
    u=np.clip((1-z)*1.12-.05+(.080*q[0]+.040*q[1] if not night else .02*q[2]),0,1)[...,None]; C=np.where(u<.35,c[0]+(c[1]-c[0])*(u/.35),np.where(u<.75,c[1]+(c[2]-c[1])*((u-.35)/.40),c[2]+(c[3]-c[2])*((u-.75)/.25)))
    if night:
        lon=np.arctan2(x/R,z+1e-3); g=np.random.default_rng(12); sea=ease((noise(n,n,27*K,31)+.75*noise(n,n,9*K,32)+.35*noise(n,n,3*K,33)+.1)/2.4); C=C*(1-.42*sea*(.5+.5*z)+.035*q[2]*z+.03*q[3]*z)[...,None]*np.array([1.,1.01,1.03])
        for _ in range(70):
            t,f=g.uniform(0,6.28),math.sqrt(g.uniform(0,.88)); cx,cy=math.cos(t)*f,math.sin(t)*f; m=math.sqrt(1-f*f); s=g.uniform(.012,.045)*(1 if _>4 else 1.7); ux,uy=(cx/f,cy/f); du=((x/R-cx)*ux+(y/R-cy)*uy)/max(m,.25); dv=-(x/R-cx)*uy+(y/R-cy)*ux; d=np.hypot(du,dv)/s; C=C*(1-.11*np.exp(-(d/.75)**2)+.10*np.exp(-((d-1.)/.30)**2)*(du<0))[...,None]
    else: C=C*(1+.015*q[3])[...,None]
    return C.astype(F4),a.astype(F4)
def person(night,p):
    """Round limbs, one ink. Each limb a rod with its own height, so the light of the ball runs along it."""
    n=300; k=4; y,x=(np.mgrid[0:n*k,0:n*k]+.5)/k; y,x=y.astype(F4),x.astype(F4); Z=np.full_like(x,-99.); NX=np.zeros_like(x); NY=np.zeros_like(x); who=np.zeros(x.shape,np.uint8)
    def rod(a,b,ra,rb,z=0.,w=1):
        d=np.array(b,float)-a; l=d@d+1e-6; t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/l,0,1); r=ra+(rb-ra)*t; ex,ey=x-a[0]-t*d[0],y-a[1]-t*d[1]; q=r*r-ex*ex-ey*ey; h=np.sqrt(np.clip(q,0,None))+z; on=(q>0)&(h>Z); Z[on]=h[on]; NX[on]=(ex/r)[on]; NY[on]=(ey/r)[on]; who[on]=w
    def bend(P,ra,rb,z=0.,w=1):
        P=np.array(P,float); t=np.linspace(0,1,13)[:,None]; Q=(1-t)**2*P[0]+2*t*(1-t)*P[1]+t*t*P[2]; r=np.linspace(ra,rb,13); [rod(Q[i],Q[i+1],r[i],r[i+1],z,w) for i in range(12)]
    if not night:            # both feet on the grass, the whole body leaning into it, head up
        bend([(134,190),(104,222),(74,253)],9.2,6.6,-6); rod((74,254),(89,256),6.4,5.4,-6)                          # the far leg, stretched
        bend([(136,190),(182,206),(158,247)],9.6,7.,4); rod((157,248),(174,248),6.6,5.6,4)                              # the near one, bent under the load
        bend([(134,189),(148,158),(182,140)],11.,12.,0)
        bend([(184,138),(204,138),(222,121)],6.6,5.4,-5); bend([(182,143),(202,168),(222,157)],7.,5.8,6); rod((224,126),(222.5,111),5.6,4.8,-5); rod((225.5,163),(224.5,147),6.,5.2,6)
        rod((200,108),(201,107),17,17,2); bend([(178,132),(188,137),(203,128)],6.8,6.2,8,2); bend([(178,132),(148,112),(116,122)],5.8,4.2,3,2); bend([(178,134),(150,132),(126,147)],5.2,3.6,2,2)
    else:                    # sitting, leaning back on the moon, one hand on the knee, one in the lap
        bend([(168,234),(196,212),(190,176)],11.5,11.,0); bend([(170,234),(146,176),(122,198)],8.6,7.2,-6); rod((122,198),(108,240),7,6.2,-6); rod((108,241),(93,241),6.,5.2,-6); bend([(168,237),(130,226),(100,231)],8.8,7.,5); rod((100,231),(64,239),7.,6.,5); rod((62,238),(58,224),6.,5.2,5)
        rod((183,146),(184,145),17,17,2); bend([(192,182),(206,214),(170,222)],6.4,5.4,8); rod((170,222),(160,221),5.4,4.8,8); bend([(186,180),(160,206),(127,193)],6.4,5.2,7); rod((127,193),(117,196),5.2,4.4,7); bend([(178,166),(188,172),(201,167)],6.6,6.,8,2); bend([(182,170),(166,190),(170,210)],5.6,4.2,9,2)
    M=n*k; a=(Z>-90).astype(F4); fib=.55*noise(M,M,1.0*k,21)+.45*noise(M,M,.42*k,22); lump=noise(M,M,5.*k,23); gy,gx=np.gradient(fib); NX=NX+.16*gx/gx.std()*a; NY=NY+.16*gy/gy.std()*a; q=np.sqrt(np.maximum(NX**2+NY**2,1)); NX,NY=NX/q,NY/q; nz=np.sqrt(np.clip(1-NX**2-NY**2,0,1)); near=1/(1+((x-(300 if not night else 235))/150.)**2)
    lit=np.clip(NX*(.95 if not night else .25)-NY*.10+nz*(-.18 if not night else -.42)+(.26 if not night else .52)*(1-nz),0,1)**1.4*near; edge=(1-nz)**1.6; lit=lit+(1.05*ease((NX-.05)/.75)*edge*near if not night else .50*edge*ease((NX*.6-NY*.7+.55)/.9)); sky=np.clip(-NY*.7+nz*.35,0,1); lit=lit+(0 if night else 1)*.22*ease((x-200)/26.)*(.35+.65*np.clip(NX*.6+nz*.5,0,1))*(who==1)
    red=(who==2)[...,None]; ink=np.where(red,L("#D8432F"),L(p["ink"]))*(1+.17*fib+.07*lump).clip(.4,1.7)[...,None]; g=np.array(p["glow"],F4); C=ink*(.50+.85*sky)[...,None]+lit[...,None]*g*np.where(red,np.array([1.,.24,.14]),np.array([.80,.58,.44]) if not night else np.array([.62,.62,.62]))*2.0*(1+.16*fib).clip(.4,1.7)[...,None]
    soft=blur(a,1.5*k); Ce=np.stack([blur(C[...,i]*a,1.5*k) for i in range(3)],-1)/np.maximum(soft,1e-3)[...,None]; C=np.where((a>0)[...,None],C,Ce*1.15); A=np.clip((soft+.105*(noise(M,M,.55*k,24)+.7*noise(M,M,1.6*k,25))-.36)/.24,0,1)*ease((soft-.04)/.10); return (C*A[...,None]).astype(F4),A.astype(F4)
SIZE=.715                                                                                   # of the person: 1 is 180 dots
def paint(view,name):
    W,H,uu,ox,oy=VIEWS[view]; night=name=="night"; p=P[name]; h,w=H*2,W*2; K=2*uu; ALL=np.zeros((h,w),F4); y,x=(np.mgrid[0:h,0:w]+.5)/K; x=x+ox; y=y+oy; y,x=y.astype(F4),x.astype(F4); g=np.array(p["glow"],F4); rd=ridge(np.arange(w)/K+.25+ox).astype(F4); d=np.hypot(x-BX,y-BY)
    # ---- the sky: deep above, light only round the ball
    t=y/2342; C=L(p["top"])+(L(p["mid"])-L(p["top"]))*ease((t-.10)/.22)[...,None]; C=C+(L(p["low"])-C)*(ease((t-.27)/.15)*(.62 if not night else .75))[...,None]; gate=ease((y-568)/300.)**.8; dd=np.clip(np.hypot((x-BX)*.86,y-BY)-R,0,None)*1.1; hal=(1.0*np.exp(-dd/38)+.62*np.exp(-dd/100)+.26*np.exp(-dd/250))*gate*p["power"]
    air=noise(h,w,46*K,5)*.5+noise(h,w,17*K,6)*.3; streak=np.asarray(Image.fromarray(noise(h,w//7,9*K,8)).resize((w,h),Image.BICUBIC)); C=C*(1+.035*air+.05*streak*ease((t-.2)/.1))[...,None]; C=C+(hal*(1+.05*streak))[...,None]*g*(.80 if not night else .46); C=np.clip(C,0,1.2)
    # ---- the grass, blade by blade, from the ridge to the front; the ball and the person stand in it
    G=np.random.default_rng(4); land=y>rd[None]; dg=(y-rd[None]); eg=dg*2.4; Ig=np.exp(-np.sqrt(((x-BX)/170.)**2+((eg-STAND*2.4)/165.)**2)*1.35)*1.25+.17*np.exp(-np.sqrt(((x-BX)/520.)**2+(eg/520.)**2)*1.5); fg=ease(dg/(520. if view=='tall' else 300.))[...,None]; und=(L(p['grass'])*(1-fg)+L(p['deep'])*fg)*(.62 if night else .80)+(L(p['lit'])*g*.62)*(Ig*p['power'])[...,None]; C=np.where(land[...,None],und,C); im=Image.fromarray(np.uint8(np.clip(srgb(C),0,1)*255+.5)); dr=ImageDraw.Draw(im,"RGBA"); bot=oy+H/uu; N=round(230000*(W/uu/1082)*((bot-838)/1504)**.588); X=G.uniform(ox-20,ox+W/uu+20,N); D=-1+G.uniform(0,1,N)**1.7*(bot-838); n2=1300; X2=BX+118*np.clip(G.normal(0,.52,n2),-1.4,1.4); D2=STAND+G.uniform(-1,13 if not night else 6,n2); extra=np.r_[np.zeros(N,bool),np.ones(n2,bool)]; X,D=np.r_[X,X2],np.r_[D,D2]; N+=n2; extra=extra[np.argsort(D)]; O=np.argsort(D); X,D=X[O],D[O]; Y=ridge(X)+D
    deep=D*2.4; r2=((X-BX)/170.)**2+((deep-STAND*2.4)/165.)**2; I=np.exp(-np.sqrt(r2)*1.35)*1.25+.17*np.exp(-np.sqrt(((X-BX)/520.)**2+(deep/520.)**2)*1.5)
    # shadows: of the person, long, away from the ball, softer as it goes; of the ball itself only right under it
    fx=(BX-R-26) if not night else BX-52; fy=STAND*2.4+(2 if not night else 20); far=(fx-X); wide=10+np.clip(far,0,None)*.13; line=(deep-fy)-(np.clip(far,0,None)*.20 if not night else np.clip(far,0,None)*.75); sh=np.exp(-(line/wide)**2)*ease((far+12)/16)*(1-ease((far-190)/260)); I=I*(1-.86*sh)
    track=np.exp(-((deep-STAND*2.4-np.clip(BX-X,0,None)**1.25*.10)/(26+.10*np.clip(BX-X,0,None)))**2)*ease((BX-60-X)/60)*(1-ease((BX-X-250)/420))                          # where the ball has rolled the grass lies flat
    calm=1-.72*ease((D-(330 if view=='tall' else 95))/(260. if view=='tall' else 130.)); lit,mid,low=L(p["lit"]),L(p["grass"]),L(p["deep"]); front=ease(D/(520. if view=='tall' else 300.)); base=mid*(1-front)[:,None]+low*front[:,None]; pat=.5+.5*np.sin(X/140.+D/75.+1.4*np.sin(X/310.-D/160.)); vary=G.uniform(.55,1.30,N)*(1+.16*np.sin(X/23.+2*np.sin(D/14.)))*(1+.14*np.sin(X/61.-D/27.)); tuft=1+.55*(np.sin(X/37.+1.7*np.sin(D/21.))>.55)*G.uniform(0,1,N); col=base*(((.72+.34*pat)*vary if night else (1+(.12*pat-.08)*calm)*(1+(vary-1)*.46*calm)))[:,None]+(lit*g*1.15)*(I*p["power"]*1.25*G.uniform(.55,1.35,N))[:,None]; hgt=(5.5+D*.030+3*G.uniform(0,1,N))*(1-.55*track)*tuft; col=col*(1+.75*track*np.minimum(I*3,1))[:,None]; rim=(D<4); col[rim]+=(g*lit)[None]*(np.exp(-np.abs(X[rim]-BX)/230.)*.55*p["power"])[:,None]
    lean=G.normal(.10,.30,N)+.10*np.sin(X/85.); wd=1.+D*.0022
    dx=(X-BX)/80.; k_=extra; m_=k_.sum(); e_=np.abs(dx[k_]); hgt[k_]=(7+15*ease(e_/.9)*(1-.75*ease((e_-.95)/.75)))*G.uniform(.45,1.30,m_); lean[k_]=G.normal(0,.22,m_)+.30*np.clip(dx[k_],-1,1); wd[k_]=1.05; col[k_]=(mid*1.05)*G.uniform(.55,1.2,m_)[:,None]+(lit*g)*(G.uniform(.05,.62,m_)*(1. if not night else .55))[:,None]          # what stands before the ball, pushed aside by it
    B_=np.uint8(np.clip(srgb(np.clip(col,0,1)),0,1)*255+.5)
    def blades(a,b,dr):
        for i in range(a,b):
            l=hgt[i]; q=lean[i]; x0,y0=X[i],Y[i]; w0=wd[i]*.8; x0-=ox; y0-=oy; dr.polygon([((x0-w0)*K,y0*K),((x0-w0*.6+q*l*.35)*K,(y0-l*.55)*K),((x0+q*l)*K,(y0-l)*K),((x0+w0*.6+q*l*.35)*K,(y0-l*.55)*K),((x0+w0)*K,y0*K)],fill=(*B_[i].tolist(),255))
    def lay(im,C,A,x0,y0):
        x0-=round(ox*K); y0-=round(oy*K); ALL[y0:y0+len(A),x0:x0+A.shape[1]]=np.maximum(ALL[y0:y0+len(A),x0:x0+A.shape[1]],A)
        a=np.asarray(im,F4)/255; h_,w_=A.shape; v=lin(a[y0:y0+h_,x0:x0+w_]); a=a.copy(); a[y0:y0+h_,x0:x0+w_]=np.clip(srgb(np.clip(v*(1-A[...,None])+C,0,1)),0,1); return Image.fromarray(np.uint8(a*255+.5))
    i1=int(np.searchsorted(D,STAND-2)); blades(0,i1,dr); bc,ba=ball(night,p,K); im=lay(im,bc*ba[...,None],ba,round((BX-R-4)*K),round((BY-R-4)*K))
    i2=int(np.searchsorted(D,STAND+(0 if not night else 7))); blades(i1,i2,ImageDraw.Draw(im,"RGBA"))
    pc,pa=person(night,p); z=round(300*K*SIZE); f=lambda v: np.asarray(Image.fromarray(v).resize((z,z),Image.LANCZOS)); pc=np.dstack([f(pc[...,i]) for i in range(3)]).clip(0,None); pa=f(pa).clip(0,1)
    hand=(229,140) if not night else (196,170); at=(0,0) if not night else (BX-24,float(ridge(BX-24))+STAND+11-(250-170)*SIZE)
    if not night: fy_=float(ridge(BX-R-46))+STAND+1-(250-140)*SIZE; at=(BX-math.sqrt(R*R-min(R*R-1,(fy_-BY)**2))+2.5,fy_)
    im=lay(im,pc,pa,round((at[0]-hand[0]*SIZE)*K),round((at[1]-hand[1]*SIZE)*K)); blades(i2,N,ImageDraw.Draw(im,"RGBA"))
    # ---- light spreads a little, also over the grass in front
    a=lin(np.asarray(im,F4)/255); core=np.where((np.hypot(x-BX,y-BY)<R)[...,None],a,0); s=6; sm=np.stack([np.asarray(Image.fromarray(core[...,i]).resize((w//s,h//s),Image.BOX)) for i in range(3)],-1); bl=sum(np.stack([blur(sm[...,i],q*K/s) for i in range(3)],-1)*m for q,m in ((10,.30),(34,.30))); bl=np.stack([np.asarray(Image.fromarray(bl[...,i]).resize((w,h),Image.BICUBIC)) for i in range(3)],-1); a=a+bl*(gate*p["power"]*np.where(d<R,.25,1))[...,None]
    out=np.clip(srgb(np.clip(a,0,1)),0,1); out=np.asarray(Image.fromarray(np.uint8(out*255+.5)).resize((W,H),Image.LANCZOS),F4); al=np.asarray(Image.fromarray(ALL).resize((W,H),Image.BOX),F4).clip(0,1); return out,al,(rd.reshape(-1,2).mean(1)-oy)*uu
def white(im,a,b,x0=.08,x1=.92):
    """How white stands on the rows from a to b, at the least; one dot in a thousand is let go."""
    v=im[round(a*len(im)):round(b*len(im)),round(x0*im.shape[1]):round(x1*im.shape[1])]/255; return 1.05/(np.percentile(lin(v)@np.array([.2126,.7152,.0722]),99.9)+.05)
PEAK=dict(tall=.246,wide=.262)
def job(a):
    folder,n,i=a; im,al,rd=paint(n,"day" if i==1 else "night"); h,w=al.shape; peak=PEAK[n]; yy=np.nonzero((al>.5).any(1))[0]; e=min(h,int((peak+.27)*h)); fade=1-np.clip((np.arange(e)-(e-.05*h))/(.05*h-2),0,1)
    print(n,i,"crown %.4f, lowest %.4f, peak %.3f | white behind the clock at least %.2f, behind the names %.2f"%(yy.min()/h,yy.max()/h,peak,white(im,.03,peak),white(im,.69,.88)),flush=True)
    q=np.uint8((im+np.random.default_rng(2).normal(0,1.5,(h,w,1))).clip(0,255)+.5); Image.fromarray(q).save(f"{folder}/{n}-{i}.webp",quality=93,method=6); Image.fromarray(np.dstack([q[:e],np.uint8(np.clip(al[:e]*fade[:,None],0,1)*255+.5)])).save(f"{folder}/front-{n}-{i}.webp",quality=92,method=6)
    if i==1: y=np.arange(h)[:,None]; d=np.where(y>rd[None],.14+.24*ease((y-rd[None])/(.6*h)),.05); d=d*(1-al)+.62*al; Image.fromarray(np.uint8(d*255)).resize((207,448) if n=="tall" else (448,285),Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp",quality=90,method=6)
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as q: list(q.map(job,[(sys.argv[1],n,i) for n in ([v for v in sys.argv[2:] if v in VIEWS] or list(VIEWS)) for i in (1,3)]))
