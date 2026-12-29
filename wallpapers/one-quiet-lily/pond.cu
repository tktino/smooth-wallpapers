// A water lily on still water. Petals are thin and let the light through; the water mirrors the sky.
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
D V U3(const S&s,int i){return v(s.u[i],s.u[i+1],s.u[i+2]);}
D void basis(V n,V&t,V&b){t=fabsf(n.x)>.7f?v(0,1,0):v(1,0,0);b=nor(cross(n,t));t=cross(b,n);}
D V cosn(V n,unsigned&s){float u=rn(s),p=6.2831853f*rn(s),q=sqrtf(u);V t,b;basis(n,t,b);return nor(t*(q*cosf(p))+b*(q*sinf(p))+n*sqrtf(1-u));}

// u: 0 w,1 h,2 first,3 many,4 y0,5 tan,6 focus,7 lens,8..19 eye X Y Z,20..22 lamp,23..25 its light,26 its size,27 night,28..30 sky above,31..33 sky low,34..36 deep water,37..39 disc,40 its size,41 its light,42 swell,43..45 flower
D V sky(const S&s,V d,bool mirror){float y=cl(d.y);V c=mix(U3(s,31),U3(s,28),ss(.22f,1.f,y+.10f*(noise(v(d.x*2.2f,d.y*3,d.z*2.2f))-.5f)));float g=fmaxf(dot(d,U3(s,20)),0);c=c+U3(s,23)*(powf(g,10)*.030f);
 if(mirror&&s.u[41]>0){float a=acosf(cl(dot(d,U3(s,37)),-1,1));V m=v(1.f,.95f,.82f);c=c+m*(s.u[41]*ss(s.u[40]*1.38f,s.u[40]*.62f,a)*(1-.22f*ss(.45f,.65f,noise(d*34))))+m*(s.u[41]*.045f*expf(-fmaxf(a-s.u[40],0.f)/(s.u[40]*1.6f)));}
 if(mirror&&s.u[27]>.5f){V q=d*95;V f=v(floorf(q.x),floorf(q.y),floorf(q.z));float h=h1(f.x,f.y,f.z);if(h>.994f){float r=len(q-f-v(.5f));c=c+v(.75f,.85f,1.f)*(.55f*ss(.34f,.05f,r)*(h-.994f)*166);}}
 return c;}
