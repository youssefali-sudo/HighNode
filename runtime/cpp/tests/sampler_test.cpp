#include "supy/runtime/sampler.hpp"
#include <cassert>
#include <stdexcept>
#include <vector>

int main() {
  using namespace supy::runtime;
  SamplingConfig greedy;
  greedy.temperature = 0.0;
  assert(sample_next_token({-1.0, 3.0, 2.0}, {}, greedy) == 1);

  SamplingConfig repeat = greedy;
  repeat.repetition_penalty = 2.0;
  assert(sample_next_token({1.0, 2.0, 3.0}, {2}, repeat) == 1);

  SamplingConfig seeded;
  seeded.seed = 123;
  const auto a = sample_next_token({0.2, 1.4, 0.7}, {}, seeded);
  const auto b = sample_next_token({0.2, 1.4, 0.7}, {}, seeded);
  assert(a == b);

  bool rejected = false;
  try { sample_next_token({}, {}, greedy); }
  catch (const std::invalid_argument&) { rejected = true; }
  assert(rejected);
  return 0;
}
