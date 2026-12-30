"""The clownfish, its anemone and the water, as shapes for reef.cu, which follows the light through them. make.py puts the pictures together."""
import sys, os, ctypes, pathlib, tempfile
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parents[1] / "tools/studio3d"))
import numpy as np
from PIL import Image
import studio_cpp as C
F = np.float32


class Build:
    """Triangles, and the tree that finds them quickly."""
    def __init__(self): self.P, self.N, self.T, self.M = [], [], [], []
    def tree(self):
        P = np.concatenate(self.P); lo, hi = P.min(1), P.max(1); C = (lo+hi)/2; order = np.arange(len(P)); nodes = [None]; todo = [(0, 0, len(P))]
        while todo:
            k, a, b = todo.pop(); o = order[a:b]; l, h = lo[o].min(0), hi[o].max(0)
            if b-a <= 4: nodes[k] = (l, h, a, b-a); continue
            c = C[o]; ax = int(np.argmax(c.max(0)-c.min(0))); m = (b-a)//2; order[a:b] = o[np.argpartition(c[:, ax], m)]; q = len(nodes); nodes += [None, None]; nodes[k] = (l, h, q, 0); todo += [(q, a, a+m), (q+1, a+m, b)]
        n = np.zeros((len(nodes), 8), F); n[:, :3] = [x[0]-1e-5 for x in nodes]; n[:, 4:7] = [x[1]+1e-5 for x in nodes]; n.view(np.int32)[:, 3] = [x[2] for x in nodes]; n.view(np.int32)[:, 7] = [x[3] for x in nodes]
        P = P[order]; t = np.zeros((len(P), 3, 4), F); t[:, 0, :3] = P[:, 0]; t[:, 1, :3] = P[:, 1]-P[:, 0]; t[:, 2, :3] = P[:, 2]-P[:, 0]
        return n, t, np.concatenate([np.concatenate(self.N), np.concatenate(self.T)], 1)[order].astype(F), np.concatenate(self.M)[order].astype(np.int32)


unit=lambda a:np.asarray(a,float)/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def T(ax,g): c,s=np.cos(np.radians(g)),np.sin(np.radians(g)); return np.array({"x":[[1,0,0],[0,c,-s],[0,s,c]],"y":[[c,0,s],[0,1,0],[-s,0,c]],"z":[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def smooth(X,Y,x):   # through the points without overshooting (Fritsch and Carlson)
    X,Y=np.array(X,float),np.array(Y,float); h=np.diff(X); d=np.diff(Y)/h; m=np.zeros(len(X)); m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1): m[i]=0 if d[i-1]*d[i]<=0 else (h[i-1]+h[i])*3/((2*h[i]+h[i-1])/d[i-1]+(h[i]+2*h[i-1])/d[i])
    x=np.clip(x,X[0],X[-1]); i=np.clip(np.searchsorted(X,x)-1,0,len(h)-1); t=(x-X[i])/h[i]; return (1+2*t)*(1-t)**2*Y[i]+t*(1-t)**2*h[i]*m[i]+t*t*(3-2*t)*Y[i+1]+t*t*(t-1)*h[i]*m[i+1]
class Sea(Build):
    def sheet(s,P,uv,mat,wrap=False,flip=False):   # a grid of points with its own smooth normals
        a=np.gradient(P,axis=0); b=np.gradient(P,axis=1)
        if wrap: b[:,0]=b[:,-1]=(P[:,1]-P[:,-2])/2
        N=np.cross(a,b); N=unit(N)*(-1 if flip else 1)
        q=lambda A:np.concatenate([np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:]],2).reshape(-1,3,A.shape[-1]),np.stack([A[:-1,:-1],A[1:,1:],A[:-1,1:]],2).reshape(-1,3,A.shape[-1])])
        p,n,t=q(P),q(N),q(uv); ok=np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)>1e-9; p,n,t=p[ok],n[ok],t[ok]; s.P.append(p); s.N.append(n.reshape(-1,9)); s.T.append(t.reshape(-1,6)); s.M.append(np.full(len(p),mat))
