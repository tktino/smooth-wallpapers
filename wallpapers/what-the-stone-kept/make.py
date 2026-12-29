"""What the Stone Kept: a plain gray stone on dark slate, broken open; its hollow is full of violet crystals. By day a warm light from the upper left falls in; by night the hollow glows by itself, on the inner rim and on the slate.
  python3 -W ignore wallpapers/what-the-stone-kept/make.py <folder> [tall] [wide] [near]      (STEP=1 draws it small and fast; near: only the stone, large)"""
import os, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[2] / q) for q in ("tools", "tools/styles")]
from finds import *

# u: dots of the picture to a unit; at: the middle of the broken face, across in units and down; top, low: where the calm behind the clock ends and the calm below begins, and over how much; names: where the first row of names begins
VIEWS = dict(tall=dict(size=(1082, 2342), u=12, at=(-.8, .3116), top=(.19, .09), low=(.40, .14), names=.60), wide=dict(size=(2200, 1400), u=12, at=(33., .392), top=(.232, .15), low=(.50, .23), names=.66))
STEP = float(os.environ.get("STEP", 1.5))                        # dots drawn for each dot of the picture; the stone itself has twice as many, three
def window(name, box, step, pad):
    """What is drawn: a box of the picture, in dots."""
    global VIEW, W, H, K, PAD, CW, CH, CEN, OFF, C0
    VIEW = v = VIEWS[name]; u = v["u"]; W, H = v["size"]; x, y, w, h = box; K, PAD, CW, CH = round(u * step), pad, w / u, h / u; CEN = A3((v["at"][0], (.5 - v["at"][1]) * H / u, 0)); OFF = A3(((x + w / 2 - W / 2) / u, (H / 2 - y - h / 2) / u, 0)); C0 = CEN - OFF
TIP=22.; RX,RY,DEEP=20.,11.7,12.0; TURN=6.; MID,REACH=-8.4,15.6            # the body is a third wider than the broken face; its middle lies this deep                        # the stone: its middle, how far its face looks up, its size, how deep, how it lies
R=rot(x=-TIP)@rot(z=TURN)                                                                    # face of the stone -> picture
if (R@A3((0,0,1)))[1]<0: R=rot(x=TIP)@rot(z=TURN)
TAU=2*math.pi
wave=lambda t,a,sd: sum(a/(k**1.15)*np.cos(k*t+np.random.default_rng(sd+k).uniform(0,TAU)) for k in range(2,9))
def poly(t,n,sd,j):
    "a broken outline: uneven straight runs between a few corners"
    q=np.random.default_rng(sd); c=(np.arange(n)+q.uniform(-.28,.28,n))*TAU/n; m=1+q.uniform(-j,j,n); P=np.c_[m*np.cos(c),m*np.sin(c)]; P=np.vstack([P[-1:],P,P[:2]]); t=np.mod(A3(t),TAU); best=np.zeros_like(t)
    for a,b in zip(P[:-1],P[1:]):
        d=b-a; den=np.cos(t)*d[1]-np.sin(t)*d[0]; den=np.where(np.abs(den)<1e-9,1e-9,den); rr=(a[0]*d[1]-a[1]*d[0])/den; w=((rr*np.cos(t)-a[0])*d[0]+(rr*np.sin(t)-a[1])*d[1])/(d@d); best=np.where((rr>0)&(w>=-1e-6)&(w<=1+1e-6),np.maximum(best,rr),best)
    return best
_t=np.linspace(0,TAU,1441)
def _soft(v,w): e=np.r_[v[:-1],v[:-1],v[:-1]]; k_=np.exp(-.5*(np.arange(-60,61)/w)**2); k_/=k_.sum(); return np.r_[np.convolve(e,k_,"same")[1440:2880],np.convolve(e,k_,"same")[1440]]
_o=_soft(poly(_t,8,5,.09),16)/.93; _i=_soft(poly(_t,7,12,.10),30)*(.905+.045*np.cos(_t-1.9)+.02*np.cos(2*_t+.6))/.95
outer=lambda t: np.interp(np.mod(t,TAU),_t,_o)+sum(.0036*np.cos(k*A3(t)+q) for k,q in zip(range(9,34),np.random.default_rng(6).uniform(0,2*math.pi,25)))
inner=lambda t: np.interp(np.mod(t,TAU),_t,_i)+wave(A3(t),.016,40)
def rock(p,q,u,v):
    """The crust: plain, gray, matte."""
    return np.broadcast_to(hx("#87827D"),p.shape+(3,)).astype(F4),0*p,0,0
