// CPU rasterizer for original block scenes. One RGB buffer, no assets or GPU.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <vector>

namespace {
constexpr int W=1080, H=1920;
struct V {
    float x,y,z;
    V operator+(V b) const { return {x+b.x,y+b.y,z+b.z}; }
    V operator-(V b) const { return {x-b.x,y-b.y,z-b.z}; }
    V operator*(float k) const { return {x*k,y*k,z*k}; }
};
float dot(V a,V b){ return a.x*b.x+a.y*b.y+a.z*b.z; }
V cross(V a,V b){ return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x}; }
V unit(V a){ return a*(1.f/std::sqrt(dot(a,a))); }
V vec(const float *f){ return {f[0],f[1],f[2]}; }
V rotate(V v,V angle){
    float c=std::cos(angle.x),s=std::sin(angle.x);
    v={v.x,c*v.y-s*v.z,s*v.y+c*v.z};
    c=std::cos(angle.y); s=std::sin(angle.y);
    v={c*v.x+s*v.z,v.y,c*v.z-s*v.x};
    c=std::cos(angle.z); s=std::sin(angle.z);
    return {c*v.x-s*v.y,s*v.x+c*v.y,v.z};
}
uint8_t byte(float f){ return static_cast<uint8_t>(std::clamp(f,0.f,255.f)); }
void paint(uint8_t *p,V c){ p[0]=byte(c.x); p[1]=byte(c.y); p[2]=byte(c.z); }
struct Vertex { float x,y,q,u,v; };
struct Canvas {
    uint8_t *pixels;
    V eye,forward,right,up;
    float focal;
    std::vector<float> depth;
    Canvas(uint8_t *dst,const float *camera):
        pixels(dst),eye(vec(camera)),forward(unit(vec(camera+3)-eye)),
        right(unit(cross(forward,{0,1,0}))),up(cross(right,forward)),
        focal(camera[6]),depth(W*H,0) {}
    Vertex project(V v,float u,float w) const {
        V d=v-eye;
        float z=dot(d,forward);
        if(z<.05f) return {};
        float q=1/z;
        return {504+dot(d,right)*focal*q,730-dot(d,up)*focal*q,q,u*q,w*q};
    }
    // Perspective-correct edge distances give fine highlights on the bevels.
    void triangle(Vertex a,Vertex b,Vertex c,V colour,float width,float height,bool shadow){
        float den=(b.y-c.y)*(a.x-c.x)+(c.x-b.x)*(a.y-c.y);
        if(std::abs(den)<.001f) return;
        int x0=std::max(0,int(std::min({a.x,b.x,c.x})));
        int x1=std::min(W-1,int(std::max({a.x,b.x,c.x})));
        int y0=std::max(0,int(std::min({a.y,b.y,c.y})));
        int y1=std::min(H-1,int(std::max({a.y,b.y,c.y})));
        for(int y=y0;y<=y1;++y){
            // Bound each scanline, particularly for long thin scenery.
            float lo=float(W),hi=0;
            auto intersect=[&](Vertex v,Vertex w){
                float row=y+.5f;
                if(row<std::min(v.y,w.y) || row>std::max(v.y,w.y) || v.y==w.y) return;
                float x=v.x+(w.x-v.x)*((row-v.y)/(w.y-v.y));
                lo=std::min(lo,x);
                hi=std::max(hi,x);
            };
            intersect(a,b); intersect(b,c); intersect(c,a);
            int first=std::max(x0,int(lo)-1),last=std::min(x1,int(hi)+1);
            for(int x=first;x<=last;++x){
                float dx=x+.5f-c.x,dy=y+.5f-c.y;
                float l=((b.y-c.y)*dx+(c.x-b.x)*dy)/den;
                float m=((c.y-a.y)*dx+(a.x-c.x)*dy)/den;
                float n=1-l-m;
                if(std::min({l,m,n})<-.000001f) continue;
                int j=y*W+x;
                float q=l*a.q+m*b.q+n*c.q;
                if(q<=depth[j]) continue;
                auto p=pixels+3*j;
                if(shadow){
                    // All shadows lie on the same ground plane. Blend once.
                    if(depth[j]==0) paint(p,{p[0]*.53f,p[1]*.59f,p[2]*.73f});
                    depth[j]=q;
                    continue;
                }
                depth[j]=q;
                float u=l*a.u+m*b.u+n*c.u, v=l*a.v+m*b.v+n*c.v;
                float edge=std::min({u,width*q-u,v,height*q-v});
                float k=std::clamp(1-edge/(q*std::min({.035f,width*.12f,height*.12f})),0.f,1.f);
                paint(p,colour+V{49,53,57}*k);
            }
        }
    }
    void box(const float *f,bool shadow){
        V centre=vec(f),size=vec(f+3),angle=vec(f+6),base=vec(f+9);
        const V light=unit({-.55f,1,.42f});
        std::array<V,3> axis={rotate({1,0,0},angle),rotate({0,1,0},angle),rotate({0,0,1},angle)};
        float span[]={size.x,size.y,size.z};
        for(int i=0;i<3;i++) for(float side:{-1.f,1.f}){
            V normal=axis[i]*side,mid=centre+normal*(span[i]*.5f);
            if(dot(normal,shadow?light:eye-mid)<=0) continue;
            int j=(i+1)%3,k=(i+2)%3;
            float w=span[j],h=span[k];
            auto point=[&](float u,float v){
                V p=mid+axis[j]*(u-w*.5f)+axis[k]*(v-h*.5f);
                if(shadow) p=p-light*(p.y/light.y);
                return project(p,u,v);
            };
            Vertex a=point(0,0),b=point(w,0),c=point(w,h),d=point(0,h);
            if(!a.q||!b.q||!c.q||!d.q) continue;
            float diffuse=std::max(0.f,dot(normal,light));
            V colour=base*(.58f+.49f*diffuse+.07f*normal.y)+V{3,6,15}*(1-diffuse);
            triangle(a,b,c,colour,w,h,shadow);
            triangle(a,c,d,colour,w,h,shadow);
        }
    }
};
}
extern "C" void draw_blocks(uint8_t *dst,const float *cam,const float *boxes,int count){
    Canvas canvas(dst,cam);
    V sky=vec(cam+7),horizon=vec(cam+10),ground=vec(cam+13);
    for(int y=0;y<H;y++){
        float slope=canvas.forward.y+canvas.up.y*(730-y)/canvas.focal;
        float t=std::clamp(1.f-slope*2.f,0.f,1.f);
        V col=sky*(1-t)+horizon*t;
        if(slope<0) col=ground+(horizon-ground)*std::exp(12*slope);
        uint8_t rgb[3];
        paint(rgb,col);
        for(int x=0;x<W;x++){
            auto p=dst+3*(y*W+x);
            p[0]=rgb[0]; p[1]=rgb[1]; p[2]=rgb[2];
        }
    }
    for(bool shadow:{true,false})
        for(int i=0;i<count;i++){
            const float *f=boxes+12*i;
            if(shadow && f[1]<=.002f) continue;
            canvas.box(f,shadow);
        }
}
