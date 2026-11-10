#include "sequences.h"
#include <cstdint>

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

} // end of namespace

void write_champernowne(long num_bits, std::ostream &out)
{
    long remaining = num_bits;
    for (std::uint64_t n = 0; remaining > 0; ++n)
        emit_binary(n, remaining, out);
}
