#include<bits/stdc++.h>
using namespace std;
using F=float;
constexpr int W=960,H=540,N=W*H;
int px[N]; F dep[N];
struct V{F x,y,z;V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};}V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};}V operator*(F s)const{return{x*s,y*s,z*s};}F dot(V b)const{return x*b.x+y*b.y+z*b.z;}V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}V unit()const{return *this*(1.f/sqrtf(dot(*this)+1e-14f));}};
struct Basis{V x{1,0,0},y{0,1,0},z{0,0,1};V operator*(V v)const{return x*v.x+y*v.y+z*v.z;}Basis operator*(Basis b)const{return{*this*b.x,*this*b.y,*this*b.z};}};
Basis yaw(F a){F c=cosf(a),s=sinf(a);return{{c,0,-s},{0,1,0},{s,0,c}};}
Basis roll(F a){F c=cosf(a),s=sinf(a);return{{c,s,0},{-s,c,0},{0,0,1}};}
Basis pitch(F a){F c=cosf(a),s=sinf(a);return{{1,0,0},{0,c,s},{0,-s,c}};}
struct Mesh{vector<V> pts;vector<array<int,3>> faces;Mesh(string name){ifstream in("meshes/"+name+".obj");string l;while(getline(in,l)){istringstream r(l);string k;r>>k;if(k=="v"){V v;r>>v.x>>v.y>>v.z;pts.push_back(v);}if(k=="f"){int a,b,c;r>>a>>b;while(r>>c){faces.push_back({a-1,b-1,c-1});b=c;}}}if(pts.empty()||pts.size()>256)throw runtime_error(name);}};
Mesh orb("orb"),bead("bead"),block("block"),tube("pipe"),skirt("skirt"),point("point"),ice("ice");
int shade(int c,F l,F spec){auto ch=[&](int v,F a){return min(255,int((v&255)*l+spec*a));};return ch(c>>16,1)*65536+ch(c>>8,1)*256+ch(c,1.18);}
void tri(V a,V b,V c,int rgb){
 V n=(b-a).cross(c-a);
 if(n.z>=-.001f)return;
 F dzx=-n.x/n.z,dzy=-n.y/n.z;
 n=n.unit();F d=max(0.f,.43f*n.x+.59f*n.y-.67f*n.z),ref=max(0.f,.24f*n.x+.32f*n.y-.915f*n.z);
 ref*=ref;ref*=ref;ref*=ref;ref*=ref;
 int col=shade(rgb,.48f+.65f*d,ref*(rgb==0xffbe41?110:32)+max(0.f,.32f+n.z)*155);
 if(a.y>b.y)swap(a,b);if(b.y>c.y)swap(b,c);if(a.y>b.y)swap(a,b);
 int y0=max(0,(int)ceilf(a.y)),y1=min(H,(int)ceilf(c.y));if(y0>=y1)return;
 F ac=(c.x-a.x)/(c.y-a.y),ab=(b.x-a.x)/max(.00001f,b.y-a.y),bc=(c.x-b.x)/max(.00001f,c.y-b.y);
 for(int y=y0;y<y1;y++){
 F x0=a.x+(y-a.y)*ac,x1=y<b.y?a.x+(y-a.y)*ab:b.x+(y-b.y)*bc;if(x0>x1)swap(x0,x1);
 int l=max(0,(int)ceilf(x0)),r=min(W,(int)ceilf(x1));F z=a.z+(l-a.x)*dzx+(y-a.y)*dzy;
 for(int i=y*W+l,e=y*W+r;i<e;i++,z+=dzx)if(dep[i]<z){dep[i]=z;px[i]=col;}
 }}
