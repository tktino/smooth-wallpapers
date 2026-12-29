"""Kingfisher: a small bird on a thin branch over still water, drawn with colored pencils.
python3 wallpapers/kingfisher/make.py folder [tall] [wide]    needs numpy and Pillow, and the pencils of tools/styles/pencils.py
Drawn by code after the build and the colors of the living bird; no picture was traced."""
import sys, pathlib; sys.path[:0]=[str(pathlib.Path(__file__).resolve().parents[2]/"tools"/"styles")]
import numpy as np, math
from PIL import Image, ImageDraw
from pencils import *
import pencils as c
arr=lambda *p: np.array(p if len(p)>1 else p[0],float)
K=3.                                                                       # dots drawn for each unit of the bird
# u: dots of the picture for one unit of the bird; at: where the bird's sheet begins; z: dots for one unit of the bank; o: where the picture begins in the bank
VIEWS=dict(tall=dict(size=(1082,2342),u=.92,at=(179,612),z=1.,o=(0.,0.),sides=(40,1050),reeds=9,wide=1.),
           wide=dict(size=(2200,1400),u=1.10,at=(632,384),z=1.196,o=(-350.,291.),sides=(-250,-20,1190,1420),reeds=8,wide=1.5))
class Fine(Sheet):
    """The same hand with a sharper point."""
    def hatch(s,m,d,color,a,width=3.1,length=46,cover=2.6,wander=.10,full=1.,lay=5): return super().hatch(m,d,color,a,width*.78,length*.92,cover*1.05,wander,full,lay)
