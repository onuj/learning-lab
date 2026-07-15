
#include <iostream>
#include <chrono>
#include <cstdio>

int main() {
    const uint32_t iterations = 200000000;
    const double param1 = 4.0;
    const double param2 = 1.0;

    auto start_time = std::chrono::high_resolution_clock::now();

    double result = 1.0;
    for (uint32_t i = 1; i <= iterations; ++i) {
        double j = static_cast<double>(i) * param1 - param2;
        result -= 1.0 / j;
        j = static_cast<double>(i) * param1 + param2;
        result += 1.0 / j;
    }
    result *= 4.0;

    auto end_time = std::chrono::high_resolution_clock::now();
    double elapsed_sec =
        std::chrono::duration<double>(end_time - start_time).count();

    printf("Result: %.12f\n", result);
    printf("Execution Time: %.6f seconds\n", elapsed_sec);

    return 0;
}
