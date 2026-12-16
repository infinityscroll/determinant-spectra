# Independent modular exclusion test

This audit uses the same list of full Gram candidates as the exact integer test. It independently checks factorization. It cannot detect omissions in the generator. The original internal review preceded completion of the order-15 search. This note and repeat-full.log cover all three completed searches.

Invert each candidate Gram matrix modulo the prime 65,537 using Gauss–Jordan elimination. Its determinant must reduce to 4^(n−1)r² modulo that prime. Because 0 < r < 65,537 this is invertible. Call the inverse B. If there is a sign factorization G = HHᵀ, its columns satisfy xᵀBx = 1 and xᵀBy = 0 for distinct columns. Flip each column to make its last coordinate positive. All 2^(n−1) choices are considered by writing x as an all-ones vector less twice a subset indicator.

Enumerate these subsets by greatest element. Retain exactly the columns whose quadratic form is one and join two when their inner product under B is zero. Any legal factor needs a clique of size n. Vertices below degree n−1 can be removed repeatedly. Color the remaining graph greedily into independent classes. A clique of size k uses k distinct colors. Enumerate each possible vertex of its last color with at least k−1 earlier classes, and recurse on its neighbors in those earlier classes. The empty search proves no integer factor exists. An actual modular clique would be inconclusive.

|Sign order|Unresolved Grams|Levels|Fewer than n columns|Most columns|Modular cliques of size n|
|---:|---:|---:|---:|---:|---:|
|12|167|24|156|768|0|
|14|2,361|170|2,017|938|0|
|15|17,110|681|15,912|815|0|

The controls require the method to retain each of 72 feasible Grams, 24 per order. Small examples also check the generator and exact factor test against the higher end of [Orrick's Table 2](https://arxiv.org/pdf/math/0401179#page=27) at orders 10 and 11. All positive witnesses are rechecked by fraction-free elimination on the bordered sign matrix. See [the full output](repeat-full.log).
