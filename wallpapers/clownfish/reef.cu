// Two animals in clear water. Arms are bodies the light goes into, wanders in and leaves again.
#define D __device__ static inline
typedef float3 V;
D V v(float x,float y,float z){return make_float3(x,y,z);} D V v(float a){return make_float3(a,a,a);} D V v(float4 a){return v(a.x,a.y,a.z);}
D V operator+(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} D V operator-(V a,V b){return v(a.x-b.x,a.y-b.y,a.z-b.z);} D V operator*(V a,V b){return v(a.x*b.x,a.y*b.y,a.z*b.z);} D V operator*(V a,float k){return v(a.x*k,a.y*k,a.z*k);} D V operator-(V a){return v(-a.x,-a.y,-a.z);}
D float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;} D float len(V a){return sqrtf(dot(a,a));} D V nor(V a){return a*(1/len(a));} D V cross(V a,V b){return v(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} D float sq(float x){return x*x;} D float mxc(V a){return fmaxf(a.x,fmaxf(a.y,a.z));}
D float cl(float x,float a=0,float b=1){return fminf(fmaxf(x,a),b);} D float mix(float a,float b,float t){return a+(b-a)*t;} D V mix(V a,V b,float t){return a+(b-a)*t;} D float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);} D V ex(V a){return v(expf(-a.x),expf(-a.y),expf(-a.z));}
D unsigned ih(int x,int y,int z){unsigned h=x*374761393u+y*668265263u+z*1274126177u;h=(h^(h>>13))*1274126177u;h^=h>>16;h*=2246822519u;return h^(h>>13);} D float h1(int x,int y=0,int z=0){return (ih(x,y,z)&0xffffff)/16777216.f;}
D float noise(V p){float fx=floorf(p.x),fy=floorf(p.y),fz=floorf(p.z);int x=fx,y=fy,z=fz;float a=p.x-fx,b=p.y-fy,c=p.z-fz;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
 return mix(mix(mix(h1(x,y,z),h1(x+1,y,z),a),mix(h1(x,y+1,z),h1(x+1,y+1,z),a),b),mix(mix(h1(x,y,z+1),h1(x+1,y,z+1),a),mix(h1(x,y+1,z+1),h1(x+1,y+1,z+1),a),b),c);}
D float rn(unsigned&s){s=s*747796405u+2891336453u;unsigned w=((s>>((s>>28)+4))^s)*277803737u;return ((w>>22)^w)*2.3283064e-10f;}
struct S{const float*u;const float4*node;const float4*tri;const float*nuv;const int*mat;};
struct Hit{float t;int id;V n,g;float a,b;};
D bool hit(const S&s,V o,V d,float far,Hit&h){V k=v(1/(fabsf(d.x)>1e-8f?d.x:1e-8f),1/(fabsf(d.y)>1e-8f?d.y:1e-8f),1/(fabsf(d.z)>1e-8f?d.z:1e-8f));float t=far;int st[48],n=0,c=0,I=-1;float U=0,W=0;
 for(;;){float4 a=s.node[c*2],b=s.node[c*2+1];int first=__float_as_int(a.w),cnt=__float_as_int(b.w);V p=(v(a)-o)*k,q=(v(b)-o)*k;float lo=fmaxf(fmaxf(fminf(p.x,q.x),fminf(p.y,q.y)),fmaxf(fminf(p.z,q.z),0)),hi=fminf(fminf(fmaxf(p.x,q.x),fmaxf(p.y,q.y)),fminf(fmaxf(p.z,q.z),t));
  if(lo<=hi*1.000001f){if(cnt){for(int i=first;i<first+cnt;i++){V A=v(s.tri[i*3]),e1=v(s.tri[i*3+1]),e2=v(s.tri[i*3+2]),P=cross(d,e2);float det=dot(e1,P);if(fabsf(det)<1e-12f)continue;float inv=1/det;V T=o-A;float u=dot(T,P)*inv;if(u<0||u>1)continue;V Q=cross(T,e1);float w=dot(d,Q)*inv;if(w<0||u+w>1)continue;float z=dot(e2,Q)*inv;if(z>1e-4f&&z<t){t=z;I=i;U=u;W=w;}}}
   else{if(n<47)st[n++]=first+1;c=first;continue;}}
  if(!n)break;c=st[--n];}
 if(I<0)return false;const float*q=s.nuv+I*15;float a0=1-U-W;h.t=t;h.g=nor(cross(v(s.tri[I*3+1]),v(s.tri[I*3+2])));h.n=nor(v(q[0],q[1],q[2])*a0+v(q[3],q[4],q[5])*U+v(q[6],q[7],q[8])*W);if(dot(h.g,h.n)<0)h.g=-h.g;h.a=q[9]*a0+q[11]*U+q[13]*W;h.b=q[10]*a0+q[12]*U+q[14]*W;h.id=s.mat[I];return true;}
