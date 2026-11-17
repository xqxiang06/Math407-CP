#include "tests.h"
#include <cmath>
#include <cstdlib>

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
