# Proof of the computational reduction

Let n denote sign order and t the first unsupported magnitude. Every invertible sign matrix H has a positive definite row Gram G, with diagonal n, off-diagonals strictly between −n and n, and determinant 4^(n−1)r² for a positive integer r. Search only r≥t. The positive witnesses establish all smaller values.

## Parity and ordering

Classify each row by the parity of its number of negative entries. Its scalar product with another row is n minus twice their Hamming distance. In even order one column flip exchanges the two classes, so the first class may have size 0 through n/2. Row flips preserve class. An edge has residue n mod 4 in a class and n−2 mod 4 between classes. With odd n congruent to 3 mod 4, row flips give all rows even parity, all edges −1 mod 4 and no more independent row flips are needed.

Order the strict upper triangle by successive rows. Label even edges v by |v| minus one for a negative entry. For odd edges in our alphabet use floor(|v|/2). Each label distinguishes the values in the appropriate alphabet. Select a lexicographically greatest word under permutations within classes and, in even order, changes of row signs. At least one such word exists.

* In each row the remaining vertices tied on all previous edges and in the same class form consecutive cells. Edges to each cell must be in decreasing label order, allowing ties. Otherwise exchanging vertices improves the word. In even order the first nonzero edge of any column must be positive since a sign change would improve it. In odd order the first edge has largest label globally.
* For each earlier vertex i and newly completed vertex k in the same cell at stage i, test placing k first at that stage. Earlier rows remain unchanged. In even order k may change sign when its prefix consists of zeros. So may each of the other vertices with all-zero prefix. For a fixed choice of sign of k, maximize its row by choosing the available positive signs and sorting within each original cell. Count labels in that cell excluding k and subtract the label counts of the original row excluding i. At the first cell with a difference, a positive highest nonzero count would give a strictly better word. Such a branch can be rejected. No uniqueness of the retained words is needed.

## Schur recursion

After k complete rows let P be the k by k leading block, d=det(P)/4^(k−1), with d=4 initially. Maintain A equal to d/4 times the Schur complement of P, filling unset edges by representatives b of their prescribed residues. Put p=A[k,k] using zero-based indices. Changing a new edge to b+4z changes its current A entry to x=A[k,j]+dz. When all new entries x_j are selected, the next d is p and the next trailing array has entries

    A'[i,j] = (p A[i,j] − x_i x_j) / d.

These identities follow by a single Schur step. The normalized leading determinants are integers. In an s by s leading or bordered minor subtract its first row and column from the others. The row differences in the first column and column differences in the first row are even, while mixed differences are multiples of four. Factoring a two from every noninitial row and column gives the claim. For bordered minors the retained first index belongs to P if k>0. Initial entries are integral as well. The programs assert exact division. Positive definiteness requires positive pivots and positive updated diagonals y_j.

Let m=n−k. Hadamard's inequality on the new Schur complement gives the necessary inequality

    product_j y_j ≥ t² p^(m−2).

Use the best possible remaining y_j independently at each partial row. The odd program in levels 3 through 8 divides every factor by eight, rounds each left factor up and each right factor down, counting t² as one factor. Both sides have m−1 factors, so the weakened pruning is safe. At k=n−1 the pivot itself equals r². The integer square root test brackets this pivot by adjacent squares and asserts the bracket. Only squares absent from the verified positive list require the next step.

## Exact decomposition

Set D=det G and L=adj G, computed by fraction-free elimination with positive pivots. The program verifies GL=DI and D=4^(n−1)r². If HHᵀ=G then HᵀLH=DI. Normalize the first entry of each column to +1. Enumerate all 2^(n−1) such sign vectors x in reflected Gray order. Under x→x+a e_j the quadratic form changes by 2a(Lx)_j + a²L_jj. Keep exactly those with xᵀLx=D. Two surviving vectors are compatible if xᵀLy=0. The n columns must form a clique. Conversely n such vectors form an invertible H satisfying HᵀG⁻¹H=I and hence HHᵀ=G. The recursion tries each possible least remaining vertex and intersects with its later neighbors. A branch with fewer available vertices than needed cannot succeed.

## Magnitudes and replay

Let C_0=4 and C_{s+1}=ceil(n C_s/4). By Hadamard the pivot at stage k is bounded by C_{k+1}. For two remaining rows, the projection term in the unscaled Schur complement has absolute value at most n by Cauchy–Schwarz, since both bordered principal extensions have positive diagonal complement. Hence each scaled entry has magnitude at most 2 C_{k+1}, including entries with placeholder values. At n≤15, k≤n−2, C_{k+1}≤441,718,369, so a numerator in the update has magnitude at most 6 C_{k+1}² < 2^63. Products in pruning fit signed 128 bits. The largest bit counts are 81, 118 and 116 respectively for n=12,14,15. Use [bounds.py](checks/bounds.py) to reproduce these bounds.

The elimination uses signed 128-bit intermediates and checks the size of each stored quotient. Every cofactor of positive definite G has magnitude at most n^(n−1) by positivity of its adjugate and the diagonal minor bound. Thus entries of Lx are bounded by n^n, inner products and entries of GL by n^(n+1), and a quadratic update term by 4(n^n+n^(n−1)). These bounds fit signed 64 bits through n=15.

## Recorded outcomes

* At n=12 the search reached 763,322 terminal nodes, of which 9,460 were square over 97 values. The positive list left 167 nodes over 24 values. None decomposed. For r=739 all 16 candidates had at most four possible columns.
* At n=14 the search reached 92,286,236 terminal nodes, of which 126,562 were square over 614 values. The positive list left 2,361 nodes over 170 values. None decomposed. No square candidate was found at r=6,739. The first exploratory positive list omitted 6,871. The search recovered a witness for that value, now included in the table and checked directly.

* At n=15 the search reached 1,529,659,060 terminal nodes, of which 553,299 were square over 1,671 values. The witness table left 17,110 nodes over 681 values. None decomposed. All 197 candidates at r=21,278 had at most nine eligible columns each. The search reached all 503 admissible first rows. The last row was followed through to the final square tally. The independent modular test also ruled out all 17,110 residual Grams.

The positive and negative directions are separate. An error in a provided witness can be caught without repeating a search. An omitted value in the positive table cannot cause an omission in the exhaustive search, since that table is used only after the final square check.
