#include "supy/runtime/sampler.hpp"
#include <algorithm>
#include <cmath>
#include <limits>
#include <numeric>
#include <random>
#include <stdexcept>
#include <utility>

namespace supy::runtime {
std::size_t sample_next_token(const std::vector<double>& logits,
                              const std::vector<std::int64_t>& history,
                              const SamplingConfig& config) {
  if (logits.empty()) throw std::invalid_argument("logits_empty");
  if (!std::isfinite(config.temperature) || config.temperature < 0.0)
    throw std::invalid_argument("temperature_invalid");
  if (!std::isfinite(config.top_p) || config.top_p <= 0.0 || config.top_p > 1.0)
    throw std::invalid_argument("top_p_invalid");
  if (!std::isfinite(config.repetition_penalty) || config.repetition_penalty < 1.0)
    throw std::invalid_argument("repetition_penalty_invalid");
  for (double value : logits)
    if (!std::isfinite(value)) throw std::invalid_argument("logit_non_finite");

  std::vector<double> adjusted = logits;
  const std::size_t begin = history.size() > config.repetition_window
      ? history.size() - config.repetition_window : 0;
  for (std::size_t i = begin; i < history.size(); ++i) {
    const auto id = history[i];
    if (id < 0 || static_cast<std::size_t>(id) >= adjusted.size())
      throw std::invalid_argument("history_token_out_of_range");
    auto& score = adjusted[static_cast<std::size_t>(id)];
    score = score < 0.0 ? score * config.repetition_penalty
                        : score / config.repetition_penalty;
  }

  const auto best = static_cast<std::size_t>(
      std::distance(adjusted.begin(), std::max_element(adjusted.begin(), adjusted.end())));
  if (config.temperature == 0.0) return best;

  std::vector<std::size_t> order(adjusted.size());
  std::iota(order.begin(), order.end(), 0);
  std::stable_sort(order.begin(), order.end(), [&](std::size_t a, std::size_t b) {
    return adjusted[a] > adjusted[b];
  });
  if (config.top_k > 0 && order.size() > config.top_k) order.resize(config.top_k);

  const double maximum = adjusted[order.front()] / config.temperature;
  std::vector<double> weights;
  weights.reserve(order.size());
  double total = 0.0;
  for (auto id : order) {
    const double weight = std::exp(adjusted[id] / config.temperature - maximum);
    weights.push_back(weight);
    total += weight;
  }
  if (!std::isfinite(total) || total <= 0.0) return best;

  if (config.top_p < 1.0) {
    double cumulative = 0.0;
    std::size_t keep = 0;
    do {
      cumulative += weights[keep] / total;
      ++keep;
    } while (keep < weights.size() && cumulative < config.top_p);
    order.resize(keep);
    weights.resize(keep);
    total = std::accumulate(weights.begin(), weights.end(), 0.0);
  }

  std::mt19937_64 generator(config.seed);
  std::discrete_distribution<std::size_t> distribution(weights.begin(), weights.end());
  return order[distribution(generator)];
}
}
