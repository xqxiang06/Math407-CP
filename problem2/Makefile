CXX = clang++
CXXFLAGS = -std=c++17 -O2 -Wall -Wextra

all: gen randtest rank_check

gen: gen_main.cpp sequences.cpp sequences.h
	$(CXX) $(CXXFLAGS) -o $@ gen_main.cpp sequences.cpp

randtest: test_main.cpp tests.cpp tests.h
	$(CXX) $(CXXFLAGS) -o $@ test_main.cpp tests.cpp

rank_check: checks/rank_check.cpp tests.cpp tests.h
	$(CXX) $(CXXFLAGS) -I. -o $@ checks/rank_check.cpp tests.cpp

clean:
	rm -f gen randtest rank_check

.PHONY: all clean