// u: 0 w,1 h,2 first,3 many,4 y0, 5 tan, 6 focus, 7 lens, 8..19 eye X Y Z, 20..22 sun, 23..25 its light, 26 its size, 27..38 water seen: top, middle, light, low; 39 haze, 40 fill, 41 glow x, 42 glow y, 43 glow size
D V U3(const S&s,int i){return v(s.u[i],s.u[i+1],s.u[i+2]);}
D V sky(const S&s,V d){float y=d.y;V up=v(.62f,1.05f,1.12f),side=v(.10f,.36f,.46f),lo=v(.020f,.060f,.075f);V c=y>0?mix(side,up,ss(0,.9f,y)):mix(side,lo,ss(0,-.6f,y));float g=fmaxf(dot(d,U3(s,20)),0);c=c+v(1.5f,1.7f,1.5f)*(powf(g,14)*.8f);return (c+v(.20f,.22f,.21f)*ss(.0f,.8f,d.z))*s.u[40];}
D V seen(const S&s,float x,float y){ // the water itself, painted by its place in the picture: no step anywhere
 V top=U3(s,27),mid=U3(s,30),lit=U3(s,33),low=U3(s,36);V c=mix(top,mid,ss(-.05f,.52f,y));c=mix(c,low,ss(.55f,1.0f,y));float q=sq((x-s.u[41])*.62f)+sq(y-s.u[42]);return c+lit*expf(-q/(2*sq(s.u[43])));}
D void basis(V n,V&t,V&b){t=fabsf(n.x)>.7f?v(0,1,0):v(1,0,0);b=nor(cross(n,t));t=cross(b,n);}
D V cosn(V n,unsigned&s){float u=rn(s),p=6.2831853f*rn(s),q=sqrtf(u);V t,b;basis(n,t,b);return nor(t*(q*cosf(p))+b*(q*sinf(p))+n*sqrtf(1-u));}
D float net(V p,V l){float x=p.x-p.y*l.x/l.y,z=p.z-p.y*l.z/l.y;V q=v(x*.42f,z*.42f,3.1f);V w=q+v(noise(q*1.7f),noise(q*1.7f+v(7)),0)*1.1f;float a=1-fabsf(2*noise(w)-1),b=1-fabsf(2*noise(w*1.9f+v(5))-1);return .62f+1.15f*powf(a,5)+.55f*powf(b,6);}
#define G .35f
D float hg(float c){float q=1+G*G-2*G*c;return (1-G*G)/(12.566371f*q*sqrtf(q));}
struct Med{V a;float s;};
D Med arm(float u,float r,float dye=.85f){ // pale green to cream, the last bit rose; every arm a little different
 V body=mix(v(1.10f,.46f,1.20f),v(.62f,.42f,1.05f),r);float ro=h1((int)(r*977));V tip=ro>.74f?v(.12f,1.35f,.55f):mix(v(.10f,.16f,.50f),v(.30f,.12f,.62f),ro/.74f);float k=ss(.80f,.985f,u);Med m;V deep=v(1.45f,.60f,.52f);body=mix(deep,body,ss(.52f,.90f,u));m.a=mix(body*dye*mix(9.f,1.5f,ss(.45f,.97f,u)),tip,k);m.a=m.a*1.55f;m.s=mix(3.0f,4.2f,k);return m;}
