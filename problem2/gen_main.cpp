#include <fstream>
#include <iostream>
#include <string>

#include "sequences.h"

int main(int argc, char* argv[])
{
    if (argc != 4) {
        std::cerr << "usage: " << argv[0]
                  << " <champ|primes> <num_bits> <output_file>\n";
        return 1;
    }

    const std::string mode = argv[1];
    const long num_bits = std::stol(argv[2]);

    std::ofstream out(argv[3]);
    if (!out) {
        std::cerr << "could not open " << argv[3] << '\n';
        return 1;
    }

    if (mode == "champ") {
        write_champernowne(num_bits, out);
    } else if (mode == "primes") {
        write_copeland(num_bits, out);
    } else {
        std::cerr << "unknown sequence: " << mode << '\n';
        return 1;
    }
}
