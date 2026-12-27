#include "supy/runtime/transformer_ops.hpp"
#include <algorithm>
#include <cmath>
#include <limits>
#include <stdexcept>

namespace supy::runtime {
namespace {
void require_finite(const std::vector<float>& x, const char* name) {
  for (float v : x) if (!std::isfinite(v))
    throw std::invalid_argument(name);
}
}
std::vector<float> rms_norm(const std::vector<float>& input,
                            const std::vector<float>& weight, float epsilon) {
  if (input.empty() || input.size() != weight.size())
    throw std::invalid_argument("rms_norm_shape_invalid");
  if (!std::isfinite(epsilon) || epsilon <= 0.0f)
    throw std::invalid_argument("rms_norm_epsilon_invalid");
  require_finite(input, "rms_norm_input_non_finite");
  require_finite(weight, "rms_norm_weight_non_finite");
  double sum = 0.0;
  for (float x : input) sum += static_cast<double>(x) * x;
  const float scale = 1.0f / std::sqrt(static_cast<float>(sum / input.size()) + epsilon);
  std::vector<float> out(input.size());
  for (std::size_t i = 0; i < input.size(); ++i) out[i] = input[i] * scale * weight[i];
  return out;
}
void apply_rope(std::vector<float>& values, std::size_t heads,
                std::size_t head_dim, std::size_t position, float theta) {
  if (heads == 0 || head_dim == 0 || head_dim % 2 != 0 ||
      values.size() != heads * head_dim)
    throw std::invalid_argument("rope_shape_invalid");
  if (!std::isfinite(theta) || theta <= 0.0f)
    throw std::invalid_argument("rope_theta_invalid");
  require_finite(values, "rope_input_non_finite");
  for (std::size_t h = 0; h < heads; ++h) {
    const std::size_t base = h * head_dim;
    for (std::size_t i = 0; i < head_dim; i += 2) {
      const float exponent = static_cast<float>(i) / static_cast<float>(head_dim);
      const float angle = static_cast<float>(position) / std::pow(theta, exponent);
      const float c = std::cos(angle), s = std::sin(angle);
      const float x = values[base + i], y = values[base + i + 1];
      values[base + i] = x * c - y * s;
      values[base + i + 1] = x * s + y * c;
    }
  }
}
std::vector<float> swiglu(const std::vector<float>& gate,
                          const std::vector<float>& up) {
  if (gate.empty() || gate.size() != up.size())
    throw std::invalid_argument("swiglu_shape_invalid");
  require_finite(gate, "swiglu_gate_non_finite");
  require_finite(up, "swiglu_up_non_finite");
  std::vector<float> out(gate.size());
  for (std::size_t i = 0; i < gate.size(); ++i) {
    const float sigmoid = 1.0f / (1.0f + std::exp(-gate[i]));
    out[i] = gate[i] * sigmoid * up[i];
  }
  return out;
}
std::vector<float> grouped_query_attention(
    const std::vector<float>& q, const std::vector<float>& k,
    const std::vector<float>& v, std::size_t sequence,
    std::size_t query_heads, std::size_t kv_heads, std::size_t head_dim) {
  if (sequence == 0 || query_heads == 0 || kv_heads == 0 || head_dim == 0 ||
      query_heads % kv_heads != 0 ||
      q.size() != query_heads * head_dim ||
      k.size() != sequence * kv_heads * head_dim || v.size() != k.size())
    throw std::invalid_argument("gqa_shape_invalid");
  require_finite(q, "gqa_query_non_finite");
  require_finite(k, "gqa_key_non_finite");
  require_finite(v, "gqa_value_non_finite");
  const float scale = 1.0f / std::sqrt(static_cast<float>(head_dim));
  const std::size_t group = query_heads / kv_heads;
  std::vector<float> out(query_heads * head_dim, 0.0f);
  std::vector<float> scores(sequence);
  for (std::size_t h = 0; h < query_heads; ++h) {
    const std::size_t kh = h / group;
    float maximum = -std::numeric_limits<float>::infinity();
    for (std::size_t t = 0; t < sequence; ++t) {
      double dot = 0.0;
      const std::size_t offset = (t * kv_heads + kh) * head_dim;
      for (std::size_t d = 0; d < head_dim; ++d)
        dot += static_cast<double>(q[h * head_dim + d]) * k[offset + d];
      scores[t] = static_cast<float>(dot) * scale;
      maximum = std::max(maximum, scores[t]);
    }
    double denominator = 0.0;
    for (float& score : scores) {
      score = std::exp(score - maximum);
      denominator += score;
    }
    if (!std::isfinite(denominator) || denominator <= 0.0)
      throw std::runtime_error("gqa_softmax_invalid");
    for (std::size_t t = 0; t < sequence; ++t) {
      const float probability = static_cast<float>(scores[t] / denominator);
      const std::size_t offset = (t * kv_heads + kh) * head_dim;
      for (std::size_t d = 0; d < head_dim; ++d)
        out[h * head_dim + d] += probability * v[offset + d];
    }
  }
  return out;
}
}