struct Skin{V c;float r,f;};
D float band(float x,float c,float w){return fabsf(x-c)-w;}
D Skin skin(float x,float y){Skin k;float n=noise(v(x*30,y*30,2))-.5f,n2=noise(v(x*85,y*85,9))-.5f;V o=mix(v(.80f,.075f,.002f),v(.92f,.215f,.006f),ss(.09f,-.15f,y));o=o*(1+.10f*n+.06f*n2);o=mix(o,v(.92f,.23f,.010f),.55f*ss(.13f,.02f,x));
 float yy=y/.2f;float e=.006f*n+.003f*n2;float b1=band(x,.222f+.030f*(1-yy*yy)-.014f,.031f+.006f*yy)+e;float bu=expf(-sq((y-.005f)/.075f));float b2=band(x,.560f-.052f*bu+.02f*yy,.038f+.044f*bu)+e;float b3=band(x,.905f+.012f*(1-sq(y/.08f)),.026f)+e;float b=fminf(b1,fminf(b2,b3));
 float w=.0075f+.013f*noise(v(x*9,y*22,4))+.012f*ss(.10f,.19f,fabsf(y));V blk=v(.010f,.009f,.010f),wh=v(.92f,.93f,.91f)*(1+.05f*n);k.c=mix(wh,mix(blk,o,ss(w*.75f,w*1.35f,b)),ss(-.0035f,.0030f,b));
 {float gx=(x-.150f)/.075f,gy=(y+.018f)/.115f;float q=gx*gx+gy*gy;k.c=k.c*(1-.16f*ss(.20f,.0f,fabsf(q-1))*(x>.17f?1.f:0.f));k.c=k.c*mix(1.f,.80f,ss(.08f,.20f,y));}
 float m=fabsf(y+.0200f-.02f*x+1.2f*x*x);k.c=k.c*(1-.60f*ss(.0040f,.0008f,m)*ss(.036f,.020f,x));k.r=mix(.46f,.27f,ss(.02f,.13f,y));k.f=.026f;return k;}
D void fin(float a,float b,int id,V&c,float&al){float ray=fabsf(sinf(a*3.14159f));float R=ss(.0f,.55f,ray);float edge=b+.035f*(noise(v(a*.9f,3,id))-.5f)-.018f*(1-ray);V o=mix(v(.88f,.130f,.003f),v(.96f,.31f,.014f),b);c=mix(o,o*v(.80f,.62f,.6f),1-R);al=mix(.93f,.66f,ss(.1f,.8f,b));al=mix(al,.92f,(1-R)*.7f);
 float blk=ss(.80f,.87f,edge);c=mix(c,v(.012f,.010f,.011f),blk);al=mix(al,.95f,blk);float rim=ss(.968f,.985f,b);c=mix(c,v(.60f,.66f,.68f),rim*.8f);al=mix(al,.35f,rim);
 if(id==5){float w=ss(-.02f,.02f,.13f-fabsf(a/18-.40f));} }
D V sunlight(const S&s,V p,V l){V T=v(1);float t=0;int in=0;Med m=arm(.5f,.5f);V o=p;for(int i=0;i<34;i++){Hit h;bool k=hit(s,o,l,1e8f,h);if(!k){break;}
  if(h.id==0){bool ent=dot(h.g,l)<0;if(!ent){Med q=arm(h.a,h.b,s.u[44]);T=T*ex((q.a+v(q.s*(1-G)*.80f))*h.t);}if(mxc(T)<.003f)return v(0);}
  else if(h.id==2||h.id==5){V c;float al;fin(h.a,h.b,h.id,c,al);T=T*(v(1-al)+c*(al*.42f));}
  else return v(0);
  o=o+l*(h.t+2e-4f);}
 float dp=fmaxf(s.u[45]-p.y,0);return T*net(p,U3(s,20))*U3(s,23)*expf(-dp*s.u[46]);}   // deeper among the arms less light arrives
