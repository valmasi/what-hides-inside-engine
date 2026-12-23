// Generic, data-only adapter for the V2 CPU rasterizer. No episode-specific code.
#include "studio.hpp"

struct Scene:Studio{
 void ball(V o,float r,Mat m){
  P prev[33],now[33];
  for(int i=0;i<=18;i++){
   float phi=pi*(i/18.f-.5f);
   for(int j=0;j<=32;j++){
    float a=tau*j/32;
    V n{cos(phi)*sin(a),sin(phi),cos(phi)*cos(a)};
    now[j]=vertex(o+n*r,n,m);
    if(i&&j)quad(prev[j-1],prev[j],now[j],now[j-1]);
   }
   std::copy(now,now+33,prev);
  }
 }
};

extern "C" int paint_scene(uint8_t* out,const float* c,const float* parts,int count,int warm){
 if(!out||!c||!parts||count<1||count>192)return 1;
 try{
  Scene scene;
  scene.camera({c[0],c[1],c[2]},c[3],c[4],c[5],c[6]);
  for(int i=0;i<count;i++){
   auto d=parts+i*15;
   V o{d[1],d[2],d[3]},v{d[4],d[5],d[6]};
   Mat m{{d[10],d[11],d[12]},d[13],d[14]};
   float a=d[7];
   switch(int(d[0])){
    case 0: scene.ring(o,v,a,d[8],m,d[9]);break;
    case 1: scene.shaft(o,v,a,m);break;
    case 2: scene.box(o,v,m,{cos(a),sin(a),0},{-sin(a),cos(a),0});break;
    case 3: scene.ball(o,a,m);break;
    default:return 2;
   }
  }
  scene.finish(out,0,warm);
 }catch(...){return 3;}
 return 0;
}
