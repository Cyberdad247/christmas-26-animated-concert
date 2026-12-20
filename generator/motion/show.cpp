#include<bits/stdc++.h>
using namespace std;
using P=void*;
extern "C"{
P cairo_image_surface_create_for_data(unsigned char*,int,int,int,int);P cairo_create(P);void cairo_set_source_rgba(P,double,double,double,double);void cairo_save(P);void cairo_restore(P);void cairo_translate(P,double,double);void cairo_scale(P,double,double);void cairo_rotate(P,double);void cairo_arc(P,double,double,double,double,double);void cairo_fill(P);void cairo_stroke(P);void cairo_set_line_width(P,double);void cairo_set_line_cap(P,int);void cairo_set_line_join(P,int);void cairo_move_to(P,double,double);void cairo_line_to(P,double,double);void cairo_close_path(P);void cairo_rectangle(P,double,double,double,double);void cairo_surface_flush(P);void cairo_surface_mark_dirty(P);void cairo_set_antialias(P,int);
}
const int W=960,H=540,K=0x100f1e,G=0xf5bc53,L=0xffedb2,I=0xfff3da;
P c;
void col(int a,double v=1){cairo_set_source_rgba(c,(a>>16)/255.,((a>>8)&255)/255.,(a&255)/255.,v);}
void push(double x=0,double y=0,double r=0,double z=1){cairo_save(c);cairo_translate(c,x,y);cairo_rotate(c,r);cairo_scale(c,z,z);}
void pop(){cairo_restore(c);}
void oval(double x,double y,double rx,double ry,int a,double v=1){if(ry<.01||rx<.01)return;push(x,y);cairo_scale(c,rx,ry);cairo_arc(c,0,0,1,0,6.284);pop();col(a,v);cairo_fill(c);}
void box(double x,double y,double w,double h,int a,double v=1){col(a,v);cairo_rectangle(c,x,y,w,h);cairo_fill(c);}
void line(double x,double y,double u,double b,double w,int a,double v=1){col(a,v);cairo_move_to(c,x,y);cairo_line_to(c,u,b);cairo_set_line_width(c,w);cairo_stroke(c);}
void poly(int a,initializer_list<double> pts,double v=1){auto it=pts.begin();cairo_move_to(c,it[0],it[1]);for(it+=2;it<pts.end();it+=2)cairo_line_to(c,it[0],it[1]);cairo_close_path(c);col(a,v);cairo_fill(c);}
void star(double x,double y,double s,int a){poly(a,{x,y-s,x+s*.2,y-s*.2,x+s,y,x+s*.2,y+s*.2,x,y+s,x-s*.2,y+s*.2,x-s,y,x-s*.2,y-s*.2});}
int song,T;
double phase,bass,hit,vocal,bands[12],t;
int robe[]={0x30305a,0x8d2728,0xf1e0c5,0x252333,0xef6322,0x406c98,0x2f263f,0xa51436,0x058463,0xd58c16,0x812331,0x27624e,0x145247,0x156856,0x28253d};
int tone[]={0x995332,0x743a27,0xa95c38,0x975439,0x814025,0xbf7450,0xbd805d,0x86452d,0x623025,0xb67148,0xc37950,0x649641,0x8b4a33,0x914522,0x914522};
vector<vector<int>> groups={{},{3,4,5,6,0,1,2},{10},{0,1,2},{11},{0,1,2,7,8,9},{0,1,2,3,4,5,6},{10},{0,1,2},{7,8,9},{11},{7,8,9},{3,4,5,6,7,8,9},{11,7,8,9},{3,4,5,6,11},{10},{3,4,5,6,10},{0,1,2,10},{11,7,8,9,10},{10},{12,13},{0,1,2,12,14},{10},{0,1,2,12},{5,10,2}};
#include "frost.hpp"
void figure(int id,int mode,double x,double y,double scale,int seq){
 int suit=song==24&&id==10?0x18517c:robe[id],skin=tone[id],hair=id==11?0x234023:0x201522;
 bool gown=id>=7&&id<=9, woman=gown||id==2,hood=id==3||id==14;

 int style=(song+seq)%4;
 double p=phase*M_PI-.095*(id%4),beat=cos(p),up=.5+.5*cos(2*p-.55);
 double effort=(song==7||song==12||song==15||song==22)?.60:1.;
 double energy=effort*(.75+.25*bass),amp=(mode==1?1.:mode==3?.33:.72)*energy;
 double sway=-sin(p)*15*amp, bob=up*(4+6*amp)+amp*4*cos(p*.5);
 double hip=-86+bob, lean=.09*sin(p-.65)*amp+.055*sin(.5*p+style);
 double yaw=.72*sin(.5*p-.4)+.27*sin(t*1.36+id);
  if(id==7)scale*=1.06;if(id==9)scale*=.94;if(id==13)scale*=.84;
 
 push(x,y,0,scale);
 oval(0,1,64,9,T,.17);oval(0,1,51,7,K,.78);
 for(int s:{-1,1}){
 // Alternate contact and swing. Each leg is two rigid links.
 double swing=max(0.,s*sin(p)),lift=swing*swing;
 double foot=s*(18+lift*amp*(style==1?24:12)*cos(p*.5)),f=-7-lift*amp*(style==2?30:19);
 double ax=s*11+sway,ay=hip+3,dx=foot-ax,dy=f-ay,r=hypot(dx,dy);
 double h=sqrt(max(0.,40*40-r*r*.25));
 double k=(ax+foot)*.5+s*h*dy/r,ky=(ay+f)*.5-s*h*dx/r;
 oval(foot,0,15-6*lift,3,K,.9-.55*lift);
 line(ax,ay,k,ky,21,K);line(k,ky,foot,f,17,K);
 line(ax,ay,k,ky,16,0x39304a);line(k,ky,foot,f,12,0x282439);
 line(ax+s*7,ay,k+s*7,ky,2,T,.72);line(k+s*6,ky,foot+s*5,f,1.6,G,.8);
 push(foot,f,s*lift*.44);oval(s*4,0,14,7,K);line(-s*6,5,s*15,5,2.5,G);line(s*5,-4,s*11,-3,2,I,.65);pop();
 }
 push(sway,hip,lean);
 if(gown||id==10||id==11||id==12){
 double hem=gown?(id==8?63:55):35,dy=gown?69-bob:38;
 poly(K,{-21,-30,21,-30,hem,dy-4,0,dy+5,-hem,dy-4});
 poly(suit,{-20,-30,20,-30,hem-3,dy-6,0,dy+2,3-hem,dy-6});
 poly(0x170d28,{-10,-24,0,dy+2,hem-3,dy-6,15,-22},.36);
 line(4-hem,dy-6,0,dy,2,G);line(0,dy,hem-4,dy-6,2,G);
 }
 if(woman||id==5||id==4)oval(0,-71,40,46,hair);
 poly(K,{-29,-51,-12,-58,13,-58,29,-51,23,9,-23,9});
 poly(suit,{-26,-49,-12,-55,13,-55,26,-49,21,6,-21,6});
 poly(0x070617,{0,-49,26,-49,21,6,5,6},.23);
 poly(K,{-14,-53,14,-53,0,-13});
 line(-17,-51,0,-13,2,G);line(17,-51,0,-13,2,G);line(0,-13,0,5,2,G);
 if(id==11){for(int s:{-1,1})for(int i=0;i<6;i++)oval(s*19,-50+i*7,8,7,0xe8dfc4);}
 if(id==13||id==6)for(int j=0;j<4;j++)line(-15,-41+9*j,15,-41+9*j,2,G);
 oval(0,-30,5,6,G);star(0,-30,4,I);
 if(id==13||id==14){
 box(-34,-3,68,37,0x741d2d);for(int j=-31;j<32;j+=13){line(j,-3,j+6,32,2,G);line(j+6,32,j+13,-3,2,G);}
 oval(0,32,34,6,G);oval(0,-3,35,9,G);oval(0,-4,32,7,I);}
 // Head, hair and expression
 push(2*yaw,-82+2*cos(2*p-1),.085*sin(p-.8)-lean*.72);
 if(hood)oval(0,-4,41,43,0x111320);
 if(id==8||id==2||id==13||id==1){for(int i=0;i<12;i++)oval((id==8?35:27)*cos(i*.38-3.6),-15+22*sin(i*.38-3.6),id==8?18:11,id==8?19:10,hair);}
 if(id==7||id==4||id==14)for(int s:{-1,1})for(int j=0;j<3;j++)line(s*(23+5*j),-18,s*(29+j*5)+beat*3,21+(id==7?37:7)-j*6,7,hair);
 for(int s:{-1,1}){
 oval(s*29,2,7,9,skin);
 if(id==11)poly(skin,{s*26.,5,s*48.,-16,s*34.,10});
 if(woman)oval(s*32,11,3,5,L);}
 oval(0,-2,32,35,hair);oval(0,1,30,31,skin);
 oval(0,1,30,31,0x240c20,.32);oval(-3,-1,27,28,skin);
 oval(-7,-3,22,24,0xffb478,.16);oval(-13,-9,12,11,0xffcd92,.13);
 oval(28,-1,1.6,11,T,.75);
 if(id==10||id==12||id==0||id==1)poly(hair,{-29,6,-20,18,0,21,20,18,29,6,23,24,0,36,-23,24});
 if(id==10||id==12||id==9||id==11||id==5){
 poly(hair,{-32,-4,-28,-32,5,-42,32,-34,21,-25,31,-22,8,-14,-13,-20});
 line(-25,-26,1,-35,3,id==10?0xded2c6:0x453041);}
 else {oval(0,-23,30,10,hair);for(int i=0;i<5;i++)oval(-22+i*11,-22+3*cos(i*2),8,9,hair);}
 if(gown){double h=id==7?23:id==8?14:19;poly(G,{-20,-29,-23,-46,-10,-38,0,-33-h,10,-38,23,-46,20,-29});line(-20,-29,20,-29,3,L);oval(0,-36,4,5,suit);}
 if(id==13){box(-30,-43,60,22,suit);line(-30,-25,30,-25,4,G);star(0,-35,8,G);}
 push(yaw*4,0);cairo_scale(c,1-.08*abs(yaw),1); bool blink=fmod(t+.48*id,3.78)<.14;
 for(int s:{-1,1}){
 line(s*7,-9-hit*2,s*19,-11,3,hair);
 if(id==3||id==11||id==12){oval(s*13,0,13,10,K);line(s*6,-4,s*16,-5,1.6,0xbdddf3);line(-4,-2,4,-2,2,G);}
 else if(blink)line(s*7,1,s*17,1,2,K);
 else{oval(s*12,0,7,6,I);oval(s*12+1+yaw*2,0,4.8,5.7,K);oval(s*12+2+yaw*2,-2,1.6,1.6,0xffffff);}
 }
 line(-2,7,2,8,2,0x582a27,.6);
 double mouth=mode==0?max(0.,vocal-.28)*(5+4*hit):1;
 oval(0,17,7+mouth*.22-3*bands[6],1.7+mouth,0x3d171e);
 if(mouth>2){line(-4,15-mouth*.35,4,15-mouth*.35,2,I);oval(0,17+mouth*.55,4,1.5,0xdb6561);}
 pop();
 pop();
 double guitar=-.32+.08*beat;
 // Guitar
 if(mode==2){push(0,-10,-.32+.08*beat);oval(-11,0,26,19,0xba5126);oval(9,0,18,16,G);box(7,-5,63,10,0x784332);line(-9,0,72,0,2,I);oval(-5,0,8,8,K);box(68,-7,15,14,G);pop();}
 for(int s:{-1,1}){
 double ex=39*s,ey=-23+beat*6,hx=50*s,hy=-24+s*beat*18;
 if(mode==0&&s==1){ex=35;ey=-28;hx=19;hy=-49;}

 else if(mode==2){double a=s<0?-7:43+7*sin(p*.5),b=s<0?11*sin(2*p):0;hx=a*cos(guitar)-b*sin(guitar);hy=-10+a*sin(guitar)+b*cos(guitar);}
 else if(id>=13){double strike=pow((1+s*beat)*.5,1.7);hx=31*s;hy=-20-19*strike;line(hx,hy,10*s,-6-strike*53,3,L);oval(s*10,-6-strike*53,4,4,I);}
 else{
 double a=.35+sin(p*.5+s*.42)*.78;
 if(style==1)a=-1.0+cos(p+s*.32)*.53;
 if(style==2)a=-.38+sin(p*.5)*1.22;
 if(style==3)a=-.65+s*sin(p)*.84;
 a*=effort;
 double reach=37+14*cos(p-.5+s*.3);
 hx=s*(23+reach*cos(a));hy=-44+reach*sin(a);
 }
 double dx=hx-s*23,dy=hy+44,r=max(1.,hypot(dx,dy)),h=sqrt(max(0.,28*28-.25*r*r));
 if((mode==0&&s==1)||mode==2||mode==3)h=-h;
 ex=s*23+dx*.5-s*h*dy/r;ey=-44+dy*.5+s*h*dx/r;
 line(s*23,-44,ex,ey,19,K);line(ex,ey,hx,hy,16,K);
 line(s*23,-44,ex,ey,15,suit);line(ex,ey,hx,hy,12,suit);
 line(s*23-4,-47,ex-4,ey-3,2,I,.32);line(.75*hx+.25*ex,.75*hy+.25*ey,hx,hy,13,G);
 oval(hx,hy,8,8,skin);oval(hx-2,hy-2,3,3,0xffbb86,.32);
 if(mode==0&&s==1){line(21,-36,8,-59,6,K);oval(8,-59,8,8,0x252833);line(4,-63,11,-64,2,I);}
 }
 pop();pop();
}
struct Cue{double phase,bass,hit,voice,b[12];};
int main(int argc,char**argv){
 song=atoi(argv[1]);T=strtol(argv[2],0,16);char key[30];sprintf(key,"work/%02d",song);string path(key);
 vector<Cue> cues;Cue u;ifstream in(path+".cue");while(in>>u.phase>>u.bass>>u.hit>>u.voice){for(auto& a:u.b)in>>a;cues.push_back(u);}
 const int len=W*H*4;vector<unsigned char> pixels(len),bg[5];
 for(int j=0;j<5;j++){bg[j].resize(len);if(!ifstream(path+to_string(j)+".bg",ios::binary).read((char*)bg[j].data(),len))return 2;}
 P surf=cairo_image_surface_create_for_data(pixels.data(),1,W,H,W*4);c=cairo_create(surf);
 cairo_set_line_cap(c,1);cairo_set_line_join(c,1);cairo_set_antialias(c,2);
 auto group=groups[song];int count=group.size(),dur=cues.size(); double last=-10;int seq=-1;
 for(int f=0;f<dur*2;f++){
  t=f/24.;u=cues[f/2];if(f%2){Cue b=cues[min(dur-1,f/2+1)];u.phase=(u.phase+b.phase)/2;u.bass=(u.bass+b.bass)/2;u.voice=(u.voice+b.voice)/2;u.hit=(u.hit+b.hit)/2;for(int i=0;i<12;i++)u.b[i]=(u.b[i]+b.b[i])/2;}phase=u.phase;bass=u.bass;hit=u.hit;vocal=u.voice;copy(u.b,u.b+12,bands);
  if((t-last>5.6&&hit>.68)||t-last>7.5){seq++;last=t;}
  if(argc>3&&f!=atoi(argv[3]))continue;
  int pattern[]={0,2,3,0,1,0,2,0,3,1,2,0};int shot=pattern[(seq+song%3*2)%12];
  if(f<94||f>=dur*2-76)shot=4;else if(seq==0)shot=0;
  memcpy(pixels.data(),bg[shot].data(),len);cairo_surface_mark_dirty(surf);
  int center=(song==20||song==21)?((seq%3==0)?count-2:count-1):(seq/2+song)%count;
  if(song==24){center=(t>=88&&t<122)||(t>=161&&t<190)?0:(t>=34&&t<88)||(t>=122&&t<161)?2:1;if(shot!=4&&(t<11||t>=190&&t<201||t>=262))shot=1;}
  double q=clamp((t-last)/7.,0.,1.);q=q*q*(3-2*q);
 double pan=(q-.5)*(seq%2?48:-48);
 if(shot!=4){
   if(shot!=1){
   for(int j=-10;j<=10;j++)line(480+pan+j*52,420,480+pan+j*103,540,1,T,.19);
   for(int j=0;j<5;j++)line(0,420+j*j*7,960,420+j*j*7,1,T,.17);
   }
   for(int i=0;i<6;i++){
    double a=72+i*163+pan*.65,b=a+sin(t*.69+i*1.72+song)*165;
    poly(i%2?T:L,{a-4,0,a+4,0,b+92,430,b-92,430},(.036+.073*bands[i])*(shot==1?.45:1));
    oval(a,2,22,15,T,.32);oval(a,3,11,7,I);
   }
   if(shot!=1){
    for(int i=0;i<43;i++){
      double x=18+i*22,y=410;
      int h=2+int(6*bands[abs(i-21)%12]);
      for(int j=0;j<h;j++)box(x,y-j*5,11,3,j==h-1?L:T,.46);
    }
    if(shot==3||shot==2){
     for(int j=0;j<60;j++){
      double a=t*.06+j*M_PI/30,rr=164+bands[j%12]*18;
      line(480+cos(a)*158,201+sin(a)*158,480+cos(a)*rr,201+sin(a)*rr,2,j%2?T:L,.63);
     }
    }
   }
  }
  if(song==24&&shot!=4)winter(pan,shot);
  for(int i=0;i<95;i++){
   double x=fmod(1000+i*133.17+sin(.43*t+i)*25+t*6,1000)-20,y=fmod(i*71.333+(10+i%29)*t,565)-12;
   if(i%15==0)star(x,y,3+2*sin(t*3+i),L);else box(x,y,1+i%3,1+i%3,I,.28+.21*sin(t*1.3+i));
  }
  if(shot!=4&&shot!=1){
   double move=0;
   double dolly=(seq%2?q:1-q),zoom=shot==3?1+.07*dolly:1+.045*dolly;
   push(480+pan,290,0,zoom);cairo_translate(c,-480,-290);
   if(shot==3){
    if(count>2)for(int s:{-1,1}){int k=group[(center+count+s)%count];figure(k,k>=13?3:1,480+s*305+move,468,1.52,seq);}
    figure(group[center],group[center]>=13?3:0,480+move,557,2.20,seq);
   }else if(shot==2){
    int n=min(count,3);if(n==2)n=1;
    if(n==3)for(int s:{-1,1}){
     int id=group[(center+count+s)%count];figure(id,id>=13?3:id==5?2:1,480+260*s-move,450,1.52,seq);}
    figure(group[center],group[center]>=13?3:0,480+move,493,1.92,seq);
   }else{
    double spacing=count>4?121:count>1?184:0;
    for(int j=0;j<count;j++){
     int id=group[song==24?(j+center+2)%3:(j+seq/3)%count];
     double a=j-(count-1)*.5,dist=fabs(a);
     double x=480+spacing*a;
     double y=472-dist*12;
     int mode=song==24&&dist<.6?0:id>=13?3:id==5||((id==3||id==6)&&seq%3==1)?2:(dist<.6||id==10||id==12)?0:1;
     figure(id,mode,x,y,count==1?1.94:count>4?1.18-dist*.065:1.57-dist*.115,seq);
    }
   }
   pop();
   // Foreground crowd with staggered movement
   for(int i=0;i<28;i++){
    double x=i*36+sin(i+t)*6,y=535+(i%5)*5-5*cos(phase*M_PI+i*.33);
    if(i%4==1){double dx=sin(phase*1.57+i)*10;line(x,y+4,x+dx+18,y-37,10,K);oval(x+dx+18,y-37,5,8,K);}
    oval(x,y+15,27,16,K);oval(x,y,12+i%4,15,K);oval(x-3,y-13,6,1.5,T,.56);
   }
  }
  if(shot==1){for(int s:{-1,1})for(int j=0;j<12;j++){double h=3+21*bands[j];box(480+s*(10+j*10),503-h,5,h,L,.84);}}
  if(shot==4){for(int s:{-1,1})star(480+121*s,387,6+3*bass,G);}
  double fade=min(f,dur*2-1-f)/18.;
  if(fade<1)box(0,0,W,H,K,1-fade);
  else if(shot!=4&&t-last<.18)box(0,0,W,H,T,.13*(1-(t-last)/.18));
  cairo_surface_flush(surf);
  if(fwrite(pixels.data(),1,len,stdout)!=len)return 3;
 }
}