D V jitter(const S&s,unsigned&r){V l=U3(s,20),t,b;basis(l,t,b);float a=6.2831853f*rn(r),q=s.u[26]*sqrtf(rn(r));return nor(l+t*(q*cosf(a))+b*(q*sinf(a)));}
D V trace(const S&s,V o,V d,float sx,float sy,unsigned&r){V L=v(0),w=v(1);int in=0;Med m=arm(.5f,.5f);bool prim=true;V fogc=seen(s,sx,sy);
 for(int b=0;b<64;b++){Hit h;h.t=1e8f;bool k=hit(s,o,d,1e8f,h);
  if(in>0){float q=-logf(fmaxf(1-rn(r),1e-7f))/m.s;if(!k){in=0;L=L+w*sky(s,d)*.5f;break;}float t=fminf(q,h.t);w=w*ex(m.a*t);if(q<h.t){o=o+d*q;prim=false;V l=jitter(s,r);L=L+w*sunlight(s,o,l)*(hg(dot(d,l))*s.u[47]);
     float u=rn(r),c=(1-G*G)/(1-G+2*G*u);c=(1+G*G-c*c)/(2*G);float p=6.2831853f*rn(r),sn=sqrtf(fmaxf(0,1-c*c));V T,B;basis(d,T,B);d=nor(T*(sn*cosf(p))+B*(sn*sinf(p))+d*c);
     float z=mxc(w);if(b>10){if(rn(r)>z)break;w=w*(1/z);}continue;}}
  if(!k){L=L+w*(prim?fogc:sky(s,d));break;}
  if(prim){float f=1-expf(-fmaxf(h.t-s.u[6]-1.2f,0)*s.u[39]);L=L+w*fogc*f;w=w*(1-f);}
  V p=o+d*h.t;V n=h.n;float c=dot(h.g,d);
  if(h.id==0){if(c<0){ // into an arm
     float nd=cl(-dot(n,d));float F=.006f+.55f*powf(1-nd,5);{V l=jitter(s,r);V hh=nor(l-d);float nh=fmaxf(dot(n,hh),0);if(dot(n,l)>0&&in==0){float a2=.0081f;float D_=a2/(3.14159f*sq(nh*nh*(a2-1)+1));L=L+w*sunlight(s,p+n*1e-3f,l)*(D_*.012f*.25f);}}
     if(in==0&&rn(r)<F){d=nor(d-n*(2*dot(n,d)));o=p+h.g*3e-4f;if(dot(d,h.g)<0)break;prim=false;continue;}
     m=arm(h.a,h.b,s.u[44]);in++;o=p+d*2e-4f;}
   else{if(in>0)in--;o=p+d*2e-4f;}
   continue;}
  if(h.id==2||h.id==5){V cc;float al;fin(h.a,h.b,h.id,cc,al);cc=cc*s.u[48];if(rn(r)>al){o=p+d*2e-4f;continue;}if(dot(n,d)>0)n=-n;V l=jitter(s,r);float nl=dot(n,l);L=L+w*cc*sunlight(s,p+l*2e-3f,l)*(fabsf(nl)*.3183f*(nl>0?.50f:.95f));bool th=rn(r)<.52f;V z=th?-n:n;d=cosn(z,r);w=w*cc*1.10f;o=p+z*1e-3f;prim=false;}
  else{Skin q;if(h.id==1){q=skin(h.a,h.b);q.c=q.c*s.u[48];}else if(h.id==3){float e=h.a;q.c=mix(v(.004f),mix(v(.60f,.15f,.008f),v(.010f),ss(.76f,.80f,e)),ss(.66f,.69f,e));q.r=.07f;q.f=.03f;}else{q.c=v(.018f,.030f,.022f);q.r=.8f;q.f=.01f;}
   if(dot(n,d)>0)n=nor(n-d*(dot(n,d)+.02f));if(h.id==1){V g=v(noise(p*16),noise(p*16+v(9)),noise(p*16+v(21)))-v(.5f);n=nor(n+g*.025f);float bk=ss(.03f,.12f,h.b)*ss(.16f,.26f,h.a);float su=h.a*62,sv=h.b*62;float row=floorf(su);float fv=sv+.5f*(row-2*floorf(row*.5f));float qx=su-row,qy=fv-floorf(fv)-.5f;float rim=sqrtf(qx*qx+qy*qy*1.6f);n=nor(n+v(-.10f,.07f,0)*(bk*(ss(.55f,.95f,rim)-.4f)));}
   V l=jitter(s,r);float nl=dot(n,l),nv=fmaxf(-dot(n,d),.02f);if(nl>-.25f){V T=sunlight(s,p+h.g*2e-3f+l*1e-3f,l);V dif=q.c*(.3183f*fmaxf(nl*.86f+.14f,0));if(h.id==1)dif=dif*1.12f;V hh=nor(l-d);float nh=fmaxf(dot(n,hh),0),a2=sq(q.r*q.r);float D_=a2/(3.14159f*sq(nh*nh*(a2-1)+1));float F=q.f+(1-q.f)*powf(1-cl(-dot(hh,d)),5);L=L+w*T*(dif+v(nl>0?D_*F*.25f/fmaxf(fmaxf(nl,nv),.1f)*nl:0));}
   float F=q.f+(1-q.f)*powf(1-nv,5)*.6f;if(rn(r)<F){float a=q.r*q.r,u=rn(r),cs=sqrtf((1-u)/(1+(a*a-1)*u)),sn=sqrtf(1-cs*cs),ph=6.2831853f*rn(r);V T,B;basis(n,T,B);V hh=nor(T*(sn*cosf(ph))+B*(sn*sinf(ph))+n*cs);d=nor(d-hh*(2*dot(d,hh)));if(dot(d,n)<=0)break;}else{d=cosn(n,r);w=w*q.c;}
   o=p+h.g*1e-3f;in=0;prim=false;}
  if(b>5){float z=cl(mxc(w)*1.3f,.02f,1);if(rn(r)>z)break;w=w*(1/z);}}
 float mm=mxc(L);if(mm>7)L=L*(7/mm);return L;}
