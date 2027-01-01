// 2D rigid-body Langevin dynamics. Each step evaluates each nonbonded pair once.
#include <cmath>
#include <random>
#include <cstdio>
#include <string>
using namespace std;
#ifndef COUNT
#define COUNT 144
#endif
constexpr int N=COUNT,L=32;
constexpr double dt=.002,T=.3;
double wrap(double x){return x-L*floor(x/L);}
double image(double x){return x-L*nearbyint(x/L);}
int main(int argc,char** argv){
 if(argc<3)return 1;
 const double hc=argc>3?stod(argv[3]):1.08;string kind=argv[1]; int n=kind=="short"?2:3;
 double a[3]={-.5,.5,0},b[3]={};
 if(kind=="long"){a[0]=-1;a[1]=0;a[2]=1;}
 if(kind=="fork"){a[0]=-0.6;a[1]=a[2]=.3;b[1]=.48;b[2]=-.48;}
 mt19937 rng(stoi(argv[2])); uniform_real_distribution<double> u; normal_distribution<double> g;
 double X[N],Y[N],A[N];
 for(int i=0;i<N;i++){X[i]=L*u(rng);Y[i]=L*u(rng);A[i]=6.283185307*u(rng);}
 for(int step=0;step<=30000;step++){
  int head[256],next[432];fill(head,head+256,-1);
  double x[432],y[432],rx[432],ry[432],fx[N]={},fy[N]={},tor[N]={};
  for(int i=0;i<N;i++){
   double c=cos(A[i]),s=sin(A[i]);
   for(int j=0;j<n;j++){
    int k=n*i+j;
    rx[k]=a[j]*c-b[j]*s;ry[k]=a[j]*s+b[j]*c;
    x[k]=wrap(X[i]+rx[k]);y[k]=wrap(Y[i]+ry[k]);
    if(step%500==0){fwrite(x+k,8,1,stdout);fwrite(y+k,8,1,stdout);}
    int p=int(x[k]/2),q=int(y[k]/2);
    for(int h=-1;h<=1;h++)for(int l=-1;l<=1;l++)
     for(int r=head[((p+h+16)%16)*16+(q+l+16)%16];r>=0;r=next[r]){
      int m=r/n;if(m==i)continue;
      double dx=image(x[k]-x[r]),dy=image(y[k]-y[r]),d2=dx*dx+dy*dy;
      if(d2>=4||d2==0)continue;
      double d=sqrt(d2),contact=(j==0||r%n==0)?hc:1.;
      double f=100*max(contact-d,0.);
      if(j&&r%n&&d>1)f-=2.2*sin(M_PI*(d-1));
      double F=f*dx/d,G=f*dy/d;
      fx[i]+=F;fy[i]+=G;fx[m]-=F;fy[m]-=G;
      tor[i]+=rx[k]*G-ry[k]*F;tor[m]-=rx[r]*G-ry[r]*F;
     }
    next[k]=head[p*16+q];head[p*16+q]=k;
   }
  }
  for(int i=0;i<N;i++){
   X[i]=wrap(X[i]+dt*fx[i]+sqrt(2*T*dt)*g(rng));
   Y[i]=wrap(Y[i]+dt*fy[i]+sqrt(2*T*dt)*g(rng));
   A[i]+=dt*tor[i]+sqrt(2*T*dt)*g(rng);
  }
 }
}
