"""Writes live.json: a floor of large and small square tiles, and lights that run beneath it. One sees them only in the joints: they turn at the corners, and now and then two meet.
The lights are disks below the tiles, so no line has to be drawn; their ways are found by chance, always with the same seed. They stay under the clock, and each fades before it starts anew, so the loop has no seam.
Run it after changing anything here, then tools/moods.py passing-lights (the day) and tools/build.py."""
import json, os, pathlib, random
U=22; L=24
def mix(a,b,t): return "#%02X%02X%02X"%tuple(round(int(a[i:i+2],16)*(1-t)+int(b[i:i+2],16)*t) for i in(1,3,5))
def ramp(st,v):
    for (a,c),(b,d) in zip(st,st[1:]):
        if v<=b: return mix(c,d,max(0,(v-a)/(b-a)))
    return st[-1][1]
MOOD={"night":dict(sky=[(-450,"#0C1022"),(-80,"#12162E"),(200,"#191734"),(450,"#15122A")],joint=("#04050C",.62),lights=["#FF6F52","#FFB44D","#4FE3C6","#AE82FF","#FF7FB8"]),
      "day":dict(sky=[(-450,"#31687A"),(-70,"#3E7583"),(60,"#93B4AC"),(190,"#E6D8C2"),(450,"#F0E3D2")],joint=("#3A3038",.20),lights=["#E23A5E","#EE7414","#0C8D94","#7B40D6","#C21F74"])}
n=lambda v:("%.1f"%v).rstrip('0').rstrip('.').replace('-0','0') if abs(v)<.05 else ("%.1f"%v).rstrip('0').rstrip('.')
# hopscotch floor: big 2x2, small 1x1; lattice (2,1), (-1,2)
own={}; T=[]
R=21
for i in range(-60,61):
    for j in range(-60,61):
        x,y=2*i-j,i+2*j
        if abs(x)>R or abs(y)>R: continue
        T+=[(x,y,2),(x+2,y,1)]
        for a in(0,1):
            for b in(0,1): own[x+a,y+b]=(x,y)
        own[x+2,y]=(x+2,y)
def edge(p,q):          # joint between two neighbouring corners
    (x,y),(a,b)=sorted((p,q)); 
    c=((x,y-1),(x,y)) if a!=x else ((x-1,y),(x,y))
    return all(k in own for k in c) and own[c[0]]!=own[c[1]]
