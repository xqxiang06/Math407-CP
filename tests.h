#ifndef TESTS_H
#define TESTS_H

#include <string>
#include <cstdint>
#include <vector>

// Each test takes a string of '0'/'1' characters and returns a p-value.
double frequency_test(const std::string &bits);

// Rank over GF(2) matrix (leftmost col = highest bit, num_cols <= 32)
int rank_gf2(std::vector<std::uint32_t> rows, int num_cols);

#endif