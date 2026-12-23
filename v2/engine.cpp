#include "studio.hpp"
struct Motor: Studio{
 void flywheel(V c,float a,float r){
  ring(c,Z,r,.16,iron,r*.75,.04);
  ring(c+Z*.07,Z,r*.98,.07,steel,r*.90);
  ring(c,Z,r*.78,.095,blue,r*.32);
  ring(c,Z,r*.36,.24,steel);
  for(int j=0;j<12;j++){
   V d=radial(a+tau*j/12);
   ring(c+d*(r*.60)+Z*.052,Z,r*.105,.012,black,0,.004,24);
   if(j%2==0)stud(c+d*(r*.25)+Z*.13,Z,.047);
  }
  for(int j=0;j<52;j++){
   V d=radial(a+tau*j/52);
   box(c+d*r,{.062f*r,.075f*r,.12},j==0?gold:steel,cross(d,Z),d);
  }
 }
 void motor(int i,float p,float a){
  bool test=i==4;
  float r=test?0:.72f, x=r*sin(a),y=r*cos(a),top=y+std::sqrt(2.2f*2.2f-x*x);
  V pin{x,y,0},wrist{0,top,0},D=(wrist-pin)*(1/2.2f),B=cross(D,Z);
  float phase=fmodf(a,2*tau);
  if(i==0)camera({0,1.63,0},.48-.46*smooth(p),.18-.2*p,10,146+24*p);
  else if(i==1)camera({0,1.55,0},-.14-.26*p,.10,10,157+8*p);
  else if(i==2)camera(pin*.58f+Y*.1f,.38-.5*p,.2,7,333+47*p);
  else if(i<=5)camera({0,1.24,0},test?.05:.15-.2*p,.09,8,186+4*p);
  else if(i<=9)camera({0,2.96,0},.21*cos(pi*(i-6+p)/2),-.045+.06*p,7,265+(i==8?30*(1-p):0));
  else if(i==10)camera({0,1.62,0},-.37+.63*p,.09,10,157);
  else camera({0,0,-.54f},-.81+.57*p,.33,8,276-20*p);
  if(i==11){flywheel({0,0,-.66},a,1.42);ring({0,0,-.13},Z,.21,1.08,steel);return;}
  if(i==0||i==1||i==10)flywheel({0,0,-.78},a,1.15);
  // Sliced-away crank web in front leaves a visible gold big-end bearing.
  ring({0,0,-.48},Z,.244,.55,steel);
  V d=radial(a),b=cross(d,Z);
  if(!test){
   box(pin*.5-Z*.264,{.50,r,.171},iron,b,d);
   ring(pin-Z*.26,Z,.25,.18,iron);
   ring({0,0,-.26},Z,.32,.185,iron);
   ring({0,0,-.26},Z,.95,.17,iron,.39,.035,42,1.82,pi/2-a+pi-.91);
   box(d*(-.36)-Z*.26,{.45,.38,.15},iron,b,d);
   for(float z:{-.29f,.29f})stud(d*(-.69)+b*z-Z*.16,Z,.073);
  }else{
   ring({0,0,-.36},Z,.95,.155,iron);
   ring({0,0,-.26},Z,.87,.08,steel,.76);
  }
  ring({0,0,-.141},Z,.145,.056,mint);
  ring({0,0,-.102},Z,.07,.04,black);
  V mid=(pin+wrist)*.5;
  box(mid,{.237,2.17,.115},copper,B,D);
  for(float s:{-1.f,1.f})box(mid+B*(s*.11),{.05,2.02,.196},steel,B,D);
  box(mid+Z*.065,{.105,1.68,.016},brass,B,D);
  ring(pin,Z,.296,.29,steel,.17,.04);
  ring(pin+Z*.14,Z,.236,.052,gold,.14);
  ring(pin,Z,.183,.42,brass);
  ring(pin+Z*.211,Z,.128,.024,gold);
  ring(pin+Z*.229,Z,.056,.024,black,0,.008,6);
  if(i>=2&&i<=5){
   if(test){
    float j=fmodf(p*4,1.f);
    ring(pin+Z*.303,Z,.335+.32*j,.008,red,.314+.32*j);
    for(int k=0;k<3;k++){
     V c={0,1.61f-.3f*k-.23f*j,.32};
     for(float side:{-1.f,1.f})shaft(c,c+V{side*.11f,.12,0},.023,red);
    }
   }else{
    for(int k=1;k<=42;k++){
     V c=radial(a-k*tau/44)*r+Z*.253;
     ring(c,Z,k<8?.022:.013,.014,k<8?gold:mint,0,.002,10);
    }

   }
  }
  // Crown and skirt. Three dark recessed lands with silver rings.
  ring(wrist+Y*.145,Y,.766,.79,steel,0,.056);
  for(float off:{.195f,.31f,.425f}){
   ring(wrist+Y*off,Y,.773,.061,black);
   ring(wrist+Y*(off+.007),Y,.78,.022,bright);
  }
  ring(wrist,Z,.151,1.56,iron);
  ring(wrist+Z*.78,Z,.137,.04,brass,.074);
  ring(wrist+Z*.8,Z,.078,.024,black,0,.007,8);
  if(i>=2&&i<=5)return;
  // Rear half of bore and sectioned head, cut progressively on the opening.
  ring({0,2.35,0},Y,.945,2.60,iron,.796,.014,50,pi,pi);
  for(int k=0;k<13;k++)
   ring({0,1.15f+.197f*k,0},Y,1.043,.063,k%3==0?blue:iron,.94,.012,34,pi,pi);
  for(float s:{-1.f,1.f}){
   box({s*.88f,2.35f,.012f},{.15,2.60,.042},steel);
   box({s*.97f,2.35f,-.23f},{.082,2.6,.39},blue);
   box({s*.808f,2.35f,.041f},{.022,2.60,.04},mint);
  }
  if(i==0&&p<.33){
   float u=.42+.58*smooth(p/.33);
   for(float s:{-1.f,1.f})ring({0,2.35,0},Y,.945,2.6,blue,.80,.02,34,pi*.5*(1-u),(s>0?pi*.5*(1+u):0));
  }
  box({0,3.78,-.48},{2.16,.26,.99},iron);
  box({0,3.68,.018},{2.16,.064,.044},bright);
  for(float s:{-1.f,1.f}){
   bool inlet=s<0;
   float lift=test?0:.22f*std::max(0.f,sin(phase))*(inlet&&phase<pi);
   if(!inlet&&phase>3*pi)lift=-.22f*sin(phase);
   V c{s*.438f,3.624f-lift,.0f};
   ring(c,Y,.224,.052,inlet?mint:red);
   ring(c+Y*.38,Y,.055,.76,steel);
   ring(c+Y*.744,Y,.14,.072,steel);
   for(int k=0;k<6;k++)ring(c+Y*(.346+.058*k),Y,.108,.024,brass,.078,.008,18);
   for(float h:{3.71f,3.90f})box({s*.89f,h,.058f},{.89,.05,.08},steel);
  }
  for(int k=0;k<6;k++)ring({0,3.58f+.096f*k,0},Y,.089,.091,k<3?iron:bright,0,.012,16);
  float roof=3.56,base=top+.54;
  bool fire=phase>=tau&&phase<3*pi;
  if(fire){
   float f=phase-tau;
   Mat glow{{255,65+93*sat(1-f*.63f),6},0,.78f};
   for(int j=0;j<18;j++){
    float h=(roof-base)/18;
    glow.col.y=(48+93*sat(1-f*.63f))*(1-j*.025f);
    panel({-.762f,base+h*j,-.07f},{.762f,base+h*j,-.07f},{.762f,base+h*(j+1),-.07f},{-.762f,base+h*(j+1),-.07f},glow);
   }
   if(f<.7)for(int k=0;k<24;k++){
    V tip{.63f*sin(k*17.f)*f,3.55f-(roof-base)*(.3f+.7f*std::abs(cos(k*2.f))),.21};
    shaft({0,3.55,.21},tip,.014,k%2?hot:frost);
   }
  }
  // Tracers, indicative flow rather than CFD. Compression keeps particle count.
  for(int k=0;k<88;k++){
   float u=fmodf(k*.618034f,1),v=.5f+.47f*sin(k*39.f);
   if(phase<pi&&u>phase/pi)continue;
   if(phase>=3*pi&&u>(4*pi-phase)/pi)continue;
   float h=base+(roof-base)*(.08f+.85f*v);
   float xx=.69f*sin(k*19.f+.51f*phase);
   if(phase<pi){float j=sat((phase/pi-u)*4);xx=xx*j-.45f*(1-j);h=3.6f*(1-j)+h*j;}
   if(phase>3*pi){float j=sat(((4*pi-phase)/pi-u)*4);xx=xx*j+.45f*(1-j);h=3.6f*(1-j)+h*j;}
   ring({xx,h,.17f+.2f*cos(k*5.f)},Z,.013+.012*u,.016,fire?(k%2?hot:frost):phase<tau?mint:steel,0,.004,8);
  }
  if(phase<pi||phase>3*pi)for(int k=0;k<12;k++){
   bool in=phase<pi;float v=fmodf(k/12.f+(in?phase:-phase)*1.53f+24,1);
   V pos{(in?-1:1)*(1.32f-.88f*sat(v*1.31)),3.80f-.28f*sat((v-.76f)*4.17),.119f};
   ring(pos,Z,.026,.018,in?mint:steel,0,.005,9);
  }
 }
 void tyre(V c,float a){
  // Local axle is Z. Rotate this assembly around Y for the top view below.
  ring(c,Z,.85,.48,rubber,.583,.11,80);
  for(int j=-1;j<=1;j++)ring(c+Z*(j*.105),Z,.852,.024,black,.827,.004,70);
  for(int k=0;k<56;k++){
   V d=radial(a+tau*k/56);
   box(c+d*.845,{.061,.012,.398},rubber,cross(d,Z),d);
  }
  ring(c,Z,.61,.5,bright,.555,.018);
  ring(c,Z,.555,.38,black,.49);
  ring(c+Z*.08,Z,.43,.07,steel,.16);
  box(c+V{-.335,0,.133},{.135,.39,.09},red);
  for(int k=0;k<7;k++){
   V d=radial(a+tau*k/7);
   box(c+d*.34+Z*.207,{.091,.455,.09},k==0?brass:iron,cross(d,Z),d);
   box(c+d*.34+Z*.252,{.033,.453,.011},k==0?gold:steel,cross(d,Z),d);
  }
  ring(c,Z,.17,.57,iron);
  ring(c+Z*.28,Z,.084,.034,brass);
  for(int k=0;k<5;k++)stud(c+Z*.281+radial(a+tau*k/5)*.124,Z,.026);
 }
 void axleWheel(V c,float a){
  ring(c,X,.85,.56,rubber,.566,.07);
  ring(c,X,.58,.57,iron,.48);
  ring(c,X,.219,.61,brass);
  for(int k=0;k<40;k++){
   V d=Y*cos(a+tau*k/40)+Z*sin(a+tau*k/40);
   box(c+d*.845,{.48,.012,.065},k==0?gold:black,X,d);
   if(k%8==0)box(c+d*.327,{.507,.49,.091},steel,X,d);
  }
  for(float s:{-1.f,1.f})ring(c+X*(s*.16),X,.854,.026,iron,.843,.003);
 }
 void drive(int i,float p,float a){
  if(i==12)camera({0,0,6.55f-1.5f*p},-1.09f-.32f*p,.38,9,215);
  if(i==13)camera({0,0,3.85f-.37f*p},-.17+.11*p,1.28,14,94);
  if(i==14)camera({0,0,.15f},-.48-.30*p,1.01,8,227+24*p);
  if(i==15)camera({0,0,.8},-.07-.24*p,1.04,12,124-12*p);
  // Longitudinal drivetrain. Engaged, direct gear, 4:1 final drive and no slip.
  flywheel({0,0,7.11},a,1.06);
  ring(Z*7.7,Z,.28,1.2,iron);
  for(int j=0;j<3;j++)ring(Z*(6.96-j*.109),Z,.829-j*.062,.107,j==1?copper:steel,.17);
  ring(Z*6.43,Z,.146,.69,brass);
  for(int k=0;k<8;k++){
   V d=radial(a+k*pi/4);
   box(Z*6.818+d*.81,{.104,.059,.347},k?iron:mint,cross(d,Z),d);
  }
  // Closed transmission housing; accent ribs stay fixed.
  for(int k=0;k<8;k++)ring(Z*(6.06-.174*k),Z,.727-.045*k,.179,iron,0,.022,12);
  for(int k=0;k<8;k++)ring(Z*(6.14-.174*k),Z,.774-.045*k,.037,steel,0,.01,12);
  for(float s:{-1.f,1.f})box({s*.42f,0,5.51},{.16,.07,1.3},blue);
  ring(Z*3.014,Z,.155,3.6,steel);
  for(float v:{4.56f,1.51f}){
   ring(Z*v,Z,.239,.32,iron);
   ring(Z*v,Z,.245,.072,brass);
  }
  for(int j=0;j<4;j++){
   V d=radial(a+pi*.5f*j);
   box(Z*3.04+d*.152,{.049,.009,2.78},j==0?gold:blue,cross(d,Z),d);
  }
  // Pitch surfaces and tooth markers, not a manufacturing tooth profile.
  float w=a*.25;
  ring(Z*1.11,Z,.24,.36,brass);
  for(int k=0;k<10;k++){
   V d=radial(a+tau*k/10);
   box(Z*1.105+d*.256,{.074,.048,.30},steel,cross(d,Z),d);
  }
  ring(X*.381,X,1.095,.19,iron,.74,.028,80);
  ring(X*.482,X,1.049,.044,brass,.98);
  for(int k=0;k<40;k++){
   V d=Y*cos(w+pi/2+tau*k/40)+Z*sin(w+pi/2+tau*k/40);
   box(X*.284+d*.958,{.059,.261,.08},k%10==0?gold:steel,X,d);
   if(k%5==0)box(X*.37+d*.56,{.17,.522,.113},iron,X,d);
  }
  ring({0,0,0},X,.364,1.03,blue);
  for(float s:{-1.f,1.f}){
   ring(X*(s*1.46),X,.124,2.2,steel);
   for(float j:{.62f,2.24f})ring(X*(s*j),X,.208,.23,brass);
   for(int k=0;k<3;k++){
    V d=Y*cos(w+tau*k/3)+Z*sin(w+tau*k/3);
    box(X*(s*1.438)+d*.121,{1.43,.013,.04},blue,X,d);
   }
   axleWheel(X*(s*2.65),w);
  }
 }
 void road(int i,float p,float w){
  bool close=i==16;
  if(close) camera({-2.12,-.23,.92},-.34+.35*p,.17-.11*p,7,366-55*p,694);
  else camera({0,.40,0},.59-.31*p,.22-.12*p,14,100+10*p,788);
  // World is translated past the tracked car at wheel radius times wheel angle.
  float distance=.85*w;
  box({0,-.91,0},{23,.12,8.6},iron);
  for(int j=0;j<12;j++){
   float x=std::fmod(2*j-distance+120,24.)-12;
   for(float s:{-1.f,1.f})box({x,-.844f,s*2.14f},{1.29,.01,.108},bright);
   box({x,-.84,-3.92},{1.918,.18,.26},j%2?copper:steel);
   float h=1.28f+.67f*sin(j*81.f);
   box({x,h-1,-5.61},{1.94,h*2,.45},blue);
   for(int k=0;k<4;k++)for(int l=0;l<5;l++)
    box({x+.31f*(l-2),h*2-1.21f-k*.243f,-5.37},{.203,.106,.028},(j+7*k+l)%4?glass:gold);
  }
  for(float z:{-1.16f,1.16f})for(float x:{-2.12f,2.12f}){
   tyre({x,0,z},w);
   ring({x,0,0},Z,.137,2.32,iron);
   ring({x,-.842f,z},Y,.49,.008,black);
  }
  // Two-door sports coupe with continuous lofted body, pillars, windows and light bars.
  box({0,.25,0},{6.50,.86,2.17},paint);
  box({0,.05,0},{2.515,.606,2.57},paint);
  box({0,-.25,0},{2.51,.086,2.69},black);
  for(float s:{-1.f,1.f}){
   for(float x:{-2.12f,2.12f}){
    ring({x,0,1.24f*s},Z,.961,.33,paint,.894,.022,48,pi);
    ring({x,0,1.4f*s},Z,.929,.072,black,.885,.008,48,pi);
   }
   box({0,.43f,s*1.30f},{2.46,.068,.07},copper);
   box({-.84f,.621f,s*1.33f},{.32,.046,.06},steel);
   box({.86f,1.132f,s*1.281f},{.323,.148,.312},paint);
  }
  struct Slice{float x,y,d;};
  Slice roof[]={{-3.37,.88,1.14},{-2.7,1.01,1.347},{-2,1.09,1.356},{-1.05,1.74,.95},{.46,1.75,.916},{1.62,1.035,1.328},{2.45,.994,1.35},{3.25,.771,1.17},{3.45,.548,1.11}};
  for(int j=1;j<9;j++){
   auto l=roof[j-1],r=roof[j];
   V u{l.x,l.y,l.d},v{r.x,r.y,r.d};
   panel(u,v,{r.x,r.y,-r.d},{l.x,l.y,-l.d},j==3||j==5?glass:paint);
   for(float s:{-1.f,1.f}){
    V a{u.x,u.y,u.z*s},b{v.x,v.y,v.z*s};
    V q{u.x,.94f,1.29f*s},h{v.x,.94f,1.29f*s};
    if(j>=3&&j<=5){
     panel(a,b,h,q,glass);
     shaft(a,q,.041,iron);shaft(a,b,.056,paint);
     shaft(q,h,.034,steel);
    }
    panel(q,h,{v.x,.624f,1.292f*s},{u.x,.624f,1.292f*s},paint);
   }
  }
  for(float s:{-1.f,1.f}){
   box({3.32,.574f,.824f*s},{.238,.174,.608},frost);
   box({-3.32,.68f,.736f*s},{.18,.141,.884},red);
  }
  for(float x:{-3.21f,3.21f}){
   box({x,.175,0},{.464,.497,2.41},paint);
   box({x,-.12,0},{.516,.134,2.52},black);
  }
  box({3.45,.201,0},{.037,.314,1.41},black);
  if(!close){box({0,-.843f,0},{5.78,.01,2.23},black);}
  if(close){
   // Backwards force on the road, right under the driving tyre.
   V head{-2.76f-.175f*p,-.836f,1.95f};
   shaft(head,{-1.65,-.836,1.95},.036,gold);
   for(float s:{-1.f,1.f})shaft(head,head+V{.17f,.0f,.19f*s},.04,gold);
  }
 }
};
extern "C" int frame(uint8_t* dst,int i,float p,float a,float t,int alt){
 if(!dst||i<0||i>17||p<0||p>1)return 1;
 try{
  Motor m;
  if(i<12)m.motor(i==0&&alt?2:i,p,a);
  else if(i<16)m.drive(i,p,a);else m.road(i,p,a*.25f);
  m.finish(dst,t,i>=16);
 }catch(...){return 1;}
 return 0;
}
