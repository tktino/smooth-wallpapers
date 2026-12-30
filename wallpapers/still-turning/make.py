"""Still Turning: a paper pinwheel in a glass bottle on a stone ledge, and its colored shadow on the wall. By day the sun, by night a street lamp.
python3 make.py folder [tall] [wide] [rough]
Units are meters: x to the right, y up, z toward us. The wall is z=0."""
import sys,math,numpy as np
from PIL import Image, ImageDraw
from concurrent.futures import ProcessPoolExecutor
VIEWS=dict(tall=dict(size=(1082,2342),f=1500.,hor=400.,box=(225,625,530,965),glow=640),wide=dict(size=(2200,1400),f=1725.,hor=130.,box=(745,385,1090,790),glow=425)); F4=np.float32; A3=lambda *p: np.array(p if len(p)>1 else p[0],F4)
ease=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1)); hx=lambda c:np.array([int(c[i:i+2],16) for i in (1,3,5)],F4)/255
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(F4); srgb=lambda v:np.where(v<=.0031308,v*12.92,1.055*np.clip(v,1e-6,None)**(1/2.4)-.055); L=lambda c:lin(hx(c)); unit=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def blur(a,s): f=lambda n:np.fft.fftfreq(n); h,w=a.shape; return np.fft.irfft2(np.fft.rfft2(a)*np.exp(-2*(math.pi*s)**2*(f(h)[:,None]**2+np.fft.rfftfreq(w)[None]**2)),s=(h,w)).astype(F4)
def nz(h,w,s,seed): a=blur(np.random.default_rng(seed).normal(0,1,(h,w)).astype(F4),s); return a/a.std()
# ---- camera: upright lines stay upright
EYE=A3(0,2.2,5.3); 
def see(view): global W,H,F,HOR,CX,WIDE; v=VIEWS[view]; (W,H),F,HOR=v['size'],v['f'],v['hor']; CX=W/2; WIDE=view=='wide'                                                                  # dots for one meter at one meter; the row of the horizon
def rays(x,y): return unit(np.stack([(x-CX)/F,-(y-HOR)/F,-np.ones_like(x)],-1).astype(F4))
def spot(p): p=np.asarray(p,float); d=EYE[2]-p[2]; return CX+F*(p[0]-EYE[0])/d,HOR-F*(p[1]-EYE[1])/d
# ---- things: each has its box of round, a way to be met, a color
PINK,ORANGE,VIOLET,GREEN="#E8357F","#F47A24","#7A4BD0","#22985A"; PAPER=(PINK,ORANGE,VIOLET,GREEN)
T=[]
HUB=(-.62,1.125,.462); LEDGE=.45; BOT=(-.375,.452); TALL=.352; WATER=.132
def wheel(hub,R,turn,n=6,m=9):
    """Six sails of paper. Each is a triangle whose free corner is bent round to the middle: a curved patch of the second degree."""
    f=unit(A3(-.30,.05,1.)); X=unit(np.cross(A3(0,1,0),f)); Y=np.cross(f,X); at=lambda a,q,z: hub+q*(math.cos(a)*X+math.sin(a)*Y)+z*f; w=2*math.pi/n
    for k in range(n):
        a=turn+k*w; O_,P_,Q_=at(0,0,0),at(a,R,.004),at(0,0,.070); op,oq,pq=at(a,R*.5,.0),at(a+w*1.02,R*1.02,.035),at(a+w*.86,R*1.16,.085); V_,N_=[],[]; ix={}
        for i in range(m+1):
            for j in range(m+1-i):
                p,q=i/m,j/m; o=1-p-q; ix[i,j]=len(V_); V_.append(o*o*O_+p*p*P_+q*q*Q_+2*o*p*op+2*o*q*oq+2*p*q*pq); dp=2*(-o*O_+p*P_+(o-p)*op-q*oq+q*pq); dq=2*(-o*O_+q*Q_+(o-q)*oq-p*op+p*pq); v=np.cross(dp,dq); N_.append(unit(v+1e-7*f))
        tr=[(ix[i,j],ix[i+1,j],ix[i,j+1]) for i in range(m) for j in range(m-i)]+[(ix[i+1,j],ix[i+1,j+1],ix[i,j+1]) for i in range(m) for j in range(m-i-1)]; V_=np.array(V_,F4); c=(V_.min(0)+V_.max(0))/2; add("mesh",(PINK,ORANGE,VIOLET)[k%3],c,np.linalg.norm(V_-c,axis=1).max()+1e-3,v=V_,n=np.array(N_,F4),t=tr,hub=hub,X=X,Y=Y,f=f,a=a,R=R,w=w)
def sheets_(t,O,D):
    """Every triangle of a sail: how far, where on it."""
    for a,b,c in t["t"]:
        A,e1,e2=t["v"][a],t["v"][b]-t["v"][a],t["v"][c]-t["v"][a]; n=np.cross(e1,e2); q=O-A; den=-(D@n); den=np.where(np.abs(den)<1e-10,1e-10,den); m=np.cross(q,D); s=(q@n)/den; u=(m@e2)/den; v=-(m@e1)/den; yield (a,b,c),s,u,v,(s>1e-3)&(u>=0)&(v>=0)&(u+v<=1)