rock.rough=1
BANDS=[(0,"#8C82A6",.04),(.13,"#B3AEBB",.035),(.20,"#737A8E",.05),(.37,"#4F4A68",.05),(.52,"#A2A0A8",.045),(.64,"#7E7F8A",.04),(.80,"#77726D",.05)]      # from the hollow outward: where a band begins, its color, how soft its border is; one is almost clear
def face(p,q,u,v):
    """The broken edge. u: from the hollow outward. Every border between two layers wanders by itself and is soft."""
    fog=nz(p,q,6,61); C=np.broadcast_to(hx(BANDS[0][1]),p.shape+(3,)).copy()
    for i,(at,c,w) in enumerate(BANDS[1:]): t=ease((u-at-.030*nz(p,q,7,70+i)-.012*nz(p,q,2.2,80+i))/w+.5); C=C+(hx(c)-C)*t[...,None]
    C=C*(1+.08*fog*(u<.62)+.05*nz(p,q,1.6,25)+.04*nz(p,q,.35,26))[...,None]; return C.astype(F4),.10*nz(p,q,3.4,27)+.05*nz(p,q,1.3,28),.04,0
face.rough=.8
def slate(p,q,u,v):
    """Cleft slate: a fine grain along one direction, calm."""
    a_=.42; x,y=p*math.cos(a_)+q*math.sin(a_),-p*math.sin(a_)+q*math.cos(a_)
    grain=nz(x*.22,y,1.5,37); f=nz(p,q,.8,39,.5); cl=nz(x*.5,y,18,41); a=hx("#4C5561")*(1+.07*cl+.05*grain+.03*f)[...,None]; return a,.10*grain+.04*f+.30*nz(x*.4,y,9,43),0,0
slate.rough=.6
def facet(s,P4,along,rnd):
    """One flat side of a crystal; P4: its four corners."""
    a,b,c,d=map(A3,P4); u=np.linspace(0,1,4)[:,None,None]; v=np.linspace(0,1,4)[None,:,None]; P=(a*(1-v)+b*v)*(1-u)+(d*(1-v)+c*v)*u; al=np.broadcast_to(along[0]+(along[1]-along[0])*u[...,0],(4,4)); s.sheet(P,np.dstack([al,np.full((4,4),rnd)]),CR,two=True)
CR=lambda p,q,u,v:(np.ones(p.shape+(3,),F4)*128,0*p,0,0)
KIND=lambda o: (lambda q: 1 if q<11 else 2 if q<19 else 0)(int(abs(math.sin(float(A3(o)@(1.7,2.9,4.3))*91.7))*1e4)%100)      # a few pale ones, a few smoky ones
GIRD=.55                                                                                       # along a crystal: 0 its foot, here the six sides end, 1 its tip
def crystal(s,g,o,ax,r,h,cap):
    """Six sides and a pointed cap whose six facets are not alike. r: how thick, h: how far its sides stand out of the wall."""
    ax=unit(ax); e=unit(np.cross(ax,(.3,.9,.2))); f=np.cross(ax,e); t=np.arange(7)*TAU/6+g.uniform(0,TAU); w=1+.13*np.cos(2*t+g.uniform(0,TAU)); lean=g.uniform(0,TAU); o=A3(o); ring=lambda z,m: o+ax*z+(np.cos(t)*w*m)[:,None]*e+(np.sin(t)*w*m)[:,None]*f; lo,mid=ring(-r*.9,r*1.03),ring(h,r)+ax*(np.cos(t+lean)*r*.20)[:,None]; tip=o+ax*(h+cap)+(e*math.cos(lean)+f*math.sin(lean))*r*.20; code=round(r*10)+100*KIND(o)
    for i in range(6): facet(s,(lo[i],lo[i+1],mid[i+1],mid[i]),(0,GIRD),code+g.uniform(.02,.97)); facet(s,(mid[i],mid[i+1],tip,tip),(GIRD,1),code+g.uniform(.02,.97))
