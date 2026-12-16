// Exact Gram search for odd orders congruent to three modulo four. Build without -DNDEBUG.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#ifdef NDEBUG
#error This verifier needs assertions
#endif
using namespace std;
using i64=int64_t;
using big=__int128_t;
constexpr int M=15, MAX=40390;
using Matrix=array<array<i64,M>,M>;
int n,cut,threshold;
bool same(int i,int j){return (i<cut)==(j<cut);}
int base(int i,int j){return -1;}
int label(int v){return abs(v)/2;}
Matrix gram{};
i64 leaves[MAX+1],visits[M];
i64 cap[M+1];
ofstream output;
bool signed_swap=true;
bool ties[M][M],freeAt[M][M];
int endCell[M][M];
bool known[MAX+1];
struct Choice{int v;i64 off,newdiag;};
void walk(int k, i64 d, const Matrix &A);
struct Pass {
    int k;
    i64 d,p;
    const Matrix &A;
    i64 chosen[M];
    bool tied[M];
    i64 scale;
    big rest[M+1],goal;
    int cnt[M];
    Choice opt[M][M];
    void fill(int j,big prod){
        if(j<n){
            int hi=tied[j]?label(gram[k][j-1]):n;
            for(int r=0;r<cnt[j];++r){
                auto [v,x,y]=opt[j][r];
                if(label(v)>hi || prod*((y+scale-1)/scale)*rest[j+1]<goal)continue;
                gram[k][j]=gram[j][k]=v;chosen[j]=x;
                fill(j+1,prod*((y+scale-1)/scale));
            }
            return;
        }
        // The next vertex must beat all challengers tied on the prefix.
        for(int i=0;i<k;++i)if(same(i,k)&&ties[i][k]){
            for(int sign=1;sign==1;sign-=2){
                bool smaller=false;
                for(int u=i;u<n&&!smaller;){
                    int v=endCell[i][u];
                    int count[15]={};
                    for(int h=u;h<v;++h)if(h!=k){
                        int target=gram[k][h];
                        ++count[label(target)];
                    }
                    for(int h=u;h<v;++h)if(h!=i){
                        --count[label(gram[i][h])];
                    }
                    for(int z=n-1;z>0;--z)if(count[z]){
                        if(count[z]>0)return;
                        smaller=true;break;
                    }
                    u=v;
                }
            }
        }
        Matrix B;
        for(int i=k+1;i<n;++i)for(int h=i;h<n;++h){
            i64 a=p*A[i][h]-chosen[i]*chosen[h];
            assert(a%d==0); B[i][h]=a/d;
        }
        walk(k+1,p,B);
    }
    void start(){
        int split=k;
        for(int h=k;h<n;++h){
            bool merge=h>k&&same(h-1,h);
            bool zero=true;
            for(int i=0;i<k;++i){
                if(gram[i][h])zero=false;
                if(h>k&&gram[i][h]!=gram[i][h-1])merge=false;
            }
            if(!merge){endCell[k][split]=h;split=h;}
            ties[k][h]=(split==k);freeAt[k][h]=zero;
        }
        endCell[k][split]=n;
        scale=(3<=k && k<=8)?8:1;
        goal=(big(threshold)*threshold)/scale;
        for(int i=0;i<n-k-2;++i)goal*=(p/scale);
        rest[n]=1;
        for(int j=n-1;j>k;--j){
            bool free=true; tied[j]=j>k+1&&same(j-1,j);
            for(int h=0;h<k;++h){
                free&=gram[h][j]==0;
                tied[j]&=gram[h][j]==gram[h][j-1];
            }
            cnt[j]=0;
            i64 best=0; int b=base(k,j);
            for(int a=-1;abs(a)<n;a=(a<0?2-a:-a-2)){
                if(k>0&&label(a)>label(gram[0][1]))break;

                assert((a-b)%4==0);
                i64 x=A[k][j]+d*((a-b)/4);
                i64 q=p*A[j][j]-x*x;
                if(q<=0)continue;
                assert(q%d==0);
                i64 y=q/d; assert(y<=cap[k+2]);
                opt[j][cnt[j]++]={a,x,y};best=max(best,y);
            }
            if(!best)return;
            rest[j]=rest[j+1]*((best+scale-1)/scale);
        }
        if(rest[k+1]>=goal)fill(k+1,1);
    }
};
void walk(int k, i64 d,const Matrix &A){
    assert(A[k][k]>0 && A[k][k]<=cap[k+1]);++visits[k];
    if(k==9 && visits[k]%10000000==0)cerr<<visits[k]<<" at 9, "<<visits[n-1]<<" leaves. First block "<<visits[1]<<" "<<visits[2]<<" "<<visits[3]<<"\n";
    if(k==n-1){
        i64 p=A[k][k];assert(p>=threshold*threshold);
        int r=(int)sqrt((double)p);
        if(r*r>p)--r;
        if((r+1)*(r+1)<=p)++r;
        assert(r*r<=p&&p<(r+1)*(r+1));
        if(r*r!=p)return;
        assert(r<=MAX);++leaves[r];
        if(output.is_open() && !known[r]){
            output<<r<<" ";
            for(int i=0;i<n;++i)for(int j=i+1;j<n;++j)output.put(char('K'+(gram[i][j]+1)/2));
            output<<"\n";
        }
        return;
    }
    Pass next{k,d,A[k][k],A};next.start();
}
int main(int argc,char**argv){
    if(argc<4)return 1;
    n=stoi(argv[1]);cut=stoi(argv[2]);threshold=stoi(argv[3]);
    assert(n>=7&&n%4==3&&n<=15&&cut==0&&threshold>=1&&threshold<=MAX);
    if(argc>4&&string(argv[4])!="-"){output.open(argv[4]);assert(output.good());}
    if(argc>5)signed_swap=stoi(argv[5]);
    if(argc>6){ifstream in(argv[6]);assert(in.good());string line;while(getline(in,line)){
        int r=stoi(line);assert(0<r&&r<=MAX);known[r]=true;
    }}
    Matrix A{};
    cap[0]=4;
    for(int i=1;i<=n;i++)cap[i]=(cap[i-1]*n+3)/4;
    for(int i=0;i<n;i++)for(int j=0;j<n;++j)A[i][j]=gram[i][j]=(i==j?n:base(i,j));
    walk(0,4,A);
    if(output.is_open()){output.close();assert(output.good());}
    cout<<"n="<<n<<" cut="<<cut<<" threshold="<<threshold<<" prefixes";
    for(int i=0;i<n;++i)cout<<" "<<visits[i];
    cout<<"\n";
    i64 total=0;
    for(int d=threshold;d<=MAX;++d)if(leaves[d]){cout<<d<<" "<<leaves[d]<<"\n";total+=leaves[d];}
    cout<<"square "<<total<<endl;
}
