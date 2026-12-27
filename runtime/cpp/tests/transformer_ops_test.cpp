#include "supy/runtime/transformer_ops.hpp"
#include <cassert>
#include <cmath>
#include <stdexcept>
#include <vector>
int main() {
  using namespace supy::runtime;
  const auto norm = rms_norm({3.0f, 4.0f}, {1.0f, 1.0f}, 1e-5f);
  assert(std::fabs(norm[0] - 0.848528f) < 1e-4f);
  assert(std::fabs(norm[1] - 1.13137f) < 1e-4f);

  std::vector<float> rope{1.0f, 0.0f};
  apply_rope(rope, 1, 2, 1, 10000.0f);
  assert(std::fabs(rope[0] - std::cos(1.0f)) < 1e-5f);
  assert(std::fabs(rope[1] - std::sin(1.0f)) < 1e-5f);

  const auto gated = swiglu({0.0f, 1.0f}, {2.0f, 3.0f});
  assert(std::fabs(gated[0]) < 1e-6f);
  assert(gated[1] > 2.1f && gated[1] < 2.2f);

  // Two query heads share one KV head; both attend over two positions.
  const auto attended = grouped_query_attention(
      {1.0f, 0.0f, 0.0f, 1.0f},
      {1.0f, 0.0f, 0.0f, 1.0f},
      {2.0f, 0.0f, 0.0f, 4.0f}, 2, 2, 1, 2);
  assert(attended.size() == 4);
  assert(attended[0] > 1.33f && attended[0] < 1.35f);
  assert(attended[3] > 2.67f && attended[3] < 2.69f);

  bool rejected = false;
  try { apply_rope(rope, 1, 3, 0); }
  catch (const std::invalid_argument&) { rejected = true; }
  assert(rejected);
  return 0;
}
