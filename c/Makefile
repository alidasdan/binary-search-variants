CC = gcc
CFLAGS = -O3 -Wall -Wextra -std=c99

.PHONY: all clean run-test run-perf

all: test_binary_search.x perf_binary_search.x

run-test: test_binary_search.x
	./test_binary_search.x | tee test.out

run-perf: perf_binary_search.x
	./perf_binary_search.x | tee perf.out

binary_search_variants.o: binary_search_variants.c binary_search_variants.h
	$(CC) $(CFLAGS) -c binary_search_variants.c

test_binary_search.x: test_binary_search.c binary_search_variants.o
	$(CC) $(CFLAGS) -o test_binary_search.x test_binary_search.c binary_search_variants.o

perf_binary_search.x: perf_binary_search.c binary_search_variants.o
	$(CC) $(CFLAGS) -o perf_binary_search.x perf_binary_search.c binary_search_variants.o

clean:
	rm -f *.o *.x
