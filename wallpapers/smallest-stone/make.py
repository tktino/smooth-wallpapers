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
SKY=dict(day=dict(top="#4B565F",glow="#B6B9B7",low="#39434B",deep="#2A333A",key=unit(A3(-.45,.80,-.42)),kc=A3(1.,.965,.90)*1.55,amb=A3(.80,.90,1.)*.62,warm="#8E8A84",cool="#7F8890",shine=(3.4,17),cat=(A3(.95,.98,1.03)*.036,A3(.80,.90,1.)*.0095,A3(.86,.93,1.)*.019,A3(.80,.92,1.05)*.42)),
         night=dict(top="#0C1220",glow="#3C4A60",low="#0A101B",deep="#050912",key=unit(A3(-.50,.74,-.46)),kc=A3(.72,.86,1.12)*.95,amb=A3(.42,.60,1.)*.105,warm="#8E8A84",cool="#7F8890",shine=(8.5,46),cat=(A3(.70,.86,1.12)*.060,A3(.50,.68,1.)*.007,A3(.55,.72,1.)*.0115,A3(.62,.82,1.15)*.34)))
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
# ---- the cat, curled up tight: the back is one arc, the head lies against the hip, the tail comes round to the nose. Its head is at its own +x; it is then turned round and set on the stone.
AT=A3(11.5,34.7,.5); FLIP=-1.; SIZE=.855
BALL=[((-.8,7.4,-1.5),(13.8,8.5,11.4)),((-5.4,5.4,5.6),(8.4,6.0,6.8)),((8.6,6.2,1.6),(6.4,6.2,7.6)),((8.2,2.8,8.6),(6.6,3.1,5.0))]
HC=A3(9.7,7.5,10.0); HF=unit(A3(-.14,-.10,.95)); HS=unit(np.cross(A3(-.13,1,.10),HF)); HU=np.cross(HF,HS)          # the head: middle, where the nose points, its side, its top
HEAD=[((0,.1,-.3),(4.6,3.9,4.5)),((-2.35,-1.15,1.2),(2.85,2.5,2.9)),((2.35,-1.15,1.2),(2.85,2.5,2.9)),((-.85,-1.6,4.05),(1.5,1.2,1.5)),((.85,-1.6,4.05),(1.5,1.2,1.5)),((0,-.40,3.35),(1.25,1.3,1.9)),((0,-2.5,3.0),(1.4,.9,1.4))]
TAIL=np.array([(-10.5,3.2,-6.),(-14.3,2.9,.4),(-13.2,2.6,7.4),(-8.8,2.3,12.6),(-2.,1.9,15.0),(4.6,1.7,16.2),(10.2,1.6,15.8),(14.4,1.6,13.0)],F4); TR=np.array([2.2,2.4,2.5,2.6,2.45,2.15,1.75,.45],F4)
CURL=A3(7.0,5.2,8.); AX=unit(A3(.04,.42,.90)); A1=unit(np.cross(A3(0,1,0),AX)); A2=np.cross(AX,A1)                  # the fur runs in arcs around this line
def ball(P,c,r): q=(P-A3(*c))/A3(*r); k=np.linalg.norm(q,axis=-1)+1e-6; return (k-1)*min(r)*(.5+.5*np.clip(k,0,1))*1.05
def join(ds,k):
    d=ds[0]
    for e in ds[1:]: h=np.clip(.5+.5*(d-e)/k,0,1); d=d*(1-h)+e*h-k*h*(1-h)
    return d
def body(P): return join([ball(P,c,r) for c,r in BALL],3.2)
def local(P): q=P-HC; return np.stack([q@HS,q@HU,q@HF],-1)
EYES=[(sd,2.0*sd,.42) for sd in (-1,1)]
def skull(P):
    q=local(P); d=join([ball(q,c,r) for c,r in HEAD],1.7)
    for sd,ex,ey in EYES: d=d+.30*np.exp(-((q[...,0]-ex*1.02)**2/1.5+(q[...,1]-ey)**2/.55))*(q[...,2]>0)     # shallow hollows for the eyes
    return d
