"""The Smallest Stone: a few big gray stones in the mist, wet and quiet. The smallest and blackest of them is a cat, curled up asleep. By night it has one eye open.
python3 make.py folder [near]        near: only the cat, large
Units are centimeters: x to the right, y up from the water, z toward us."""
import sys,math,numpy as np
np.seterr(all='ignore')
from PIL import Image, ImageDraw
F4=np.float32; A3=lambda *p: np.array(p,F4); ease=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1)); unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.clip(v,1e-7,None)**(1/2.4)-.055); L=lambda c:lin(np.array([int(c[i:i+2],16) for i in (1,3,5)],float)/255).astype(F4)
W,H,FO,HOR=1082,2342,2340.,135.; EYE=A3(0,110,260)
def spot(P): d=EYE[2]-P[...,2]; return np.stack([W/2+FO*P[...,0]/d,HOR+FO*(EYE[1]-P[...,1])/d],-1)
def rays(x,y): return unit(np.stack([(x-W/2)/FO,-(y-HOR)/FO,-np.ones_like(x)],-1).astype(F4))
_g=np.random.default_rng(11); _G=[(_g.normal(0,1,(24,3)).astype(F4),_g.uniform(0,6.28,24).astype(F4)) for _ in range(6)]
def waves(P,size,k=0):
    """A soft, smooth noise in space, about -1 to 1."""
    q,o=_G[k]; return np.sin((P/size)@q.T+o).mean(-1)*3.2
# ---- the two hours
SKY=dict(day=dict(top="#4B565F",glow="#B6B9B7",low="#39434B",deep="#2A333A",key=unit(A3(-.45,.80,-.42)),kc=A3(1.,.965,.90)*1.55,amb=A3(.80,.90,1.)*.62,warm="#8E8A84",cool="#7F8890",gl=1.),
         night=dict(top="#0C1220",glow="#3C4A60",low="#0A101B",deep="#050912",key=unit(A3(-.50,.74,-.46)),kc=A3(.72,.86,1.12)*.95,amb=A3(.42,.60,1.)*.105,warm="#8E8A84",cool="#7F8890",gl=.8))
def back(x,y,part):
    """Mist: dark enough for white digits above, a soft light behind the stones, quiet and dark below."""
    s=SKY[part]; x,y=np.asarray(x,F4),np.asarray(y,F4); P=np.stack([x/260,y/120,0*x+(1 if part=="day" else 3)],-1); n=waves(P,1.6,0)*.6+waves(P,.7,1)*.3
    t=L(s["top"]); g=L(s["glow"]); lo=L(s["low"]); de=L(s["deep"]); a=np.exp(-((x-600)/620)**2)*ease((y+46*n+.05*(x-541)-588)/265)*(1-ease((y+30*n-900)/330)); b=ease((y-820)/420); c=ease((y-1200)/900)
    base=t*(1-b)[...,None]+lo*b[...,None]; base=base*(1-c)[...,None]+de*c[...,None]; base=base*(1+.09*n*(1-c))[...,None]; return (base*(1-a[...,None])+g*a[...,None]).astype(F4)
# ---- stones: middle, half sizes, turn, roundness, warm or cool
ST=[(A3(-25,15,-26),A3(37,27.5,25),.25,2.35,0),(A3(13,26.2,0),A3(37,9.4,25),-.12,2.5,1),(A3(6,3.5,8),A3(60,14.8,36),.10,2.7,0),(A3(74,2,-78),A3(33,26,26),.4,2.3,1),(A3(-52,1.5,28),A3(17,10.5,15),.5,2.3,1)]
def stone(P,i):
    c,r,a,e,_=ST[i]; q=P-c; ca,sa=math.cos(a),math.sin(a); x,z=q[...,0]*ca+q[...,2]*sa,-q[...,0]*sa+q[...,2]*ca; X=np.stack([x/r[0],q[...,1]/r[1],z/r[2]],-1); k=(np.abs(X)**e).sum(-1)**(1/e)+1e-4; gk=np.linalg.norm((np.abs(X)/k[...,None])**(e-1)/A3(*r),axis=-1)+1e-6; return (k-1)/gk+waves(P,19.,2)*.75*min(1,r.min()/14)
def stones(P,who=False):
    d=np.stack([stone(P,i) for i in range(len(ST))]); return (d.min(0),d.argmin(0)) if who else d.min(0)
