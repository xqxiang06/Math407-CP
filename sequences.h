#ifndef SEQUENCES_H
#define SEQUENCES_H

#include <iostream>

// Each function writes the first num_bits bits of its sequence
// as ASCII '0'/'1' characters.
void write_champernowne(long num_bits, std::ostream &out);
void write_copeland(long num_bits, std::ostream &out);

#endif