EARS=[]
for sd in (-1,1):
    e=unit(HU*.88+sd*.47*HS-.12*HF); wide=unit(HS*.90-sd*.42*HF); wide=unit(wide-(wide@e)*e); fr=np.cross(wide,e); fr=fr*np.sign(fr@HF); EARS.append((HC+HU*2.35+sd*2.95*HS-1.35*HF,e,wide,fr))
def ear(P,i):
    b,e,w,f=EARS[i]; q=P-b; v,u,t=q@e/4.2,q@w,q@f; hw=2.35*np.clip(1-np.clip(v,0,1)**1.45,0,1)**.9; x=np.clip(u/2.35,-1,1); mid=-1.0*(1-x*x)*(1-np.clip(v,0,1))**.6-.35*v; return np.maximum(np.maximum(np.abs(u)-hw,np.abs(t-mid)-.13),np.maximum(-.12+(.66 if i==0 else .46)*np.clip(u*(1 if i==0 else -1)/1.9,0,1)-v,v-1)*4.2)*.55
def ears(P): return np.minimum(ear(P,0),ear(P,1))
def head(P): return join([skull(P),ears(P)],1.0)
def curve(P,n):
    P=np.asarray(P,float); t=np.linspace(0,len(P)-1.0001,n); i=t.astype(int); f=(t-i)[:,None] if P.ndim>1 else t-i; g=lambda j:P[np.clip(i+j,0,len(P)-1)]; a,b,c,d=g(-1),g(0),g(1),g(2); return (.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)).astype(F4)
TP,TQ=curve(TAIL,90),curve(TR,90); TT=unit(np.gradient(TP,axis=0)).astype(F4)
def tail(P): d=np.linalg.norm(P[...,None,:]-TP,axis=-1)-TQ; return d.min(-1)
def cat(P): return np.minimum(np.minimum(body(P),skull(P)),tail(P))
def out_(P): return P*A3(FLIP,1,1)*SIZE+AT
def in_(P): return (P-AT)/SIZE*A3(FLIP,1,1)
def grad(f,P,e=.08): return unit(np.stack([f(P+A3(*(e*(j==i) for j in range(3))))-f(P-A3(*(e*(j==i) for j in range(3)))) for i in range(3)],-1).astype(F4))
def lay_(P,n,t): return unit(t-(t*n).sum(-1,keepdims=True)*n)
def strands(a,b):
    """Few, long, soft strands: a goes across the fur, b along it."""
    q=np.stack([a,b*.16,0*a],-1).astype(F4); z=q+.75*waves(q,3.2,2)[:,None]*A3(1,0,0); w=waves(z,1.7,3)*.95+waves(z,.80,0)*.60+waves(q,.42,4)*.30+waves(np.stack([a,b*.10,0*a+3],-1).astype(F4),.16,5)*.22; return w
def coat(P,which):
    """How the fur lies at these points: outward, along, how light the strand is, how long-haired."""
    if which=="body":
        n=grad(body,P,.25); q=P-CURL; x,y=q@A1,q@A2; f=np.cross(AX,q)+q*.10; t=lay_(P,n,unit(f)); r=np.linalg.norm(q,axis=-1); a=np.arctan2(np.hypot(x,y),q@AX)*9.; return n,t,strands(a,np.arctan2(y,x)*11.),np.ones(len(P))
    if which=="tail":
        d=np.linalg.norm(P[:,None]-TP,axis=-1)-TQ; i=d.argmin(1); T=TT[i]; al_=((P-TP[i])*T).sum(-1); n=unit(P-TP[i]-T*al_[:,None]); s=unit(np.cross(T,A3(0,1,0))); ang=np.arctan2((n*np.cross(s,T)).sum(-1),(n*s).sum(-1)); return n,lay_(P,n,T),strands(ang*2.6,i*.55+al_+ang*2.),np.ones(len(P))
    q=local(P); n=grad(head,P,.06); far=ease((1.6-q[:,2])/4.6); side=np.sign(q[:,0])*ease(np.abs(q[:,0])/2.2); f=-HF*(.55+far)[:,None]+HS*(.75*side)[:,None]+HU*(1.2*ease((q[:,1]+1.2)/1.6)-.75)[:,None]; t=lay_(P,n,unit(f)); return n,t,strands(q[:,0]*.9+q[:,1]*.9*np.sign(q[:,0]),-q[:,2]*1.5)*far+.35*(1-far)*waves(q.astype(F4),.16,2),far