TOP=([0,.008,.03,.07,.12,.2,.3,.42,.55,.7,.82,.9,.96,1.0],[-.010,.026,.064,.106,.144,.183,.206,.212,.200,.160,.112,.084,.076,.080])
BOT=([0,.008,.03,.07,.12,.2,.3,.45,.6,.72,.82,.9,1.0],[-.014,-.042,-.071,-.103,-.133,-.166,-.186,-.196,-.182,-.146,-.104,-.078,-.074])
WID=([0,.008,.03,.07,.12,.22,.35,.5,.7,.85,1.0],[0,.029,.051,.071,.088,.107,.112,.103,.070,.040,.016])
def fish(B,at,R,size,bend=0.,wave=0.,open_=1.,seed=0):
    r=np.random.default_rng(seed)
    def put(P): P=np.asarray(P,float); x=P[...,0]; z=P[...,2]+bend*np.maximum(x-.25,0)**2*1.6; Q=np.stack([.45-x,P[...,1],z],-1); Q=Q*[.95,1.12,1.04]; return (Q*size)@R.T+np.array(at,float)
    u=np.linspace(0,1,120)**1.35; th=np.linspace(0,2*np.pi,73); t,b,w=smooth(*TOP,u),smooth(*BOT,u),smooth(*WID,u); c,h=(t+b)/2,(t-b)/2; cs,sn=np.cos(th),np.sin(th); e=lambda k,p:np.sign(k)*np.abs(k)**p
    y=c[:,None]+h[:,None]*e(sn,.96); z=w[:,None]*e(cs,.92); z=z*(1+.05*np.exp(-((u[:,None]-.2)/.05)**2)*np.exp(-((y+.03)/.09)**2)); P=np.stack([np.repeat(u[:,None],73,1),y,z],-1); B.sheet(put(P),P[...,:2],1,True,True)
    for sd in (1,-1):    # eyes: set into the head, a little out of it
        x0,y0,rr=.108,.040,.0335; wz=np.interp(x0,u,w)*(1-((y0-np.interp(x0,u,c))/np.interp(x0,u,h))**2)**.46; O=np.array([x0,y0,sd*(wz-.0175)]); A=unit(np.array([-.18,.10,sd*1.])); X=unit(np.cross([0,1,0],A)); Y=np.cross(A,X); a=np.linspace(0,np.pi/2,24)[:,None]; p=np.linspace(0,2*np.pi,49)[None]; E=O+rr*(np.sin(a)*np.cos(p))[...,None]*X+rr*(np.sin(a)*np.sin(p))[...,None]*Y+rr*.86*(np.cos(a)+0*p)[...,None]*A; B.sheet(put(E),np.stack([np.sin(a)+0*p,0*a+0*p],-1),3,True,sd<0)
        B.N[-1]*=np.sign((B.N[-1].reshape(-1,3)*(B.P[-1].reshape(-1,3)-put(O))).sum()) or 1
    def fin(base,L,dirs,rays,mat=2,n=40,m=16,rip=.010,ph=0.,side=(0,0,1)):   # base(s): points, L(s): length, dirs(s): way out; soft folds between the rays
        s=np.linspace(0,1,n*3); o=np.linspace(0,1,m); b=base(s); d=unit(dirs(s)); l=L(s); P=b[:,None]+d[:,None]*l[:,None,None]*o[None,:,None]; P=P+np.array(side,float)*((rip*np.sin(s*rays*np.pi)[:,None]*.35+rip*1.6*np.sin(s*7+ph)[:,None])*o[None]**1.4)[...,None]; back=np.array([.10,0,0])*(l[:,None]*o[None]**2)[...,None]; B.sheet(put(P+back),np.stack([np.repeat(s[:,None]*rays,m,1),np.repeat(o[None],n*3,0)],-1),mat)
    f=lambda a,b:(lambda s:a+(b-a)*s); tp=lambda x:np.interp(x,u,t); bt=lambda x:np.interp(x,u,b)
    X=f(.27,.865); fin(lambda s:np.stack([X(s),tp(X(s))-.012,0*s],-1),lambda s:smooth([.27,.30,.36,.46,.55,.61,.67,.74,.80,.84,.865],[.02,.055,.080,.084,.074,.066,.100,.142,.138,.092,.03],X(s)),lambda s:np.stack([.38+.75*s**2,1-.25*s,0*s],-1),26,5,ph=1+seed)
    X2=f(.60,.86); fin(lambda s:np.stack([X2(s),bt(X2(s))+.012,0*s],-1),lambda s:smooth([.60,.64,.70,.77,.82,.86],[.02,.085,.128,.132,.092,.03],X2(s)),lambda s:np.stack([.50+.65*s**2,-1+.2*s,0*s],-1),15,2,ph=2+seed)
    a=lambda s:np.radians(-34+68*s); fin(lambda s:np.stack([.985+0*s,-.070+.146*s,0*s],-1),lambda s:.150+.082*np.sin(np.pi*np.clip(s*.94+.03,0,1))**.55,lambda s:np.stack([np.cos(a(s)),np.sin(a(s)),0*s],-1),15,2,rip=.014,ph=wave)
    for sd in (1,-1):
        o_=open_*(1 if sd>0 else .82); wz=.106; g=lambda s:np.radians(58-112*s)     # chest fin: a round fan that stands off the body
        fin(lambda s:np.stack([.300+.012*np.sin(np.pi*s),.012-.075*s,sd*(wz-.004)+0*s],-1),lambda s:.115+.100*np.sin(np.pi*np.clip(s*.9+.07,0,1))**.7,lambda s:np.stack([np.cos(g(s))*.80,np.sin(g(s))*.80,sd*(.42+.55*o_)+0*s],-1),17,2,rip=.012,ph=wave+sd,side=(.5,0,sd*.6))
        fin(lambda s:np.stack([.315+.055*s,-.180+0*s,sd*.028+0*s],-1),lambda s:.10+.085*np.sin(np.pi*np.clip(s*.85+.05,0,1)),lambda s:np.stack([.55+.65*s,-1+.15*s,sd*.30+0*s],-1),7,2,rip=.008,ph=sd)
    return lambda p:put(p)
