import sys; sys.path.insert(0,'tools'); import icons, numpy as np
from PIL import Image, ImageFilter
S=sys.argv[1]; J="phone messages mail camera photos maps calendar clock music weather settings store health food home pets".split()
def rim(im, w=1.5, dark=.60):
    A=np.asarray(im).astype(np.float32)/255; a=A[...,3]; W=im.width
    r=w*W/108; z=icons.blur(np.clip((a-.5)/.3,0,1), r*.55); e=np.clip((z-.06)/.10,0,1)
    k=lambda q: icons.blur(q, r*1.2)
    k=lambda q: icons.blur(q, r*2.6)
    l=A[...,:3].max(-1); sat=l-A[...,:3].min(-1); m=np.clip((a-.6)/.3,0,1)*np.clip((l-.45)/.15,0,1)*(.12+sat); n=k(m)+1e-5; c=np.dstack([k(A[...,i]*m)/n for i in range(3)])
    g=c.mean(-1,keepdims=True); c=np.clip(g+(c-g)*1.25,0,1)*dark
    q=np.dstack([c,e]); return Image.alpha_composite(Image.fromarray((q*255+.5).astype(np.uint8)), im)
z=150; o=Image.new('RGB',(16*z,6*z+30),(238,241,247)); y=0; lost={}
for g in ('light','middle','dark'):
  for f in (0,1):
    bg=icons.GROUNDS[g]; n=0; lo=999
    for i,j in enumerate(J):
        im=Image.open(f'icons/little-town/{j}.webp').convert('RGBA'); im=rim(im) if f else im
        t=im.resize((192,192),Image.LANCZOS); c=Image.new('RGBA',(z,z),bg+(255,)); c.alpha_composite(im.resize((134,134),Image.LANCZOS),(8,8)); o.paste(c.convert('RGB'),(i*z,y))
        n+=icons.lost(t,t,bg)>5
    lost[g,('now','rim')[f]]=n; y+=z
  y+=10
print(lost); o.save(S+'/ltown.png')
