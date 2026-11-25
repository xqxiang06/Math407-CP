#ifndef TESTS_H
#define TESTS_H

#include <string>
#include <cstdint>
#include <vector>

// Each test takes a string of '0'/'1' characters and returns a p-value.
double frequency_test(const std::string &bits);

// Rank over GF(2) matrix (leftmost col = highest bit, num_cols <= 32)
int rank_gf2(std::vector<std::uint32_t> rows, int num_cols);

// Binary matrix rank test (NIST SP 800-22, 32x32 matrices).
// Needs at least 38 matrices, i.e. 38 * 1024 = 38912 bits.
double rank_test(const std::string &bits);

#endif