def bird(v):
    W_=(v['size'][0]-v['at'][0])/v['u']; long=W_>1000; s=Fine(math.ceil(W_),380,K); X,Y=s.X,s.Y
    lay=lambda m,d,tone,a,w=1.9,l=20,cv=2.6,wa=.14,full=1.: s.hatch(m,d,tone,a,w,l,cv,wa,full)
    # ---- the branch, thin, coming from the right
    mid=sp(([(1450,214),(1330,216),(1210,230),(1100,238)] if long else [])+[(990,252),(900,268),(800,276),(700,292),(600,297),(500,309),(420,312),(330,325),(250,327),(206,338)],closed=False); w=np.interp(mid[:,0],[206,460,990,1450],[4.5,8.5,11.5,15.])*(1+.10*np.sin(np.arange(len(mid))/5.)+.06*np.sin(np.arange(len(mid))/2.1))
    def wood(line,w,x0=0):
        P=band(line,w); m=s.mask(P); s.clear(m); yy=np.interp(X[0],line[::-1,0] if line[0,0]>line[-1,0] else line[:,0],line[::-1,1] if line[0,0]>line[-1,0] else line[:,1]); ww=np.interp(X[0],np.sort(line[:,0]),w[np.argsort(line[:,0])]) if np.ndim(w) else w; d=np.clip(.5+.42*(Y-yy[None])/ww+.12*np.sin(X/9+3*np.sin(X/31)),0,1); c.shade(s,m,np.maximum(d,.16),-.10+.12*np.sin(X/40),("#D9BE98","#A07F5E","#6E5349","#473C78","#35263A"),.10,width=1.7,length=26,base=.5); s.line(P,"#35263A",1.7,m=s.mask(P,soft=.5)); return m
    for q,ww in ((sp([(760,283),(728,262),(690,250),(660,232)],closed=False),3.2),(sp([(300,326),(272,344),(240,352)],closed=False),2.6))+(((sp([(1240,228),(1204,202),(1168,192),(1140,170)],closed=False),3.6),) if long else ()): wood(q,np.linspace(ww,1.4,len(q)))
    mb=wood(mid,w)
    for x,y,a,l in ((660,232,-2.45,46),(684,248,-2.0,38),(240,352,2.95,40),(206,338,3.3,44),(706,256,-1.15,34))+(((1140,170,-2.4,48),(1166,192,-3.0,40),(1186,196,-1.2,38)) if long else ()):          # narrow willow leaves
        u=arr((math.cos(a),math.sin(a))); v=arr((-u[1],u[0])); t=np.linspace(0,1,24); wd=l*.13*np.sin(math.pi*t**.8); L=arr((x,y))+u*(t*l)[:,None]+v*(3*np.sin(t*3))[:,None]; P=band(L,wd+.2); m=s.mask(P); s.clear(m); sd=((X-x)*v[0]+(Y-y)*v[1])>0; c.shade(s,m,np.where(sd,.30,.62),a+np.where(sd,.4,-.4),"leaf",.06,width=1.5,length=13,base=.55); s.line(P,BOX["leaf"][4],1.4); s.line(L,BOX["leaf"][4],1.1,closed=False,passes=1)
    # ---- the bird: tail first, then body, back, wing, head, bill
    GB=("#8FD8D2","#2C97A8","#135468","#2B2F78","#0F2B45"); BL=("#7FDDF2","#1FA4E0","#1660B8","#36309A","#102A66"); OR=("#FFCE7A","#F69A3C","#D9601F","#8A3F6E","#7A3222"); WH=("#EEF0F8","#C9D0EA","#9DA6D2","#8A7DC0","#4A5188")
    axis=math.atan2(190,-105)
    tail=sp([(340,276),(360,292),(352,316),(338,340),(328,349),(316,345),(309,330),(315,302)]); m=s.mask(tail); s.clear(m); u=(X-338)*math.sin(axis)-(Y-290)*math.cos(axis); c.shade(s,m,np.clip(.42+u/50+.18*np.sin(u/2.6),.1,1),axis,BL,.05,width=1.7,length=30,base=.6); s.line(tail,BL[4],1.7)
    under=sp([(356,292),(382,298),(370,316),(352,334),(342,339),(346,318)]); m=s.mask(under); s.clear(m); c.shade(s,m,np.full_like(X,.42),axis,OR,.05,width=1.7,length=18); s.line(under,OR[4],1.2)
    # feet: small, red, three toes forward
    for fx,far in ((462,1),(430,0)):
        for i,(dx,dy,l) in enumerate(((0,0,26),(5,-3,24),(-6,3,20))):
            P=band(sp([(fx-6+dx,299+dy*.4),(fx+4+dx,300+dy*.4),(fx+14+dx*1.3,304+dy*.6),(fx+dx*1.3+l,312+dy*.5)],closed=False),np.linspace(4.4,2.6,43)); m=s.mask(P); s.clear(m); c.shade(s,m,np.clip(.35+.2*far+(Y-300)/26,0,1),.35,"red",.04,width=1.5,length=9,base=.6); s.line(P,BOX["red"][4],1.3); s.line(arr((fx+dx*1.3+l,311+dy*.5),(fx+dx*1.3+l+5,316+dy*.5)),"#2B1F3A",2.2,closed=False)
    trunk=sp([(516,96),(528,126),(536,160),(535,196),(522,234),(498,267),(464,290),(424,302),(386,306),(354,303),(332,290),(324,266),(330,228),(342,190),(358,154),(376,122),(396,92),(450,60)]); m=s.mask(trunk); s.clear(m); gx,gy=swell(m); d=np.clip(dark(gx,gy,.9)*.66+.06+.18*ease((Y-262)/50)+.10*ease((150-Y)/40),0,1); a=np.arctan2(Y-40,(X-470)*.9-(Y-100)*.62); a=.55*a+.45*axis
    feather=.12*np.sin((X*.5+Y*.86)/5.2+2.2*np.sin((X*.86-Y*.5)/6.5)); d=np.clip(d+feather*1.1-.24*np.exp(-(((X-502)/28)**2+((Y-214)/56)**2)),0,1); c.shade(s,m,np.maximum(d,.12),a,OR,.03,width=1.7,length=21,base=.62,rich=1.0); s.line(trunk,OR[4],1.3,m=s.mask(trunk,soft=.5),hard=.7); c.tufts(s,sp([(528,126),(536,160),(535,196),(522,234),(498,267),(464,290),(424,302),(386,306)],closed=False),a,"#D9702A",520,13,1.3,.7)
    # the bright blue down the back
    back=sp([(398,100),(382,120),(360,152),(342,192),(330,230),(322,268),(312,302),(326,310),(346,290),(362,248),(384,204),(412,160),(430,126)]); m=s.mask(back); s.clear(m); u=(X-372)*math.sin(axis)-(Y-190)*math.cos(axis); barb=np.sin(u/2.1+1.3*np.sin((Y+X*.4)/8)); AZ=("#5CE4FF","#1CC4F7","#0C93E4","#2B62CC","#0E55A8")
    s.press(.50*m,AZ[0]); lay(m,.74+.18*barb,AZ[0],axis,1.9,24,2.8,.08); c.shade(s,m,np.clip(.15+.18*barb+.20*ease((Y-266)/46)+.16*ease((122-Y)/22)+.24*ease((u+4)/9),.04,1),axis,AZ,.0,width=1.5,length=24,base=.5); core=blur(m,3*K)**2*np.exp(-(((X-(396-(Y-110)*.40+.0006*(Y-110)**2))/7.)**2)); s.C+=(hx("#A6F6FF")-s.C)*(core*.62*(.60+.40*barb))[...,None]; azure=m.copy(); s.line(back[:98],AZ[4],1.3,closed=False,hard=.6)
    # the wing
    wing=sp([(424,112),(456,120),(484,138),(496,166),(492,198),(474,228),(446,254),(408,278),(364,299),(322,318),(311,320),(316,304),(331,272),(346,238),(364,200),(386,160),(404,130)]); hard_=s.mask(wing); hair=np.sin(((X-430)*math.sin(axis)-(Y-150)*math.cos(axis))/1.55+2.*np.sin((X+Y*1.7)/11.))*.5+np.sin(((X-430)*math.sin(axis)-(Y-150)*math.cos(axis))/3.7+1.)*.35; front=ease((X-452)/26)*ease((250-Y)/40); m=hard_*(1-front)+front*ease((blur(hard_,5.2*K)-.46+.30*hair)/.16)*ease((blur(hard_,1.2*K)-.05)/.3); fall(s,hard_,s.mask(trunk)*ease((Y-206)/30),3,5,7,.7,OR[3],axis); s.clear(m); base=np.clip(dark(gx,gy,.9)*.62+.26+.10*ease((Y-230)/60),0,1)
    ux,uy=math.cos(axis),math.sin(axis); q=(X-430)*ux+(Y-150)*uy; p=(X-430)*uy-(Y-150)*ux                               # q along the wing to its tip, p across it, larger toward the belly
    flight=ease((q+p*.55-58)/34); step=np.floor((p+q*.16)/9.5); f=(p+q*.16)/9.5-step; vane=np.where(f<.22,.0,.32+.42*f)                                # long feathers, each with a bright outer edge
    row=np.floor((q+.0018*p*p)/13); z=(q+.0018*p*p)/13-row; col=(p/11+.5*(row%2)); g=col-np.floor(col)-.5; scale=.26*ease((z-.55)/.4)*(1-1.2*np.abs(g)); spot=np.clip(1-np.hypot(g*11/2.7,(z-.62)*13/4.4),0,1)**.5*(1-flight)*(np.abs(p-4)<44)*(q>4)
    d=np.clip(base*(.62)+(1-flight)*(scale+.24)+flight*(vane+.06+.10*ease((q-150)/40)),0,1)*(1-.95*spot); col_=ease((q+p*.3-40)/60)
    tone=tuple(hx(g_)+(hx(b_)-hx(g_))*(.12+.88*col_)[...,None] for g_,b_ in zip(GB[:4],('#74CDEB','#2093D2','#17569F','#332F8E')))+(GB[4],); c.shade(s,m,np.maximum(d,.20*(1-spot)),axis+.08*np.sin(p/20),tone,.03,width=1.6,length=19,base=.72); lay(m*ease((q-134)/26),.85*(1-.5*(f<.22)),"#3A3350",axis,1.7,24,3.); s.line(wing,GB[4],1.6,m=s.mask(wing,soft=.5)*(1-front)*ease((Y-150)/40)); c.tufts(s,sp([(316,304),(331,272),(346,238),(364,200),(386,160),(404,130)],closed=False),axis+.10,'#115C86',150,15,1.4,.7); azure*=1-m; c.tufts(s,sp([(484,138),(496,166),(492,198),(478,224)],closed=False),axis+.25,'#E07A2C',150,15,1.4,.75); c.tufts(s,sp([(478,136),(489,166),(485,196),(470,224)],closed=False),axis+.15,'#17546A',120,13,1.2,.7)
    for i in range(-3,6):                                                                              # the edges of the long feathers
        e=i*9.5; t=np.linspace(74-e*.35,196,30); P=np.c_[430+ux*t+uy*(e-t*.16),150+uy*t-ux*(e-t*.16)]; s.line(P,GB[4],1.2,closed=False,passes=1,m=m,hard=.8)
    # ---- the head
    X0,Y0=X,Y; X=526+(X0-526)/1.18; Y=90+(Y0-98)/1.16; HM=lambda P: np.c_[526+(np.asarray(P,float)[:,0]-526)*1.18,98+(np.asarray(P,float)[:,1]-90)*1.16]; head=HM(sp([(524,76),(514,52),(494,33),(464,24),(434,30),(412,48),(400,74),(395,102),(398,124),(426,133),(462,134),(494,126),(518,108),(526,92)])); m=s.mask(head); s.clear(m); R=np.hypot((X-462)/64,(Y-78)/54); a=np.arctan2(Y-92,X-478)+math.pi/2; lit=np.clip(.50+.30*((X-462)*.45+(Y-78)*.75)/54+.12*R,.12,1)
    B1=lambda *P,soft=1.6: s.mask(HM(sp(list(P))),soft=soft)
    throat=B1((526,92),(500,98),(476,112),(448,128),(470,140),(500,132),(522,114),(530,100)); ear=B1((486,79),(468,76),(446,79),(426,86),(415,95),(428,98),(450,96),(472,92),(485,87),soft=1.); lore=B1((526,68),(514,60),(502,62),(500,72),(512,77),(526,78)); neck=B1((428,92),(414,90),(402,98),(393,112),(389,127),(399,129),(412,119),(426,106),soft=1.); 
    crown=m*(1-throat)*(1-ear)*(1-lore)*(1-neck); th=np.arctan2(Y-96,X-484); rr=np.hypot(X-484,(Y-96)*1.08); ring=np.floor(rr/8.2); zz=rr/8.2-ring; cc=th*(ring+1.5)*1.05+.5*(ring%2); gg=cc-np.floor(cc)-.5; bar=np.clip(1-np.hypot(gg/.40,(zz-.55)/.30),0,1)**.45*(Y<100-.25*(484-X))*(rr>22); malar=B1((524,88),(498,92),(470,102),(436,116),(420,132),(444,134),(470,122),(500,104)); bar=np.maximum(bar*(1-malar),malar*np.clip(np.sin(X/3.1+Y/7)*np.sin(Y/2.9-X/9),0,1)*.6)
    c.shade(s,crown,np.clip(lit+.34,0,1)*(1-.88*bar),a,("#86DCE0","#2590AC","#0F4666","#262A74","#0C2340"),.03,width=1.5,length=11,base=.72); c.shade(s,ear,np.clip(lit*.8+.06*np.sin(X/3+Y/4),0,1),.12-math.pi,OR,.03,width=1.6,length=14,base=.7); c.shade(s,lore,np.full_like(X,.40),2.7,OR,.03,width=1.5,length=9,base=.7)
    sh=np.clip(.10+.40*ease((Y-112)/22),0,1); c.shade(s,throat,sh,2.7,WH,.10,width=1.5,length=13); c.shade(s,neck,np.clip(.08+.45*ease((Y-104)/20),0,1),2.3,WH,.10,width=1.5,length=13); [s.line(HM(sp([(526,94),(500,100),(474,114),(448,130)],closed=False)),"#0C2340",1.3,closed=False) for _ in (0,)]; flow=2.62+.004*(X-420); E_=lambda *P: HM(sp(list(P))); c.tufts(s,E_((486,77),(468,74),(446,78),(426,86)) ,2.95,"#1B5A78",44,6.5,1.1,.6,head_:=s.mask(head,soft=.5)); c.tufts(s,E_((418,95),(430,101),(452,100),(472,95),(485,87)),2.9,"#1B5A78",44,6.5,1.1,.6,head_); c.tufts(s,E_((426,86),(418,95),(430,101)),2.75,"#E8792A",34,13,1.4,.9)
    c.tufts(s,E_((428,92),(414,90),(402,98),(393,112)),2.3,"#1B5A78",30,6.5,1.1,.6,head_); c.tufts(s,E_((399,129),(412,119),(426,106)),2.2,"#1B5A78",30,6.5,1.1,.6); c.tufts(s,E_((526,94),(500,99),(474,113),(448,129)),2.6,"#1B5A78",44,6,1.1,.55,head_); s.line(head[14:100],"#0C2340",1.5,closed=False,m=1-.7*neck); c.tufts(s,HM(sp([(434,30),(412,48),(400,74),(396,96)],closed=False)),2.2,"#0F3A58",70,9,1.3,.8); c.tufts(s,HM(sp([(448,132),(470,140),(500,132),(520,116)],closed=False)),2.1,"#C56A3A",80,9,1.2,.5); c.tufts(s,HM(sp([(396,112),(400,126),(426,133),(450,134)],closed=False)),2.2,'#14506C',150,14,1.4,.8)
    # bill: a little longer than the head, black in the male, paper-gray light on the ridge
    X,Y=X0,Y0; BM=lambda P: np.c_[526+(np.asarray(P,float)[:,0]-526)*.93,98+(np.asarray(P,float)[:,1]-90)*1.06]; up=BM(sp([(520,75),(556,82),(600,94),(648,110),(646,113),(600,103),(556,95),(522,90)])); lo=BM(sp([(522,90),(556,95),(600,103),(645,113),(600,111),(556,108),(524,104)])); BK=("#AAB4CC","#5B6384","#2C2F50","#2A2058","#17142E")
    for P,dd in ((lo,.80),(up,None)): m=s.mask(P); s.clear(m); d=np.full_like(X,dd) if dd else np.clip(.30+ (Y-(82+(X-520)*.29))/13*.75,.2,1); c.shade(s,m,d,.24,BK,.10,width=1.5,length=26,base=.8); s.line(P,BK[4],1.5)
    s.line(BM(sp([(526,90),(560,96),(604,104),(644,112)],closed=False)),"#100E22",1.4,closed=False); s.hatch(s.mask(ell(537,92,5,1.6,14)),.9,"#17142E",.25,1.2,5,5)
    e=s.mask(ell(488,75,11.4,11.4)); lid=s.mask(ell(488,75,14,13.6)); s.hatch(lid,.95,"#1A1630",a,1.6,9,5); hi=s.mask(ell(484,70,3.2,2.8)); s.clear(e); s.hatch(e*(1-hi),1.,"#2A1A2C",.4,1.7,10,7); s.hatch(e*(1-hi),1.,"#1C1838",1.4,1.7,10,6); s.hatch(e*s.mask(ell(496,75,6,3.4)),.0,"#6A4A3A",.2,1.4,6,3); s.line(arr((522,89),(502,80)),"#15132C",2.6,closed=False); s.azure=azure*(1-s.mask(head)); s.head=s.mask(head)
    return s
