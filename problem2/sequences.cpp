#include "sequences.h"
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>

namespace {
  
/* Write n in binary, without exceeding 'remaining' bits */
void emit_binary(std::uint64_t n, long &remaining, std::ostream &out)
{   
    // 0 has no 1-bits: special case
    if (n == 0) {
        out.put('0');
        --remaining;
        return;
    }

    int k = 0;
    while ((n >> (k+1)) != 0)   // find position of highest 1-bit
        ++k;
    
    for (; k >= 0 && remaining > 0; --k, --remaining)
        out.put(((n >> k) & 1) ? '1' : '0');
}

/*
To find all primes up to some limit, start by assuming every number is prime,
then cross out multiples:
1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20
- cross out all even numbers except 2
- 3 isn’t crossed out, so it’s prime. Cross out 9, 15 (6, 12, 18 are already gone).
- 4 is crossed out, so skip it.
- 5: 5 × 5 = 25 > 20, so stop.
Everything still standing is prime: 2, 3, 5, 7, 11, 13, 17, 19.
    * For each prime p, start crossing out at p × p.
    Smaller multiples like 3 × 2 were already crossed out by a smaller prime *
*/

// is_prime[i] is true iff i is prime, for 0 <= i <= limit
std::vector<bool> sieve(std::uint64_t limit) {
    // initialize a boolean vector representing numbers from 0 to limit all as prime
    std::vector<bool> is_prime(limit + 1, true);
    
    is_prime[0] = is_prime[1] = false;

    for (std::uint64_t p = 2; p*p <= limit; ++p)
        if (is_prime[p])
            // If p is prime, mark its multiples as not prime
            for (std::uint64_t m = p*p; m <= limit; m += p)
                is_prime[m] = false;

    return is_prime;
}

} // end of namespace

void write_champernowne(long num_bits, std::ostream &out)
{
    long remaining = num_bits;
    for (std::uint64_t n = 0; remaining > 0; ++n)
        emit_binary(n, remaining, out);
}


/*
We need produce N bits, then choose a limit x big enough
that the primes up to x produce at least N bits.
A quick estimate:

There are about x / ln x primes up to x.
Each has about log₂ x = ln x / ln 2 binary digits.
The product is about x / ln 2 ≈ 1.44x bits.

So sieving up to x = N gives roughly 44% more bits than needed,
which is a comfortable margin.
*/

void write_copeland(long num_bits, std::ostream &out)
{
    long remaining = num_bits;

    // deal with 0 and 1
    if (remaining > 0) emit_binary(0, remaining, out);
    if (remaining > 0) emit_binary(1, remaining, out);

    const std::uint64_t limit = std::max(num_bits, 10L);
    const std::vector<bool> is_prime = sieve(limit);

    for (std::uint64_t p = 2; p <= limit && remaining > 0; ++p)
        if (is_prime[p])
            emit_binary(p, remaining, out);
        
    if (remaining > 0)
        std::cerr << "warning: sieve too small, " << remaining << " bits missing\n";
}