def add(kind,mat,mid,rad,**k): T.append(dict(kind=kind,mat=mat,mid=A3(mid),rad=float(rad),**k))
def rod(a,b,r,mat,r2=None): a,b=A3(a),A3(b); add("rod",mat,(a+b)/2,np.linalg.norm(b-a)/2+max(r,r2 or r),a=a,b=b,r=r)
def line(P,r,mat): [rod(P[i],P[i+1],r,mat) for i in range(len(P)-1)]
def curve(P,n=8):
    P=np.asarray(P,float); out=[]
    for i in range(len(P)-1): a,b,c,d=(P[min(max(i+j,0),len(P)-1)] for j in (-1,0,1,2)); t=np.linspace(0,1,n,endpoint=False)[:,None]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    return np.vstack(out+[P[-1:]])
WOOD,IRON,CORD,GLASS="wood","iron","cord","glass"
def chair(o,turn):
    c,s_=math.cos(turn),math.sin(turn); Q=.96; at=lambda x,y,z: (o[0]+(x*c+z*s_)*Q,y*Q,o[2]+(-x*s_+z*c)*Q); w,d,h=.205,.20,.455                     # front is +z
    for x in (-1,1):
        rod(at(x*w,.0,d+.02),at(x*w*.92,h,d-.02),.0155,WOOD); line(curve([at(x*w*1.02,0,-d-.07),at(x*w*.95,.25,-d-.005),at(x*w*.95,h,-d),at(x*w*.98,.70,-d-.035),at(x*w*.93,.885,-d-.085)],5),.0155,WOOD); rod(at(x*w,.16,d),at(x*w,.18,-d-.02),.0095,WOOD); rod(at(x*w,.29,d-.01),at(x*w*.97,.30,-d-.01),.0095,WOOD)
    rod(at(-w,.23,d),at(w,.23,d),.0105,WOOD); rod(at(-w,.245,-d-.01),at(w,.245,-d-.01),.0095,WOOD); line(curve([at(-w*.93,.885,-d-.085),at(-w*.5,.925,-d-.108),at(0,.935,-d-.116),at(w*.5,.925,-d-.108),at(w*.93,.885,-d-.085)],4),.021,WOOD); line(curve([at(-w*.97,.63,-d-.025),at(0,.645,-d-.05),at(w*.97,.63,-d-.025)],4),.0125,WOOD)
    for x in (-.55,-.185,.185,.55): rod(at(x*w,.64,-d-.042),at(x*w,.915,-d-.105),.0072,WOOD)
    add("slab",WOOD,at(0,h+.004,0),.33,o=A3(at(0,h+.004,0)),ax=A3(c,0,-s_),az=A3(s_,0,c),e=A3(w+.022,.0155,d+.028)*F4(Q),rnd=.03)
    top=curve([at(-w*1.02,.80,-d-.045),at(-w*.86,.915,-d-.118),at(-w*.42,.80,-d-.066),at(0,.755,-d-.052),at(w*.42,.80,-d-.066),at(w*.86,.915,-d-.118),at(w*1.02,.80,-d-.045)],24); return at,top