# ---- the cat: soft balls grown into one another. It lies with its head at its own +x and is then turned round and set on the stone.
AT=A3(13.5,34.4,1.5); FLIP=-1.; SIZE=1.06
BALL=[((-8.,7.8,-1.),(11.6,8.4,9.6)),((2.5,7.9,-2.4),(11.8,7.8,8.4)),((10.2,6.0,.0),(7.8,6.2,7.6)),((-9.,5.2,5.0),(8.4,5.3,5.6)),((13.6,3.0,7.0),(6.8,3.0,4.4)),((15.2,1.8,10.0),(4.6,1.8,2.7))]
HC=A3(15.9,8.3,7.4); HF=unit(A3(.36,-.13,.90)); HS=unit(np.cross(A3(.10,1,.12),HF)); HU=np.cross(HF,HS)            # the head: middle, where the nose points, its side, its top
HEAD=[((0,0,0),(5.1,4.4,4.9)),((0,-1.25,3.6),(2.7,2.0,2.7)),((-2.2,-1.3,1.9),(2.5,2.3,2.4)),((2.2,-1.3,1.9),(2.5,2.3,2.4))]
TAIL=np.array([(-13.5,5.0,-1.5),(-18.4,3.4,4.8),(-13.6,2.7,11.4),(-5.,2.3,13.6),(4.,2.1,14.6),(11.,2.0,15.2),(17.,2.2,14.8)],F4); TR=np.array([2.0,2.2,2.4,2.5,2.4,2.1,1.5],F4)
def ball(P,c,r): q=(P-A3(*c))/A3(*r); k=np.linalg.norm(q,axis=-1)+1e-6; return (k-1)*min(r)*(.5+.5*np.clip(k,0,1))*1.05
def join(ds,k):
    d=ds[0]
    for e in ds[1:]: h=np.clip(.5+.5*(d-e)/k,0,1); d=d*(1-h)+e*h-k*h*(1-h)
    return d
def body(P): return join([ball(P,c,r) for c,r in BALL],2.6)
def head(P): q=P-HC; q=np.stack([q@HS,q@HU,q@HF],-1); return join([ball(q,c,r) for c,r in HEAD],1.5)
def curve(P,n):
    P=np.asarray(P,float); t=np.linspace(0,len(P)-1.0001,n); i=t.astype(int); f=(t-i)[:,None] if P.ndim>1 else t-i; g=lambda j:P[np.clip(i+j,0,len(P)-1)]; a,b,c,d=g(-1),g(0),g(1),g(2); return (.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)).astype(F4)
TP,TQ=curve(TAIL,60),curve(TR,60)
def tail(P): d=np.linalg.norm(P[...,None,:]-TP,axis=-1)-TQ; return d.min(-1)
def cat(P): return np.minimum(np.minimum(body(P),head(P)),tail(P))
def out_(P): return P*A3(FLIP,1,1)*SIZE+AT
def in_(P): return (P-AT)/SIZE*A3(FLIP,1,1)
def grad(f,P,e=.08): return unit(np.stack([f(P+A3(*(e*(j==i) for j in range(3))))-f(P-A3(*(e*(j==i) for j in range(3)))) for i in range(3)],-1).astype(F4))
SPINE=curve([(16.3,8.,5.),(12.,10.5,1.),(5.,14.,-3.),(-4.,16.,-3.),(-13.,14.,-1.),(-19.,8.,0),(-19.,3.,3.)],70); SD=unit(np.gradient(SPINE,axis=0))
def flow(P): d=((P[:,None]-SPINE)**2).sum(-1); w=np.exp(-(d-d.min(1,keepdims=True))/14); return unit(w@SD)
def roots(g,f,balls,n,frame=None):
    """Points on the skin, the same number for every square centimeter, near enough."""
    out=[]
    for c,r in balls:
        a=4*math.pi*((((r[0]*r[1])**1.6+(r[0]*r[2])**1.6+(r[1]*r[2])**1.6)/3)**(1/1.6)); m=int(a*n); q=A3(*c)+unit(g.normal(0,1,(m,3)))*A3(*r); q=q if frame is None else HC+q[:,:1]*HS+q[:,1:2]*HU+q[:,2:]*HF; out.append(q.astype(F4))
    P=np.vstack(out); P=P[np.abs(f(P))<1.1]
    for _ in range(3): P=P-f(P)[:,None]*grad(f,P)
    return P
