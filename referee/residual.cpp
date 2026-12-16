// Independent necessary test in F_65537. No exact inverse or Gray code.
// A clique-free modular graph certifies no integer sign factorization.
#ifdef NDEBUG
#error Assertions required.
#endif
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
constexpr int P=65537,N=15,H=1<<(N-1);
using row=array<int,N>;
using mat=array<row,N>;
using ll=long long;
int n;
int red(ll z){const int t=z%P;return t<0?t+P:t;}
int recip(int x){
    int a=1;
    for(int i=P-2;i>0;i/=2){
        if(i%2)a=red(1LL*a*x);
        x=red(1LL*x*x);
    }
    return a;
}
mat B{};
int inverse(mat A){
    int d=1;
    B=mat{};
    for(int k=0;k<n;k++)B[k][k]=1;
    for(int k=0;k<n;k++){
        int u=k;while(u<n && A[u][k]==0)++u;assert(u<n);
        if(u!=k){swap(A[u],A[k]);swap(B[u],B[k]);d=P-d;}
        d=red(1LL*d*A[k][k]);
        int y=recip(A[k][k]);
        for(int j=0;j<n;j++)A[k][j]=red(1LL*A[k][j]*y),B[k][j]=red(1LL*B[k][j]*y);
        for(int i=0;i<n;i++)if(i!=k){
            int a=A[i][k];
            for(int j=0;j<n;j++){
                A[i][j]=red(A[i][j]-1LL*a*A[k][j]);
                B[i][j]=red(B[i][j]-1LL*a*B[k][j]);
            }
        }
    }
    for(int k=0;k<n;k++)for(int j=0;j<n;j++)assert(B[k][j]==B[j][k]);
    return d;
}
vector<row>X,Y;
int quad[H];
void columns(){
    X.clear();Y.clear();
    row S{};int all=0;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)all+=B[i][j],S[i]+=B[i][j];
    // x = 1 - 2 mask, last index always positive.
    quad[0]=red(all);
    for(int j=0;j<n-1;j++){
        int z[H/2]={};
        int top=1<<j;
        z[0]=4*(B[j][j]-S[j]);
        for(int i=0;i<j;i++){
            int a=8*B[i][j];
            for(int x=0;x<(1<<i);x++)z[x+(1<<i)]=z[x]+a;
        }
        for(int x=0;x<top;x++)quad[x+top]=red(quad[x]+z[x]);
    }
    for(int t=0;t<1<<(n-1);t++)if(quad[t]==1){
        row x{},y{};
        for(int i=0;i<n;i++)x[i]=(t>>i&1) ? -1 : 1;
        int q=0;
        for(int i=0;i<n;i++){
            for(int k=0;k<n;k++)y[i]+=B[i][k]*x[k];
            y[i]=red(y[i]);q+=y[i]*x[i];
        }
        assert(red(q)==1);
        X.push_back(x);Y.push_back(y);
    }
}
vector<vector<unsigned char>>adj;
ll calls=0;
bool possible(const vector<int>&v,int k){
    calls++;
    if((int)v.size()<k)return false;
    if(k<=1)return true;
    vector<vector<int>> colors;
    for(int a:v){
        unsigned u=0;
        for(;u<colors.size();u++){
            bool ok=true;
            for(int b:colors[u])if(adj[a][b]){ok=false;break;}
            if(ok)break;
        }
        if(u==colors.size())colors.emplace_back();
        colors[u].push_back(a);
    }
    if((int)colors.size()<k)return false;
    for(int i=(int)colors.size()-1;i>=k-1;i--)for(int a:colors[i]){
        vector<int> child;
        for(int j=0;j<i;j++)for(int b:colors[j])if(adj[a][b])child.push_back(b);
        if(possible(child,k-1))return true;
    }
    return false;
}
bool modular_clique(){
    int m=X.size();if(m<n)return false;
    adj.assign(m,vector<unsigned char>(m));
    vector<int>d(m);
    for(int i=0;i<m;i++)for(int j=0;j<i;j++){
        int t=0;for(int h=0;h<n;h++)t+=Y[i][h]*X[j][h];
        if(red(t)==0)adj[i][j]=adj[j][i]=1,d[i]++,d[j]++;
    }
    vector<int>v;
    for(int i=0;i<m;i++)if(d[i]>=n-1)v.push_back(i);
    sort(v.begin(),v.end(),[&](int a,int b){return d[a]>d[b];});
    return possible(v,n);
}
int main(int argc,char**argv){
    assert(argc==3);
    for(int t=2;t*t<=P;t++)assert(P%t!=0);
    n=stoi(argv[1]);assert(n>=2&&n<=15);
    ifstream f(argv[2]);assert(f.good());
    int r,tot=0,bad=0,high=0,small=0;
    map<int,int>levels,C;
    string s;
    while(f>>r){
        assert(0<r&&r<P);
        if(!(f>>s))return 2;
        assert((int)s.size()==n*(n-1)/2);
        mat A{};
        int z=0;
        for(int i=0;i<n;i++){
           A[i][i]=n;
           for(int j=i+1;j<n;j++){
               int k=2*(s[z++]-'K')-n%2;
               assert(abs(k)<n); A[j][i]=A[i][j]=red(k);
           }
        }
        int d=inverse(A);
        int h=red(1LL*r*(1<<(n-1)));
        assert(d==red(1LL*h*h));
        columns();++tot;++levels[r];high=max(high,int(X.size()));
        if(int(X.size())<n)++small;
        if(modular_clique())++bad,++C[r];
    }
    assert(f.eof() && !f.bad() && tot>0);
    cout<<"order "<<n<<", grams "<<tot<<", levels "<<levels.size()<<", fewer than n columns "<<small
        <<", maximum modular columns "<<high<<", coloring calls "<<calls<<", modular cliques "<<bad<<endl;
    for(auto [r,c]:C)cout<<"unresolved "<<r<<" "<<c<<endl;
    return bad?1:0;
}
