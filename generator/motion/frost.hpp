// Orthographic projection of a Sculta convex OBJ, with depth ordering and facet lighting.
struct Ice {
 struct V{double x,y,z;};
 vector<V> verts;
 vector<array<int,3>> faces;
 Ice(){
  ifstream in("frost.obj"); string s;
  while(getline(in,s)){
   istringstream r(s);string type;r>>type;
   if(type=="v"){V v;r>>v.x>>v.y>>v.z;verts.push_back(v);}
   if(type=="f"){int a,b,d;r>>a>>b;while(r>>d){faces.push_back({a-1,b-1,d-1});b=d;}}
  }
  if(verts.size()!=24||faces.size()!=44)throw runtime_error("Invalid frost mesh");
 }
 void draw(double x,double y,double size,double angle,double twist){
  vector<V> p;
  for(auto v:verts){
   double a=v.x*cos(angle)-v.y*sin(angle),b=v.x*sin(angle)+v.y*cos(angle);
   p.push_back({a,v.z*.96-b*.28,b*.96+v.z*.28});
  }
  vector<pair<double,int>> order;
  for(int i=0;i<int(faces.size());i++){auto f=faces[i];order.push_back({p[f[0]].z+p[f[1]].z+p[f[2]].z,i});}
  sort(order.begin(),order.end());push(x,y,twist,size);
  for(auto item:order){
   auto f=faces[item.second];auto a=p[f[0]],b=p[f[1]],d=p[f[2]];
   double nx=(b.y-a.y)*(d.z-a.z)-(b.z-a.z)*(d.y-a.y),ny=(b.z-a.z)*(d.x-a.x)-(b.x-a.x)*(d.z-a.z),nz=(b.x-a.x)*(d.y-a.y)-(b.y-a.y)*(d.x-a.x);
   double light=-(-nx*.52-ny*.60+nz*.60)/sqrt(nx*nx+ny*ny+nz*nz);
   int color=light>.87?0xfff3ca:light>.58?0xbdf7ff:light>.29?0x51bce7:light>.05?0x347fc2:0x183b79;
   poly(color,{a.x,a.y,b.x,b.y,d.x,d.y});
  }pop();
 }
};
void winter(double pan,int shot){
 static Ice ice;
 for(int s:{-1,1})for(int i=0;i<3;i++){
  double x=480+s*(292+i*64)+pan*.45,y=54+(i==1?56:0)+sin(t*1.4+i)*7;
  line(x,0,x,y,1.2,G,.85);
  ice.draw(x,y,32+9*i+5*bass,t*1.45+i+s,.07*sin(t+i));star(x+8,y-12,2+5*hit,I);
 }
 if(shot==1){
  box(0,0,960,540,0x041635,.46);
  for(int i=0;i<8;i++){
   double a=i*M_PI/4+t*.21;
   ice.draw(480+cos(a)*163,256+sin(a)*163,67+13*bass,t+i,a+M_PI/2);
  }
  ice.draw(480,256,119+hit*14,t*1.3,.12*sin(t));
 }
}
