#include <fstream>
#include <iostream>
#include <string>
#include "tests.h"

int main(int argc, char* argv[])
{
    if (argc != 2) {
        std::cerr << "usage: " << argv[0] << " <bit_file>\n";
        return 1;
    }

    std::ifstream in(argv[1]);
    if (!in) {
        std::cerr << "could not open " << argv[1] << '\n';
        return 1;
    }

    std::string bits;
    in >> bits; // file is one long run of 0s and 1s, no spaces

    /*Frequency Test*/
    std::cout << "n = " << bits.size() << "\n"
              << "frequency test p-value: " << frequency_test(bits) << "\n";

    /*Rank Test*/
    if (bits.size() < 38 * 1024)
        std::cout << "rank test: needs at least 38912 bits\n";
    else 
        std::cout << "rank test p-value: " << rank_test(bits) << '\n';
}