def shade(P,part,which,c=None,thin=0.):
    """Black fur: hardly any color of its own, a gleam along the strands, velvet on the face, a cool rim against the mist."""
    s=SKY[part]; n,t,w,long=c or coat(P,which); key=s["key"]*A3(FLIP,1,1); eye=unit(in_(EYE)-P); occ=np.ones(len(P)); sh=np.ones(len(P))
    for h in (1.2,2.6,4.6): occ-=np.clip(h-cat(P+n*h),0,h)/h*.30
    for h in (1.5,3.,5.,8.): sh=np.minimum(sh,ease((cat(P+n*.7+key*h)+.6)/(1.2+.30*h)))
    occ=np.clip(occ,.10,1)*(.40+.60*ease((P[:,1]-.2)/5)); up=n[:,1]*.5+.5; tone=np.where(long>.5,.12+1.25*ease((w+1.0)/2.6)**1.4*1.7,np.clip(1+.5*w,.3,2.)); hf=unit(unit(A3(.50,.70,.55))+eye); h1=unit(key+eye); h2=unit(A3(0,.9,-.1)+eye)
    k1=np.sqrt(np.clip(1-(t*h1).sum(-1)**2,0,1))**22*np.clip((n@key)*.6+.4,0,1)*sh; k2=np.sqrt(np.clip(1-(t*h2).sum(-1)**2,0,1))**9*up**1.6*occ; vel=np.clip((n*hf).sum(-1),0,1)**7*occ; nv=np.clip((n*eye).sum(-1),0,1); rim=1.35*(1-nv)**7.5*ease((n[:,1]+.25)/.8)*(.35+.65*sh)*np.clip(occ*1.3,0,1)
    if which=='tail': root=ease((np.linalg.norm(P[:,None]-TP,axis=-1).argmin(1)-4)/22); rim,k2,k1=rim*(.35+.65*root),k2*(.5+.5*root),k1*(.5+.5*root)
    if which=='head': vel=vel+.42*np.clip(n@unit(A3(.45,.22,.85)),0,1)**5*(.4+.6*occ)
    C=A3(.0040,.0041,.0045)*(occ*(.3+.9*up))[:,None]*s["amb"].mean()*1.9+s["cat"][0]*(k1*tone*((.25+.75*long) if which!='head' else .06+.60*long**1.6))[:,None]+s["cat"][1]*(k2*tone*((.2+.8*long) if which!='head' else .06+.36*long))[:,None]+s["cat"][2]*(vel*(1-long)*(1+.25*w))[:,None]+s["cat"][3]*(rim*(1+.65*w*long).clip(.15,2.2)*(1 if which!='head' else .34))[:,None]
    return C,occ