FL=[]
def arms(B,base,way,length,rad,seed,keep=(),steps=40,sides=12,sway=(.5,0,0),relax=26,clear=()):
    """base n x 3, way n x 3; soft bodies with round ends that give way to each other and to the fish (keep: center, turn, half axes)"""
    r=np.random.default_rng(seed); n=len(base); k=24; s=np.linspace(0,1,k); d=unit(way); side=unit(np.cross(d,r.normal(size=(n,3)))); up2=np.cross(d,side); L=length[:,None]; cur=r.uniform(.00,.10,(n,1)); a1,a2=r.uniform(0,6.28,(2,n,1)); w1=r.uniform(.6,1.3,(n,1))
    P=base[:,None]+d[:,None]*(L*s)[...,None]+side[:,None]*(L*cur*s**2)[...,None]+side[:,None]*(.17*np.sin(a1+s*5.2*w1)*s)[...,None]+up2[:,None]*(.17*np.sin(a2+s*4.4*w1)*s)[...,None]+np.array(sway,float)*((s**1.8)[None]*L*.30)[...,None]
    R=rad[:,None]*np.ones(k); own=np.repeat(np.arange(n),k)
    for it in range(relax):
        Q=P.reshape(-1,3); mv=np.zeros_like(Q); cell=max(.45,rad.max()*2.1); key=np.floor(Q/cell).astype(int); D={}
        for i,c in enumerate(map(tuple,key)): D.setdefault(c,[]).append(i)
        for c,I in D.items():
            J=[j for x in(-1,0,1) for y in(-1,0,1) for z in(-1,0,1) for j in D.get((c[0]+x,c[1]+y,c[2]+z),())]; I,J=np.array(I),np.array(J); v=Q[I][:,None]-Q[J][None]; l=np.linalg.norm(v,axis=2)+1e-6; m=(R.ravel()[I][:,None]+R.ravel()[J][None])*.97-l; m[(m<0)|(own[I][:,None]==own[J][None])]=0; mv[I]+=(v/l[...,None]*(m*.42)[...,None]).sum(1)
        for O,M,ax in keep:
            q=(Q-O)@M; e=q/(np.array(ax)+rad.mean()); l=np.linalg.norm(e,axis=1); m=l<1; q2=q[m]/np.maximum(l[m],.12)[:,None]; mv[m]+=(q2-q[m])@M.T*.6
        mv=np.clip(mv,-.35,.35).reshape(n,k,3)*np.minimum(s*4,1)[None,:,None]; P=P+mv; P[:,1:-1]=P[:,1:-1]*.62+(P[:,:-2]+P[:,2:])*.19
    good=np.ones(n,bool)      # nothing stands between the lens and these places (eye, place, how wide)
    for E,O,wide in clear:
        O=np.array(O,float); dr=O-E; D=np.linalg.norm(dr); dr/=D; q=P-E; t=q@dr; off=np.linalg.norm(q-t[...,None]*dr,axis=2)*D/np.maximum(t,1); good&=~((off<wide+R*.9)&(t<D-.35)&(t>1)).any(1)
    print("left out",(~good).sum()); P,rad,R,n=P[good],rad[good],R[good],good.sum()
    ss=np.linspace(0,1,steps); prof=np.interp(ss,[0,.5,.86,.955,1],[1.06,1.0,.98,1.10,1.06]); tone=r.random(n); th=np.linspace(0,2*np.pi,sides+1)
    cap=np.linspace(0,np.pi/2,8)[1:]
    for i in range(n):
        p=np.stack([np.interp(ss,s,P[i,:,c]) for c in range(3)],1); 
        for _ in range(4): p[1:-1]=p[1:-1]*.5+(p[:-2]+p[2:])*.25
        t=unit(np.gradient(p,axis=0)); x=unit(np.cross(t[0],[.3,.2,1.])); X=[]
        for j in range(steps): x=unit(x-t[j]*np.dot(x,t[j])); X.append(x)
        X=np.array(X); Y=np.cross(t,X); rr=rad[i]*prof*(1+.045*np.sin(ss*23+tone[i]*40)*np.sin(ss*9+i)); e=p[-1]; er=rr[-1]; p=np.vstack([p,e+t[-1]*(np.sin(cap)*er*1.05)[:,None]]); rr=np.r_[rr,np.maximum(np.cos(cap)*er,1e-4)]; X=np.vstack([X,np.repeat(X[-1:],7,0)]); Y=np.vstack([Y,np.repeat(Y[-1:],7,0)]); uu=np.r_[ss*.965,.965+.035*np.sin(cap)]
        G=p[:,None]+(X[:,None]*np.cos(th)[None,:,None]+Y[:,None]*np.sin(th)[None,:,None])*rr[:,None,None]; B.sheet(G,np.stack([np.repeat(uu[:,None],sides+1,1),np.full((len(uu),sides+1),tone[i])],-1),0,True); mid=np.repeat(p[1:-1],sides,0); g=(G[:-2,:-1]-p[:-2,None]).reshape(-1,3); nn=np.cross(np.gradient(G,axis=0),np.gradient(G,axis=1))[:-2,:-1].reshape(-1,3); FL.append((nn*g).sum()<0); B.N[-1]*=-1 if FL[-1] else 1
    return P
