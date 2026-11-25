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

double rank_test(const std::string &bits)
{
    /*
    1. Count the matrices. With n bits, there are N = ⌊n / 1024⌋ full matrices.
    Leftover bits at the end are ignored, which is what NIST does too.
    */
    const int M = 32; // matrix is M x M
    const std::size_t block = M * M; // 1024 bits per matrix
    const std::size_t N = bits.size() / block;

    // Tally ranks: full (32), one less (31), anything lower.
    long f32 = 0, f31 = 0, f_low = 0;

    /*
    2. Pack each block into 32 rows.
    Matrix m uses bits m·1024 through m·1024 + 1023,
    and row r of that matrix is the 32 bits starting at m·1024 + r·32.
    */
    for (std::size_t m = 0; m < N; ++m) {
        // initialize an array named rows
        // containing M unsigned 32-bit integers, all set to 0
        std::vector<std::uint32_t> rows(M,0);

        for (int r = 0; r < M; ++r) {
            const std::size_t start = m * block + r * M;
            for (int c = 0; c < M; ++c)
                /*append one bit*/
                rows[r] = (rows[r] << 1) | (bits[start + c] == '1');
        }

        /*
        3. Compute the rank of each matrix with rank_gf2,
        and tally three counts: F₃₂ (rank 32), F₃₁ (rank 31),
        and F₍≤30₎ (everything lower)
        */
        const int rank = rank_gf2(rows, M);
        if (rank == M)          ++f32;
        else if (rank == M - 1) ++f31;
        else                    ++f_low;
    }

    /*
    4. Compare with the expected probabilities using chi-square,
    then convert to a p-value.
    */
    // Expected probs for a random 32*32 matrix over GF(2)
    /*
    Build a random matrix one row at a time and ask:
        what’s the chance every new row is independent of the ones before it?

    Row 1 must not be the zero row.
        There are 2³² possible rows and only 1 is all zeros, so the chance is 1 − 2⁻³².
    Row 2 must not be a combination of row 1.
        Over GF(2), row 1’s combinations are 0 and row 1, which is 2 rows out of 2³².
        The chance it escapes is 1 − 2/2³² = 1 − 2⁻³¹.
    Row 3 must avoid the combinations of rows 1 and 2:
        0, R1, R2, and R1⊕R2, which is 4 rows. The chance is 1 − 4/2³² = 1 − 2⁻³⁰.
    */
    double p32 = 1.0;
    for (int k = 1; k <= M; ++k)
        /* P(rank 32) = (1 − 2⁻³²)(1 − 2⁻³¹)⋯(1 − 2⁻¹) = ∏ₖ₌₁³² (1 − 2⁻ᵏ) */
        p32 *= 1.0 - std::pow(2.0, -k);
    const double p31 = 2.0 * p32 * (1.0 - std::pow(2.0, -M));
    const double p_low = 1.0 - p32 - p31;

    /* Chi-square with 2 degrees of freedom. */
    // are the observed counts close enough to the expected counts, or too far off
    const double n = static_cast<double>(N);
    // For each bin, compute (observed − expected)² / expected
    /*χ² = Σ (O - E)^2 / E*/
    const double chi2 = (f32   - n * p32)   * (f32   - n * p32)   / (n * p32)
                      + (f31   - n * p31)   * (f31   - n * p31)   / (n * p31)
                      + (f_low - n * p_low) * (f_low - n * p_low) / (n * p_low);
    /*p-value*/
    // P(chi2_2 >= observed)
    /* The chi-square distribution with 2 degrees of freedom has density:
       f(x) = ½ e^(−x/2) for x ≥ 0, which is an exp dist with mean 2. */
    // NIST’s rule: if p < 0.01, reject randomness
    // A large p-value means the test found no evidence against randomness
    return std::exp(-chi2 / 2.0);
}
