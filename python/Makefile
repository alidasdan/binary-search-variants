# Python Binary Search Variants Makefile

PYTHON = python3
TEST_SCRIPT = test_binary_search.py
PERF_SCRIPT = perf_binary_search.py

.PHONY: all clean run-test run-perf

all: run-test run-perf

run-test:
	$(PYTHON) $(TEST_SCRIPT) | tee test.out

run-perf:
	$(PYTHON) $(PERF_SCRIPT) | tee perf.out

clean:
	rm -f test.out perf.out
	rm -rf __pycache__