CRACKS=(((21,-5),(27,-8.2),(33,-8.6),(38,-11.4),(46,-12.2)),((-21,-7),(-28,-10.6),(-33,-10.9),(-41,-14.6)))                    # away from the stone, seen from its middle
def cracks(x,y):
    """Two cracks in the slate: how dark, and how bright the edge that looks to the light is."""
    dark,lit=0*x,0*x; zig=lambda v,n,sd: np.interp(v,np.arange(-90,91)*n+.3*n*np.sin(np.arange(181)*7.1+sd),np.random.default_rng(sd).uniform(-1,1,181)); w=.42*zig(x+.3*y,2.1,51)+.16*zig(x-.4*y,.8,52)
    for P_ in map(A3,CRACKS):
        L_=np.linalg.norm(np.diff(P_,axis=0),axis=1).sum(); best,side,run,l0=np.full(x.shape,1e9,F4),0*x,0*x,0
        for a,b in zip(P_[:-1],P_[1:]):
            d=b-a; l=np.linalg.norm(d); d=d/l; t=np.clip((x-a[0])*d[0]+(y-a[1])*d[1],0,l); ex,ey=x-a[0]-t*d[0],y-a[1]-t*d[1]; e=np.hypot(ex,ey); m=e<best; n=(-d[1],d[0]) if d[0]>0 else (d[1],-d[0]); best=np.where(m,e,best); side=np.where(m,ex*n[0]+ey*n[1],side); run=np.where(m,(l0+t)/L_,run); l0+=l
        z=.115*(1-run)**.6+.03; on=(best<2)*ease((1-run)/.12); dark=np.maximum(dark,np.exp(-((side+w)/z)**2)*on); lit=np.maximum(lit,np.exp(-((side+w+z*1.7)/(z*.8))**2)*on)
    return dark,lit
def strata(x,y,k):
    """How much brighter or darker the slate is where its thin layers end, and its grain."""
    y=y*1.38; a_=.30; u,v=x*math.cos(a_)+y*math.sin(a_),-x*math.sin(a_)+y*math.cos(a_); h=0*x; tone=0*x
    zig=lambda w,n,sd: np.interp(w,np.arange(-90,91)*n+.32*n*np.sin(np.arange(181)*7.1+sd),np.random.default_rng(sd).uniform(-1,1,181))
    for sd,step,deep in ((61,9.4,.30),(67,6.1,.17)):
        m=v+1.5*nz(u*.30,v*.2,11,sd)+.95*zig(u+.25*v,3.3,sd)+.34*zig(u-.4*v,1.05,sd+1)+.10*zig(u+.7*v,.36,sd+2); z=m/step+sd*.37; n=np.floor(z); q=z-n; on=ease((nz(u*.22+n*17,n*5.3,8,sd+3)+.30)/.30); t=q*step+.05*zig(u,.21,sd+5); wide=np.clip(.75+.55*nz(u*.6+n*9,n*3.1,3.4,sd+4),.12,1.5)*deep/.30; layer=t/(wide/3.3); w_=ease((wide-t)/.05)*ease(t/.04)
        tone=tone+on*(w_*(.10+.13*np.sin(np.floor(layer)*2.4+n)-.10*np.exp(-((layer-np.floor(layer))/.18)**2))-.30*np.exp(-(np.clip(t-wide,0,None)/.16)**2)*(t>wide)*deep/.30+.085*np.sin(n*12.9+1)-.10*np.exp(-np.clip(t-wide,0,None)/1.2)*(t>wide))
    h=.020*nz(u*.5,v,.50,81)+.012*nz(u*.7,v,.20,82); gy,gx=np.gradient(h*k); return np.clip((-gx*SUN[0]+gy*SUN[1])*.40,-.35,.35)+tone+.05*nz(u*.4,v,1.4,84)+.06*nz(u*.7,v,.24,85)+.04*nz(u,v,.12,86)
