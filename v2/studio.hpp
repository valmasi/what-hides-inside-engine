// Perspective CPU mesh studio. Y up, right handed, units internal to the model.
#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <vector>
#include <cstdint>
#include <stdexcept>
using std::sin; using std::cos;
constexpr float pi=3.14159265359f, tau=2*pi;
float sat(float x){return std::clamp(x,0.f,1.f);}
float smooth(float x){x=sat(x); return x*x*(3-2*x);}
struct V{
 float x=0,y=0,z=0;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float s)const{return {x*s,y*s,z*s};}
};
V X{1,0,0},Y{0,1,0},Z{0,0,1};
V blend(V a,V b,float u){return a+(b-a)*u;}
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V unit(V a){return a*(1/std::sqrt(std::max(1.e-14f,dot(a,a))));}
V radial(float a){return {sin(a),cos(a),0};}
struct Mat {V col; float metal=.65f,light=0;};
const Mat iron{{66,85,112}},black{{22,29,42},.22},rubber{{26,33,44},.04},
 steel{{170,193,218}},bright{{226,238,250}},brass{{255,147,28},.8},
 gold{{255,182,44},.52,.32},copper{{235,89,31}},blue{{22,117,169}},
 mint{{20,221,243},.31,.47},red{{255,69,25},.4,.28},hot{{255,149,19},.12,.95},
 frost{{191,252,255},.1,.85},glass{{21,45,65},.76},paint{{236,56,23},.68};