def garland(P,r,step):
    """A chain of paper rings along a line, every other one turned."""
    q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    for i,t in enumerate(np.arange(r,q[-1]-r*.5,step)):
        p=A3([np.interp(t,q,P[:,j]) for j in range(3)]); p2=A3([np.interp(t+.01,q,P[:,j]) for j in range(3)]); way=unit(p2-p); side=unit(np.cross(way,A3(0,.15,1))); up=np.cross(side,way); n=side if i%2 else up; n=unit(n+.25*way*(1 if i%3 else -1)); add("ring",PAPER[(i*3+i//4)%4],p+A3(0,-.004*(i%2),.006*(i%2)),r*1.35,n=A3(n),r=r,w=r*.40)
def STEM(): bx,bz=BOT; return curve([(bx+.040,LEDGE+.012,bz),(bx+.012,LEDGE+.22,bz),(bx-.012,LEDGE+TALL,bz),(bx-.095,LEDGE+TALL+.14,bz),(HUB[0],HUB[1],HUB[2]-.008)],9)
def scene():
    T.clear(); g=np.random.default_rng(5); bx,bz=BOT; H_=A3(HUB)
    add("slab","ledge",(0,LEDGE/2,.29),4.2,o=A3(0,LEDGE/2,.29),ax=A3(1,0,0),az=A3(0,0,1),e=A3(4,LEDGE/2,.29),rnd=.03)
    add("bottle",GLASS,(bx,LEDGE+TALL/2,bz),TALL/2+.03)
    wheel(H_,.318,.30); line(STEM(),.0056,WOOD); rod(H_-A3(0,0,.008),H_+A3(0,0,.080),.003,"pin"); add("ball","pin",H_+A3(0,0,.086),.015,r=.015)
def prof(h):
    """Half the width of the bottle at a height, and how it changes."""
    f=lambda h: np.where(h<.014,.094+.014*np.sqrt(np.clip(1-((.014-h)/.014)**2,0,1)),.108-.074*ease((h-.168)/.108))+.006*ease((h-(TALL-.028))/.007)
    return f(h),(f(h+.002)-f(h-.002))/.004
def march(O,D,far=1.2):
    c=np.array([BOT[0],LEDGE,BOT[1]],F4); s=np.full(len(D),.0,F4); mid=c+A3(0,TALL/2,0); s=np.maximum(((mid-O)*D).sum(-1)-(TALL/2+.03),0.); hit=np.zeros(len(D),bool)
    def f(P): q=P-c; return np.maximum(np.maximum(np.hypot(q[:,0],q[:,2])-prof(q[:,1])[0],q[:,1]-TALL),-q[:,1])
    e=s+2*(TALL/2+.03)
    for _ in range(56): v=np.abs(f(O+s[:,None]*D)); hit|=v<.0005; s=np.where(hit,s,s+np.maximum(v*.62,.0004))
    p=O+s[:,None]*D-c; rd=np.hypot(p[:,0],p[:,2])+1e-6; n=unit(np.stack([p[:,0]/rd,-prof(p[:,1])[1],p[:,2]/rd],-1).astype(F4)); return np.where(hit&(s<e+.05),s,np.inf).astype(F4),n
def refract(d,n,eta): c=-(d*n).sum(-1); k=1-eta*eta*(1-c*c); return np.where((k>0)[:,None],eta[:,None]*d+(eta*c-np.sqrt(np.clip(k,0,None)))[:,None]*n,d+2*c[:,None]*n).astype(F4)
def meet(t,O,D):
    """Distance along the rays and the normal there; inf where the thing is not met."""
    k=t["kind"]; far=np.full(len(D),np.inf,F4); N=np.zeros_like(D)
    if k=="rod":
        a,b,r=t["a"],t["b"],t["r"]; ba=b-a; oa=O-a; bb=ba@ba; bd=D@ba; bo=oa@ba; rd=(D*oa).sum(-1); oo=(oa*oa).sum(-1); A=bb-bd*bd; B=bb*rd-bo*bd; C=bb*oo-bo*bo-r*r*bb; h=B*B-A*C; ok=h>0; s=np.where(ok,(-B-np.sqrt(np.clip(h,0,None)))/np.where(np.abs(A)<1e-9,1e-9,A),np.inf); y=bo+s*bd; body=ok&(y>0)&(y<bb)&(s>1e-3); far=np.where(body,s,np.inf)
        for c in (a,b): oc=O-c; e=(D*oc).sum(-1); f=e*e-(oc*oc).sum(-1)+r*r; z=np.where(f>0,-e-np.sqrt(np.clip(f,0,None)),np.inf); far=np.minimum(far,np.where((z>1e-3)&~body,z,np.inf))
        hit=np.isfinite(far); p=O[hit]+far[hit,None]*D[hit]; u=np.clip((p-a)@ba/bb,0,1)[:,None]; N[hit]=unit(p-a-u*ba)
    elif k=="ball": oc=O-t["mid"]; e=(D*oc).sum(-1); f=e*e-(oc*oc).sum(-1)+t["r"]**2; far=np.where(f>0,-e-np.sqrt(np.clip(f,0,None)),np.inf); far=np.where(far>1e-3,far,np.inf); hit=np.isfinite(far); N[hit]=unit(O[hit]+far[hit,None]*D[hit]-t["mid"])
    elif k=="skin":                                                                          # round above, longer below
        for low in (0,1):
            q=A3(1,1/(LOW if low else 1.),1); oc=(O-t["c"])*q; d_=D*q; A=(d_*d_).sum(-1); B=(oc*d_).sum(-1); C=(oc*oc).sum(-1)-t["r"]**2; h=B*B-A*C; sq=np.sqrt(np.clip(h,0,None))
            for z in ((-B-sq)/A,(-B+sq)/A):
                y_=oc[:,1]+z*d_[:,1]; on=(h>0)&(z>1e-3)&(z<far)&((y_<0) if low else (y_>=0)); far=np.where(on,z,far); m_=unit((oc+z[:,None]*d_)*q); N[on]=m_[on]
    elif k=="bottle": far,N[:]=march(O,D)
    elif k=="mesh":
        for (a,b,c),s,u,v,on in sheets_(t,O,D): on=on&(s<far); far=np.where(on,s,far); n=t["n"]; N[on]=(n[a]*(1-u-v)[on,None]+n[b]*u[on,None]+n[c]*v[on,None])
        N=unit(N); N=np.where(((D*N).sum(-1)>0)[:,None],-N,N)
    elif k=="tri":
        a,b,c=t["p"]; e1,e2=b-a,c-a; n=np.cross(e1,e2); q=O-a; den=-(D@n); m=np.cross(q,D); s=(q@n)/np.where(np.abs(den)<1e-9,1e-9,den); u=(m@e2)/np.where(np.abs(den)<1e-9,1e-9,den); v=-(m@e1)/np.where(np.abs(den)<1e-9,1e-9,den); hit=(s>1e-3)&(u>=0)&(v>=0)&(u+v<=1); far=np.where(hit,s,np.inf); N[:]=unit(n); N=np.where(((D@n)>0)[:,None],-N,N)
    elif k=="ring":
        c,n,r,w=t["mid"],t["n"],t["r"],t["w"]; q=O-c; dn,qn=D@n,q@n; d2,q2=D-dn[:,None]*n,q-qn[:,None]*n; A=(d2*d2).sum(-1)+1e-9; B=(d2*q2).sum(-1); C=(q2*q2).sum(-1)-r*r; h=B*B-A*C; sq=np.sqrt(np.clip(h,0,None))
        for z in ((-B+sq)/A,(-B-sq)/A): far=np.where((h>0)&(z>1e-3)&(np.abs(qn+z*dn)<w),z,far)
        hit=np.isfinite(far); v=q2[hit]+far[hit,None]*d2[hit]; n_=unit(v); N[hit]=np.where(((n_*D[hit]).sum(-1)>0)[:,None],-n_,n_)
    elif k=="slab":
        o,X,Z,e=t["o"],t["ax"],t["az"],t["e"]; M=np.stack([X,A3(0,1,0),Z]); o_=(O-o)@M.T; d_=D@M.T; d_=np.where(np.abs(d_)<1e-9,1e-9,d_); t1,t2=(-e-o_)/d_,(e-o_)/d_; lo=np.minimum(t1,t2); hi=np.maximum(t1,t2); n_=lo.max(-1); f_=hi.min(-1); hit=(n_<f_)&(n_>1e-3); far=np.where(hit,n_,np.inf); p=o_+np.where(hit,n_,0)[:,None]*d_; ax=lo.argmax(-1); q=np.zeros_like(D); q[np.arange(len(D)),ax]=-np.sign(d_[np.arange(len(D)),ax]); soft=np.clip((np.abs(p)/e-.86)/.14,0,1)**2*np.sign(p)*.9; soft[:,1]*=.4; N=unit(q+soft)@M
    return far.astype(F4),N.astype(F4)
def near_(t,O,D): oc=t["mid"]-O; s=(oc*D).sum(-1); return ((oc*oc).sum(-1)-s*s<t["rad"]**2)&(s>-t["rad"])
def cast(O,D,skip=None):
    """The first thing on each ray: distance, normal, number of the thing (-1 the wall, -2 the ground)."""
    n=len(D); far=np.full(n,np.inf,F4); N=np.zeros((n,3),F4); who=np.full(n,-9,np.int16)
    z=np.where(D[:,2]<-1e-6,-O[:,2]/np.where(D[:,2]<-1e-6,D[:,2],-1),np.inf); y=np.where(D[:,1]<-1e-6,-O[:,1]/np.where(D[:,1]<-1e-6,D[:,1],-1),np.inf); far=np.minimum(z,y).astype(F4); w=z<y; who[w]=-1; N[w]=(0,0,1); who[~w]=-2; N[~w]=(0,1,0); who[~np.isfinite(far)]=-9
    for i,t in enumerate(T):
        if t["mat"]==skip: continue
        k=np.nonzero(near_(t,O,D))[0]
        if len(k): f,m=meet(t,O[k],D[k]); b=f<far[k]; far[k[b]]=f[b]; N[k[b]]=m[b]; who[k[b]]=i
    return far,N,who
def shade_(P,D,most):
    """How much light comes through along D: paper lets some color pass."""
    out=np.ones((len(P),3),F4)
    for t in T:
        k=np.nonzero(near_(t,P,D))[0]
        if t["mat"]=="pin": continue
        if len(k) and t["mat"]==GLASS:
            f,nn=meet(t,P[k],D[k]); on=f<(most[k] if np.ndim(most) else most); b=k[on]
            if len(b): co=np.abs((nn[on]*D[b]).sum(-1)); h=P[b,1]+f[on]*D[b,1]-LEDGE; wet=1-ease((h-WATER)/.01); out[b]*=(A3(.80,.90,.88)*((.22+.72*ease(co/.55))*(1-.25*wet)+1.5*wet*ease((co-.90)/.08))[:,None])
            continue
        if len(k) and t["kind"]=="mesh":
            c=np.zeros(len(k)); lim=most[k] if np.ndim(most) else most
            for _,f,u,v,on in sheets_(t,P[k],D[k]): c+=on&(f<lim)
            out[k]*=(1.05*L(t["mat"])**.72+.01)**c[:,None]; continue
        if len(k): f,nn=meet(t,P[k],D[k]); on=f<(most[k] if np.ndim(most) else most); b=k[on]
        if len(k) and t["mat"]=="skin": co=np.abs((nn[on]*D[b]).sum(-1)); out[b]*=(.90*SKIN**(.20/np.clip(co,.16,1))[:,None])*(.45+.55*ease(co/.45))[:,None]; continue
        if len(k): out[b]*=(L(t["mat"])*.42 if t["mat"][0]=="#" else 0.)
    return out
# ---- the ground: rounded stones in rows, their wet joints, puddles, paper bits
GX,GZ,GS=(-2.6,2.6),(0.,5.2),330
def ground():
    w,h=round((GX[1]-GX[0])*GS),round((GZ[1]-GZ[0])*GS); g=np.random.default_rng(3); y,x=(np.mgrid[0:h,0:w]/GS).astype(F4); x=x+GX[0]; a,b=.52,.36; bow=.10*np.sin(x*1.15+.4)+.012*nz(h,w,60,1); r=(y+bow)/b; row=np.floor(r); rs=g.uniform(0,1,400); cx=x/a*(1)+rs[row.astype(int)%400]+.03*np.sin(x*3.1+row*1.7); col=np.floor(cx); u,v=cx-col-.5,r-row-.5; idn=((row*131+col*71)%997).astype(int); jx,jy,hh,tn=(g.uniform(-1,1,997)[idn] for _ in range(4)); u=u+.035*nz(h,w,9,2)+.03*jx; v=v+.035*nz(h,w,9,4)+.03*jy
    q=(np.abs(u/.485)**9+np.abs(v/.48)**9)**(1/9); top=np.ones_like(q); stone=.0125*(1-np.exp(-top*26))+.0009*nz(h,w,3.2,7)+.0011*nz(h,w,11,8); pool=nz(h,w,95,24)*.7+nz(h,w,38,12)*.32; pool=pool+1.9*np.exp(-(((x-.15)/.62)**2+((y-.40)/.17)**2))+1.5*np.exp(-(((x+1.05)/.42)**2+((y-.62)/.16)**2))+1.3*np.exp(-(((x+.35)/.55)**2+((y-1.95)/.24)**2))-.35; lev=.0055+.0088*np.clip(pool,-1,1.6); depth=np.clip((lev-stone)/.0032,0,1); top_=np.maximum(stone,lev); gy,gx=np.gradient(top_*GS); f=ease(depth); gx=np.where(f>.99,0,gx); gy=np.where(f>.99,0,gy)
    tint=np.ones(x.shape+(3,),F4)*(1+.07*nz(h,w,2.2,9)+.06*nz(h,w,6,10))[...,None]*(.42+.58*ease(top/.035))[...,None]
    im=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(im); n=0
    for _ in range(n):                                                                    # paper bits, thick by the chair and the wall, thin toward us
        if g.uniform()<.62: px,pz=g.normal(.30,.62),abs(g.normal(.55,.42))+.03
        else: px,pz=g.uniform(-2.3,2.3),g.uniform(.05,2.3)
        c=tuple(round(255*v) for v in hx(PAPER[g.integers(4)])); s=g.uniform(.012,.023)*GS; X,Y=(px-GX[0])*GS,pz*GS; t=g.uniform(0,6.28); m=g.integers(3)
        if m==0: d.ellipse((X-s*.8,Y-s*.8,X+s*.8,Y+s*.8),fill=c+(255,))
        else: q_=[(X+math.cos(t+o)*s*(1.15 if m==1 else 1),Y+math.sin(t+o)*s*(1.15 if m==1 else 1)) for o in ((.42,2.72,3.56,5.86) if m==1 else (0,2.1,4.2))]; d.polygon(q_,fill=c+(255,))
    e=np.asarray(im,F4)/255; bits=e[...,3]; return dict(gx=gx,gy=gy,f=f,tint=tint.astype(F4),top=top,bits=bits,col=lin(e[...,:3]))
def wallmap():
    h,w=900,1300; a=nz(h,w,46,41)*.5+nz(h,w,15,42)*.35; fine=nz(h,w,1.6,43)*.6+nz(h,w,4.5,44)*.5; gy,gx=np.gradient(fine+1.4*nz(h,w,24,46)); return dict(a=a,gx=gx,gy=gy,fine=fine)
def pick(M,k,X,Y):
    a=M[k]; h,w=a.shape[:2]; q=w-2.; X=q-np.abs(np.mod(X,2*q)-q); X=np.clip(X,0,w-1.01); Y=np.clip(Y,0,h-1.01); i,j=X.astype(int),Y.astype(int); f,g=(X-i),(Y-j)
    if a.ndim==3: f,g=f[:,None],g[:,None]
    return (a[j,i]*(1-f)+a[j,i+1]*f)*(1-g)+(a[j+1,i]*(1-f)+a[j+1,i+1]*f)*g
LAMPC=A3(1.,.56,.22); SRC=dict(day=A3(-2.82,1.655,1.386),night=A3(-3.02,1.62,1.386))
MOOD=dict(day=dict(amb=A3(.42,.66,.86)*.60,wall="#93A0A2",stone="#5C6A74",sky=A3(.44,.64,.84)*.50,src=A3(1.,.70,.38)*6.6,soft=.018),night=dict(amb=A3(.23,.36,.68)*.27,wall="#73879A",stone="#4C5868",sky=A3(.10,.16,.36)*.22,src=A3(1.,.555,.205)*6.4,soft=.019))
LAMPC=A3(1.,.56,.20)
def gobo(P,name):
    """The light comes between two houses: a slanting patch whose top fades out long before the digits."""
    S_=SRC[name]; W_=S_+(P-S_)*(S_[2]/np.maximum(S_[2]-P[:,2],.3))[:,None]; x,y=W_[:,0],W_[:,1]; u=x-.30*(y-.9); day=name=="day"; mid,half,n_=(.13,1.42,4.6) if day else (.17,1.50,3.0); y=y+(.05 if day else .03)*((u-mid)/half)**2+(.085 if WIDE else .090)     # one calm arch, no straight edge under the digits
    q=(np.abs((u-mid)/half)**n_+(np.maximum(y-.42,0)/(1.16 if day else 1.19))**n_)**(1/n_); g_=1-ease((q-(.70 if day else .63))/(.31 if day else .39)); low=1.
    if WIDE: low=np.where((P[:,2]>.575)&(P[:,1]<LEDGE),np.exp(-((LEDGE-P[:,1])/.085)**2),1.)
    return g_*low*(P[:,2]<.5803)
def light(P,N,name,lamp,seed,soft=6,flat=False):
    m=MOOD[name]; g=np.random.default_rng(seed); up=N[:,1]*.5+.5; front=np.clip(N[:,2],0,1); h=P[:,1]-LEDGE; occ=np.where(P[:,2]<.02,.55+.45*ease(h/.30),1.)*np.where((h>-.01)&(h<.02)&(P[:,2]>.02),.55+.45*ease(P[:,2]/.22),1.)*np.where((P[:,2]>.575)&(h<-.02),1-(.50 if not WIDE else .62 if name=='night' else .50)*ease((-.02-h)/(.30 if WIDE else .43)),1.)*np.where(h<-.449,(1. if WIDE else .72+.28*ease((P[:,2]-.58)/.6))*1.,1.); C=m["amb"]*((.45+.55*up+.25*front)*occ)[:,None]
    v=unit(lamp-P); nl=np.clip((N*v).sum(-1),0,1); go=gobo(P,name); k=np.nonzero(nl*go>.003)[0]
    if len(k):
        s=np.zeros((len(k),3),F4)
        for _ in range(soft): q=lamp+g.normal(0,m["soft"],3).astype(F4)-P[k]; dq=np.linalg.norm(q,axis=-1); s+=shade_(P[k]+N[k]*.002,q/dq[:,None],dq)
        C[k]+=m["src"]*(nl[k]*go[k])[:,None]*s/soft
    return C+m["src"]*(.020*np.exp(-((P[:,0]-.2)/1.0)**2)*np.exp(-np.clip(P[:,2],0,9)/.8)*(h<.6)*(N[:,2]<.5))[:,None]
def color(P,N,D,who,name,lamp,W_,G_,seed,deep):
    m=MOOD[name]; n=len(P); out=np.zeros((n,3),F4); out[:]=m["sky"]
    k=np.nonzero(who==-1)[0]
    if len(k):
        p=P[k]; X,Y=(p[:,0]+2.6)*250,(p[:,1])*250+4; a=pick(W_,"a",X,np.clip(Y,0,890)); q=unit(np.stack([-pick(W_,"gx",X,Y)*.10,-pick(W_,"gy",X,Y)*.10,np.ones(len(k))],-1).astype(F4)); base=L(m["wall"])*(1+.085*a+.035*pick(W_,"fine",X,Y))[:,None]; high=high=1-.48*ease((p[:,1]-1.38)/.65); out[k]=base*light(p,q,name,lamp,seed,28 if deep else 2)*(high)[:,None]
    for i,t in enumerate(T):
        k=np.nonzero(who==i)[0]
        if not len(k): continue
        p,q,d=P[k],N[k],D[k]; mat=t["mat"]
        if mat==GLASS:
            co=np.clip(-(q*d).sum(-1),.02,1); wet=p[:,1]-LEDGE<WATER; e_=np.where(wet,1/1.33,1.).astype(F4); d1=unit(refract(d,q,e_)); o=p-q*.0025; o[:,1]=np.maximum(o[:,1],LEDGE+.002); te,ne=march(o+d1*.004,d1); te=np.where(np.isfinite(te),te+.004,.01); f1,n1,w1=cast(o,d1,GLASS); in_=f1<te; ex=o+te[:,None]*d1; d2=unit(np.where(wet[:,None],refract(d1,-ne,np.where(wet,1.33,1.).astype(F4)),d1)).astype(F4); o2=ex+d2*.004; o2[:,1]=np.maximum(o2[:,1],LEDGE+.002); f2,n2,w2=cast(o2,d2,GLASS); f_=np.where(in_,f1,np.where(np.isfinite(f2),f2,0)); o3=np.where(in_[:,None],o,o2); d3=np.where(in_[:,None],d1,d2); bk=color(o3+f_[:,None]*d3,np.where(in_[:,None],n1,n2),d3,np.where(in_,w1,w2),name,lamp,W_,G_,seed,deep)
            foot=(~in_)&(ex[:,1]<LEDGE+.004); r_=np.hypot(ex[:,0]-BOT[0],ex[:,2]-BOT[1]); bk[foot]=((m['src']*.066+m['amb']*.25)*(.80+3.2*r_[:,None])*A3(.92,1.,.97))[foot]     # through the base one sees the stone it stands on
            thick=np.clip(.16/co,0,2.2); out[k]=bk*(A3(.58,.84,.80)**(thick*np.where(wet,1.35,1.))[:,None])*(1-.62*ease((.62-co)/.40))[:,None]; fz=.04+.96*(1-co)**5; out[k]+=m["sky"]*(fz*.9)[:,None]
            ph=np.arctan2(q[:,0],q[:,2]); hh=(p[:,1]-LEDGE)/TALL; go=gobo(p,name); out[k]+=m["src"]*((.34*np.exp(-((ph+.66)/.10)**2)*ease((hh-.05)/.06)*(1-ease((hh-.92)/.05))+.13*np.exp(-((ph-1.0)/.08)**2)*ease((hh-.05)/.06))*(.25+.75*go))[:,None]+m["src"]*(.11*np.exp(-(((p[:,1]-LEDGE)-WATER)/.0032)**2))[:,None]; continue
        c=light(p,q,name,lamp,seed,(8 if name=='day' else 14) if deep else 2)
        if mat[0]=="#":
            b=light(p-q*.003,-q,name,lamp,seed+1,(8 if name=='day' else 14) if deep else 2); gr=1+.035*np.sin(p[:,0]*610+p[:,1]*370)*np.sin(p[:,1]*590); out[k]=L(mat)*(c*.80)+L(mat)**1.05*b*1.1
            if t["kind"]=="mesh":                                                             # thin paper: what is behind it shines through; one fold, one cut edge
                o=p+d*.004; fb,nb,wb=cast(o,d); bk=color(o+np.where(np.isfinite(fb),fb,0)[:,None]*d,nb,d,wb,name,lamp,W_,G_,seed,False); out[k]=out[k]*.86+np.clip(bk,0,1.6)*L(mat)**.62*.42
                v=p-t["hub"]; hz=v@t["f"]; X,Y=v@t["X"],v@t["Y"]; a=t["a"]; along,side=X*math.cos(a)+Y*math.sin(a),-X*math.sin(a)+Y*math.cos(a); flat=hz<.030; a2=.30*t["w"]; al2,sd2=along*math.cos(a2)+side*math.sin(a2),-along*math.sin(a2)+side*math.cos(a2); gr=gr*(1-.26*np.exp(-(sd2/.0024)**2)*flat+.22*np.exp(-((sd2-.0048)/.0024)**2)*flat); out[k]+=(c*.30)*(np.exp(-((side-.0010)/.0022)**2)*flat)[:,None]
            out[k]*=gr[:,None]; continue
        if mat=="ledge":
            n_=pick(W_,"a",(p[:,0]+2.6)*250,p[:,2]*700+(p[:,1]<LEDGE-.02)*(500-p[:,1]*250)); fi=pick(W_,"fine",(p[:,0]+2.6)*250,p[:,2]*250+400-p[:,1]*250); out[k]=L("#7C8482")*c*(1+.10*n_+.05*fi)[:,None]*(1-.30*ease((LEDGE-.02-p[:,1])/.1))[:,None]; 
            top=p[:,1]>LEDGE-.004; bx,bz=BOT; dx,dz=p[:,0]-bx,p[:,2]-bz; rr=np.hypot(dx,dz); out[k]*=(1-.90*(top&(rr>.0975))*(.86*np.exp(-(np.maximum(rr-.101,0)/.0075)**1.4)+.24*np.exp(-np.maximum(rr-.095,0)/.040)).clip(0,1))[:,None]                       # the foot stands on the stone
            v=np.array([bx-lamp[0],bz-lamp[2]]); v=v/np.hypot(*v); under=top&(rr<.103); out[k[under]]=m['src']*.056+m['amb']*.22; a_,t_=dx*v[0]+dz*v[1],-dx*v[1]+dz*v[0]; w_=np.clip(.060*(1-(a_-.10)/.17),0,.07); inn=ease((a_-.100)/.012)*(1-ease((a_-.27)/.10)); spot_=inn*(.62*np.exp(-((np.abs(t_)-w_)/.0065)**2)+.34*np.exp(-(t_/(.010+.55*w_))**2))+.55*np.exp(-((a_-.255)/.030)**2-(t_/.010)**2); out[k]+=m["src"]*(top*spot_*gobo(p,name)*.115)[:,None]          # what the water gathers
            continue
        if mat==WOOD: g_=1+.09*np.sin(p[:,0]*46+3*np.sin(p[:,2]*8+p[:,1]*5))+.05*np.sin(p[:,0]*170+p[:,2]*30); out[k]=L("#B9A183")*c*g_[:,None]
        else: out[k]=L("#D9A43A" if mat=="pin" else "#2A2E36" if mat==IRON else "#D8CDB8")*c
        l=unit(lamp-p); h=unit(l-d); out[k]+=(m["src"]*.05*gobo(p,name)[:,None])*(np.clip((q*h).sum(-1),0,1)**38)[:,None]
    k=np.nonzero(who==-2)[0]
    if len(k):
        p,d=P[k],D[k]; X,Y=(p[:,0]-GX[0])*GS,p[:,2]*GS; f=np.full(len(k),.35,F4); gx,gy=pick(G_,"gx",X,Y),pick(G_,"gy",X,Y); far=np.linalg.norm(p-EYE,axis=-1); calm=.55*(1-.92*ease((p[:,2]-(1.15 if not WIDE else -1.))/.75)); plain=ease((p[:,2]-(1.15 if not WIDE else -1.))/.75)[:,None]; gx=gx*calm*1.25; gy=gy*calm*1.25; q=unit(np.stack([-gx,np.ones(len(k)),-gy],-1).astype(F4)); bits=pick(G_,"bits",X,Y); base=L(m["stone"])*(pick(G_,"tint",X,Y)*(1-.85*plain)+.85*plain*.92)*.50*(1-.55*f)[:,None]; base=base*(1-bits[:,None])+pick(G_,"col",X,Y)*bits[:,None]*(1-.25*f)[:,None]; c=light(p,q,name,lamp,seed,6 if deep else 2); front=1-.62*ease((p[:,2]-1.0)/2.4); out[k]=base*c*front[:,None]
        if deep:                                                                                  # the wet: a mirror for what stands above it
            calm_=np.ones((len(k),1),F4) if WIDE else ease((p[:,2]-.80)/1.08)[:,None]; gr=np.random.default_rng(int(abs(p[0,0])*1e5)+int(p[0,2]*1e5)); acc=np.zeros((len(k),3),F4); M_=12
            for z in range(M_):                                                              # a wet stone is a mirror that blurs, most of all up and down
                ro=.050; mir=unit(np.stack([-gx*.55+gr.normal(0,.35,len(k))*ro,np.ones(len(k)),-gy*.45+gr.normal(0,1.,len(k))*ro],-1).astype(F4)); r_=d-2*(d*mir).sum(-1,keepdims=True)*mir; r_[:,1]=np.abs(r_[:,1])+.01; r_=unit(r_); o=p+A3(0,.004,0); o[:,2]=np.maximum(o[:,2],.586); fr,nr,wr=cast(o,r_); pr=o+np.where(np.isfinite(fr),fr,0)[:,None]*r_; cr=color(pr,nr,r_,wr,name,lamp,W_,G_,seed+7,False); co=np.clip(-(d*mir).sum(-1),0,1); fz=.035+.965*(1-co)**5; wet=np.clip((fz*2.5+.05+.05*f)*(1-.55*bits*(1-f)),0,.85); acc+=(np.minimum(cr,2.)*(1-calm_)+m['amb']*L(m['wall'])*.45*calm_)*wet[:,None]/M_
            out[k]+=acc*(.42+.58*front)[:,None]
    return out
READY={}
def tile(a):
    """One piece of the picture, drawn k times as large and scaled down."""
    view,name,x0,y0,x1,y1,k=a; see(view); lamp=SRC[name]
    if not READY: scene(); READY.update(G=ground(),W=wallmap())
    ys,xs=y0+(np.arange((y1-y0)*k)+.5)/k,x0+(np.arange((x1-x0)*k)+.5)/k; Y,X=np.meshgrid(ys,xs,indexing="ij"); D=rays(X.ravel(),Y.ravel()); O=np.broadcast_to(EYE,D.shape).astype(F4); f,N,w=cast(O,D); p=O+f[:,None]*D; C=np.minimum(color(p,N,D,w,name,lamp,READY["W"],READY["G"],5,True),2.); thing=(w>=1).astype(F4); z=np.where(thing>0,.62,.06+.10*np.clip(p[:,2],0,4)).astype(F4)
    out=np.dstack([C.reshape(len(ys),len(xs),3),thing.reshape(len(ys),len(xs)),z.reshape(len(ys),len(xs))]); return out.reshape(y1-y0,k,x1-x0,k,5).mean((1,3))
def finish(view,C):
    h,w=C.shape[:2]; y=np.arange(h)+.5; s=4; pad=200; b=C*np.clip((C@A3(.2126,.7152,.0722)-.85)/.6,0,1)[...,None]; b=np.pad(b,((pad,pad),(pad,pad),(0,0))); sz=(b.shape[1]//s,b.shape[0]//s); bl=0
    for q,m in ((9,.35),(38,.30)): bl=bl+m*np.stack([np.asarray(Image.fromarray(blur(np.asarray(Image.fromarray(b[...,i]).resize(sz,Image.BOX)),q/s)).resize((b.shape[1],b.shape[0]),Image.BICUBIC)) for i in range(3)],-1)
    C=C+bl[pad:-pad,pad:-pad]*ease((y-VIEWS[view]["glow"])/160)[:,None,None]; f=lambda v: np.where(v>.6,.6+.4*(1-np.exp(-(v-.6)/.55)),v); m=C.max(-1,keepdims=True); return srgb(np.clip(.45*f(C)+.55*C*f(m)/np.maximum(m,1e-6),0,1))*255
def white(im,a,b,x0=.08,x1=.92):
    """How white stands on the rows from a to b, at the least; one dot in a thousand is let go."""
    v=im[round(a*len(im)):round(b*len(im)),round(x0*im.shape[1]):round(x1*im.shape[1])]/255; return 1.05/(np.percentile(lin(v)@np.array([.2126,.7152,.0722]),99.9)+.05)
if __name__=="__main__":
    folder=sys.argv[1]; rough="rough" in sys.argv
    with ProcessPoolExecutor(4) as pool:
        for view in [v for v in sys.argv[2:] if v in VIEWS] or list(VIEWS):
            (w,h),(a0,b0,a1,b1)=VIEWS[view]["size"],VIEWS[view]["box"]; X=[*range(0,w,120),w]; Y=[*range(0,h,60),h]
            for i,name in ((1,"day"),(3,"night")):
                J=[(view,name,x0,y0,x1,y1,1 if rough else 4 if x1>a0 and x0<a1 and y1>b0 and y0<b1 else 2) for y0,y1 in zip(Y,Y[1:]) for x0,x1 in zip(X,X[1:])]; C=np.zeros((h,w,5),F4)
                for j,o in zip(J,pool.map(tile,J,chunksize=4)): C[j[3]:j[5],j[2]:j[4]]=o
                im,al=finish(view,C[...,:3]),C[...,3]; rows=np.nonzero((al>.5).any(1))[0]; crown=rows.min()/h; peak=round(crown-(.0364 if view=='tall' else .025),3); low=peak+(.0225 if view=='tall' else 0); e=int((peak+.27)*h); fade=1-np.clip((np.arange(e)-(e-.05*h))/(.05*h-2),0,1)
                print(view,name,"crown %.4f, lowest %.4f, peak %.3f | white behind the clock at least %.2f, behind the names %.2f"%(crown,rows.max()/h,peak,white(im,.03,low),white(im,.62 if view=="tall" else .67,.88)),flush=True)
                q=np.uint8((im+np.random.default_rng(2).normal(0,1.5,(h,w,1))).clip(0,255)+.5); Image.fromarray(q).save(f"{folder}/{view}-{i}.webp",quality=93,method=6); Image.fromarray(np.dstack([q[:e],np.uint8(np.clip(al[:e]*fade[:,None],0,1)*255+.5)])).save(f"{folder}/front-{view}-{i}.webp",quality=92,method=6)
                if i==1: Image.fromarray(np.uint8(C[...,4]*255)).resize((207,448) if view=="tall" else (448,285),Image.BOX).convert("RGB").save(f"{folder}/depth-{view}.webp",quality=90,method=6)