EDGE=lambda T: 1.0*np.cos(3*T+1)+.8*np.cos(5*T+2)+.45*np.cos(9*T)                          # the edge broke unevenly
def carve():
    g=np.random.default_rng(11); s=Stump("stone",k=K,w=CW,h=CH,pad=PAD,view=np.eye(3),scale=1.); part=s.part={}
    bx_,by_=CW/2+PAD+1,CH/2+PAD+1; x=np.linspace(-bx_,bx_,round(bx_*8.4)); y=np.linspace(-by_,by_,round(by_*8)); X,Y=np.meshgrid(x,y,indexing="ij"); z0=lambda Y: -27.4-(Y-C0[1]+3.7)*.95; loc=np.einsum('ij,abj->abi',np.linalg.inv(R[:2,:2]),np.dstack([X-C0[0],Y-C0[1]])); dent=np.hypot(loc[...,0]/RX,loc[...,1]/RY)<.93*outer(np.arctan2(loc[...,1]/RY,loc[...,0]/RX)); s.sheet(np.dstack([X,Y,z0(Y)-40*dent]),np.dstack([X+OFF[0],(Y+OFF[1])*1.38]),slate,two=True); part["rock"]=len(s.mats)
    q_=np.random.default_rng(23); Nn=q_.normal(size=(22,3)); Nn=Nn/np.linalg.norm(Nn,axis=1)[:,None]; Dd=q_.uniform(.80,.93,22)                      # where pieces broke off
    t=np.linspace(0,TAU,620); h=np.linspace(0,1,190); T,Q=np.meshgrid(t,h,indexing="ij"); a0=math.acos(-MID/REACH); an=math.pi/2-a0+Q*(a0+math.pi/2)                                                # from the broken edge out over the belly and round to the back
    z_=MID+REACH*np.sin(math.pi/2-a0-Q*(math.pi-a0)*1.0) ; z_=MID+REACH*np.cos(a0+Q*(math.pi-a0)); c=np.sin(a0+Q*(math.pi-a0)); lump=1+.050*np.cos(2*T+1.2+2*Q)+.040*np.cos(3*T-1+3*Q)*np.sin(Q*math.pi)+.03*np.cos(5*T+4*Q)*np.sin(Q*math.pi); ro=outer(T)*(1-ease(Q*2.2))+ease(Q*2.2)*(1+.35*(outer(T)-1)); rr=c/c[0,0]*ro*(1+(lump-1)*ease(Q*3)); V=np.dstack([rr*np.cos(T)*c[0,0],rr*np.sin(T)*c[0,0],(z_-MID)/REACH]); fl=np.full(T.shape,1.03)
    for n_,d_ in zip(Nn,Dd): dn=V@n_; fl=np.minimum(fl,np.where(dn>.3,d_/np.maximum(dn,.3),9))
    fl=1+(fl-1)*ease(Q*3.2); rr=rr*fl; z_=MID+(z_-MID)*fl; z_=z_+EDGE(T)*(1-Q)**4
    s.at(R,C0); s.sheet(np.dstack([RX*rr*np.cos(T),RY*(1+.03*ease(Q*5))*rr*np.sin(T),z_]),np.dstack([T*17,Q*40]),rock,two=True,bend=1.)
    T,Q=np.meshgrid(t,np.linspace(0,1,40),indexing="ij"); ro=outer(T)*.965; s.sheet(np.dstack([RX*ro*np.cos(T),RY*ro*np.sin(T),EDGE(T)-.35-5*Q]),np.dstack([T*22,Q*7]),lambda p,q,u,v:(np.ones(p.shape+(3,),F4)*hx("#6A6663"),0*p,0,0),two=True)      # a lining, so that nothing shows between shell and edge
    s.at(R,C0); part["face"]=len(s.mats); u=np.linspace(0,1,60); T,U=np.meshgrid(t,u,indexing="ij"); ri,ro=inner(T),outer(T); q=ri+(ro-ri)*U; s.sheet(np.dstack([RX*q*np.cos(T),RY*q*np.sin(T),.7*np.sin(U*math.pi)+EDGE(T)*U]),np.dstack([RX*q*np.cos(T),RY*q*np.sin(T)]),lambda p,q_,a,b: face(p,q_,b,a),two=True,bend=.6)
    part["bowl"]=len(s.mats); T,Q=np.meshgrid(t,np.linspace(0,1,80),indexing="ij"); c=np.cos(Q*math.pi/2); ri=inner(T); s.sheet(np.dstack([RX*ri*c*np.cos(T),RY*ri*c*np.sin(T),-DEEP*np.sin(Q*math.pi/2)]),np.dstack([T,Q]),CR,two=True); part["crystals"]=len(s.mats)
    spots=[]                                                                                  # side by side: a crystal stands only where there is room for it
    def stand(k_,a,r):
        ri=float(inner(A3(a))); d=math.sqrt(1-k_*k_); o=A3((RX*ri*k_*math.cos(a),RY*ri*k_*math.sin(a),-DEEP*d))
        if any(np.linalg.norm(o-q)<(.72 if r+m>4 else .62)*(r+m) for q,m in spots): return None
        spots.append((o,r)); n=-A3((o[0]/RX**2,o[1]/RY**2,o[2]/DEEP**2)); return o,unit(unit(n)+(0,0,.12)+g.normal(0,.17,3)),d
    for k_,a,r,lift,lx in ((.70,-1.22,3.1,3.0,-.30),(.72,-2.02,2.6,3.5,.26),(.80,-.55,2.7,2.7,.10),(.86,-2.66,2.2,2.4,-.12),(.30,-1.1,2.7,2.3,.12),(.46,2.6,2.3,1.9,-.10),(.50,.5,2.3,2.0,.16),(.86,-.02,1.9,2.2,-.22)):
        q=stand(k_,a,r)
        if q: crystal(s,g,q[0],unit(q[1]*.8+R.T@A3((lx,.86,.18))),r,r*lift,r*1.25)
    for _ in range(16000):
        k_=math.sin(math.acos(g.uniform(.03,1) if _%3 else g.uniform(.03,.30))); rim=k_>.955; r=g.uniform(.36,.66) if rim else g.uniform(.95,1.75)*(1 if _<6000 else .68); a=g.uniform(0,TAU); q=stand(k_,a,r)
        if q: crystal(s,g,q[0],unit(q[1]+R.T@A3((g.normal(0,.12),.45+.25*math.sin(a),0))),r,r*(g.uniform(.6,1.5) if rim else g.uniform(1.,2.1)),r*g.uniform(1.05,1.4))
    for t in np.linspace(0,TAU,520,endpoint=False):                                           # the smallest grow out of the agate itself, along the whole edge
        t=t+g.uniform(-.008,.008); m=float(inner(A3(t)))+g.uniform(-.012,.016); z=g.uniform(.26,.52); n=A3((-math.cos(t),-math.sin(t),0)); crystal(s,g,(RX*m*math.cos(t),RY*m*math.sin(t),-.05),n*.35+(0,0,1)+R.T@A3((0,.30,0))+g.normal(0,.16,3),z,z*g.uniform(.5,1.3),z*g.uniform(1.,1.4))
    s.at(); part["end"]=len(s.mats)
    return s