D float wave(const S&s,float x,float z){float dx=x-s.u[43],dz=z-s.u[45],r=sqrtf(dx*dx+dz*dz);float a=s.u[42];float y=z+s.u[47];return a*(.0075f*sinf(r*6.2f-1.f)*expf(-r*.42f)*ss(.6f,1.6f,r)+(s.u[27]>.5f?.017f*sinf(y*2.05f+.9f*sinf(x*.8f+.4f)+.7f*sinf(y*.61f))+.0024f*sinf(y*8.3f+1.6f*sinf(x*1.1f+1.f)+1.9f*sinf(y*1.37f+x*.5f))+.0011f*sinf(y*14.9f-2.f*sinf(x*1.9f)+2.3f*sinf(y*2.2f)):.050f*noise(v(x*.55f,z*.95f,3))+.012f*noise(v(x*1.7f,z*3.1f,8))));}
D V wn(const S&s,V p){float e=.02f,h=wave(s,p.x,p.z);return nor(v(-(wave(s,p.x+e,p.z)-h)/e,1,-(wave(s,p.x,p.z+e)-h)/e));}
D V petal(float a,float b,int kin,bool night){float vein=noise(v(b*26,a*2.2f,kin*7))-.5f;V c=mix(v(.95f,.80f,.55f),v(.965f,.84f,.87f),ss(.02f,.24f,a));c=mix(c,v(.93f,.40f,.60f),powf(ss(.30f,1.04f,a),1.5f)*.92f);c=mix(c,v(.94f,.52f,.68f),.45f*ss(.55f,1.f,fabsf(b)));c=c*(1+.10f*vein)*(1-.10f*expf(-sq(b/.05f))*(1-a));return c;}
D V sunlight(const S&s,V p,V l){V T=v(1);V o=p;for(int i=0;i<12;i++){Hit h;if(!hit(s,o,l,1e8f,h))break;if(h.id<10){V c=petal(h.a,h.b,h.id,false);T=T*c*c*.40f;if(mxc(T)<.004f)return v(0);}else return v(0);o=o+l*(h.t+1e-3f);}return T*U3(s,23);}
D V jitter(const S&s,unsigned&r){V l=U3(s,20),t,b;basis(l,t,b);float a=6.2831853f*rn(r),q=s.u[26]*sqrtf(rn(r));return nor(l+t*(q*cosf(a))+b*(q*sinf(a)));}
D V trace(const S&s,V o,V d,unsigned&r){V L=v(0),w=v(1);bool mirror=false;bool night=s.u[27]>.5f;
 for(int b=0;b<12;b++){Hit h;bool k=hit(s,o,d,1e8f,h);float tw=d.y<-1e-5f?-o.y/d.y:1e9f;
  if(s.u[46]>.5f){bool th=k&&h.t<tw;return v(th?1.f:0.f,cl((36.f-(th?h.t:tw))/25.f),0);}   // only: is it a thing or water, and how near
  if(tw>1e-4f&&(!k||tw<h.t)&&tw<1e8f){V p=o+d*tw;V n=wn(s,p);float c=cl(-dot(n,d),.02f,1);float F=.02f+.98f*powf(1-c,5);V l=jitter(s,r);V T=sunlight(s,p+v(0,.002f,0),l);float q=mxc(T)/fmaxf(mxc(U3(s,23)),1e-5f);float far=ss(3.f,-14.f,p.z);V deep=U3(s,34)*mix(1.15f,.70f,far)*(.62f+.38f*q)*(1+.20f*(noise(v(p.x*.5f,p.z*.5f,1))-.5f));L=L+w*deep*(1-F);w=w*F;d=nor(d-n*(2*dot(n,d)));if(d.y<.01f)d.y=.01f;o=p+v(0,.003f,0);mirror=true;if(mxc(w)<.004f)break;continue;}
  if(!k){L=L+w*sky(s,d,mirror);break;}
  V p=o+d*h.t,n=dot(h.n,d)>0?-h.n:h.n;V g=dot(h.g,d)>0?-h.g:h.g;V l=jitter(s,r);float nl=dot(n,l);
  if(h.id<10){V c=petal(h.a,h.b,h.id,night);V T=sunlight(s,p+l*4e-3f,l);V tc=c*mix(c,v(1),.35f);L=L+w*(nl>0?c*.56f:tc*.62f)*T*(fabsf(nl)*.3183f);bool th=rn(r)<.44f;V z=th?-n:n;d=cosn(z,r);w=w*(th?tc:c)*1.02f;o=p+(th?-g:g)*2e-3f;mirror=false;}
  else{V c;float f=.04f,ro=.30f;
   if(h.id==10){float R=h.a,a=h.b;bool up=h.g.y*1.f>0||true;float ve=fabsf(sinf(a*9.f));float line=ss(.10f,.0f,ve)*ss(1.f,.75f,R)*ss(.03f,.12f,R);float fork=ss(.16f,.0f,fabsf(sinf(a*18.f+R*1.5f)))*ss(.55f,.8f,R)*.5f;c=mix(v(.022f,.105f,.040f),v(.050f,.165f,.040f),noise(v(p.x*1.3f,p.z*1.3f,4)));c=c*mix(.75f,1.15f,ss(1.f,.2f,R));c=c*(1+.22f*(noise(p*17)-.5f));c=mix(c,v(.16f,.30f,.10f),fmaxf(line,fork)*.60f);c=mix(c,v(.20f,.085f,.040f),ss(.93f,1.f,R)*.75f);if(d.y>0)c=v(.16f,.045f,.05f);n=nor(n+v(cosf(a),0,sinf(a))*(.030f*sinf(R*9.f+a*2))+v(-sinf(a),0,cosf(a))*((s.u[27]>.5f?.035f:.085f)*cosf(a*18.f)*ss(.05f,.4f,R)));f=s.u[27]>.5f?.016f:.045f;ro=s.u[27]>.5f?.52f:.44f;}
   else if(h.id==11){c=mix(v(.90f,.48f,.05f),v(.98f,.76f,.16f),h.a);f=.03f;ro=.6f;}
   else {c=mix(v(.16f,.26f,.07f),v(.34f,.20f,.10f),h.a);f=.03f;ro=.5f;}
   nl=dot(n,l);float nv=fmaxf(-dot(n,d),.03f);if(nl>0){V T=sunlight(s,p+g*3e-3f,l);if(h.id==10)T=mix(v(dot(T,v(.3f,.4f,.3f))/dot(U3(s,23),v(.3f,.4f,.3f))),v(1),.34f)*U3(s,23);V hh=nor(l-d);float nh=fmaxf(dot(n,hh),0),a2=sq(ro*ro);float D_=a2/(3.14159f*sq(nh*nh*(a2-1)+1));float F=f+(1-f)*powf(1-cl(-dot(hh,d)),5);L=L+w*T*(c*(.3183f*nl)+v(fminf(D_*F*.25f/fmaxf(fmaxf(nl,nv),.1f)*nl,2.f)));}
   float F=f+(1-f)*powf(1-nv,5)*.7f;if(rn(r)<F){float a=ro*ro,u=rn(r),cs=sqrtf((1-u)/(1+(a*a-1)*u)),sn=sqrtf(1-cs*cs),ph=6.2831853f*rn(r);V T,B;basis(n,T,B);V hh=nor(T*(sn*cosf(ph))+B*(sn*sinf(ph))+n*cs);d=nor(d-hh*(2*dot(d,hh)));if(dot(d,n)<=0)break;}else{d=cosn(n,r);w=w*c;}o=p+g*3e-3f;mirror=false;}
  if(b>4){float z=cl(mxc(w)*1.3f,.03f,1);if(rn(r)>z)break;w=w*(1/z);}}
 float mm=mxc(L);if(mm>8)L=L*(8/mm);return L;}
extern "C" __global__ void run(float4*o,const float*u,const float4*node,const float4*tri,const float*nuv,const int*mat){int W=u[0],H=u[1];int x=blockIdx.x*8+threadIdx.x,y=blockIdx.y*8+threadIdx.y+(int)u[4];if(x>=W||y>=H)return;S s;s.u=u;s.node=node;s.tri=tri;s.nuv=nuv;s.mat=mat;
 V eye=U3(s,8),X=U3(s,11),Y=U3(s,14),Z=U3(s,17),c=v(0);unsigned r=ih(x,y,(int)u[2]*7+3)|1u;rn(r);int n=u[3];for(int i=0;i<n;i++){float px=x+.5f+(rn(r)+rn(r)-1)*.8f,py=y+.5f+(rn(r)+rn(r)-1)*.8f;V d=nor(X*((px-W*.5f)/(H*.5f)*u[5])+Y*((H*.5f-py)/(H*.5f)*u[5])+Z);float a=6.2831853f*rn(r),q=u[7]*sqrtf(rn(r));V f=eye+d*(u[6]/dot(d,Z));V e=eye+X*(q*cosf(a))+Y*(q*sinf(a));c=c+trace(s,e,nor(f-e),r);}
 float4&z=o[y*W+x];z.x+=c.x;z.y+=c.y;z.z+=c.z;z.w+=n;}
