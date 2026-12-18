#include<bits/stdc++.h>
using namespace std;
const int W=864,H=486,N=W*H;
struct C{float r,g,b;C operator*(float k)const{return {r*k,g*k,b*k};}C operator+(C a)const{return {r+a.r,g+a.g,b+a.b};}};
struct P{float x,y,z;};struct E{float bass,mid,hi;}e[7900];
const C ice{.53,.79,1},gold{1,.55,.14},white{1,.94,.77};
float sat(float a){return max(0.f,min(1.f,a));}float smooth(float t){t=sat(t);return t*t*(3-2*t);}
float rnd(){return rand()/float(RAND_MAX);}
struct Dot{P p;float w,l;int k;};vector<Dot>city,bell,snow;
void init(){
for(int i=-13;i<=13;i++)for(int j=-10;j<17;j++){
float x=7*i+(i>=0?7:-7),z=j*7,h=4+int(rnd()*6)*1.6;
for(int a=0;a<4;a++)for(int b=0;b<12;b++){
float u=b*.45-2.5;float X=x+(a<2?u:a==2?-2.5:2.5),Z=z+(a>=2?u:a==0?-2.5:2.5);
city.push_back({{X,h,Z},.055f,rnd(),0});
if(b%3==1)for(float y=1;y<h-.7;y+=1.65)if(rnd()<.57)city.push_back({{X,y,Z},.12f,rnd(),1});
}
if(abs(i)<3)for(int b=0;b<10;b++)city.push_back({{x+(i>=0?-3:3),0,z+b*.7f},.07f,rnd(),2});
}
for(int i=0;i<10500;i++){
float a=rnd()*6.283,y=rnd(),r=.36+.48*pow(1-y,4)+.16*(1-y);
if(i%6==0)y=0,r=1;
if(i%6==1)y=.08,r=.871;
if(i%6==2)y=.14,r=.78;
float Y=1.6*y-.8;
if(i%10==3)r=.36*sin(y*1.57),Y=.8+.35*cos(y*1.57);
if(i%10==4)r=.16*sin(y*3.14),Y=-.84+.16*cos(y*3.14);
if(i%10==5)r=.104,Y=1.22+.13*sin(a),a=cos(a)>0?0:3.14159;
bell.push_back({{r*cos(a),Y,r*sin(a)},.008f,rnd(),3});}
for(int i=0;i<3600;i++)snow.push_back({{rnd()*2-1,rnd(),rnd()},rnd(),rnd(),4});
}
unsigned char lut[65536];
void render(int f,unsigned char*out){
float t=f/24.f,b=e[f].bass,m=e[f].mid,h=e[f].hi;
for(int k=1;k<=8&&k<=f;k++){b=max(b,e[f-k].bass*(1-k*.09f));h=max(h,e[f-k].hi*(1-k*.11f));}
vector<C>buf(N);
for(int y=0;y<H;y++){float u=y/float(H);C c={.009f+.025f*u,.018f+.047f*u,.057f+.08f*u};fill_n(&buf[y*W],W,c);}
auto glow=[&](float x,float y,float r,C c){
if(x<-r||x>W+r||y<-r||y>H+r)return;
float inv=1/(r*r);
for(int j=max(0,int(y-r));j<=min(H-1,int(y+r));j++){float d=(j-y)*(j-y)*inv;for(int i=max(0,int(x-r));i<=min(W-1,int(x+r));i++){float q=1-d-(i-x)*(i-x)*inv;if(q>0)buf[j*W+i]=buf[j*W+i]+c*(q*q*q);}}};
float power=.16+.84*smooth((t-10)/30),drop=smooth((t-104.96)/.33),soft=smooth((t-164)/2)*(1-smooth((t-186)/4)),ending=smooth((t-238)/2);
float drive=(.22+.78*power)*(1-.66*soft)*(1-.78*ending);
float air=smooth((t-81)/10)*(1-smooth((t-94)/4))+.77*smooth((t-144)/8)*(1-smooth((t-159)/5))+.9*smooth((t-210)/9)*(1-smooth((t-221)/5))+smooth((t-226)/17);
float spin=.27*t+.9*sin(t*.23);
float dist=17+2.4*sin(t*.41)+air*12+9*(1-smooth(t/12))+ending*15;
float elevation=.09+.095*sin(t*.35)+air*1.19;
float ca=cos(spin),sa=sin(spin),ce=cos(elevation),se=sin(elevation);
C pink{1,.11,.23},blue{.095,.38,1},amber{1,.37,.045};
glow(432,242,470,blue*(.105+.14*m));
glow(432,300,300,amber*(.15*b+.1*drop));
auto dot=[&](float x,float y,float z,float r,C c,float halo=0.f){
float u=x*ca-z*sa,v=x*sa+z*ca,w=y-4.4,D=dist-v*ce-w*se;
if(D<2.5)return;float s=475/D,X=432+u*s,Y=243-(w*ce-v*se)*s,R=min(14.f,.76f+r*s);
if(X<-40||Y<-40||X>904||Y>526)return;
glow(X,Y,R,c);if(halo>0)glow(X,Y,R*4.8,c*halo);};
for(auto&d:city){
 P a=d.p;if(a.x*a.x+a.z*a.z<185)continue;
 float q=d.l*.77+.23;
 C c=d.k==0?blue*.59f:d.k==1?gold*(.45+.7*drop):ice;
 dot(a.x,a.y,a.z,d.w,c*(q*drive*(.55+.95*m)),d.k==1&&q>.7?.14:0);}
for(int j=0;j<7;j++){
float an=6.283*j/7,dx=cos(an),dz=sin(an),v=j<3?m:h;
C c=j<3?amber:blue;
if(t>190)c=gold;
for(int k=0;k<360;k++){
float u=k/360.f,a=an+sin(.9*t+j)*u*.46;
float R=6.5+u*(4+3*cos(.65*t+j));dot(R*cos(a),.22+u*15,R*sin(a),.045+.17*u,c*(.08*drive*v*(1-u)));}
for(int q=0;q<16;q++){
float theta=q*6.283/16,xx=cos(theta)*.68,zz=sin(theta)*.68;
dot(dx*6.5+xx,.2,dz*6.5+zz,.08,c*(.7+v),.18);}
for(int k=-3;k<=3;k++){
float ht=.3+drive*(.3+2.9*v)*(.62+.38*sin(t*3+j+k*.74));
for(float y=.28;y<ht;y+=.13)dot(dx*6.5-dz*k*.19,y,dz*6.5+dx*k*.19,.083,c*(1.15+y*.14),.087);}}
for(int i=0;i<550;i++){
float a=i*.011424;
for(int k=0;k<3;k++){float R=4.7+2*k+.23*sin(7*a+t);
dot(R*cos(a),.09,R*sin(a),.024,(k==1?ice:gold)*(.35+drive*b));}
float R=2+fmod(t*6,10.f);dot(R*cos(a),.03,R*sin(a),.047,ice*(drive*b*1.8*(12-R)/10));}
for(int i=0;i<5900;i++){
const Dot &d=bell[i];float u=i/5900.f,a=2.39996*i;
float R=(1-u)*3.24*(.77+.23*d.l)*(1+.025*b)+.018;
float q=.12+.88*smooth((t-37-u*67)/2.4);
float light=(.23+.77*d.l)*q*(.46+m*.45+b*.57)*(1-.58*soft);
C c=i%7==0?pink:i%9==0?ice:gold;
dot(R*cos(a),.62+u*8.12,R*sin(a),.017+.033*d.l,c*(light*1.9),i%11==0?.21:0);}
for(int k=0;k<2;k++)for(int i=0;i<1350;i++){
float u=i/1350.f,a=u*35+t*(k?1.7:-1.3),R=(1-u)*3.52+.08;
C c=k?ice:amber;if(t>190)c=k?white:gold;
dot(R*cos(a),.65+u*8.2,R*sin(a),.037,c*((.35+h)*(.11+drive)*(.6+.54*cos(a*.7-t*4))),.18);}
for(int i=0;i<600;i++){
float A=i/60.f;int j=A;float f=A-j;
auto star=[](int i){float a=i*.628319,r=i%2?.32:.78;return complex<float>(sin(a)*r,cos(a)*r);};
auto pt=star(j)*(1-f)+star(j+1)*f;
dot(pt.real()*ca,9.39+pt.imag(),-pt.real()*sa,.043,white*(.1+drop*.38+.1*b),.09);}
if(t<37.4||soft>.01||ending>.01){
float vis=1-smooth((t-31)/6)+soft+ending;
float radius=74*vis,xx=432+78*sin(t*.32),yy=232+15*cos(t*.6),ang=.29*sin(t*2.2)+b*.12;
for(auto &d:bell){float x=d.p.x*cos(t)+d.p.z*sin(t),y=d.p.y;
glow(xx+radius*(x*cos(ang)-y*sin(ang)),yy-radius*(x*sin(ang)+y*cos(ang)),1.8,(ice+white*(d.l*.53))*((.31+.43*h)*vis));}}
for(auto &d:snow){float q=d.p.z,x=432+d.p.x*483+40*sin(t*.6+d.l*30),y=fmod(d.p.y*540+t*(10+q*q*48),540.)-20;float r=.78+q*q*2.6;glow(x,y,r,ice*(.15+d.l*(.45+h*.3)));if(q>.973)glow(x,y,r*3,white*.11f);}
float fade=smooth(t/.66)*smooth((250.8-t)/.44);
for(int i=0;i<N;i++){C c=buf[i]*fade;for(float v:{c.r,c.g,c.b})*out++=lut[min(65535,int(v*4096))];}}
int main(int argc,char**argv){
init();fread(e,sizeof(E),7900,fopen("env","rb"));for(int i=0;i<65536;i++)lut[i]=255*pow(1-exp(-i/4096.),.7);
int B=6;vector<unsigned char>p(N*3*B);int n=argc>1?atoi(argv[1]):6019;
for(int i=0;i<n;i+=B){
#pragma omp parallel for num_threads(6)
for(int j=0;j<B;j++)render(argc>2?atoi(argv[2])+i+j:i+j,&p[j*N*3]);fwrite(p.data(),N*3,min(B,n-i),stdout);if(i%600==0)cerr<<i<<endl;}}
