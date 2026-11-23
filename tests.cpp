#include "tests.h"
#include <cmath>
#include <cstdlib>
#include <utility>

double frequency_test(const std::string &bits)
{
    long sum = 0;
    /*
    If the bits are random, each is 0 or 1 with prob ½, independently.
    Convert each bit to ±1 (1 → +1, 0 → −1) and add them up:
        Sₙ = X₁ + X₂ + … + Xₙ
    Each Xᵢ has mean 0 and variance 1,
    so by the CLT, Sₙ / √n is approximately standard normal.
    A random sequence should give a value near 0.
    If there are too many 1s (or too many 0s), the value gets large.
    */
    for (char c: bits)
        sum += (c == '1') ? 1 : -1; // map 1 → +1, 0 → -1

    const double n = static_cast<double>(bits.size());
    // Z-stats
    const double s_obs = std::abs(sum) / std::sqrt(n);
    /*
    For p-value:
        the complementary error function (erfc) is identical to
        the two-tailed area under a standard normal bell curve.
    While the standard (erf) integrates a bell-shaped curve from 0 to x
        erfc(x) = 1 - erf(x) = 2/√pi * integral(e^(-t^2)dt) from x to ∞
    */
   // p-value
    return std::erfc(s_obs / std::sqrt(2.0));
}

/*
Rank test:
1. Cut the bit sequence into blocks of 1024 bits.
2. Fill each block row by row into a 32 × 32 matrix of 0s and 1s.
3. Compute each matrix’s rank.
4. Compare how often you get rank 32, rank 31, and rank 30 or below
   with what truly random matrices would give.
*/
int rank_gf2(std::vector<std::uint32_t> rows, int num_cols)
{
    const int num_rows = static_cast<int>(rows.size());
    int rank = 0;

    // Walk columns left to right: highest bit first
    for (int bit = num_cols - 1; bit >= 0 && rank < num_rows; --bit) {
        // Find a pivot: a row at or below `rank` with a 1 in this column
        int pivot = -1;
        for (int r = rank; r <num_rows; ++r) { // check each row
            if ((rows[r] >> bit) & 1) {
                pivot = r;
                break;
            }
        }
        if (pivot == -1)
            continue; // no 1s left in this column
        // move pivot row into place
        std::swap(rows[rank], rows[pivot]);

        // Clear this column in every row below the pivot.
        for (int r = rank + 1; r < num_rows; ++r)
            if ((rows[r] >> bit) & 1)
                // row addition (Gaussian elimination) over GF(2) = XOR
                rows[r] ^= rows[rank];

        ++rank;
    }
    return rank;
}