def hairs(g):
    """Every hair: where it grows, where it goes, how long, how thick, which layer, how dark."""
    R=[]; near=lambda P,n:((n*unit(in_(EYE)-P)).sum(-1)>-.42)&(P[:,1]>.1)
    def put(P,n,t,lift,ln,wd,lay,tone,sag=.35,mess=.16,lock=60,dens=48,zz=1.,edge_=.30,vary=.22):
        k=near(P,n); P,n,t=P[k],n[k],t[k]; pick=lambda v:(np.broadcast_to(v,k.shape)[k] if np.ndim(v)==1 or np.ndim(v)==0 else v); ln,lift=pick(ln),pick(lift); t=unit(t-(t*n).sum(-1,keepdims=True)*n); s=np.cross(n,t); c=waves(P,1.15,3)*.55+waves(P,3.4,4)*.45; G=g.choice(len(P),max(8,int(len(P)/lock)),replace=False); own=np.concatenate([((P[i:i+2000,None]-P[G][None])**2).sum(-1).argmin(1) for i in range(0,len(P),2000)]); gd=unit(n[G]*(lift[G]*g.uniform(.6,1.6,len(G)))[:,None]+t[G]+s[G]*(c[G]*.45+g.normal(0,.15,len(G)))[:,None]); gl=ln[G]*g.uniform(.72,1.28,len(G)); gt=g.uniform(1-vary,1+vary,len(G)); gz=g.normal(0,.9,len(G)); ln=gl[own]*(.42+.80*g.beta(2.4,1.5,len(P))); aim=P[G][own]+gd[own]*(gl[own]*1.0)[:,None]-P; tone=tone*gt[own]
        far=np.linalg.norm(P-P[G][own],axis=1); mid=np.exp(-(far/(.55*np.sqrt(lock/dens)))**2); tone=tone*((1-edge_)+edge_*1.25*mid)
        d=unit(n*(lift*g.uniform(.7,1.3,len(P)))[:,None]+t+s*(c*.3+g.normal(0,mess,len(P)))[:,None]); R.append(dict(z=gz[own]*zz,aim=(aim/ln[:,None]).astype(F4),P=P,n=n,d=d,l=ln,w=wd*g.uniform(.7,1.25,len(P)),lay=np.full(len(P),lay),tone=tone*(1+.2*c)*g.uniform(.7,1.3,len(P)),sag=np.full(len(P),sag)))
    P=roots(g,body,BALL,62); n=grad(body,P); f=flow(P); up=ease((P[:,1]-2)/8); put(P,n,f+A3(0,-.35,0)*(1-up)[:,None],.27,(4.9+.8*np.clip(1-up,0,1)+1.0*ease((P[:,0]-4)/6))*(1-.72*ease((P[:,0]-13)/4.5)),.058,0,.92,lock=85,dens=62,zz=.30)
    P=roots(g,head,HEAD,95,1); n=grad(head,P); q=P-HC; a,b,c=q@HS,q@HU,q@HF; f=unit(-HF+.55*np.sign(a)[:,None]*HS*ease(np.abs(a)/3)[:,None]+HU*(1.9*ease((b+1.5)/1.3)*(1-.6*ease((b-1.5)/2.5))-.5)[:,None]); far=ease((2.6-c)/3.4); low=ease((.4-b)/2.4); put(P,n,f,.20+.35*far,.60+1.3*far+2.4*far*low,.055,1,.9,.25,.10,lock=14,dens=95,zz=.15,edge_=.05,vary=.10)
    m=30000; i=g.uniform(0,59,m); j=i.astype(int); c=TP[j]+(TP[j+1]-TP[j])*(i-j)[:,None]; T=unit(np.gradient(TP,axis=0))[j]; r=TQ[j]; v=unit(g.normal(0,1,(m,3))); n=unit(v-(v*T).sum(-1,keepdims=True)*T).astype(F4); tp=ease((i-44)/15); fr_=body(c+n*(r*.72)[:,None])>.1; c,n,T,r,tp=c[fr_],n[fr_],T[fr_],r[fr_],tp[fr_]; put(c+n*(r*.72)[:,None],n,T,.55*(1-.75*tp),4.1-2.2*tp,.058,2,1.05,.30,.20,lock=60,dens=46,zz=.7)
    # the ears: two thin shells, open to the front, short fur at the rim, long soft hair from inside
    for sd in (-1,1):
        e=unit(HU*.93+sd*.40*HS-.10*HF); base=HC+HU*2.75+sd*2.95*HS-.55*HF; wide=unit(HS*.92-sd*.40*HF); wide=unit(wide-(wide@e)*e); fr=np.cross(wide,e); fr=fr*np.sign(fr@HF); m=5200; u,v=g.uniform(-1,1,m),g.uniform(0,1,m)**1.25; hw=2.45*(1-v**1.55)**.85; P=(base+e*(4.3*v)[:,None]+wide*(hw*u)[:,None]-fr*(1.05*(1-u*u)*(1-v)**.6)[:,None]).astype(F4); nn=np.broadcast_to(fr,P.shape).astype(F4); edge=ease((np.abs(u)-.72)/.2); d=unit(e+wide*(.38*u)[:,None]+fr*.12+g.normal(0,.10,(m,3)))
        R.append(dict(P=P,n=nn,d=d.astype(F4),z=np.zeros(m),aim=d.astype(F4),l=.75+.25*edge,w=np.full(m,.075),lay=np.full(m,.5 if True else 1),tone=np.where(edge>.5,1.2,.75)*g.uniform(.7,1.3,m),sag=np.full(m,0.)))
        m=170; u=g.uniform(-.75,.35,m)*sd*-1; d=unit(e*.9+wide*(sd*-.42)+fr*.35+g.normal(0,.10,(m,3))).astype(F4); P=(base+e*g.uniform(.5,2.2,m)[:,None]+wide*(1.7*u)[:,None]+fr*.05).astype(F4); R.append(dict(z=np.zeros(m),aim=d,P=P,n=np.broadcast_to(fr,P.shape).astype(F4),d=d,l=g.uniform(1.2,2.3,m),w=np.full(m,.045),lay=np.full(m,.6),tone=g.uniform(1.6,3.2,m),sag=np.full(m,.1)))
    return {k:np.concatenate([r[k] for r in R]) for k in R[0]}