class Card(C.Card):
    def __init__(s,card):
        s.c=ctypes.CDLL("libcuda.so.1"); s.do("cuInit",0); d,x=ctypes.c_int(),ctypes.c_void_p(); s.do("cuDeviceGet",ctypes.byref(d),card); s.do("cuCtxCreate_v2",ctypes.byref(x),4,d); a,b=ctypes.c_int(),ctypes.c_int(); s.do("cuDeviceGetAttribute",ctypes.byref(a),75,d); s.do("cuDeviceGetAttribute",ctypes.byref(b),76,d); m=ctypes.c_void_p(); s.do("cuModuleLoadData",ctypes.byref(m),s.compile((H/"reef.cu").read_text(),f"{a.value}{b.value}",pathlib.Path(tempfile.gettempdir()))); s.k=ctypes.c_void_p(); s.do("cuModuleGetFunction",ctypes.byref(s.k),m,b"run")
    def put(s,a): a=np.ascontiguousarray(a); p=ctypes.c_uint64(); s.do("cuMemAlloc_v2",ctypes.byref(p),ctypes.c_size_t(a.nbytes)); s.do("cuMemcpyHtoD_v2",p,a.ctypes.data_as(ctypes.c_void_p),ctypes.c_size_t(a.nbytes)); return p
    def shoot(s,w,h,spp,u,mesh,step=4,rows=304):
        o=s.put(np.zeros((h,w,4),F)); q=[o,s.put(u),*[s.put(m) for m in mesh]]; p=(ctypes.c_void_p*6)(*[ctypes.addressof(i) for i in q])
        for k in range(0,spp,step):
            for y in range(0,h,rows): u[2:5]=k,step,y; s.do("cuMemcpyHtoD_v2",q[1],u.ctypes.data_as(ctypes.c_void_p),ctypes.c_size_t(u.nbytes)); s.do("cuLaunchKernel",s.k,(w+7)//8,(min(rows,h-y)+7)//8,1,8,8,1,0,None,p,None); s.do("cuCtxSynchronize")
        a=np.zeros((h,w,4),F); s.do("cuMemcpyDtoH_v2",a.ctypes.data_as(ctypes.c_void_p),o,ctypes.c_size_t(a.nbytes)); [s.do("cuMemFree_v2",i) for i in q]; return a if u[49]>0 else a[...,:3]/a[...,3:]
def field(seed,n,xr,zr,floor,up,L,R,lean=.35):   # feet on a soft hill, not on a grid
    r=np.random.default_rng(seed); P=[]; tries=0; gap=np.sqrt((xr[1]-xr[0])*(zr[1]-zr[0])/n)*.80
    while len(P)<n and tries<60000:
        tries+=1; p=np.array([r.uniform(*xr),r.uniform(*zr)])
        if all((p[0]-q[0])**2+(p[1]-q[1])**2>gap*gap for q in P): P.append(p)
    P=np.array(P); b=np.stack([P[:,0],np.array([floor(x,z) for x,z in P]),P[:,1]],1); w=np.stack([P[:,0]*lean/6+r.normal(0,.16,len(P)),np.ones(len(P)),P[:,1]*lean/6+r.normal(0,.16,len(P))],1)+np.array(up,float); return b,w,r.uniform(*L,len(P)),r.uniform(*R,len(P))
def look(eye,to,roll=0): Z=unit(np.array(to,float)-eye); X=unit(np.cross(Z,[0,1,0])); Y=np.cross(X,Z); c,s=np.cos(np.radians(roll)),np.sin(np.radians(roll)); return X*c+Y*s,Y*c-X*s,Z
WATER=dict(top=(.006,.070,.125),mid=(.008,.105,.155),lit=(.03,.17,.19),low=(.002,.020,.030),glow=(.10,.34,.22))
NIGHT=dict(top=(.0015,.0060,.020),mid=(.0018,.0090,.026),lit=(.004,.016,.036),low=(.0004,.0018,.0055),glow=(.10,.30,.24))
def bush(B,seed,n,xr,zr,floor,L,R,keep,sway,clear=()):
    b,w,Ln,rd=field(seed,n,xr,zr,floor,(0,0,0),L,R,.22); w[:,0]*=.6; w[:,2]*=.6; arms(B,b,w,Ln,rd,seed+2,keep=keep,sway=sway,clear=clear)
def near(night=False,wide=False):
    B=Sea(); at=np.array([.72,.10,.6]); R=T("y",-46)@T("z",3)@T("x",5); fish(B,at,R,3.9,bend=.22,wave=.6,open_=.9); eye=np.array([-1.2,3.2,30.]); K=((at+R@np.array([-.2,0,0]),R,(2.3,.85,.62)),(at+R@np.array([1.9,.1,.9]),R,(1.35,.85,1.2)))
    bush(B,3,1370 if wide else 820,(-15,15) if wide else (-9,9),(-10,6.0),lambda x,z:-8.2-.010*x*x-.16*max(z-1,0)**1.25+.05*z,(6.4,8.8),(.125,.185),K,(.95,-.16,.25))
    bush(B,31,17 if wide else 9,(-10.5,10.5) if wide else (-5.5,5.5),(11,14),lambda x,z:-9.2,(5.2,7.0),(.20,.26),K,(.95,-.16,.10))      # a few near the lens, out of focus
    o=dict(eye=eye,to=(.10,-.42,0) if wide else (0,-.95,0),fov=16.2 if wide else 21.5,focus=at+R@np.array([1.3,0,.4]),f=.50,sun=(-.38,.80,-.36),light=(10.5,9.8,8.0),water=WATER,fill=.62,haze=.075,arm=.72,sink=.62,top=-1.0)
    if night: o.update(sun=(-.22,.90,-.30),light=(.62,.95,1.45),water=NIGHT,fill=.017,haze=.085,arm=1.9,sink=.75,fish=.72)
    return B,o
def night(): return near(True)
def wide(): return near(False,True)
def widenight(): return near(True,True)
def develop(a,gain=1.):
    a=np.maximum(a*gain,0); l=(a@np.array([.2126,.7152,.0722],F))[...,None]; f=lambda x:np.where(x<.42,x,.42+.58*(1-np.exp(-(x-.42)/.58))); c=a*f(l)/np.maximum(l,1e-5); d=f(a); m=np.clip(l*.7,0,.65); o=np.clip(c*(1-m)+d*m,0,1); return np.where(o<.0031308,o*12.92,1.055*o**(1/2.4)-.055)
def finish(a,seed=1):
    h,w=a.shape[:2]; b=np.maximum(a-.75,0); im=[np.asarray(Image.fromarray(b[...,k]).resize((w//4,h//4),Image.BOX)) for k in range(3)]; k=np.exp(-.5*(np.arange(-24,25)/8)**2); k/=k.sum(); g=np.stack([np.apply_along_axis(np.convolve,1,np.apply_along_axis(np.convolve,0,i,k,"same"),k,"same") for i in im],-1); g=np.stack([np.asarray(Image.fromarray(g[...,j].astype(F)).resize((w,h),Image.BICUBIC)) for j in range(3)],-1); c=develop(a+g*.22); return Image.fromarray(np.uint8(np.clip(c*255+.5+np.random.default_rng(seed).normal(0,.9,(h,w))[...,None],0,255)))
def draw(n,w,h,spp,card):   # the picture in linear light, then what is seen first: 1/distance, height on an arm, fish, all
    B,c=globals()[n](); m=B.tree(); X,Y,Z=look(c["eye"],c["to"]); u=np.zeros(64,F); u[:2]=w,h; u[5]=np.tan(np.radians(c["fov"]/2)); u[6]=np.dot(np.array(c["focus"])-c["eye"],Z); u[7]=c["f"]; u[8:20]=*c["eye"],*X,*Y,*Z; u[20:23]=unit(c["sun"]); u[23:26]=c["light"]; u[26]=.085; W=c["water"]; u[27:39]=*W["top"],*W["mid"],*W["lit"],*W["low"]; u[39]=c.get("haze",.045); u[40]=c.get("fill",1.15); u[41:44]=W["glow"]; u[44]=c.get("dye",.85); u[45]=c.get("top",0.); u[46]=c.get("sink",.40); u[47]=c.get("arm",.36); u[48]=c.get("fish",1.)
    K=Card(card); a=K.shoot(w,h,spp,u,m); u[49]=1; return a,K.shoot(w,h,32,u,m)
