#ifndef TESTS_H
#define TESTS_H

#include <string>

// Each test takes a string of '0'/'1' characters and returns a p-value.
double frequency_test(const std::string &bits);

#endif