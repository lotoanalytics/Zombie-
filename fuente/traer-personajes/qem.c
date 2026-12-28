#include <stdlib.h>
#include <math.h>
#include <string.h>
// colapsa aristas u->v sin mover puntos. T: indices, devuelve nuevo numero de triangulos
typedef struct{double q[10];}Q;
static double ev(const Q*a,const Q*b,const float*p){double q[10];for(int i=0;i<10;i++)q[i]=a->q[i]+b->q[i];double x=p[0],y=p[1],z=p[2];return q[0]*x*x+2*q[1]*x*y+2*q[2]*x*z+2*q[3]*x+q[4]*y*y+2*q[5]*y*z+2*q[6]*y+q[7]*z*z+2*q[8]*z+q[9];}
static void nor(const float*P,int a,int b,int c,double*n){double u[3],v[3];for(int i=0;i<3;i++){u[i]=P[b*3+i]-P[a*3+i];v[i]=P[c*3+i]-P[a*3+i];}n[0]=u[1]*v[2]-u[2]*v[1];n[1]=u[2]*v[0]-u[0]*v[2];n[2]=u[0]*v[1]-u[1]*v[0];}
typedef struct{double c;int u,v;}E;static int cmp(const void*a,const void*b){double x=((E*)a)->c,y=((E*)b)->c;return x<y?-1:x>y;}
int reduce(const float*P,const float*N,int nv,int*T,int nt,int meta,const unsigned char*lockIn){
 Q*q=calloc(nv,sizeof(Q));for(int t=0;t<nt;t++){int*a=T+t*3;double n[3];nor(P,a[0],a[1],a[2],n);double l=sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]);if(l<1e-14)continue;double w=l;for(int i=0;i<3;i++)n[i]/=l;double d=-(n[0]*P[a[0]*3]+n[1]*P[a[0]*3+1]+n[2]*P[a[0]*3+2]);double k[10]={n[0]*n[0],n[0]*n[1],n[0]*n[2],n[0]*d,n[1]*n[1],n[1]*n[2],n[1]*d,n[2]*n[2],n[2]*d,d*d};for(int j=0;j<3;j++)for(int i=0;i<10;i++)q[a[j]].q[i]+=k[i]*w;}
 int*st=malloc((nv+1)*sizeof(int)),*ad=malloc(nt*3*sizeof(int));char*to=malloc(nv);E*e=malloc(nt*6*sizeof(E));
 for(int pas=0;pas<60&&nt>meta;pas++){memset(st,0,(nv+1)*sizeof(int));for(int i=0;i<nt*3;i++)st[T[i]+1]++;for(int i=0;i<nv;i++)st[i+1]+=st[i];int*c=malloc(nv*sizeof(int));memcpy(c,st,nv*sizeof(int));for(int i=0;i<nt*3;i++)ad[c[T[i]]++]=i/3;free(c);
  int ne=0;for(int t=0;t<nt;t++)for(int j=0;j<6;j++){int u=T[t*3+j%3],v=T[t*3+(j<3?(j+1)%3:(j+2)%3)];if(lockIn[u])continue;double d=0,nn=0;for(int i=0;i<3;i++){double x=P[u*3+i]-P[v*3+i];d+=x*x;nn+=N[u*3+i]*N[v*3+i];}e[ne].c=ev(&q[u],&q[v],P+v*3)+d*d*.02+(1-nn)*d*.02;e[ne].u=u;e[ne++].v=v;}
  qsort(e,ne,sizeof(E),cmp);memset(to,0,nv);int hechos=0,quiero=(nt-meta)/2+1;if(quiero>nt/6)quiero=nt/6+1;
  for(int k=0;k<ne&&hechos<quiero;k++){int u=e[k].u,v=e[k].v;if(to[u]||to[v])continue;int ok=1,comp=0;
   for(int i=st[u];i<st[u+1]&&ok;i++){int*a=T+ad[i]*3;if(a[0]==v||a[1]==v||a[2]==v){comp++;continue;}double n0[3],n1[3];nor(P,a[0],a[1],a[2],n0);nor(P,a[0]==u?v:a[0],a[1]==u?v:a[1],a[2]==u?v:a[2],n1);double d=n0[0]*n1[0]+n0[1]*n1[1]+n0[2]*n1[2],l=sqrt((n0[0]*n0[0]+n0[1]*n0[1]+n0[2]*n0[2])*(n1[0]*n1[0]+n1[1]*n1[1]+n1[2]*n1[2]));if(d<.35*l||l<1e-16)ok=0;}
   if(!ok||comp!=2)continue;for(int i=st[u];i<st[u+1];i++){int*a=T+ad[i]*3;for(int j=0;j<3;j++)to[a[j]]=1;}for(int i=st[v];i<st[v+1];i++){int*a=T+ad[i]*3;for(int j=0;j<3;j++)to[a[j]]=1;}
   for(int i=st[u];i<st[u+1];i++){int*a=T+ad[i]*3;for(int j=0;j<3;j++)if(a[j]==u)a[j]=v;}for(int i=0;i<10;i++)q[v].q[i]+=q[u].q[i];hechos++;}
  int m=0;for(int t=0;t<nt;t++){int*a=T+t*3;if(a[0]==a[1]||a[1]==a[2]||a[0]==a[2])continue;memmove(T+m*3,a,12);m++;}nt=m;if(!hechos)break;}
 free(q);free(st);free(ad);free(to);free(e);return nt;}