struct Rig{
 V o;Basis R; F scale;
 Rig local(V v,Basis b={})const{return{o+R*v*scale,R*b,scale};}
 void mesh(const Mesh&m,V pos,V radii,int color,Basis b={})const{
 V p=o+R*pos*scale;Basis d=R*b;d.x=d.x*(scale*radii.x);d.y=d.y*(scale*radii.y);d.z=d.z*(scale*radii.z);
 V pts[256];int j=0;for(auto v:m.pts){auto a=p+d*v;pts[j++]={a.x,-a.y,a.z};}
 for(auto f:m.faces)tri(pts[f[0]],pts[f[1]],pts[f[2]],color);
 }
 void ball(V p,V r,int col)const{mesh(r.x>8?orb:bead,p,r,col);}
 void bar(V a,V b,F r,int color)const{
 V z=(b-a).unit(),x=z.cross(fabs(z.y)<.93f?V{0,1,0}:V{0,0,1}).unit(),y=z.cross(x);
 mesh(tube,(a+b)*.5f,{r,r,sqrtf((b-a).dot(b-a))*.5f},color,{x,y,z});}
};
constexpr int gold=0xffbe41,ink=0x191426,white=0xfff1d5;
F t,ph,env,hit,voice;int song;
int robe[]={0x30305a,0x8d2728,0xf1e0c5,0x252333,0xef6322,0x406c98,0x2f263f,0xa51436,0x058463,0xd58c16,0x812331,0x27624e,0x145247,0x156856,0x28253d};
int tone[]={0x995332,0x743a27,0xa95c38,0x975439,0x814025,0xbf7450,0xbd805d,0x86452d,0x623025,0xb67148,0xc37950,0x649641,0x8b4a33,0x914522,0x914522};
vector<vector<int>> groups={{},{3,4,5,6,0,1,2},{10},{0,1,2},{11},{0,1,2,7,8,9},{0,1,2,3,4,5,6},{10},{0,1,2},{7,8,9},{11},{7,8,9},{3,4,5,6,7,8,9},{11,7,8,9},{3,4,5,6,11},{10},{3,4,5,6,10},{0,1,2,10},{11,7,8,9,10},{10},{12,13},{0,1,2,12,14},{10},{0,1,2,12},{5,10,2}};
void actor(Rig a,int id,int mode,int seq){
 F p=ph*3.141593f-id*.084f,k=sinf(p),w=cosf(p),E=(song==15||song==7||song==22?.56f:1.f)*(.7f+.3f*env);
 bool queen=id>=7&&id<=9,lady=queen||id==2,drum=id>=13,glasses=id==3||id==11||id==12;
 int suit=song==24&&id==10?0x2464a0:robe[id],skin=tone[id],hair=id==11?0x1b401d:0x211728;
 F shift=-k*10*E,bob=E*(4*cosf(2*p-.4f)+2*w);
 V hip{shift,77-bob,0};
 for(F s:{-1.f,1.f}){
 F l=max(0.f,k*s); l=l*l*E;
 V ankle{s*(16+l*9*w),7+18*l,9*l},h=hip+V{s*10,0,0},axis=ankle-h;
 V dir=axis.unit(),pole{s*.35f,0,1};
 V knee=(h+ankle)*.5f+(pole-dir*dir.dot(pole)).unit()*sqrtf(max(0.f,39*39-axis.dot(axis)*.25f));
 if(!queen){a.bar(h,knee,9,0x25233a);a.ball(knee,{8.8f,9,9},0x25233a);a.bar(knee,ankle,7,0x302f48);}
 a.mesh(block,ankle+V{0,0,4},{9,6,14},ink,roll(s*l*.26f));a.mesh(block,ankle+V{0,-4,4},{9,1.6f,14},gold);
 }
 Rig b=a.local(hip,roll(.095f*E*sinf(p-.5f))*yaw(.13f*w));
 b.mesh(skirt,{0,21,0},{27,17,32},suit,pitch(1.570796f));
 b.ball({0,43,0},{26,14,15},suit);
 if(queen||id==10||id==11)b.mesh(skirt,{0,queen?-26.f:-6.f,0},{queen?48.f:30.f,queen?61.f:21.f,queen?36.f:14.f},suit,pitch(-1.570796f));
 b.bar({0,-5,0},{0,-2,0},25,gold);
 for(F s:{-1.f,1.f})b.bar({s*14,51,13},{0,20,15},1.4f,gold);
 b.ball({0,20,16},{4,4,3},gold);b.bar({0,44,0},{0,66,0},11,skin);
 Rig h=b.local({0,81+1.8f*sinf(2*p),1},yaw(.24f*sinf(p*.5f+.2f))*roll(-.09f*sinf(p-.88f))*pitch(.055f*w));
 if(lady||id==4||id==5)h.ball({0,-2,-13},{37,42,23},hair);
 h.ball({0,0,0},{31,32,28},skin);
 h.ball({0,19,-4},{33,20,29},hair);
 for(int j=-3;j<=3;j++){
 F x=j*7.5f;h.ball({x,23-abs(x)*.17f+2*cosf(j+id),13-x*x*.013f},{10,9,10},hair);
 if(id==8||id==2||id==1)h.ball({x*1.28f,33-abs(x)*.37f,2},{13,13,14},hair);
 }
 if(id==13){h.bar({0,26,0},{0,52,0},27,suit);h.bar({0,47,0},{0,51,0},28,gold);h.ball({0,39,27},{5,6,3},gold);}
 if(queen){
 h.bar({0,30,0},{0,38,0},26,id==13?suit:gold);
 for(int j=0;j<8;j++){F angle=j*.785398f;h.mesh(point,{22*sinf(angle),42,22*cosf(angle)},{6,6,10},gold,pitch(-1.570796f));}
 h.ball({0,36,26},{4,5,3},suit);}
 if(id==3||id==14){h.mesh(tube,{0,27,0},{34,30,11},suit,pitch(-1.570796f));h.ball({0,19,22},{33,3,22},suit);}
 bool blink=fmodf(t+id*.62f,3.49f)<.105f;
 for(F s:{-1.f,1.f}){
 h.ball({s*30,-1,0},{5,8,5},skin);if(lady)h.ball({s*31,-10,4},{3,5,3},gold);
 if(id==7||id==4||id==14)for(int j=0;j<3;j++)h.bar({s*(27+j),15,1.f+j*4},{s*(31+3*j)+4*k,-31.f-j*4,3.f+j*4},3,hair);
 if(glasses){h.ball({s*13,1,26},{13,10,5},ink);h.bar({s*8,4,31},{s*15,6,31},.9f,white);}
 else if(blink)h.bar({s*6,0,29},{s*18,0,24},1.4f,ink);
 else{
 h.ball({s*12,0,25},{7,7.5f,4.3f},white);
 h.ball({s*11+.9f*w,0,28.4f},{4.4f,5.8f,2},0x391e18);
 h.ball({s*11+.9f*w,0,29.8f},{3.2f,4.2f,1},ink);h.ball({s*11-1,2,31},{1.45f,1.45f,1},0xffffff);}
 h.bar({s*6,10+hit*2,26},{s*18,12,21},1.7f,hair);
 }
 h.ball({0,-6,27},{3.5f,3,3.8f},skin);
 if(id==10||id==0||id==12||id==1)h.ball({0,-20,12},{22,13,12},hair);
 F mouth=mode==0?max(0.f,voice-.23f)*(5+hit*3):.45f;
 h.ball({0,-15,24},{7+mouth*.16f,1.6f+mouth,2.3f},0x451523);
 if(mouth>1.8f){h.ball({0,-14+mouth*.55f,26},{5,1.3f,1},white);h.ball({0,-16-mouth*.58f,26},{3.8f,1.5f,1},0xdf5367);}
 if(drum){b.bar({0,-21,32},{0,11,32},30,0xaf2531);for(int j:{-21,10})b.bar({0,F(j),32},{0,F(j+3),32},31,gold);b.bar({0,13,32},{0,14,32},28,white);}
 if(mode==2){b.ball({-12,9,26},{23,17,7},0xc75326);b.ball({9,9,26},{15,14,7},gold);b.bar({4,10,27},{65,34,27},4,0x8f451d);b.ball({-6,9,33},{7,7,2},ink);b.bar({-18,6,35},{66,35,31},1,white);}
 for(F s:{-1.f,1.f}){
 V shoulder{s*22,43,0},palm;
 F ang=.17f+.93f*sinf(.5f*p+s*.47f+seq*.75f);
 if(seq%4==1)ang+=.68f;if(seq%4==2)ang=.38f+s*.86f*k;
 F reach=38+10*cosf(p-.6f);
 palm=shoulder+V{s*reach*cosf(ang),reach*sinf(ang),14+8*w};
 if(mode==0&&s>0){palm={17,53,37};b.bar({23,40,36},{8,68,39},3.4f,ink);b.ball({8,68,39},{7,7,7},0x49455a);b.bar({12,64,39},{11,66,39},6,gold);}
 if(mode==2)palm=s<0?V{-10,9+9*sinf(2*p),37}:V{43+4*w,26+2*w,31};
 if(drum){F strike=(1+s*w)*.5f;palm={s*32,24+18*strike,27};b.bar(palm,{s*12,14+47*strike,38},1.6f,white);}
 V delta=palm-shoulder,u=delta.unit(),bend{s*.7f,-1,-.15f};
 V elbow=(shoulder+palm)*.5f+(bend-u*u.dot(bend)).unit()*sqrtf(max(0.f,29*29-delta.dot(delta)*.25f));
 b.ball(shoulder,{10,10,10},suit);b.bar(shoulder,elbow,9,suit);b.ball(elbow,{9,9,9},suit);b.bar(elbow,palm,7,suit);b.bar(elbow*.27f+palm*.73f,palm,7.4f,gold);
 b.ball(palm,{8,8,8},skin);b.ball(palm+V{-s*6,2,2},{3.8f,4,4},skin);
 }
}
struct Cue{F p,e,h,v,b[12];};
void dot(int x,int y,int r,int col){
 for(int i=max(0,y-r);i<=min(H-1,y+r);i++)for(int j=max(0,x-r);j<=min(W-1,x+r);j++)if((i-y)*(i-y)+(j-x)*(j-x)<=r*r)px[i*W+j]=col;}