struct P {float x,y,q; V c;};
constexpr int W=1080,H=1400;
struct Studio{
 V eye,F,R,U; float focus,zoom,cy;
 std::vector<float> depth=std::vector<float>(W*H);
 std::vector<V> color=std::vector<V>(W*H);
 void camera(V target,float yaw,float pitch,float dist,float pixels,float center=740){
  eye=target+V{sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch)}*dist;
  F=unit(target-eye);R=unit(cross(F,Y));U=cross(R,F);focus=dist;zoom=dist*pixels;cy=center;
 }
 // Long white softboxes, cool and warm edge lights, dark horizon band.
 P vertex(V v,V n,Mat m){
  V d=v-eye,l=unit(d)*(-1);float q=1/dot(d,F);
  float f=std::abs(dot(n,l)); V r=n*(2*dot(n,l))-l;
  float x=dot(r,R),y=dot(r,U),z=dot(r,F);
  auto strip=[](float v){return 1.f/(1.f+v*v);};
  float a=strip((x+.54f-.28f*y)*10)*sat(1.3f+y)+.65f*strip((y-.67f)*9)
     +.54f*strip((x-.8f+.2f*y)*19)+.35f*strip((y+.62f)*12);
  float shine=std::max(0.f,.3f+y)*.39f+1.25f*a+.22f*strip((y-.11f)*16);
  float key=sat(dot(n,R*(-.48)+U*.75-F*.45));
  float edge=(1-f)*(1-f);
  V c=m.col*(.29f+.34f*key+.11f*n.y+m.metal*shine+m.light)
   +V{169,196,223}*(m.metal*a*a*.62f)
   +V{43,142,210}*(sat(-x)*(.42f+edge)*m.metal)
   +V{255,133,58}*(sat(x)*edge*m.metal)
   +V{85,167,201}*(sat(z)*edge*.68f);
  return {510+dot(d,R)*zoom*q,cy-dot(d,U)*zoom*q,q,c*q};
 }
 void tri(P a,P b,P c){
  float den=(b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y);
  if(std::abs(den)<.0001f||std::min({a.q,b.q,c.q})<=0)return;
  int x0=std::max(0,int(std::min({a.x,b.x,c.x}))),x1=std::min(W-1,int(std::max({a.x,b.x,c.x})));
  int y0=std::max(0,int(std::min({a.y,b.y,c.y}))),y1=std::min(H-1,int(std::max({a.y,b.y,c.y})));
  if(x1<x0||y1<y0)return;
  float da=(b.y-c.y)/den,db=(c.y-a.y)/den;
  for(int y=y0;y<=y1;y++){
   float lo=x1+1,hi=x0-1;
   auto span=[&](P u,P v){if((u.y>y+.5f)!=(v.y>y+.5f)){float x=u.x+(v.x-u.x)*((y+.5f-u.y)/(v.y-u.y));lo=std::min(lo,x);hi=std::max(hi,x);}};
   span(a,b);span(b,c);span(c,a);
   int j=std::max(x0,int(std::ceil(lo-.5f))),k=std::min(x1,int(std::floor(hi-.5f)));
   float l=(j+.5f-c.x)*da+(c.x-b.x)*(y+.5f-c.y)/den;
   float m=(j+.5f-c.x)*db+(a.x-c.x)*(y+.5f-c.y)/den;
   for(int x=j;x<=k;x++,l+=da,m+=db){
    int h=y*W+x;float n=1-l-m,q=l*a.q+m*b.q+n*c.q;
    if(q<=depth[h])continue;
    depth[h]=q;color[h]=(a.c*l+b.c*m+c.c*n)*(1/q);
   }
  }
 }
 void quad(P a,P b,P c,P d){tri(a,b,c);tri(a,c,d);}
 void panel(V a,V b,V c,V d,Mat m){
  V n=unit(cross(b-a,c-a));if(dot(n,eye-a)<0)n=n*(-1);
  quad(vertex(a,n,m),vertex(b,n,m),vertex(c,n,m),vertex(d,n,m));
 }
 void box(V o,V size,Mat m,V u=X,V v=Y){
  V w=cross(u,v)*(size.z*.5);u=u*(size.x*.5);v=v*(size.y*.5);
  for(int i=0;i<3;i++){
   V p=dot(w,eye-o)>0?o+w:o-w;
   panel(p-u-v,p+u-v,p+u+v,p-u+v,m);
   V t=u;u=v;v=w;w=t;
  }
 }
 // Lathed annulus, both cap faces, true hole and bevelled tips.
 void ring(V o,V axis,float r,float h,Mat m,float bore=0,float bevel=.018,int sides=56,float arc=tau,float start=0){
  V w=unit(axis),u=unit(cross(std::abs(w.y)>.98?Z:Y,w)),v=cross(w,u);
  float b=std::min({bevel,h*.32f,(r-bore)*.32f}),l=h*.5f;
  std::array<P,8> prev{},now{};
  for(int k=0;k<=sides;k++){
   float angle=start+arc*k/sides;V d=u*cos(angle)+v*sin(angle);
   int j=0;
   auto put=[&](float radius,float z,V n){now[j++]=vertex(o+d*radius+w*z,n,m);};
   put(bore,-l,w*(-1));put(r-b,-l,w*(-1));put(r,-l+b,d);put(r,l-b,d);put(r-b,l,w);put(bore,l,w);
   if(bore){put(bore,l,d*(-1));put(bore,-l,d*(-1));}
   if(k)for(int i=1;i<j;i++)if(i!=6)quad(prev[i-1],prev[i],now[i],now[i-1]);
   if(arc<tau-.001&&(k==0||k==sides))panel(o+d*bore-w*l,o+d*r-w*l,o+d*r+w*l,o+d*bore+w*l,bright);
   prev=now;
  }
 }
 void shaft(V a,V b,float r,Mat m){V w=b-a;ring((b+a)*.5,w,r,std::sqrt(dot(w,w)),m,0,.01,24);}
 void stud(V c,V axis,float r,Mat m=steel){ring(c,axis,r,.037,m,0,.006,8);ring(c+axis*.022,axis,r*.49,.011,black,0,.002,6);}
 void finish(uint8_t* out,float t,bool outside);
};
// Depth-aware contact shading and a small bloom kernel on the brightest edges.
void Studio::finish(uint8_t* out,float t,bool outside){
 auto channel=[](float x){return uint8_t(std::clamp(x,0.f,255.f));};
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int j=y*W+x;float q=depth[j],u=(x-510)/630.f,v=(y-710)/660.f;
  float fall=sat(1-.55f*u*u-.59f*v*v);
  V c=V{5,11,21}+V{14,41,57}*(fall*fall)+V{6,20,35}*(sat(.3f-u-.4f*v)*fall);
  if(outside)c=c+V{85,32,16}*(fall*sat(1.4f+u));
  if(q>0){
   float occ=0;
   for(int k:{4,13,28}){
    if(x<k||x>=W-k||y<k||y>=H-k)continue;
    for(int delta:{-k,k,-W*k,W*k}){
     float diff=(depth[j+delta]-q)*focus;
     occ+=sat(diff*380)*sat(1.3f-diff*7);
    }
   }
   c=color[j]*(1-.047f*occ);
  }
  if(x>10&&x<W-10&&y>10&&y<H-10){
   for(int delta:{6,-6,6*W,-6*W}){
    V a=color[j+delta];c=c+a*(sat((std::max({a.x,a.y,a.z})-248)*.008f)*.035f);
   }
  }
  float mask=smooth((y-218)/84.f)*smooth((1295-y)/100.f);
  c=blend(V{6,13,23},c,mask);
  out[3*j]=channel(c.x);out[3*j+1]=channel(c.y);out[3*j+2]=channel(c.z);
 }
}
