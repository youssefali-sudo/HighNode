#pragma once
#include <cstdint>
#include <vector>

namespace supy::runtime {
struct SamplingConfig {
  double temperature = 0.8;
  std::size_t top_k = 40;
  double top_p = 0.95;
  double repetition_penalty = 1.0;
  std::size_t repetition_window = 64;
  std::uint64_t seed = 42;
};

// Deterministic CPU reference sampler. Production kernels must match this
// contract within documented numerical tolerances.
std::size_t sample_next_token(const std::vector<double>& logits,
                              const std::vector<std::int64_t>& history,
                              const SamplingConfig& config);
}