int main(int argc,char**argv){
 song=atoi(argv[1]);int T=strtol(argv[2],0,16);char key[32];sprintf(key,"work/%02d",song);string prefix(key);
 ifstream in(prefix+".cue");vector<Cue> cues;Cue v;
 while(in>>v.p>>v.e>>v.h>>v.v){for(auto &x:v.b)in>>x;cues.push_back(v);}
 vector<int>bg[5];for(int i=0;i<5;i++){bg[i].resize(N);if(!ifstream(prefix+to_string(i)+".bg",ios::binary).read((char*)bg[i].data(),N*4))return 1;}
 auto group=groups[song];int count=group.size(),dur=cues.size()*2,seq=-1;F last=-20;
 for(int f=0;f<dur;f++){
 t=f/24.f;auto a=cues[f/2],b=cues[min(int(cues.size())-1,(f+1)/2)];ph=(a.p+b.p)*.5f;env=(a.e+b.e)*.5f;voice=(a.v+b.v)*.5f;hit=(a.h+b.h)*.5f;
 if((t-last>5.6f&&hit>.68f)||t-last>7.5f){seq++;last=t;}
 if(argc>3&&atoi(argv[3])!=f)continue;
 int pattern[]={0,2,3,0,1,2,0,3,2,0,1,3};int shot=seq==0?0:pattern[(seq+2*song)%12];if(f<92||f>dur-76)shot=4;
 if(song==24&&shot!=4&&(t<10||(t>190&&t<201)||t>263))shot=1;
 memcpy(px,bg[shot].data(),4*N);fill(dep,dep+N,-1e6f);
 F q=min(1.f,(t-last)/7.f);q=q*q*(3-2*q);F pan=(q-.5f)*(seq%2?46:-46);
 if(shot!=4){
 for(int s:{-1,1})for(int j=0;j<3;j++){
 F x=480+s*(285+69*j)+pan*.4f,y=54+(j%2)*50+6*sinf(t*1.6f+j);
 Rig r{{x,-y,-600},yaw(t*1.8f+j)*roll(.15f*sinf(t+j)),1};
 for(int h=0;h<y;h++)px[h*W+int(x)]=gold;
 F size=32+6*j+6*hit;r.mesh(ice,{},{size,size,size},j==1?gold:T);
 }
 if(shot==1){
 for(int j=0;j<9;j++){F angle=t*.34f+j*.785398f,R=j==8?0.f:146.f;
 Rig r{{480+R*cosf(angle),-260+R*sinf(angle),0},roll(angle)*yaw(t*1.4f+j),j==8?115.f+env*22:57.f+env*9};
 r.mesh(ice,{},{1,1,1},j%2?T:gold);}
 }else{
 int lead=(seq/2+song)%count;
 if(song==24)lead=(t>=88&&t<122)||(t>=161&&t<190)?0:(t>=34&&t<88)||(t>=122&&t<161)?2:1;
 int num=shot==0?count:shot==3?1:min(3,count);
 if(num==2&&shot!=0)num=1;
 for(int j=0;j<num;j++){
 F side=j-(num-1)*.5f,dist=abs(side);
 int id=group[(lead+count+j-num/2)%count];
 F size=(shot==3?2.79f:shot==2?(dist<.1f?2.03f:1.54f):num==1?1.96f:num>4?1.20f-dist*.065f:1.63f-dist*.12f);
 size*=1+.035f*q;if(id==13)size*=.84f;
 F x=480+side*(num>4?128:num==3&&shot==2?270:202)+pan,y=shot==3?655:shot==2?498-dist*38:478-dist*14;
 F angle=-side*.122f+.21f*sinf(t*.61f+song)+.09f*cosf(ph*1.57f);
 if(y<540)for(int h=-10;h<=10;h++){int dx=int(44*size*sqrtf(1-h*h*.0099f));for(int l=max(0,int(x)-dx);l<min(W,int(x)+dx);l++)px[(int(y)+h)*W+l]=0x131121;}
 int mode=id>=13?3:(num==1||dist<.6f)?0:id==5?2:1;
 actor({{x,-y,-dist*175},yaw(angle)*pitch(-.026f),size},id,mode,seq);
 }
 for(int j=0;j<34;j++){int x=j*30+5*sinf(t+j),y=542+5*cosf(ph*3.14f+.4f*j);dot(x,y,16,ink);dot(x-3,y-14,2,T);}
 }
 }
 for(int j=0;j<90;j++){int x=fmodf(1045+j*139.33f+sin(t*.52f+j)*31+t*5,1020)-30,y=fmodf(61.6f*j+t*(j%31+8),560)-10;if(y>480||x<175||x>780||y<75)dot(x,y,j%3,j%3==0?white:gold);}
 F fade=min(f,dur-1-f)/16.f;if(fade<1)for(auto &co:px)co=shade(co,fade,0);
 if(fwrite(px,4,N,stdout)!=N)return 3;
 }}