ALONG=[hx(c) for c in ("#30106A","#5C26B4","#9A60E8","#DCC4FA")]; AT=(0,.34,.70,1.)                 # dark and rich at the foot, pale toward the tip
BY_DAY=(("#F1ECFA","#C3AAEE","#6526C6","#300A80"),("#EDE6F8","#D0BDF0","#A585E2","#7E52CE"),("#CFC3CC","#94809F","#5B4270","#35213F"))      # the stone itself, by day: nearly clear at the root, deepest at the tip; pale ones; smoky ones
SUN=unit((-.50,.52,.69)); P=dict(day=dict(amb=1.,tone=(1.05,1.0,.93),shade=(.42,.51,.66)),night=dict(amb=.34,tone=(.60,.76,1.15),shade=(.40,.50,.85)))
def paint(s,base,name):
    col,a,M,sh=base; p=P[name]; k=K; h,w=a.shape; day=name=="day"; X=np.broadcast_to(((np.arange(w)+.5)/k-s.W/k/2)[None].astype(F4),(h,w)); Y=np.broadcast_to((s.H/k/2-(np.arange(h)+.5)/k)[:,None].astype(F4),(h,w)); f=.5-(Y+OFF[1])*VIEW['u']/H; ID=s.ID; part=s.part; cr=(ID>=part["bowl"])&(ID<part["end"]); L=SUN.astype(F4); Q=np.dstack([X-C0[0],Y-C0[1],s.Z-C0[2]]).astype(F4)
    dot=lambda A,v: A[...,0]*v[0]+A[...,1]*v[1]+A[...,2]*v[2]
    im=col*(np.array(p["shade"],F4)*sh[...,None]+np.array(p["tone"],F4)*(1-sh[...,None]))*p["amb"]
    crust=(ID>=part['rock'])&(ID<part['face']); un=np.hypot(Q[...,0],Q[...,1]/math.cos(math.radians(TIP))); SX,SY=X+OFF[0],Y+OFF[1]
    v1,v2=nz(SX,SY,1.5,21),nz(SX+.4*nz(SX,SY,2,5),SY,.7,22); pit=np.clip(v1-.35,0,None)**2*1.1+.8*np.clip(v2-.45,0,None)**2; hgt=.035*nz(SX,SY,.42,9)+.028*nz(SX,SY,.22,8)-.07*pit; gy,gx=np.gradient(hgt*k*.30); bump=np.clip((-gx*L[0]+gy*L[1])*1.5,-.45,.45); mott=1+.09*nz(SX,SY,5,11)+.06*nz(SX,SY,1.3,12)+.04*nz(SX,SY,.3,13)-.12*np.minimum(pit,1.5); rough=(1+bump)*mott
    ln=np.hypot(Q@R.astype(F4)[:,0]/RX,Q@R.astype(F4)[:,1]/RY); at_=np.arctan2(Q@R.astype(F4)[:,1]/RY,Q@R.astype(F4)[:,0]/RX); uf=(ln-inner(at_))/(outer(at_)-inner(at_)); wf=np.where(ID==part['face'],.40+.60*ease((uf-.78)/.10),0)+crust; sm_=(ID>=part['crystals'])&(ID<part['end']); foot=blurred(sm_.astype(F4),.32*k)*.75+blurred(sm_.astype(F4),1.1*k)*.45; im=im*np.where(ID==part['face'],1-.62*np.clip(foot,0,1),1)[...,None]; im=im*(1+(rough-1)*wf)[...,None]; gs=strata(SX-CEN[0],SY-CEN[1],k); close_=np.exp(-(np.hypot((X-C0[0])/40,(Y-C0[1]+2)/17))**2.4); im=im*(1+(ID==1)*gs*(.10+1.15*close_)*(1-.55*sh)*(1. if day else .45))[...,None]; dk,lt=cracks(X-C0[0],Y-C0[1]); im=im*(1+(ID==1)*(lt*(.38 if day else .35)*(1-.7*sh)-.70*dk))[...,None]
    # ---- one shaft of light: a column along the way of the sun that goes into the hollow
    e1=unit(np.cross(SUN,(0,0,1))); e2=np.cross(SUN,e1); mid=R@A3((RX*.20,-RY*.16,-DEEP*.62)); u1,u2=dot(Q,e1)-mid@e1,dot(Q,e2)-mid@e2; beam=ease((13.-np.abs(u1+.25*u2))/4.)*ease((13.-np.abs(u2))/4.)
    INK=np.array([1.,1.35,.62],F4)
    al,co=np.where(ID==part['bowl'],0,s.P[...,0]),s.P[...,1]; uu,vv=s.P[...,2],s.P[...,3]; kind=np.floor(co/100); rad=np.floor(co%100)/10; rn=co-np.floor(co); point=al>GIRD+1e-4; B_=np.stack([np.interp(al,AT,[c[i] for c in ALONG]) for i in range(3)],-1).astype(F4); B_=np.where((ID==part["bowl"])[...,None],hx("#2A0E5C"),B_)
    big=np.clip((rad-1.6)/.6,0,1); pale=al*(.80+.20*big); B_=np.where((ID==part['bowl'])[...,None],B_,np.stack([np.interp(pale,AT,[c[i] for c in ALONG]) for i in range(3)],-1).astype(F4))
    if day:
        for n_,row in enumerate(BY_DAY): row=[hx(c) for c in row]; B_=np.where(((kind==n_)&(ID!=part['bowl']))[...,None],np.stack([np.interp(al,(0,.30,.66,1.),[c[i] for c in row]) for i in range(3)],-1).astype(F4),B_)
    zc=np.where(cr,s.Z,C0[2]).astype(F4); m=cr.astype(F4); ao=np.ones((h,w),F4)
    for r_,amt in ((.8,.42),(2.4,.45)): zz=blurred(zc*m,r_*k)/np.maximum(blurred(m,r_*k),.02); ao*=1-amt*np.clip((zz-zc)/(r_*1.3),0,1)
    wide=rad*np.where(point,1-uu,1.); edge=np.clip(1-np.minimum(vv,1-vv)*wide/.075,0,1)*(rad>0)+.7*np.clip(1-np.abs(np.where(point,uu*1.5,(1-uu)*1.6))*rad/.075,0,1)*(rad>0); edge=np.clip(edge,0,1)
    core=R@A3((1.5,-.5,-DEEP*.50)); D=core-Q; dist=np.sqrt((D**2).sum(-1)); D=D/np.maximum(dist,.3)[...,None]; fall=1/(1+(dist/8.)**2); nl=np.clip((M*D).sum(-1),-1,1)
    g_=(.07+fall*(.80+.80*np.clip(nl,0,1)+.34*np.clip(-nl,0,1)*(1-al)+.30*(rn-.5)))*(.45+.55*ao); r2=np.modf(rn*7.31)[0]; p1=ease((vv-(.28+.44*rn)-.42*(al-.4))/.05+.5); p1=np.where(point,.5+(p1-.5)*.35,p1); p2=ease((al-(.22+.36*r2)+.55*(vv-.5))/.06+.5); g_=g_*(1+big*(.34*(p1-.5)+.40*(p2-.5)))*1.25; night=B_*g_[...,None]*np.array([1.06,.92,1.18],F4)+(fall*np.exp(-((al-.25)/.28)**2)*ao)[...,None]*np.array([96,34,190],F4); hot=np.exp(-(dist/4.2)**2); night=night+(hot*(.55+.45*np.clip(nl,0,1))*ao)[...,None]*np.array([128,108,160],F4)+(edge*(.01+.12*fall)*(.4+.6*big))[...,None]*np.array([214,176,255],F4)
    if day:
        d=dot(M,L); r2=np.modf(rn*7.31)[0]; r3=np.modf(rn*17.7)[0]; sun=(1-sh)*beam; open_=blurred((sun*m).astype(F4),1.6*k)
        # the back facets seen through the front: two or three clear tones with straight borders
        p1=ease((vv-(.28+.44*rn)-.42*(al-.4))/.05+.5); p1=np.where(point,.5+(p1-.5)*.45,p1); p2=ease((al-(.22+.36*r2)+.55*(vv-.5)*np.where(r3>.5,1,-1))/.06+.5); inside=1+(.35+.65*big)*(.56*(p1-.5)+.52*(p2-.5))
        g_=(.20+.30*np.clip(dot(M,unit((-.55,.62,.56)))*.5+.5,0,1)**2+1.32*np.clip(d,0,1)**1.7*(.18+.82*sun))*inside
        C=B_*g_[...,None]*np.array([1.05,1.,1.],F4)*ao[...,None]**INK
        thru=np.exp(-((vv-.32-.36*r3-.25*(al-.3))/.10)**2)*np.exp(-((al-.36)/.24)**2)*big*(1-.6*np.clip(d,0,1))*open_; C=C+thru[...,None]*np.array([170,120,250],F4)*.55
        leave=np.clip(.42-d,0,1)*np.exp(-((al-.30-.12*r2)/.20)**2)*np.exp(-((vv-.5)/.34)**2)*open_*(.35+.65*big); C=C+leave[...,None]*np.array([176,92,250],F4)*.65          # the sun leaves the crystal again on the far side, low down
        rz=M*(2*M[...,2:3]); rz=rz-np.array([0,0,1],F4); shine=np.exp(-(1-dot(rz,unit((-.45,.62,.64))))/.16)*(.35+.65*vv); C=C+(shine*.34*(.25+.75*sun)*ao)[...,None]*np.array([236,214,255],F4)
        C=C+(edge*(.05+.42*np.clip(d+.1,0,1)*sun)*(.35+.65*(r3>.35))*ao)[...,None]*np.array([240,220,255],F4); C=C+np.array([24,8,50],F4)*(1-ao)[...,None]
        C=C+night*((.08+.30*big)*(1-.85*ease((al-.35)/.45)))[...,None]+(big*np.clip(.45-d,0,1)*np.exp(-((al-.22)/.20)**2)*np.exp(-((vv-.55)/.30)**2)*ao)[...,None]*np.array([150,84,236],F4)*.55          # a little of the light of the night: paler to the tip, a soft patch low on the side away from the sun
        top=C.max(-1); knee=np.where(top>175,175+65*(1-np.exp((175-np.maximum(top,175))/95)),top); C=C*(knee/np.maximum(top,1))[...,None]                # bright light keeps its color
        im=np.where(cr[...,None],C,im*(.90+.16*beam*(1-sh)*(ID!=1)*(ID!=part['face']))[...,None]*np.where(beam[...,None]>.01,1.,1))
    else:
        C=night; im=np.where(cr[...,None],C,im)
        lum=(cr*np.clip(fall*1.2,0,1)).astype(F4); e_=blurred(lum,2.5*k); far=blurred(lum,11*k)+.8*blurred(lum,22*k); tint=np.array([146,96,250],F4); im=im+np.where(cr,0,1)[...,None]*(col/200)*tint*(np.where(ID==part["face"],e_*2.0*np.clip(1.25-np.abs(np.hypot(Q[...,0]/RX,Q[...,1]/RY)-.8)*.6,0,1),0)+far*np.where(ID==1,2.3,1.)+np.where(ID==1,1.15*np.exp(-((X-C0[0]-2)/27)**2-((Y-C0[1]+7)/9.5)**2),0))[...,None]; im=im+blurred((cr*np.clip(hot,0,1)).astype(F4),2.6*k)[...,None]*np.array([74,40,120],F4)*.55; body=(ID>=part['rock'])&(ID<part['face']); moon=np.clip(dot(M,unit((-.74,.62,.26))),0,1)**2.0*np.clip(1+(-gx*-.77+gy*.64)*2.2,.45,1.6)*mott**1.6*(.72+.5*ease((nz(SX,SY,3.2,31)+.5)/1.2)); im=im+(moon*body)[...,None]*np.array([74,92,128],F4)*.62+(np.clip(dot(M,unit((-.6,.7,.4))),0,1)**5*(ID==part['face']))[...,None]*np.array([26,32,46],F4)
    if day: im=im*(1+(np.array([.27,.21,.13],F4))*np.exp(-(((X-C0[0]+6)/44)**2+((Y-C0[1]+1)/19)**2))[...,None]*(~cr)[...,None])
    t0,t1=VIEW['top']; l0,l1=VIEW['low']; q=(1-ease((f-t0)/t1))[...,None]; low=ease((f-l0)/l1)[...,None]; im=im*(1-(.46 if day else .42)*q)*(1-(.42 if day else .35)*low); sm=np.stack([blurred(im[...,i],2.2*k) for i in range(3)],-1); im=im+(sm-im)*(.80*np.maximum(q,low)*(~cr)[...,None])
    if day:                                                                                    # the shaft in the air, very faint, gone before the clock
        lx,ly=unit(SUN[:2]); t=(X-C0[0]-mid[0])*lx+(Y-C0[1]-mid[1])*ly; n=(X-C0[0]-mid[0])*-ly+(Y-C0[1]-mid[1])*lx; air=ease((5.6-np.abs(n))/3.5)*ease((t+3)/7)*ease((30-t)/22)*ease((f-t0-.035)/.05); im=im+air[...,None]*np.array([30,29,27],F4)
    im=np.where(im>222,222+33*(1-np.exp((222-im)/33)),im).clip(0); half=lambda v: v[:h//2*2,:w//2*2].reshape((h//2,2,w//2,2)+v.shape[2:]).mean((1,3)); e_,ww,hh=PAD*k//2,round(CW/2*k),round(CH/2*k); cut=lambda v: half(v)[e_:e_+hh,e_:e_+ww]; front=(ID>1).astype(F4)
    return cut(im),cut(front),np.maximum(cut(np.clip((f-.2)*.95,0,.80)*(ID==1)),.55*cut(front))
def white(im,a,b):
    """How white stands on the rows from a to b."""
    v=np.asarray(im,float); v=v[round(a*len(v)):round(b*len(v))]/255; v=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4); c=1.05/(v@A3((.2126,.7152,.0722))+.05); return "least %.2f, most %.2f, under 4.5: %.2f %%"%(c.min(),c.max(),(c<4.5).mean()*100)