D=[(1,0),(0,1),(-1,0),(0,-1)]
def make(mood):
    M=MOOD[mood]; rnd=random.Random(5); r2=random.Random(4); layers=[]
    at=[round(i/12,3) for i in range(13)]; g=[mix(ramp(M["sky"],-390+780*a),*M["joint"]) for a in at]
    k=.5523                                                          # what a curve needs to be a circle
    circ=lambda r,ox=0:f"M{n(ox+r)} 0C{n(ox+r)} {n(r*k)} {n(ox+r*k)} {n(r)} {n(ox)} {n(r)}C{n(ox-r*k)} {n(r)} {n(ox-r)} {n(r*k)} {n(ox-r)} 0C{n(ox-r)} {n(-r*k)} {n(ox-r*k)} {n(-r)} {n(ox)} {n(-r)}C{n(ox+r*k)} {n(-r)} {n(ox+r)} {n(-r*k)} {n(ox+r)} 0Z"
    speed=4.4; WAYS=4; span=L/WAYS; box=(-9,-2,9,17); steps=int(speed*(span-.9)); seen={}
    for i,c in enumerate(M["lights"]):
        kx=[];ky=[];ka=[]; lead=i*1.25
        for w in range(WAYS):
            best=None
            for tr in range(400):
                s=(rnd.randint(-8,8),rnd.randint(-1,16))
                if not any(edge(s,(s[0]+a,s[1]+b)) for a,b in D): continue
                p=None; q=[s]; d=None
                while len(q)<steps+1:
                    o=[z for z in D if (d is None or (z[0]!=-d[0] or z[1]!=-d[1])) and edge(q[-1],(q[-1][0]+z[0],q[-1][1]+z[1])) and box[0]<=q[-1][0]+z[0]<=box[2] and box[1]<=q[-1][1]+z[1]<=box[3] and (q[-1][0]+z[0],q[-1][1]+z[1]) not in q]
                    if not o: break
                    d=rnd.choice(o); q.append((q[-1][0]+d[0],q[-1][1]+d[1]))
                if len(q)<steps+1: continue
                far=abs(q[-1][0]-q[0][0])+abs(q[-1][1]-q[0][1]); t=lambda m:round(((w*span+lead+m/speed)%L)*4)
                meet=sum((v,t(m)) in seen for m,v in enumerate(q) if 5<m<steps-5); near=sum(abs(v[0]-a[0])+abs(v[1]-a[1])<3 for m,v in enumerate(q) for a in seen.get(t(m),()))
                sc=far+(14 if meet==1 else 0)-(near if not meet else 0)
                if best is None or sc>best[0]: best=(sc,q,meet)
            _,p,meet=best
            for m,v in enumerate(p):
                tt=round(((w*span+lead+m/speed)%L)*4); seen[v,tt]=1; seen.setdefault(tt,[]).append(v)
            t0=w*span
            for m,q in enumerate(p):
                if m in(0,len(p)-1) or (p[m][0]-p[m-1][0],p[m][1]-p[m-1][1])!=(p[m+1][0]-p[m][0],p[m+1][1]-p[m][1]): kx.append((t0+m/speed,q[0]*U)); ky.append((t0+m/speed,q[1]*U))
            e=t0+(len(p)-1)/speed; ka+=[(t0,0),(t0+.5,1),(e-.6,1),(e,0)]
        kx.append((L,kx[0][1]));ky.append((L,ky[0][1]));ka.append((L,0))
        def mv(what,keys,lag): return dict(what=what,every=L,phase=round((-(lead+lag)/L)%1,6),ease="line",keys=[[round(a/L,5),round(b,2)] for a,b in keys])
        def lay(r,a,lag,fill,dep): return dict(kind="path",depth=dep,at=[.5,.5],off=[0,0],d=circ(r)+circ(r,-20*U)+circ(r,20*U),fill=fill,alpha=round(a,3),moves=[mv("x",kx,lag),mv("y",ky,lag),mv("alpha",ka,lag)])
        T_=10
        for j in range(T_,0,-1): f=1-j/(T_+1); layers.append(lay(7.8,.06+.72*f**1.3,j*7.8/(speed*U),mix(c,'#FFFFFF',.35*f**4) if mood=='night' else c,.1))
        layers.append(lay(7.8,1,0,mix(c,'#FFFFFF',.80 if mood=='night' else .0),.1))
    # the tiles: six shades, scattered where one goes over into the next
    lo=[ramp(M["sky"],y) for y in range(-450,451,10)]; K=6; pal=[ramp(M["sky"],-450+900*i/(K-1)) for i in range(K)] if mood=="night" else [ramp(M["sky"],y) for y in(-420,-150,-35,45,120,300)]
    ys=[-450+900*i/(K-1) for i in range(K)] if mood=="night" else [-420,-150,-35,45,120,300]; by={}
    for x,y,s in T:
        v=(y+s/2)*U+r2.gauss(0,26 if mood=="day" else 70); v=min(v,-60) if (y+s/2)*U<-85 else v
        by.setdefault(min(range(K),key=lambda i:abs(ys[i]-v)),[]).append((x,y,s))
    G=.95; w=2.0
    for b,ts in sorted(by.items()):
        q=G+w/2; layers.append(dict(kind="path",depth=.2,at=[.5,.5],off=[0,0],d="".join(f"M{n(x*U+q)} {n(y*U+q)}H{n((x+s)*U-q)}V{n((y+s)*U-q)}H{n(x*U+q)}Z" for x,y,s in ts),fill=pal[b],stroke=pal[b],width=w))
    return dict(format=1,loop=L,fps=30,clock=1.0,still=9,ground=dict(colors=g,at=at),layers=layers)


mood=os.environ.get("MOOD") or "night"; o=make(mood); text=json.dumps(o,separators=(",",":"))+"\n"
pathlib.Path(__file__).with_name("live-day.json" if mood=="day" else "live.json").write_text(text)
print(f"passing-lights {mood}: {len(o['layers'])} layers, {len(text)//1024} KB, {L} s")