def furl(part,box,K,ss=3):
    """The cat, drawn hair by hair from the back to the front; box in dots of the whole picture, K times as large."""
    g=np.random.default_rng(4); s=SKY[part]; h=hairs(g); x0,y0,x1,y1=box; Z=K*ss; w_,h_=round((x1-x0)*Z),round((y1-y0)*Z); im=Image.new("RGBA",(w_,h_),(0,0,0,0)); D=ImageDraw.Draw(im); to=lambda P:(spot(out_(P))-A3(x0,y0))*Z; one=FO/(EYE[2]-AT[2])*SIZE*Z
    key=s["key"]*A3(FLIP,1,1); eye=unit(in_(EYE)-HC)
    # how open to the sky and to the light each root is
    P,n=h["P"],h["n"]; occ=np.ones(len(P)); sh=np.ones(len(P))
    for t in (1.2,2.6,4.6): occ-=np.clip(t-cat(P+n*t),0,t)/t*.30
    for t in (1.5,3.,5.,8.): sh=np.minimum(sh,ease((cat(P+n*.7+key*t)+.5)/(.9+.25*t)))
    occ=np.clip(occ,.12,1)*(.45+.55*ease((P[:,1]-.2)/5)); up=n[:,1]*.5+.5; N=6; tt=np.linspace(0,1,N+1); grav=A3(0,-1,0)
    pts=np.stack([P+(h["d"]*(1-.93*t**1.15)+h["aim"]*(.93*t**1.15))*(h["l"]*t)[:,None]+(grav*(h["sag"]*h["l"]*t*t)[:,None])-n*(.27*h["l"]*t*t)[:,None] for t in tt],1); pts[...,1]=np.maximum(pts[...,1],.05); q=to(pts); T=unit(np.diff(pts,axis=1)); half=unit(key+eye); hh=unit(key*.5+eye+A3(0,.8,0))
    sp=np.sqrt(np.clip(1-(T@half)**2,0,1))**26; sp2=np.sqrt(np.clip(1-(T@hh)**2,0,1))**7; m=(tt[:-1]+tt[1:])/2; tip=.42+.58*np.sin(math.pi*np.clip(.08+m*.92,0,1)); rim=(1-np.clip((n*eye).sum(-1),0,1))**2.2
    lit=(np.clip((n@key)*.6+.4,0,1)*sh)[:,None]; C=(A3(.0045,.0044,.0048)*(occ*(.35+.9*up))[:,None,None]*s["amb"].mean()*1.8+(s["kc"]*(A3(.92,.97,1.04)*.066 if part=="day" else .17))*(sp*lit*h["tone"][:,None]*tip)[...,None]+(s["amb"]*(.022 if part=="day" else .060))*(sp2*(occ*up**1.5*h["tone"])[:,None]*tip)[...,None]+(s["amb"]*.034+s["kc"]*(.030 if part=="day" else .075))*((rim*up*occ)[:,None]*tip)[...,None]); col=np.uint8(srgb(np.clip(C,0,1))*255+.5)
    depth=((P-in_(EYE))**2).sum(-1)**.5+h["z"]; order=np.lexsort((-depth,h["lay"])); wd=np.maximum(h["w"]*one,1.)
    def base(f,shift):                                                                         # the skin under the hair, black
        yy,xx=np.mgrid[0:h_:4,0:w_:4]; R=rays((xx/Z+x0).astype(F4),(yy/Z+y0).astype(F4)).reshape(-1,3); O=in_(EYE); d=R*A3(FLIP,1,1); s_=np.full(len(d),200/SIZE,F4); hit=np.zeros(len(d),bool)
        for _ in range(26): v=f(O+s_[:,None]*d)+shift; hit|=v<.05; s_=s_+np.where(hit,0,v*.9)
        return Image.fromarray(np.uint8(hit.reshape(yy.shape)*255)).resize((w_,h_),Image.BILINEAR)
    last=-1; tone=tuple(int(v) for v in srgb(A3(.006,.006,.0065)*s["amb"].mean()*1.4)*255)
    def layer(v):
        if v==0: im.paste(tone+(255,),(0,0),base(body,.25))
        if v==1: im.paste(tone+(255,),(0,0),base(head,.15))
        if v==2: face()
        if v==2: im.paste(tone+(255,),(0,0),base(lambda P:np.maximum(tail(P)+.7,.25-body(P)),0.))
    at=lambda a,b,c: HC+a*HS+b*HU+c*HF
    def face():
        on=lambda a,b:(lambda P:P-head(P)[:,None]*unit(P-HC))(at(np.asarray(a)[:,None],np.asarray(b)[:,None],4.6)-0)
        def skin(a,b):
            P=at(np.asarray(a,float)[:,None],np.asarray(b,float)[:,None],8.).astype(F4)
            for _ in range(30): P=P-HF*np.maximum(head(P),0)[:,None]*.8
            return to(P+HF*.18)
        for sd in (-1,1):
            u=np.linspace(-1,1,25); ex,ey=2.05*sd,.85; open_=part=="night" and sd==WINK; tilt=.16*sd
            if open_:
                rim_=[(ex+1.16*c_,ey+tilt*1.1*c_*1+.80*s_*(.72 if s_>0 else .82)) for c_,s_ in ((math.cos(t),math.sin(t)) for t in np.linspace(0,6.283,48))]; e_=[(ex+.98*c_,ey+tilt*1.0*c_+.64*s_*(.62 if s_>0 else .80)) for c_,s_ in ((math.cos(t),math.sin(t)) for t in np.linspace(0,6.283,48))]
                D.polygon([tuple(p) for p in skin(*zip(*rim_))],fill=(3,3,4,255)); R0=skin(*zip(*e_)); D.polygon([tuple(p) for p in R0],fill=(188,132,34,255)); D.polygon([tuple(p) for p in skin([ex+.80*math.cos(t) for t in np.linspace(0,6.283,40)],[ey-.10+.44*math.sin(t) for t in np.linspace(0,6.283,40)])],fill=(236,186,72,255))
                D.polygon([tuple(p) for p in skin([ex+.30*math.cos(t) for t in np.linspace(0,6.283,30)],[ey-.06+.46*math.sin(t) for t in np.linspace(0,6.283,30)])],fill=(4,4,5,255)); c_=skin([ex-.34],[ey+.16])[0]; r=.15*one; D.ellipse((c_[0]-r,c_[1]-r,c_[0]+r,c_[1]+r),fill=(240,244,250,255)); lid=skin(ex+1.12*u,ey+tilt*1.1*u+.46*np.sqrt(np.clip(1-u*u,0,1))); D.line([tuple(p) for p in lid],fill=(2,2,3,255),width=max(1,round(.26*one)),joint="curve")
            else:
                a_=ex+.98*u; b_=ey-.34+tilt*u*1.15-.20*(1-u*u); D.line([tuple(p) for p in skin(a_,b_+.26)],fill=tuple(int(v) for v in srgb(s["amb"]*.030+s["kc"]*.010)*255)+(255,),width=max(1,round(.26*one)),joint="curve"); D.line([tuple(p) for p in skin(a_,b_)],fill=(1,1,2,255),width=max(1,round(.17*one)),joint="curve")
        nose=[(-.62,-.62),(0,-.52),(.62,-.62),(.30,-1.10),(0,-1.28),(-.30,-1.10)]; D.polygon([tuple(p) for p in skin(*zip(*nose))],fill=tuple(int(v) for v in srgb(A3(.020,.018,.019)*s["amb"].mean()*2.2)*255)+(255,)); D.line([tuple(p) for p in skin([-.42,0,.42],[-.66,-.58,-.66])],fill=tuple(int(v) for v in srgb(s["amb"]*.11)*255)+(255,),width=max(1,round(.10*one)))
    hl=h["lay"]
    for i in order:
        if hl[i]!=last: 
            for v in (0,1,2):
                if last<v<=hl[i]: layer(v)
            last=hl[i]
        a=q[i]; c=col[i]; w0=wd[i]
        for j in range(N): D.line((a[j,0],a[j,1],a[j+1,0],a[j+1,1]),fill=(int(c[j,0]),int(c[j,1]),int(c[j,2]),255),width=max(1,int(w0*(1-.75*m[j])+.5)))
    for sd in (-1,1):                                                                          # whiskers
        for k in range(6):
            P0=at(sd*(1.5+.12*k),-1.05-.17*(k%3),5.0); d=unit(HS*sd*1.0+HU*(.30-.13*k)+HF*(.30-.05*k)+g.normal(0,.05,3)); u=np.linspace(0,1,18)[:,None]; P_=(P0+d*u*g.uniform(5.,7.5)+A3(0,-1,0)*u*u*1.3).astype(F4); r_=to(P_); v_=srgb(s["amb"]*.42+s["kc"]*.16)*255
            for j in range(17): D.line((*r_[j],*r_[j+1]),fill=(int(v_[0]),int(v_[1]),int(v_[2]),int(215*(1-.6*j/17))),width=max(1,round(.07*one*(1-.6*j/17))))
    a=np.asarray(im,F4)/255; a=np.dstack([lin(a[...,:3])*a[...,3:],a[...,3]]); return a.reshape(round((y1-y0)*K),ss,round((x1-x0)*K),ss,4).mean((1,3))