def face(P,C,part):
    """Eyes, nose and mouth, laid onto the head's own curve."""
    q=local(P); a,b=q[:,0],q[:,1]; front=ease((q[:,2]-.3)/1.); s=SKY[part]; mix=lambda C,m,c:C*(1-m[:,None])+c*m[:,None]; soft=lambda v,e:np.clip(.5-v/e,0,1); lum=s["amb"]*.6+s["kc"]*.12; dark=A3(.0010,.0010,.0012)*(1 if part=="day" else .5)
    for sd,ex,ey in EYES:
        u=(a-ex)*sd/(1.10 if part=='day' or sd!=WINK else .98); tilt=.07*(a-ex)*sd; v=b-ey-tilt; arch=np.clip(1-u*u,0,1); inu=ease((1.08-np.abs(u))/.14)*front
        if part=="night" and sd==WINK:
            hi,lo=.31*arch**.75+.02,-.40*arch**.85-.02; e_=.07; m=soft(v-hi,e_)*soft(lo-v,e_)*(np.abs(u)<1)*front; C=mix(C,np.exp(-(np.maximum(np.maximum(v-hi,lo-v),0)/.17)**2)*ease((1.22-np.abs(u))/.2)*front*.9,dark)
            deep=np.clip((hi-v)/.62,0,1); r=np.hypot(u*1.22,v+.03); fine=1+.10*np.sin(np.arctan2(v+.03,u*1.22)*31)+.08*np.sin(np.arctan2(v+.03,u*1.22)*17+1); iris=L("#E2A03A")*(.02+.74*ease(deep)**1.35)[:,None]*(fine*(1-.45*ease((r-.45)/.75)))[:,None]; pup=np.exp(-((u*1.22/(.17*np.sqrt(np.clip(1-((v+.03)/.62)**2,.02,1))))**4)); iris=iris*(1-.97*pup)[:,None]; gl=np.exp(-(((u*1.22+.24*sd)/.10)**2+((v-.06)/.075)**2)); iris=iris+A3(.55,.62,.72)*gl[:,None]*.45; C=mix(C,m,iris)
            C=C+(lum*.05)*(np.exp(-((v-hi-.25)/.12)**2)*inu)[:,None]
        else:
            line=-.16-.24*arch; C=mix(C,np.exp(-((v-line)/.085)**2)*inu*.95,dark); C=C+(lum*(.030 if part=="day" else .05))*(np.exp(-((v-line-.34)/.20)**2)*inu*ease(arch*1.3))[:,None]
    nx,ny=a,b+1.12; top=np.clip((.30-ny)/.62,0,1); half=.62*(1-top)**.7+.10; m=soft(np.maximum(np.abs(nx)-half,np.maximum(ny-.30,-ny-.36)),.10)*front; C=mix(C,m,lum*(.030+.05*np.exp(-((ny-.16)/.12)**2))[:,None]); C=mix(C,m*np.exp(-(((np.abs(nx)-.30)/.11)**2+((ny+.02)/.09)**2)),dark)
    my=-1.52-.42*np.minimum(np.abs(a)/1.15,1)**1.0; m=np.maximum(np.exp(-(a/.05)**2)*soft(np.abs(b+1.62)-.13,.08),np.exp(-((b-my-.22+.0*a)/.06)**2)*ease((1.35-np.abs(a))/.3))*front; return mix(C,m*.8,dark)
def roots(g,f,balls,n,frame=None):
    """Points on the skin, the same number for every square centimeter, near enough."""
    out=[]
    for c,r in balls:
        a=4*math.pi*((((r[0]*r[1])**1.6+(r[0]*r[2])**1.6+(r[1]*r[2])**1.6)/3)**(1/1.6)); m=int(a*n); q=A3(*c)+unit(g.normal(0,1,(m,3)))*A3(*r); q=q if frame is None else HC+q[:,:1]*HS+q[:,1:2]*HU+q[:,2:]*HF; out.append(q.astype(F4))
    P=np.vstack(out); P=P[np.abs(f(P))<1.1]
    for _ in range(3): P=P-f(P)[:,None]*grad(f,P)
    return P
