// Offline CPU renderer for a perspective rotation of the laboratory scene.
// Input is a molecule or a crystal, never an image. Dimensions are the units
// of the source scene (Å unless dimensionless), colours are linear sRGB.
// This algorithm parallels src/raycast.js, including depth and closed rods.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <vector>

using namespace std;
struct V {
    float x=0,y=0,z=0;
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator*(float k)const{return {x*k,y*k,z*k};}
    V ry(float s,float c)const{return {x*c+z*s,y,z*c-x*s};}
    float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
    float norm2()const{return dot(*this);}
};
istream& operator>>(istream &f,V& p){return f>>p.x>>p.y>>p.z;}
struct Atom{V p;float r;V col;};
struct Rod{V a,b;float r;V col;};
struct RGB{uint8_t r,g,b;};
static_assert(sizeof(RGB)==3);
constexpr int steps=8192;
array<uint8_t,steps+1> curve{};
uint8_t encode(float x){return curve[clamp(int(steps*x+0.5f),0,steps)];}
float square(float x){return x*x;}
float oct(float x){return square(square(square(max(0.f,x))));}
// In world coordinates +Z points to the eye. z is depth on the viewing
// ray, through (x,y,0) + z*(-x/D,-y/D,1). Larger z wins.
RGB shade(V color,V normal,V ray,float ambient){
    float x=normal.x,y=normal.y,z=normal.z;
    float key=max(0.f,-.424f*x+.764f*y+.485f*z);
    float rim=max(0.f,.762f*x+.2f*y-.615f*z);
    float fill=max(0.f,-.609f*x+.144f*y-.78f*z);
    float diff=(.31f+.073f*y+.72f*key+.26f*fill+.26f*rim)*ambient;
    V view=ray*(1.f/sqrt(ray.norm2()));
    float facing=max(0.f,normal.dot(view));
    V r=normal*(2*facing)-view;
    float spec=oct(-.424f*r.x+.764f*r.y+.485f*r.z);
    float shine=oct(.762f*r.x+.2f*r.y-.615f*r.z);
    float sky=oct(-.609f*r.x+.144f*r.y-.78f*r.z);
    float edge=1-facing;
    float light=(spec*.14f+square(square(spec))*.59f+square(shine)*.38f+
        square(sky)*.24f+edge*edge*edge*.09f)*ambient;
    return {encode(color.x*diff*.98f+light*.90f),encode(color.y*diff+light),
        encode(color.z*diff*1.048f+light*1.13f)};
}
struct Raster{
    int width,side;
    float unit,inv;
    vector<float> depth;
    vector<RGB> rgb,result;
    struct Box {int x0,y0,x1,y1;};
    Raster(int n,float eye,float extent):width(n),side(2*n),unit(extent/n),inv(1.f/eye),
        depth(side*side),rgb(side*side),result(width*width){}
    Box bounds(V a,V b,float r)const{
        Box m{side,side,0,0};
        // The perspective images of both endpoint cubes bound the cylinder.
        for(V p:{a,b})for(float z:{p.z-r,p.z+r}){
            float s=1/(unit*(1-z*inv));
            m.x0=min(m.x0,int(floor(width+(p.x-r)*s)));
            m.y0=min(m.y0,int(floor(width-(p.y+r)*s)));
            m.x1=max(m.x1,int(ceil(width+(p.x+r)*s)));
            m.y1=max(m.y1,int(ceil(width-(p.y-r)*s)));
        }
        return {max(0,m.x0),max(0,m.y0),min(side,m.x1),min(side,m.y1)};
    }
    void ball(const Atom &a,const vector<Atom>& atoms){
        auto [x0,y0,x1,y1]=bounds(a.p,a.p,a.r);
        vector<Atom> neighbors;
        for(auto& q:atoms)if(&a!=&q&&(a.p-q.p).norm2()<square(1.88f*a.r+1.6f*q.r))
            neighbors.push_back(q);
        const float f=1-a.p.z*inv,rr=1/a.r;
        for(int j=y0;j<y1;++j){
            float y=(width-j-.5f)*unit,dy=y*f-a.p.y;
            for(int i=x0,k=side*j+i;i<x1;++i,++k){
                float x=(i+.5f-width)*unit;
                V ray{-x*inv,-y*inv,1},d{x*f-a.p.x,dy,0};
                float A=ray.norm2(),B=ray.dot(d),D=B*B-A*(d.norm2()-a.r*a.r);
                if(D<0)continue;
                float t=(sqrt(D)-B)/A,z=a.p.z+t;
                if(z<=depth[k])continue;
                depth[k]=z;
                V n=(d+ray*t)*rr;
                V pt=a.p+n*a.r;
                float ao=1;
                for(auto& q:neighbors){
                    V h=q.p-pt;
                    float dot=n.dot(h);
                    if(dot<=0)continue;
                    float len=h.norm2();
                    ao*=1-min(.72f,1.15f*q.r*q.r*dot/(len*sqrt(len)));
                }
                rgb[k]=shade(a.col,n,ray,ao);
            }
        }
    }
    void cylinder(Rod r){
        if(r.r==0)r.r=1.25f*unit;
        V v=r.b-r.a;
        float len=sqrt(v.norm2());
        if(len<1e-7f)return;
        v=v*(1/len);
        auto [x0,y0,x1,y1]=bounds(r.a,r.b,r.r);
        const float f=1-r.a.z*inv,rr=1/r.r;
        for(int j=y0;j<y1;++j){
            float y=(width-j-.5f)*unit,dy=y*f-r.a.y;
            for(int i=x0,k=side*j+i;i<x1;++i,++k){
                float x=(i+.5f-width)*unit;
                V ray{-x*inv,-y*inv,1},d{x*f-r.a.x,dy,0};
                float h=d.dot(v),dr=ray.dot(v);
                V u=ray-v*dr,e=d-v*h;
                float A=u.norm2(),B=e.dot(u),D=B*B-A*(e.norm2()-r.r*r.r);
                if(D<0&&A>1e-12f)continue;
                float t=0;
                if(A>1e-12f)t=(sqrt(D)-B)/A;
                float axial=h+t*dr;
                V n;
                if(A<=1e-12f||axial<0||axial>len){
                    if(abs(dr)<1e-10f)continue;
                    float cap=dr>0?len:0;
                    t=(cap-h)/dr;
                    if((d+ray*t-v*cap).norm2()>r.r*r.r)continue;
                    n=dr>0?v:v*(-1);
                }else n=(e+u*t)*rr;
                float z=r.a.z+t;
                if(z<=depth[k])continue;
                depth[k]=z;
                rgb[k]=shade(r.col,n,ray,1);
            }
        }
    }
    bool paint(const vector<Atom>& atoms,const vector<Rod>& rods){
        fill(depth.begin(),depth.end(),-numeric_limits<float>::infinity());
        fill(rgb.begin(),rgb.end(),RGB{255,255,255});
        for(auto& a:atoms)ball(a,atoms);
        for(auto& r:rods)cylinder(r);
        // Four genuinely traced subpixels per output pixel.
        for(int j=0;j<width;++j)for(int i=0;i<width;++i){
            int k=j*side*2+2*i;
            RGB a=rgb[k],b=rgb[k+1],c=rgb[k+side],d=rgb[k+side+1];
            result[j*width+i]={uint8_t((a.r+b.r+c.r+d.r+2)/4),
                uint8_t((a.g+b.g+c.g+d.g+2)/4),uint8_t((a.b+b.b+c.b+d.b+2)/4)};
        }
        return fwrite(result.data(),sizeof(RGB),result.size(),stdout)==result.size();
    }
};
int main(int argc,char**argv){
    if(argc<3||argc>4)return 1;
    int n=atoi(argv[1]),frames=atoi(argv[2]),limit=argc==4?atoi(argv[3]):frames;
    if(n<16||n>4096||frames<1||limit<1||limit>frames)return 1;
    int na,nr;float eye,extent;
    if(!(cin>>na>>nr>>eye>>extent)||na<=0||na>5000||nr<0||nr>50000||extent<=0||eye<=extent)return 1;
    vector<Atom> atoms(na);
    vector<Rod> rods(nr);
    for(auto& a:atoms)if(!(cin>>a.p>>a.r>>a.col)||a.r<=0||a.p.norm2()>=eye*eye)return 2;
    for(auto& r:rods)if(!(cin>>r.a>>r.b>>r.r>>r.col)||r.r<0)return 3;
    for(int i=0;i<=steps;++i){
        float u=i/float(steps);
        curve[i]=uint8_t(lround(255*(u<=.0031308f?12.92f*u:1.055f*pow(u,1.f/2.4f)-.055f)));
    }
    Raster raster(n,eye,extent);
    for(int i=0;i<limit;++i){
        double angle=i*(2*acos(-1.0)/frames);
        float s=sin(angle),c=cos(angle);
        auto A=atoms;auto B=rods;
        for(auto& a:A)a.p=a.p.ry(s,c);
        for(auto& r:B){r.a=r.a.ry(s,c);r.b=r.b.ry(s,c);}
        if(!raster.paint(A,B))return 4;
    }
    return 0;
}