def dice(P,size,k):
    """One number between 0 and 1 for each small cell of space."""
    q=np.floor(P/size).astype(np.int64); h=(q[...,0]*73856093)^(q[...,1]*19349663)^(q[...,2]*83492791)^(k*2654435761); h=(h^(h>>13))*1274126177; return ((h^(h>>16))&0xffff)/65535.
def fleck(P,size,k,share):
    """Round flecks, one in some of the cells."""
    c=(np.floor(P/size)+.5)*size; return (np.linalg.norm(P-c,axis=-1)<size*(.28+.24*dice(P,size,k+40)))&(dice(P,size,k)<share)
def beads(P,N):
    """Small drops: how much of one is here, and which way its surface looks."""
    size=1.15; q=np.floor(P/size); best=np.zeros(len(P)); M=N.copy()
    for dx in (0,-.5):
        o=q+0; f=P-(o+.5+dx*0)*size; j=np.stack([dice(P,size,a)-.5 for a in (21,22,23)],-1)*size*.5; v=f-j; v=v-(v*N).sum(-1,keepdims=True)*N; ra=.07+.17*dice(P,size,24)**3; d=np.linalg.norm(v,axis=-1)/ra; on=(d<1)&(dice(P,size,25)<.42); w=np.where(on,1-d**4,0); M=np.where(on[:,None],unit(N+v/ra[:,None]*1.1),M); best=np.maximum(best,w); break
    return best.astype(F4),M.astype(F4)