D V first(const S&s,V o,V d,unsigned&r){for(int i=0;i<8;i++){Hit h;if(!hit(s,o,d,1e8f,h))return v(0);if(h.id==2||h.id==5){V c;float al;fin(h.a,h.b,h.id,c,al);if(rn(r)>al){o=o+d*(h.t+2e-4f);continue;}}
 V Z=U3(s,17);float z=dot(o+d*h.t-U3(s,8),Z);return v(1/z,h.id==0?h.a:-1,h.id==0?h.b:h.id+(h.id==2||h.id==5?.5f+.4f*h.b:0));}return v(0);}
extern "C" __global__ void run(float4*o,const float*u,const float4*node,const float4*tri,const float*nuv,const int*mat){int W=u[0],H=u[1];int x=blockIdx.x*8+threadIdx.x,y=blockIdx.y*8+threadIdx.y+(int)u[4];if(x>=W||y>=H)return;S s;s.u=u;s.node=node;s.tri=tri;s.nuv=nuv;s.mat=mat;
 V eye=U3(s,8),X=U3(s,11),Y=U3(s,14),Z=U3(s,17),c=v(0);float cov=0;unsigned r=ih(x,y,(int)u[2]*7+3)|1u;rn(r);int n=u[3];for(int i=0;i<n;i++){float px=x+.5f+(rn(r)+rn(r)-1)*.8f,py=y+.5f+(rn(r)+rn(r)-1)*.8f;V d=nor(X*((px-W*.5f)/(H*.5f)*u[5])+Y*((H*.5f-py)/(H*.5f)*u[5])+Z);float a=6.2831853f*rn(r),q=u[7]*sqrtf(rn(r));V f=eye+d*(u[6]/dot(d,Z));V e=eye+X*(q*cosf(a))+Y*(q*sinf(a));V dd=nor(f-e);if(s.u[49]>0){V q=first(s,e,dd,r);if(q.x>0){c.x+=q.x;c.y+=q.y<0?0:q.y;c.z+=q.y<0?1:0;cov+=1;}}else{c=c+trace(s,e,dd,px/H,py/H,r);}}
 float4&z=o[y*W+x];z.x+=c.x;z.y+=c.y;z.z+=c.z;z.w+=s.u[49]>0?cov:n;}
