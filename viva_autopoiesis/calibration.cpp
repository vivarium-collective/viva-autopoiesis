#include <cmath>
#include <random>
#include <cstdio>
#include <string>
#include <algorithm>
using namespace std;
const int N=192;
const double dt=.004,rc=pow(2.,1./6); double wc;
double x[N],y[N],u[N],v[N],fx[N],fy[N];
double wrap(double a){return a-32*floor(a/32);}
double img(double a){return a-32*nearbyint(a/32);}
void forces(bool attract){
 int head[81],next[N];fill(head,head+81,-1);fill(fx,fx+N,0);fill(fy,fy+N,0);
 for(int i=0;i<N;i++){
  int a=int(x[i]*8/32),b=int(y[i]*8/32);
  for(int k=-1;k<=1;k++)for(int l=-1;l<=1;l++)
   for(int j=head[((a+k+8)%8)*8+(b+l+8)%8];j>=0;j=next[j]){
    double dx=img(x[i]-x[j]),dy=img(y[i]-y[j]),r2=dx*dx+dy*dy;
    if(r2>=(rc+wc)*(rc+wc))continue;
    bool tt=i%3&&j%3;double d=tt?1:.95,r=sqrt(r2),f=0;
    if(r<rc*d){double z=d*d/r2;z=z*z*z;f=24*z*(2*z-1)/r2;}
    if(tt&&attract&&r>rc) f-=M_PI/(2*wc)*sin(M_PI*(r-rc)/wc)/r;
    fx[i]+=f*dx;fy[i]+=f*dy;fx[j]-=f*dx;fy[j]-=f*dy;
   }
  next[i]=head[a*8+b];head[a*8+b]=i;
  for(int j=i-i%3;j<i;j++){
   double dx=img(x[i]-x[j]),dy=img(y[i]-y[j]),q=dx*dx+dy*dy;
   if(i-j==1 && !(q<2.25)) abort();
   double f=i-j==1?-30/(1-q/2.25):10*(4/sqrt(q)-1);
   fx[i]+=f*dx;fy[i]+=f*dy;fx[j]-=f*dx;fy[j]-=f*dy;
  }
 }
}
int main(int argc,char**argv){
 wc=stod(argv[3]);double temp=stod(argv[4]);string kind=argv[1];mt19937 rng(stoi(argv[2]));normal_distribution<double> g;uniform_real_distribution<double> r;
 double c=exp(-dt),s=sqrt(temp*(1-c*c));
 for(int m=0;m<64;m++){
  bool inner=m<24;
  double gap=kind=="ring"?0:(argc>5?stod(argv[5]):.44);
  double a=gap/2+(2*M_PI-gap)*((inner?m:m-24)+.5)/(inner?24:40);
  double t=r(rng)*2*M_PI,X=2+4*(m%8)+.5*(r(rng)-.5),Y=2+4*(m/8)+.5*(r(rng)-.5);
  for(int j=0;j<3;j++){
   int i=3*m+j;double radius=inner?4.08+.96*j:9.08-.96*j;
   x[i]=kind=="dispersed"?X+(j-1)*.96*cos(t):16+radius*cos(a);
   y[i]=kind=="dispersed"?Y+(j-1)*.96*sin(t):16+radius*sin(a);
   u[i]=sqrt(temp)*g(rng);v[i]=sqrt(temp)*g(rng);
  }
 }
 forces(kind!="off");
 for(int t=0;t<=60000;t++){
  if(t%500==0)for(int i=0;i<N;i++){fwrite(x+i,8,1,stdout);fwrite(y+i,8,1,stdout);}
  for(int i=0;i<N;i++){
   u[i]+=.5*dt*fx[i];v[i]+=.5*dt*fy[i];
   double U=c*u[i]+s*g(rng),V=c*v[i]+s*g(rng);
   x[i]=wrap(x[i]+.5*dt*(u[i]+U));y[i]=wrap(y[i]+.5*dt*(v[i]+V));u[i]=U;v[i]=V;
  }
  forces(kind!="off");
  for(int i=0;i<N;i++){u[i]+=.5*dt*fx[i];v[i]+=.5*dt*fy[i];}
 }
}