def to(v,w,h): return np.stack([np.asarray(Image.fromarray(q.astype(np.float32)).resize((w,h),1)) for q in np.moveaxis(np.atleast_3d(v),-1,0)],-1)
def draw(name,box,step,pad):
    window(name,box,step,pad); s=carve(); base=s.picture(sun=SUN,raw=True,long=1.); return {i:[to(v,box[2],box[3]) for v in paint(s,base,n)] for i,n in ((1,"day"),(3,"night"))}
def close(name):
    """The box round the stone."""
    v=VIEWS[name]; u,(w,h)=v["u"],v["size"]; x,y=w/2+v["at"][0]*u,v["at"][1]*h; return round(x-32*u),round(y-20*u),64*u,45*u
def out(folder,names):
    for n in names:
        w,h=VIEWS[n]["size"]; got=draw(n,(0,0,w,h),STEP,6); x,y,a,b=box=close(n); fine=draw(n,box,STEP*2,20); m=3*VIEWS[n]["u"]; ramp=lambda z: ease(np.minimum(np.arange(z)+.5,z-.5-np.arange(z))/m); k=(ramp(b)[:,None]*ramp(a)[None])[...,None]
        for i in got:
            for q,z in zip(got[i],fine[i]): q[y:y+b,x:x+a]+=(z-q[y:y+b,x:x+a])*k
        yy,xx=np.nonzero(got[1][1][...,0]>.5); top=yy.min()/h; peak=round(top-.025,3); e=int((peak+.27)*h); fade=1-np.clip((np.arange(e)-(e-.05*h))/(.05*h-2),0,1)
        for i,(im,front,_) in got.items():
            im=Image.fromarray((im+np.random.default_rng(4).normal(0,1.,(h,w,1))).clip(0,255).astype(np.uint8)); print(n,i,"stone x %.3f..%.3f, y %.4f..%.4f, peak %.3f | clock %s; names %s"%(xx.min()/w,xx.max()/w,top,yy.max()/h,peak,white(im,.03,top),white(im,VIEWS[n]["names"],.96))); im.save(f"{folder}/{n}-{i}.webp",quality=90,method=6)
            Image.fromarray(np.dstack([np.asarray(im)[:e],np.uint8(np.clip(front[:e,:,0]*fade[:,None],0,1)*255+.5)])).save(f"{folder}/front-{n}-{i}.webp",quality=88,method=6)
        Image.fromarray(np.uint8(np.clip(got[1][2][...,0],0,1)*255)).resize((207,448) if n=="tall" else (448,285),Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp",quality=90,method=6)
def near(folder):
    """Only the stone, twice as large as in the tall picture."""
    window("tall",close("tall"),STEP*2,20); s=carve(); base=s.picture(sun=SUN,raw=True,long=1.); [Image.fromarray(paint(s,base,n)[0].clip(0,255).astype(np.uint8)).resize((1280,900),1).save(f"{folder}/near-{n}.png") for n in ("day","night")]
if __name__=="__main__": near(sys.argv[1]) if "near" in sys.argv else out(sys.argv[1],[q for q in sys.argv[2:] if q in VIEWS] or list(VIEWS))