def solid(P): return np.minimum(stones(P),(cat(in_(P))-1.2)*SIZE*.9)
def march(O,D,far=520.,n=170):
    s_=np.full(len(D),0.,F4); live=np.ones(len(D),bool); hit=np.zeros(len(D),bool)
    for _ in range(n):
        k=np.nonzero(live)[0]
        if not len(k): break
        v=stones(O[k]+s_[k,None]*D[k]); hit[k]=v<.03; s_[k]+=np.where(v<.03,0,v*.88); live[k]=(v>=.03)&(s_[k]<far)
    return s_,hit|(np.abs(np.where(s_<far,1,9)*stones(O+s_[:,None]*D))<.35)
def paint(P,D,part,wet=1.):
    """A wet stone: its own gray, the sky on it, a soft gleam, dark where things touch."""
    s=SKY[part]; g=np.random.default_rng(int(abs(P[0]).sum()*997)%2**31); d,who=stones(P,True); N=grad(stones,P,.12); fine=waves(P,.55,5)*.5+waves(P,1.5,1)*.5; big=waves(P,13.,0); warm=np.array([q[4] for q in ST])[who][:,None]
    al=(L(s["warm"])*warm+L(s["cool"])*(1-warm))*(1+.055*fine+.13*big+.05*waves(P,4.,3))[:,None]; a1,a2,a3=dice(P,.13,1),dice(P,.27,2),dice(P,.42,3); al=al*.80*(.88+.24*a1)[:,None]*np.where(fleck(P,.34,2,.11),.72,np.where(fleck(P,.30,7,.08),1.26,1.))[:,None]*np.where(fleck(P,.55,3,.05),.74,1.)[:,None]; N0=N; N=unit(N+.050*np.stack([waves(P,.42,q)+.7*waves(P,1.1,q) for q in (1,3,4)],-1)).astype(F4)
    vein=np.abs((P@unit(A3(.35,1.,-.3)))+2.2*waves(P,15.,4)+.35*waves(P,3.,5)-np.array([27.,24.,-90.,15.,90.])[who]); al=al*(1+.55*np.exp(-(vein/.38)**2)*(.6+.4*waves(P,5.,1)).clip(0,1.3))[:,None]
    ao=np.ones(len(P))
    for t,w in ((1.2,.30),(3.5,.30),(8.,.26),(16.,.20)): ao-=w*np.clip(t-solid(P+N*t),0,t)/t
    ao=np.clip(ao,.06,1)*(.35+.65*ease((P[:,1]+2)/16)); sh=np.ones(len(P)); K_=s["key"]
    for t in (1.,2.2,4.,7.,11.,17.,26.,40.): sh=np.minimum(sh,ease((solid(P+N0*1.1+K_*t)/(.60*t)+.60)/1.25))
    bd,n3=beads(P,N0); bd=bd*ease((N0[:,1]+.25)/.6); film=ease((waves(P,6.5,5)+.55*waves(P,2.3,2)+.55)/1.1);
    up=.16+.84*(N[:,1]*.5+.5); nl=np.clip(unit(N0*.72+N*.28)@K_*.86+.14,0,1); nl=.35*nl+.65*nl*ease(nl/.35); C=al*(1-.22*film-.2*bd)[:,None]*(s["amb"]*(up**1.2*ao)[:,None]+s["kc"]*(nl*sh)[:,None])
    n2=unit(N0*(1+2.2*film[:,None])+(N-N0)*1.0); n2=unit(n2*(1-bd[:,None])+n3*bd[:,None]); R=D-2*(D*n2).sum(-1,keepdims=True)*n2; co=np.clip(-(D*n2).sum(-1),0,1); fr=.035+.55*(1-co)**4.2; env=s["amb"]*(.10+1.1*ease((R[:,1]+.15)/1.1))[:,None]+s["kc"]*(1.5*np.clip(R@K_,0,1)**6+8.5*np.clip(R@K_,0,1)**46)[:,None]; shine=np.maximum(.30+.95*film,1.5*bd)
    return C+env*(wet*fr*ao*shine*(.35+.65*sh))[:,None]
