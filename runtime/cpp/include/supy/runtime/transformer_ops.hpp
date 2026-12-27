#pragma once
#include <cstddef>
#include <vector>

namespace supy::runtime {
// CPU reference kernels. Tensor layouts are contiguous and documented per API.
std::vector<float> rms_norm(const std::vector<float>& input,
                            const std::vector<float>& weight,
                            float epsilon = 1e-5f);

// Applies RoPE in-place to [heads, head_dim] using adjacent even/odd pairs.
void apply_rope(std::vector<float>& values, std::size_t heads,
                std::size_t head_dim, std::size_t position,
                float theta = 10000.0f);

// SwiGLU: output[i] = silu(gate[i]) * up[i].
std::vector<float> swiglu(const std::vector<float>& gate,
                          const std::vector<float>& up);

// Single-token grouped-query attention. q: [query_heads, head_dim].
// k/v: [sequence, kv_heads, head_dim]. Query heads are evenly grouped
// over KV heads. Returns [query_heads, head_dim].
std::vector<float> grouped_query_attention(
    const std::vector<float>& q, const std::vector<float>& k,
    const std::vector<float>& v, std::size_t sequence,
    std::size_t query_heads, std::size_t kv_heads,
    std::size_t head_dim);
}
