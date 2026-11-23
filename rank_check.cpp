#include <cstdint>
#include <iostream>
#include <vector>
#include "tests.h"

int main()
{
    // The 4x4 example from 1011 0110 1101 0101: expect rank 3.
    std::vector<std::uint32_t> example = {0b1011, 0b0110, 0b1101, 0b0101};
    std::cout << "4x4 example rank: " << rank_gf2(example, 4) << '\n';

    // All 16 possible 2x2 matrices: expect 6 of full rank (probability 3/8).
    int full_rank = 0;
    for (std::uint32_t m = 0; m < 16; ++m) {
        // top 2 bits, bottom 2 bits
        std::vector<std::uint32_t> rows = {m >> 2, m & 0b11};
        if (rank_gf2(rows, 2) == 2)
            ++full_rank;
    }
    std::cout << "full-rank 2x2 matrices: " << full_rank << " / 16\n";
}