def look(x,y,part):
    """What stands at these dots of the picture, without the cat."""
    s=SKY[part]; D=rays(x,y); O=np.broadcast_to(EYE,D.shape); B_=back(x,y,part); C=B_.copy(); t,hit=march(O,D); k=np.nonzero(hit&((O+t[:,None]*D)[:,1]>0))[0]; far=np.full(len(x),1e9)
    if len(k): P=(O[k]+t[k,None]*D[k]).astype(F4); c=paint(P,D[k],part); z=np.clip((-P[:,2]-4)/75,0,1); m=.62*ease(z)+.26*ease((13-P[:,1])/14)*ease((10-P[:,2])/40); C[k]=c*(1-m[:,None])+B_[k]*m[:,None]; far[k]=t[k]
    w=np.where(D[:,1]<0,-O[:,1]/np.minimum(D[:,1],-1e-6),1e9); j=np.nonzero((w<far)&(w<900))[0]
    if len(j):
        P=(O[j]+w[j,None]*D[j]).astype(F4); q=P*A3(1,0,.35); n=unit(np.stack([.010*waves(q,5.,2)+.006*waves(q,1.7,3),np.ones(len(j)),.016*waves(q,4.,4)],-1).astype(F4)); R=D[j]-2*(D[j]*n).sum(-1,keepdims=True)*n; R[:,1]=np.abs(R[:,1]); t2,h2=march(P+A3(0,.05,0),R,260.,44); mir=np.zeros((len(j),3),F4); mir[:]=0; b=np.nonzero(h2)[0]; cs=back(np.full(len(j),541.),np.full(len(j),900.),part)*.42
        mir=cs
        if len(b): p2=(P[b]+t2[b,None]*R[b]).astype(F4); mir=mir.copy(); mir[b]=paint(p2,R[b],part,.12)*.55*(1-.5*ease(t2[b]/60))[:,None]
        co=np.clip(-(D[j]*n).sum(-1),0,1); fr=(.05+.95*(1-co)**4)[:,None]; near=ease((w[j]-250)/130)[:,None]; W_=mir*(fr*.9+.20)+L(s["deep"])*.75; quiet=ease((P[:,2]-18)/55)[:,None]; W_=W_*(1-quiet)+B_[j]*quiet; C[j]=W_*(1-near)+B_[j]*near
    return C
