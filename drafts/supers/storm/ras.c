// triangles with a depth buffer and K numbers per corner, perspective correct
#include <math.h>
void ras(int W,int H,int K,int nt,const int*tri,const float*P,const float*A,float*Z,float*out,signed char*face){
  // P: x,y,w(depth)  Z: starts at 1e9   out: K*H*W   face: +1/-1
  for(int t=0;t<nt;t++){
    const int*i=tri+3*t; const float*a=P+3*i[0],*b=P+3*i[1],*c=P+3*i[2];
    if(a[2]<0.2f||b[2]<0.2f||c[2]<0.2f) continue;
    float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
    if(fabsf(ar)<1e-9f) continue;
    float x0f=fminf(a[0],fminf(b[0],c[0])),x1f=fmaxf(a[0],fmaxf(b[0],c[0]));
    float y0f=fminf(a[1],fminf(b[1],c[1])),y1f=fmaxf(a[1],fmaxf(b[1],c[1]));
    if(x1f<0||y1f<0||x0f>W||y0f>H) continue;
    int x0=(int)floorf(x0f-0.5f),x1=(int)ceilf(x1f),y0=(int)floorf(y0f-0.5f),y1=(int)ceilf(y1f);
    if(x0<0)x0=0; if(y0<0)y0=0; if(x1>=W)x1=W-1; if(y1>=H)y1=H-1;
    float ia=1.0f/a[2],ib=1.0f/b[2],ic=1.0f/c[2]; float s=1.0f/ar;
    for(int y=y0;y<=y1;y++) for(int x=x0;x<=x1;x++){
      float px=x+0.5f,py=y+0.5f;
      float wa=((b[0]-px)*(c[1]-py)-(b[1]-py)*(c[0]-px))*s;
      float wb=((c[0]-px)*(a[1]-py)-(c[1]-py)*(a[0]-px))*s;
      float wc=1.0f-wa-wb;
      if(wa<-1e-4f||wb<-1e-4f||wc<-1e-4f) continue;
      float iw=wa*ia+wb*ib+wc*ic; float z=1.0f/iw;
      long q=(long)y*W+x;
      if(z>=Z[q]) continue;
      Z[q]=z; face[q]=ar>0?1:-1;
      for(int k=0;k<K;k++) out[(long)k*W*H+q]=(A[K*i[0]+k]*wa*ia+A[K*i[1]+k]*wb*ib+A[K*i[2]+k]*wc*ic)*z;
    }
  }
}