def furl(part,C,box,K,ss=3):
    """The cat on the finished stones, C being that piece of the picture: first the soft black form, then its hair, from the back to the front."""
    g=np.random.default_rng(4); s=SKY[part]; x0,y0,x1,y1=box; Z=K*ss; h_,w_=C.shape[0]*ss,C.shape[1]*ss; put8=lambda c:np.uint8(srgb(np.clip(c,0,1))*255+.5); im=Image.fromarray(put8(C)).resize((w_,h_),Image.BICUBIC); to=lambda P:(spot(out_(P))-A3(x0,y0)[:2])*Z; one=FO/(EYE[2]-AT[2])*SIZE*Z; O=in_(EYE)
    yy,xx=np.mgrid[0:h_,0:w_]; R=rays(((xx+.5)/Z+x0).astype(F4),((yy+.5)/Z+y0).astype(F4)).reshape(-1,3)*A3(FLIP,1,1); mid=O-A3(0,6,4); near_=np.linalg.norm(mid)-24
    def form(f,which,steps=46,behind=None):
        """The smooth form of one part."""
        d=R; t=np.full(len(d),near_,F4); live=np.arange(len(d)); hit=np.zeros(len(d),bool)
        for _ in range(steps):
            v=f(O+t[live,None]*d[live]); ok=v<.02; hit[live[ok]]=True; t[live]+=np.where(ok,0,v*.93); live=live[(~ok)&(t[live]<near_+50)]
            if not len(live): break
        if behind is not None: hit&=t<behind+.05
        k=np.nonzero(hit)[0]; P=(O+t[k,None]*d[k]).astype(F4); c=[]
        for i in range(0,len(k),60000):
            p=P[i:i+60000]; q,occ=shade(p,part,which)
            if which=="head":
                q=q*(1-.55*ease((.45-ears(p))/.4)*ease((skull(p)-.05)/.5))[:,None]
                for j in (0,1):
                    b,e,w,fr=EARS[j]; z=p-b; inn=(ear(p,j)<.05)&((grad(head,p,.06)@fr)>.1); v=np.clip(z@e/4.2,0,1); q=q+(s["cat"][2]*(3.2 if j==0 else 1.1)*np.array([1.08,.98,.95]))*(inn*ease((.95-v)/.5)*ease((2.0*(1-v)-np.abs(z@w))/.8)*(.6+.4*waves(np.stack([z@w,(z@e)*.12,0*v],-1).astype(F4),.16,1)))[:,None]
                q=face(p,q,part)
            c.append(q)
        if len(k): A=np.zeros((h_*w_,3),np.uint8); A[k]=put8(np.vstack(c)); M=np.uint8(hit.reshape(h_,w_)*255); im.paste(Image.fromarray(A.reshape(h_,w_,3)),(0,0),Image.fromarray(M))
        return np.where(hit,t,1e9)
    def hair(P,which,ln,lift,wd,al,mess=.10,sag=.15,want=None,gain=1.):
        """Hair on that part, each in the light of the place where it grows."""
        c=coat(P,which); n=c[0]; eye=unit(O-P); k=((n*eye).sum(-1)>-.35)&(P[:,1]>.1)
        if want is not None: k&=want(P,n,eye)
        P=P[k]; c=tuple(v[k] for v in c); n,t,w,long=c; pick=lambda v:v[k] if np.ndim(v) else np.full(len(P),v); ln,lift,al=pick(ln)*g.uniform(.6,1.25,len(P)),pick(lift),pick(al); C_=shade(P,part,which,c)[0]*(g.uniform(.72,1.30,len(P))*gain)[:,None]; side=np.cross(n,t); d=unit(t+n*(lift*g.uniform(.5,1.4,len(P))*(1+.75*w*long).clip(.15,2.4))[:,None]+side*(g.normal(0,mess,len(P))+.16*w)[:,None]); N=6; tt=np.linspace(0,1,N+1)
        pts=np.stack([P+d*(ln*u)[:,None]-n*(.18*ln*u*u*lift/.25)[:,None]+A3(0,-1,0)*(sag*ln*u*u)[:,None] for u in tt],1); pts[...,1]=np.maximum(pts[...,1],.05); q=to(pts); col=put8(C_); order=np.argsort(-((P-O)**2).sum(-1)); D=ImageDraw.Draw(im,"RGBA"); w0=np.maximum(wd*g.uniform(.7,1.3,len(P))*one,1.)
        for i in order:
            a=q[i]; r_=(int(col[i,0]),int(col[i,1]),int(col[i,2]))
            for j in range(N): D.line((a[j,0],a[j,1],a[j+1,0],a[j+1,1]),fill=r_+(int(al[i]*(1-.80*(j/N)**1.5)),),width=max(1,int(w0[i]*(1-.7*j/N)+.5)))
    deep=form(body,"body"); P=roots(g,body,BALL,70); hair(P,"body",4.2,.27,.050,165)
    form(head,"head"); P=roots(g,skull,HEAD,130,1); q=local(P); far=ease((1.2-q[:,2])/4.4); hair(P,"head",.45+3.0*far,.16+.05*far,.040,165*ease(far*1.1)**1.3,want=lambda P,n,eye:local(P)[:,2]<.4-1.5*np.abs(g.normal(0,1,len(P))),gain=.50)
    P=roots(g,skull,HEAD,60,1); hair(P,"head",.42,.45,.030,120,want=lambda P,n,eye:np.abs((n*eye).sum(-1))<.16)          # single fine hairs, only at the outline
    m=1500; u=np.r_[-np.ones(m//2),np.ones(m//2)]; D=ImageDraw.Draw(im,"RGBA")
    for b,e,w,fr in EARS:
        v=g.uniform(0,.98,m); P=(b+e*(4.2*v)[:,None]+w*(u*2.35*np.clip(1-v**1.45,0,1)**.9)[:,None]-fr*(.35*v)[:,None]).astype(F4); q=to(np.stack([P,P+(e*.30+w*(u*.16)[:,None]+g.normal(0,.05,(m,3)))*g.uniform(.6,1.3,m)[:,None]],1)); c=put8(s["cat"][3]*.035+.001)
        for r in q: D.line((*r[0],*r[1]),fill=(int(c[0]),int(c[1]),int(c[2]),150),width=max(1,round(.03*one)))
    form(tail,"tail",behind=deep); m=26000; i=g.uniform(0,89,m); j=i.astype(int); v=unit(g.normal(0,1,(m,3))); n=unit(v-(v*TT[j]).sum(-1,keepdims=True)*TT[j]); P=(TP[j]+(TP[j+1]-TP[j])*(i-j)[:,None]+n*TQ[j][:,None]).astype(F4); see=unit(O-P); k=np.min([body(P+see*v) for v in (.0,.6,1.5,3.,5.,8.,12.)],0)>-.1; P,j=P[k],j[k]; hair(P,"tail",3.0-1.6*ease((j-66)/22),.13,.050,150,mess=.10)
    at=lambda a,b,c: HC+a*HS+b*HU+c*HF; D=ImageDraw.Draw(im,"RGBA"); v_=put8(s["amb"]*.34+s["kc"]*.14)
    for sd in (-1,1):                                                                          # whiskers
        for k in range(4):
            P0=at(sd*(1.0+.16*k),-1.45-.17*(k%3),5.05); d=unit(HS*sd*1.0+HU*(.20-.13*k)+HF*(.22-.04*k)+g.normal(0,.04,3)); u=np.linspace(0,1,18)[:,None]; r_=to((P0+d*u*g.uniform(4.2,5.6)+A3(0,-1,0)*u*u*1.1).astype(F4))
            for j in range(17): D.line((*r_[j],*r_[j+1]),fill=(int(v_[0]),int(v_[1]),int(v_[2]),int(170*(1-.75*j/17))),width=max(1,round(.05*one*(1-.6*j/17))))
    return lin(np.asarray(im.resize((C.shape[1],C.shape[0]),Image.BOX),F4)/255)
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
    n2=unit(N0*(1+2.2*film[:,None])+(N-N0)*1.0); n2=unit(n2*(1-bd[:,None])+n3*bd[:,None]); R=D-2*(D*n2).sum(-1,keepdims=True)*n2; co=np.clip(-(D*n2).sum(-1),0,1); fr=.035+.55*(1-co)**4.2; env=s["amb"]*(.10+1.1*ease((R[:,1]+.15)/1.1))[:,None]+s["kc"]*(1.5*np.clip(R@K_,0,1)**6+s["shine"][0]*np.clip(R@K_,0,1)**s["shine"][1])[:,None]; shine=np.maximum(.30+.95*film,1.5*bd)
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
    cb=(480,640,810,885); a,b,c,d=[round(v*K) for v in (cb[1]-y0,cb[3]-y0,cb[0]-x0,cb[2]-x0)]; C[a:b,c:d]=furl(part,C[a:b,c:d],cb,K)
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