def wisps(x,y,part):
    P=np.stack([x/300,y/75,0*x+5.],-1).astype(F4); n=waves(P,1.5,4)*.6+waves(P,.6,2)*.25; return .60*ease((n+.25)/1.5)*np.exp(-((y-868)/82)**2)*(1-.85*np.exp(-((x-600)/250)**2))
def piece(a):
    part,x0,y0,x1,y1,K,ss=a; Z=K*ss; n,m=round((y1-y0)*Z),round((x1-x0)*Z); y,x=np.meshgrid(y0+(np.arange(n)+.5)/Z,x0+(np.arange(m)+.5)/Z,indexing="ij"); x,y=x.ravel().astype(F4),y.ravel().astype(F4); return look(x,y,part).reshape(n//ss,ss,m//ss,ss,3).mean((1,3))
def whole(pool,part,box,K,ss):
    x0,y0,x1,y1=box; J=[(part,x,y,min(x+130,x1),min(y+90,y1),K,ss) for y in range(y0,y1,90) for x in range(x0,x1,130)]; h_,w_=round((y1-y0)*K),round((x1-x0)*K); C=np.zeros((h_,w_,3),F4)
    for j,o in zip(J,pool.map(piece,J)): a,b=round((j[2]-y0)*K),round((j[1]-x0)*K); C[a:a+o.shape[0],b:b+o.shape[1]]=o
    cb=(330,600,900,880); c=furl(part,cb,K); X0,Y0=round((cb[0]-x0)*K),round((cb[1]-y0)*K); u0,v0=max(0,-X0),max(0,-Y0); hh,ww=min(c.shape[0]-v0,h_-max(Y0,0)),min(c.shape[1]-u0,w_-max(X0,0)); c=c[v0:v0+hh,u0:u0+ww]; q=C[max(Y0,0):max(Y0,0)+hh,max(X0,0):max(X0,0)+ww]; q[:]=q*(1-c[...,3:])+c[...,:3]
    y,x=np.meshgrid(y0+(np.arange(h_)+.5)/K,x0+(np.arange(w_)+.5)/K,indexing="ij"); m=wisps(x.astype(F4),y.astype(F4),part)[...,None]; C=C*(1-m)+L(SKY[part]["glow"])*.9*m
    return srgb(np.clip(C,0,1))*255+np.random.default_rng(1).normal(0,1.2,(h_,w_,1))
WINK=-1
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    folder=sys.argv[1]
    with ProcessPoolExecutor(4) as pool:
        for i,part in ((1,"day"),(3,"night")):
            save=lambda a,n: Image.fromarray(np.uint8(a.clip(0,255)+.5)).save(folder+"/"+n)
            if "near" in sys.argv: save(whole(pool,part,(300,590,920,1000),2,2),f"near-{i}.png")
            elif "near" not in sys.argv: a=whole(pool,part,(0,0,W,H),1,2 if "fine" in sys.argv else 1); save(a,f"tall-{i}.webp" if "webp" in sys.argv else f"tall-{i}.png")
