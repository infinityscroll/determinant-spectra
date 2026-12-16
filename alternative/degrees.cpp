// Independently ordered sign-Gram tree for orders 11 and 15.
// Rank vertices by the histogram of their *whole* weighted degree first.
// If equal, break ties by the best next row in the current ordered partition.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#ifdef NDEBUG
#error Keep assertions enabled.
#endif
using i64 = std::int64_t;
using u64 = std::uint64_t;
using u128 = __uint128_t;
constexpr int MAX = 15;
using Matrix = std::array<std::array<i64,MAX>,MAX>;
using Vector = std::array<i64,MAX>;

template<int N,int T>
class Enumeration {
    static_assert(N==11 || N==15);
    // For a label l the scalar product is -1 + 4*offset(l).
    static constexpr int offset(int l) { return l%2 ? (l+1)/2 : -(l/2); }
    static constexpr int h=(N+1)/4;
    static constexpr int threshold=T*T;
    static constexpr int top=(N-3)/2;
    static constexpr int by=4;
    static constexpr bool scaled(int j) {return N==15 && j>=3 && j<=8;}
    using Words=std::array<u64,MAX>;
    // signature[i]'s low 3*k bits hold the labels assigned to i before row k.
    // The low bits are the earlier entries; sorting is by contiguous runs.
    Words signature{},degree{},nodes{};
    std::array<std::array<unsigned,MAX>,MAX> edge{};
    std::array<u64,41000> squares{};
    std::array<bool,4096> residue{};
    std::array<bool,41000> have{};
    std::ostream& output;
    u64 total=0, written=0;
    int split,index;
    static u64 unit(int l){return u64(1)<<(4*l);}
    bool beats(int start,int rival) const {
        // Take out the rival and sort each prefix cell separately by its incident label.
        // Comparing 4-bit counts also accounts for a tie extending over several cells.
        u64 keep=(u64(1)<<(3*start))-1;
        for(int a=start,b;a<N;a=b){
            u64 lhs=0,rhs=0;
            for(b=a;b<N && !((signature[b]^signature[a])&keep);++b){
                if(b!=rival) lhs+=unit(edge[rival][b]);
                if(b!=start) rhs+=unit(edge[start][b]);
            }
            if(lhs!=rhs) return lhs>rhs;
        }
        return false;
    }
    void finish(i64 square) {
        assert(square>=threshold && square<(1LL<<31));
        if(!residue[square&4095])return;
        int lo=T,hi=41000;
        while(hi>lo+1){
            int m=(hi+lo)/2;
            if(i64(m)*m<=square) lo=m; else hi=m;
        }
        assert(i64(lo)*lo<=square && square<i64(hi)*hi);
        if(i64(lo)*lo!=square)return;
        ++squares[lo]; ++total;
        if(have[lo]) return;
        output<<lo<<' ';
        for(int a=0;a<N;a++)for(int b=a+1;b<N;b++)
            output.put(char('K'+2*offset(edge[a][b])));
        output<<'\n';
        ++written;
    }
    struct Candidate { int label; i64 x,weight; };
    struct Branch {
        Enumeration& root;
        const Matrix& bias;
        const int row;
        const i64 d,p;
        Branch(Enumeration& e, const Matrix& m, int k, i64 div)
          :root(e),bias(m),row(k),d(div),p(h*div-m[k][k]){}
        int length[MAX];
        Candidate list[MAX][top+1];
        u128 bound[MAX+1];
        u128 goal;
        Vector v;
        bool tied[MAX];
        std::array<int,MAX> constraints;
        int count;
        i64 quant(i64 y) const {return scaled(row)?(y+by-1)/by:y;}
        void assign(int j,u128 product,u64 degrees) {
            if (j<N) {
                unsigned cap=tied[j]?root.edge[row][j-1]:top;
                for(int a=0;a<length[j];++a) {
                    const auto& item=list[j][a];
                    if(unsigned(item.label)>cap) continue;
                    u128 here=product*item.weight;
                    if(here*bound[j+1]<goal)continue;
                    root.edge[row][j]=root.edge[j][row]=item.label;
                    v[j]=item.x;
                    assign(j+1,here,degrees+unit(item.label));
                }
                return;
            }
            for(int c=0;c<count;c++){
                int i=constraints[c];
                if(degrees>root.degree[i] || (degrees==root.degree[i] && root.beats(i,row)))return;
            }
            root.degree[row]=degrees;
            // The last vertex has no row to choose. Omitting its comparisons is safe.
            if(row==N-2){
                i64 t=p*(h*d-bias[N-1][N-1])-v[N-1]*v[N-1];
                assert(t>0 && t%d==0);
                ++root.nodes[N-1];
                root.finish(t/d);
                return;
            }
            Matrix next;
            for(int a=row+1;a<N;a++){
                root.signature[a]|=u64(root.edge[row][a])<<(3*row);
                for(int b=a;b<N;b++){
                    i64 z=p*bias[a][b]+v[a]*v[b];
                    assert(z%d==0);
                    next[a][b]=z/d;
                }
            }
            root.descend(row+1,p,next);
            for(int a=row+1;a<N;a++) root.signature[a]&=(u64(1)<<(3*row))-1;
        }
        void visit() {
            assert(p>0);
            u64 already=0;
            count=0;
            for(int a=0;a<row;a++){
                already+=unit(root.edge[row][a]);
                if(!((root.signature[a]^root.signature[row])&((u64(1)<<(3*a))-1)))
                    constraints[count++]=a;
            }
            i64 z=scaled(row)?by:1;
            goal=threshold/z;
            for(int i=0;i<N-row-2;i++) goal*=p/z;
            bound[N]=1;
            int high=row?int(root.edge[0][1]):top;
            for(int j=N-1;j>row;j--){
                tied[j]=j!=row+1 && root.signature[j-1]==root.signature[j];
                i64 tail=p*(h*d-bias[j][j]);
                i64 largest=0;
                length[j]=0;
                for(int l=high;l>=0;l--){
                    i64 x=d*offset(l)-bias[row][j];
                    i64 t=tail-x*x;
                    if(t<=0)continue;
                    assert(t%d==0);
                    i64 w=quant(t/d);
                    largest=std::max(largest,w);
                    list[j][length[j]++]={l,x,w};
                }
                if(!largest)return;
                bound[j]=bound[j+1]*largest;
            }
            if(bound[row+1]>=goal)assign(row+1,1,already);
        }
    };
    void descend(int row,i64 divisor,const Matrix& bias){
        ++nodes[row];
        if(row==2 && (int((nodes[2]-1)%split)!=index))return;
        if(row==9 && !(nodes[9]%5000000))
            std::cerr<<index<<" at depth 9 "<<nodes[9]<<", first "<<nodes[1]<<", second "<<nodes[2]
                     <<", terminal "<<nodes[N-1]<<", residual "<<written<<"\n";
        Branch b{*this,bias,row,divisor};
        b.visit();
    }
public:
    Enumeration(std::ostream& stream, int portions, int part):output(stream),split(portions),index(part) {
        for(int i=0;i<4096;i++)residue[(i*i)&4095]=true;
    }
    void run(const std::string& existing) {
        if(existing!="-"){
            std::ifstream table(existing);
            assert(table.good());
            std::string row;
            while(std::getline(table,row)){
                int m=std::stoi(row);
                assert(0<m && m<int(have.size()) && !have[m]);
                have[m]=true;
            }
        }
        Matrix start;
        for(auto& r:start)r.fill(1);
        descend(0,4,start);
        std::cout<<N<<" "<<index<<" "<<split<<" prefix";
        for(int k=0;k<N;k++)std::cout<<' '<<nodes[k];
        std::cout<<'\n';
        for(unsigned i=T;i<squares.size();i++)if(squares[i])std::cout<<i<<" "<<squares[i]<<'\n';
        std::cout<<"total "<<total<<" residual "<<written<<"\n";
        output.flush();assert(output.good());
    }
};
int main(int argc,char** argv) {
    if(argc!=6){
        std::cerr<<"usage: degrees 11|15 file.grams positive-table-or-minus portions part\n";
        return 2;
    }
    std::ofstream f(argv[2]);
    assert(f.good());
    int portions=std::stoi(argv[4]),part=std::stoi(argv[5]);
    assert(portions>0 && part>=0 && part<portions);
    if(std::stoi(argv[1])==11)Enumeration<11,269>(f,portions,part).run(argv[3]);
    else if(std::stoi(argv[1])==15)Enumeration<15,21278>(f,portions,part).run(argv[3]);
    else return 2;
    f.close();assert(f.good());
}
