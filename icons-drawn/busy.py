"""busy.py <smooth-wallpapers> <out folder> <picture folder>...: all 60 icons at 48 dp on five busy wallpapers, day and night, two dots for each dp.
Says for which icons little of the outline stands out from what really lies around it. Each icon is tried in every place of the grid."""
import sys,pathlib,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
R,O=map(pathlib.Path,sys.argv[1:3])
sys.path.insert(0,str(R/'tools'))
from icons import JOBS,light
P={'white-thread':('tall-1','tall-3'),'tile-street':('tall-1','tall-3'),'cooling-fields':('preview/tall-day','preview/tall'),'hover-race':('preview/tall-day','preview/tall'),'pocket-post':('preview/tall','preview/tall-night')}
def ground(n,f):
    im=Image.open(R/'wallpapers'/n/(f+'.webp')).convert('RGB'); h=round(824*im.height/im.width); im=im.resize((824,h),Image.LANCZOS)
    return im.crop((0,int(h*.30),824,int(h*.30)+1130))
places=[(24+i%7*113,20+i//7*122) for i in range(63)]
def one(q):
    fam,n,part=q; g=ground(n,P[n][part]); m=g.convert('RGBA'); l=light(np.asarray(g)); icons=[Image.open(pathlib.Path(fam)/f'{j}.webp').convert('RGBA').resize((96,96),Image.LANCZOS) for j in JOBS]
    for i,(x,y) in zip(icons,places): m.alpha_composite(i,(x,y))
    m.convert('RGB').save(O/f'{pathlib.Path(fam).name}-{n}-{"day night".split()[part]}.png')
    res=[]
    for i in icons:
        a=np.zeros((108,108));a[6:102,6:102]=np.asarray(i)[...,3]; c=np.zeros((108,108,3));c[6:102,6:102]=np.asarray(i)[...,:3]; v=[]
        for x,y in places:
            if x<6 or y<6 or y+102>1130 or x+102>824: continue
            b=l[y-6:y+102,x-6:x+102]; k=a[...,None]/255; f=light(c*k+np.asarray(g)[y-6:y+102,x-6:x+102]*(1-k)); on=a>=110; done=np.zeros_like(on); ok=al=0; m_=6; s=lambda q,dx,dy:q[m_+dy:108-m_+dy,m_+dx:108-m_+dx]
            # the best of the outer rows inside against what lies just outside
            for dx,dy in((1,0),(-1,0),(0,1),(0,-1)):
                e=s(on,0,0)&~s(done,0,0)&(s(a,3*dx,3*dy)<20); B=s(b,3*dx,3*dy); best=0
                for z in range(4): F=s(f,-z*dx,-z*dy); best=np.maximum(best,(np.maximum(F,B)+.05)/(np.minimum(F,B)+.05)*(s(a,-z*dx,-z*dy)>150))
                done[m_:108-m_,m_:108-m_]|=e; al+=e.sum(); ok+=(e&(best>=3)).sum()
            v.append(100*ok/max(al,1))
        res.append((np.median(v),min(v)))
    return fam,n,part,res
if __name__=='__main__':
    O.mkdir(exist_ok=True); Q=[(f,n,p) for f in sys.argv[3:] for n in P for p in(0,1)]
    with ProcessPoolExecutor(6) as e:
        for f,n,p,r in e.map(one,Q):
            z=sorted(zip((a for a,_ in r),(b for _,b in r),JOBS)); print(f'{pathlib.Path(f).name:10} {n:15} {"day night".split()[p]:5} middle {np.median([a for a,_,_ in z]):3.0f}  lowest '+', '.join(f'{j} {a:.0f}({b:.0f})' for a,b,j in z[:7]))
