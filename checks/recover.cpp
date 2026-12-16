// Exact sign-column and factorization tests.
#include <algorithm>
#include <array>
#include <cassert>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <vector>
#ifdef NDEBUG
#error This checker requires assertions
#endif
using namespace std;
using i64=int64_t;
using Wide=__int128_t;
constexpr int N=15;
using V=array<i64,N>;
using M=array<V,N>;
int n;
M G,L;
i64 D;
int r;
inline i64 dot(const V&a,const V&b){i64 p=0;for(int i=0;i<n;++i)p+=a[i]*b[i];return p;}
void inverse(){
    M W=G;
    L=M{};
    for(int i=0;i<n;++i)L[i][i]=1;
    D=1;
    for(int k=0;k<n;++k){
        i64 p=W[k][k];assert(p>0);
        for(int i=0;i<n;++i)if(i!=k){
            i64 f=W[i][k];
            for(int j=k+1;j<n;++j){
                Wide x=Wide(p)*W[i][j]-Wide(f)*W[k][j];
                assert(x%D==0&&-Wide(1LL<<60)*D<=x&&x<=Wide(1LL<<60)*D);W[i][j]=x/D;
            }
            for(int j=0;j<n;++j){
                Wide x=Wide(p)*L[i][j]-Wide(f)*L[k][j];
                assert(x%D==0&&-Wide(1LL<<60)*D<=x&&x<=Wide(1LL<<60)*D);L[i][j]=x/D;
            }
            W[i][k]=0;
        }
        D=p;
    }
    assert(D==i64(r)*r*(1LL<<(2*n-2)));
    for(int i=0;i<n;++i)for(int j=0;j<n;++j){
        assert(L[i][j]==L[j][i] && dot(G[i],L[j])==(i==j?D:0));
    }
}
struct Column{V x,y;};
vector<Column> C;
void columns(){
    C.clear();
    V x{},y{};
    for(int i=0;i<n;++i)x[i]=1;
    for(int i=0;i<n;++i)y[i]=dot(L[i],x);
    i64 f=dot(x,y);
    for(unsigned t=0;t<(1u<<(n-1));++t){
        if(t){
            int j=1+std::countr_zero(t);
            i64 a=-2*x[j];
            f+=2*a*y[j]+4*L[j][j];
            x[j]=-x[j];
            for(int i=0;i<n;++i)y[i]+=a*L[j][i];
        }
        if(f==D){assert(dot(x,y)==D);C.push_back({x,y});}
    }
}
vector<vector<bool>> edges;
vector<int> selected;
i64 calls;
bool clique(const vector<int>&eligible,int remain){
    ++calls;
    if(!remain)return true;
    if(int(eligible.size())<remain)return false;
    for(int i=0;i+remain<=int(eligible.size());++i){
        int v=eligible[i];vector<int> child;
        for(int j=i+1;j<int(eligible.size());++j)if(edges[v][eligible[j]])child.push_back(eligible[j]);
        selected.push_back(v);
        if(clique(child,remain-1))return true;
        selected.pop_back();
    }
    return false;
}
bool factor(){
    int m=int(C.size());if(m<n)return false;
    edges.assign(m,vector<bool>(m));
    vector<int> E;
    for(int i=0;i<m;++i){
        E.push_back(i);
        for(int j=0;j<i;++j)edges[j][i]=(dot(C[j].y,C[i].x)==0);
    }
    selected.clear();
    if(!clique(E,n))return false;
    assert(int(selected.size())==n);
    for(int i=0;i<n;++i)for(int j=0;j<n;++j){
        i64 s=0;for(int v:selected)s+=C[v].x[i]*C[v].x[j];assert(s==G[i][j]);
    }
    return true;
}
int main(int argc,char**argv){
    if(argc<3)return 1;
    n=stoi(argv[1]);assert(n<=N&&n>=2);
    map<int,int> count,sol,best,hist;
    int total=0;
    for(int a=2;a<argc;++a){
        ifstream in(argv[a]);assert(in.good());
        string s;
        while(in>>r>>s){
            assert(int(s.size())==n*(n-1)/2);int t=0;
            for(int i=0;i<n;++i){
                G[i][i]=n;
                for(int j=i+1;j<n;++j)G[j][i]=G[i][j]=2*(s[t++]-'K')-(n%2);
            }
            inverse();columns();
            ++total;++count[r];++hist[int(C.size())];
            best[r]=max(best[r],int(C.size()));
            if(factor()&&++sol[r]==1){
                cout<<"new "<<r;
                for(int i=1;i<n;++i){
                    int mask=0;
                    for(int j=1;j<n;++j)mask|=(C[selected[0]].x[i]!=C[selected[j]].x[i])<<(j-1);
                    cout<<" "<<mask;
                }
                cout<<endl;
            }
        }
        assert(in.eof());
    }
    cout<<"tested "<<total<<" at "<<count.size()<<" values. clique calls "<<calls<<"\n";
    for(auto [d,v]:count)cout<<d<<" "<<v<<" "<<best[d]<<" "<<sol[d]<<"\n";
    for(auto [k,v]:hist)cout<<"columns "<<k<<" "<<v<<"\n";
}