def ground(v,night):
    """A shaded river bank, out of focus: dark leaves above, reeds at both sides, light lying on the water behind the bird. Pencil strokes over all of it."""
    (w_,h_),z_,(ox,oy)=v['size'],v['z'],v['o']; W,H=1082,2342; s=Sheet(w_/z_,h_/z_,1.5*z_); s.g=1-(1-s.g)*.42; X,Y=s.X+F4(ox),s.Y+F4(oy); O=np.array([ox,oy]); f=v['wide']; many=lambda n: round(n*(1.7 if f>1 else 1)); y,x=Y/H,X/W; k=s.k; g=np.random.default_rng(8); mix=lambda C,c_,t: C+(hx(c_)-C)*np.clip(t,0,1)[...,None]
    P=dict(top="#1B332D",mid="#28493E",lit="#A9CDA2",sun="#E3E8B4",deep="#1D3A35",leaf="#35614A",far="#4C7F62",dark="#15302A") if not night else dict(top="#0B1630",mid="#122444",lit="#3E6892",sun="#7FA6C4",deep="#0C1A33",leaf="#1A3558",far="#254870",dark="#081226")
    C=np.empty((s.H,s.W,3),F4); C[:]=hx(P["top"]); C=mix(C,P["mid"],ease((y-.17)/.12)); C=mix(C,P["deep"],ease((y-.42)/.10))
    def soft(shapes,sig,color,much):
        im=Image.new("L",(s.W//2,s.H//2)); d=ImageDraw.Draw(im); [d.polygon([tuple(p) for p in (np.asarray(q)-O)*k/2],fill=255) for q in shapes]; a=blur(np.asarray(im,F4)/255,sig*k/2); return np.asarray(Image.fromarray(a).resize((s.W,s.H),Image.BILINEAR))*much
    leaf=lambda cx,cy,l,a_,w_: (lambda t: band(np.c_[cx+math.cos(a_)*l*t,cy+math.sin(a_)*l*t],l*w_*np.sin(math.pi*np.clip(t,.01,.99))+.5))(np.linspace(0,1,24))
    for z in range(3): C=mix(C,(P["leaf"],P["mid"],P["dark"])[z],soft([leaf(g.uniform(ox-80,ox+w_/z_),g.uniform(-60,500),g.uniform(120,260),g.uniform(.4,1.4),.17) for _ in range(many(16))],26,None,(.34,.4,.5)[z])*(1-ease((y-.20)/.07)))                    # hanging leaves, hardly there
    wx=.5+.03*np.sin(y*60); glow=np.exp(-np.abs((x-wx)/(.43*f))**2.6-np.abs((y-.352)/.062)**2.4); C=mix(C,P["lit"],glow*(.80 if not night else .62)); C=mix(C,P["sun"],np.exp(-((x-.60)/(.20*f))**2-((y-.345)/.032)**2)*(.55 if not night else .34))
    gl=[ell(W*.5+g.normal(0,190*f),800+g.normal(0,62),g.uniform(26,80),g.uniform(3,7),0,40) for _ in range(many(46))]; C=mix(C,P["sun"],soft(gl,5,None,.42 if not night else .22)*glow); gl=[ell(W*.5+g.normal(0,230*f),860+g.normal(0,60),g.uniform(40,120),g.uniform(3,8),0,40) for _ in range(many(40))]; C=mix(C,P["far"],soft(gl,6,None,.5)*glow)
    def reed(x0,y0,top,lean,w_): t=np.linspace(0,1,30); return band(np.c_[x0+lean*t**1.8,y0+(top-y0)*t],w_*(1-t)**.7+.6)
    side=lambda far,n: [reed(sx+g.normal(0,95),g.uniform(1010,1120),g.uniform(560,820)+(70 if abs(sx-W/2)<420 else 0),g.uniform(-90,90),g.uniform(6,13)*far) for sx in v['sides'] for _ in range(n)]
    low=ease((y-.245)/.05); C=mix(C,P["far"],soft(side(1.3,v['reeds']),13,None,.70)*low); C=mix(C,P["leaf"],soft(side(1.2,v['reeds']),9,None,.80)*low); C=mix(C,P["dark"],soft(side(1.,6),7,None,.72)*low)
    pads=[ell(cx,cy,a_,a_*.17,g.uniform(-4,4),50) for cx,cy,a_ in ((120,1010,120),(300,1052,86),(960,1036,130),(800,1092,80),(40,1100,110))+(((-230,1030,150),(-120,1090,90),(1230,1050,140),(1380,1100,110)) if f>1 else ())]; C=mix(C,P["leaf"],soft(pads,8,None,.6)); C=mix(C,P["far"],soft([p+[0,-6] for p in pads],8,None,.30))
    s.C[:]=np.clip(C*1.13,0,1); t=lambda c_,q: "#"+"".join("%02x"%round(255*v) for v in 1-(1-hx(c_))*q); q=.52 if not night else .6; wat=np.maximum(ease((y-.385)/.06),glow*.8); up=1-wat; near=.34+.66*np.exp(-((y-.36)/.12)**2); sway=.22*np.sin(x*4+y*11)+.16*np.sin(x*9-y*17)
    s.hatch(up,.42*near,t("#6FA08C",q),1.35+sway,3.6,90,2.2,.08,1.,3); s.hatch(up,.36*near,t("#7A8FB8",q),1.05+sway,3.4,80,2.0,.08,1.,3); s.hatch(up,.34*near,t("#C0A86A",q),1.7-sway,3.2,70,1.5,.08,1.,3)
    s.hatch(wat,.40*near,t("#79A79A",q),0.,3.4,130,2.2,.02,1.,3); s.hatch(wat,.32*near,t("#7B90B8",q),0.,3.,110,2.0,.02,1.,3); s.hatch(wat,.30*near,t("#C9B070",q),0.,2.8,90,1.3,.02,1.,3); return s
def full(v,b,night):
    """Bird and bank together, and the bird alone."""
    (W,H),u,(PX,PY)=v['size'],v['u'],v['at']; BW,BH=W-PX,round(380*u); g=ground(v,night); fit=lambda a,w,h: np.asarray(Image.fromarray(a.astype(F4)).resize((w,h),Image.LANCZOS)).clip(0,1); A=np.dstack([fit(g.C[...,i],W,H) for i in range(3)]); wu=round(BW/u*K); small=lambda a: fit(a[:,:wu],BW,BH)
    p=np.dstack([small(b.C[...,i]*b.A) for i in range(3)]+[small(b.A)]); al=p[...,3:]; rgb=p[...,:3]/np.maximum(al,1e-3); az=small(b.azure)[...,None]
    if night:                                                        # moonlight from the left: a cool gray-blue, white held back, a thin lit edge on that side
        l=(rgb@np.array([.3,.55,.15],F4))[...,None]; held=rgb*(1.12/(1+1.25*l)); warm=np.clip(rgb[...,:1]-rgb[...,2:],0,1); xx=np.arange(BW)[None,:,None]; side=1.18-.42*ease((xx/u-330)/300.); rgb=held*np.array([.41,.60,.80],F4)*side+warm*np.array([.115,.0,-.02],F4); a0=al[...,0]; edge=np.clip(a0-np.roll(blur(a0,2.2),(3,6),(0,1)),0,1)*(a0>.6); rgb=rgb+edge[...,None]*np.array([.16,.26,.36],F4)+az*np.array([.0,.10,.17],F4)*(.3+.9*p[...,1:2])
    if night: rgb=rgb+(np.array([.78,.90,1.],F4)-rgb)*(.92*np.exp(-(((np.arange(BW)[None,:]-482.6*u)/(3.15*u))**2+((np.arange(BH)[:,None]-70.7*u)/(2.95*u))**2)**1.5))[...,None]      # one small light: the bird is awake
    line=round(PY+435*u); f=np.zeros((H,W,4),F4); f[PY:PY+BH,PX:]=np.dstack([rgb*al,al]); m=np.zeros_like(f); n=round(326*u); m[line:line+n]=f[line-n:line][::-1]; m=np.dstack([blur(m[...,i],7.6*u) for i in range(4)]); yy=np.arange(H)[:,None]; k=.30*ease((yy-line)/(33*u))*(1-ease((yy-line-130*u)/(217*u))); A=A*(1-m[...,3:]*k[...,None])+m[...,:3]*k[...,None]*.8
    box=A[PY:PY+BH,PX:]; box[:]=box*(1-al)+rgb*al; f[...,:3]=0; return np.clip(A,0,1),f[...,3]
def white(im,a,b,x0=.08,x1=.92):
    """How white stands on the rows from a to b, at the least."""
    v=im[round(a*len(im)):round(b*len(im)),round(x0*im.shape[1]):round(x1*im.shape[1])]; v=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4); return 1.05/((v@np.array([.2126,.7152,.0722])).max()+.05)
def out(folder,names):
    for n in names:
        v=VIEWS[n]; b=bird(v); w,h=v['size']
        for i in (1,3):
            im,al=full(v,b,i==3); body=al[:,round(v['at'][0]+300*v['u']):round(v['at'][0]+680*v['u'])]; yy=np.nonzero((body>.5).any(1))[0]; top=yy.min()/h; low=np.nonzero((al>.5).any(1))[0].max()/h; peak=round(top-.04,3); e=int((peak+.27)*h); fade=1-np.clip((np.arange(e)-(e-.05*h))/(.05*h-2),0,1)
            print(n,i,"crown %.4f, lowest %.4f, peak %.3f | white behind the clock at least %.2f, below %.2f"%(top,low,peak,white(im,.03,peak),white(im,.60 if n=="tall" else .66,1.)))
            q=np.uint8((im*255+np.random.default_rng(4).normal(0,.9,(h,w,1))).clip(0,255)+.5); Image.fromarray(q).save(f"{folder}/{n}-{i}.webp",quality=93,method=6); Image.fromarray(np.dstack([q[:e],np.uint8(np.clip(al[:e]*fade[:,None],0,1)*255+.5)])).save(f"{folder}/front-{n}-{i}.webp",quality=92,method=6)
        d=np.clip(.06+.22*ease((np.arange(h)[:,None]/h-.42)/.4),0,1)*np.ones((1,w)); d=d*(1-al)+.80*al; Image.fromarray(np.uint8(d*255)).resize((207,448) if n=="tall" else (448,285),Image.BOX).convert("RGB").save(f"{folder}/depth-{n}.webp",quality=90,method=6)
if __name__=="__main__": out(sys.argv[1],[q for q in sys.argv[2:] if q in VIEWS] or list(VIEWS))
