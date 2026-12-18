#include<bits/stdc++.h>
using namespace std;
const int w=960,h=540,N=w*h,B=N*3/2;
unsigned char a[5][B],p[B];
float rnd(){return rand()/float(RAND_MAX);}
struct flake{float x,y,s,v;}snow[265];
int main(int argc,char**argv){
if(argc!=4)return 2;int id=atoi(argv[1]),n=atoi(argv[2]),l=atoi(argv[3]);if(l<1||l>5||n<=0)return 3;string d="work/"+to_string(id);
for(int i=0;i<l;i++)fread(a[i],1,B,fopen((d+"-"+to_string(i)+".yuv").c_str(),"rb"));
FILE*en=fopen((d+".env").c_str(),"rb");
srand(95*id);for(auto &f:snow)f={rnd()*w,rnd()*600,rnd(),rnd()};
float b[35]={},v[35]={};
for(int j=0;j<n;j++){
float t=j/24.f,u=float(j)/n;
fread(v,4,35,en);for(int i=0;i<35;i++)b[i]=max(v[i],b[i]*.83f);
int k=(u<.09||u>.915)?0:int(t/(id==15||id==2?18:11))%l;
memcpy(p,a[k],B);
auto light=[](int x,int y,int f){if(x<0||x>=w||y<0||y>=h)return;auto &q=p[y*w+x];q=min(235,q+f);};
auto star=[&](int x,int y,int s){light(x,y,s);for(int r=1;r<=s/29;r++){int m=s/(r*2+1);light(x-r,y,m);light(x+r,y,m);light(x,y-r,m);light(x,y+r,m);}};
for(auto &f:snow){
float y=fmod(f.y+t*(9+31*f.s),600)-26,x=f.x+17*sin(t*.62+f.v*11);
float val=(.58+.42*sin(t*2+f.y))*(.7+b[30]*.6)*(44+110*f.s);
if(x>308&&x<650)val*=.43;star(x,y,val);}
for(int side:{-1,1}){
for(int i=0;i<32;i++){float amp=b[i];int x=480+side*(214+7*i),height=1+amp*amp*29;
for(int y=-height;y<=height;y++){int m=140-abs(y)*3;light(x,390+y,m);light(x+1,390+y,m);}}
for(int r=0;r<3;r++)for(int i=0;i<425;i++){
float g=i/425.f,ang=g*(6.28+id%5)+t*(.7+.04*id)+r*.25;
float amp=sin(g*3.14159f)*(13+42*b[1]+10*r);
float y=277+amp*sin(ang)+15*cos(ang*1.7f+side*t*.42);
int x=480+side*(202+g*250);
light(x,y,(38+77*b[10+r])/(r+1));light(x,y+1,29);if(i==(j*4+r*10)%425)star(x,y,230);}
for(int i=0;i<185;i++){
float ph=i*.16+side*t*(.44+b[4]*.035),rad=19+i*.22+7*b[2];
int x=480+side*330+rad*cos(ph),y=165+rad*sin(ph)*(.54+.24*cos(t*.55));
star(x,y,43+85*b[i%32]);}}
int x=28+904*u;for(int i=28;i<x;i++)light(i,519,121);star(x,519,213);
fwrite(p,1,B,stdout);}}
