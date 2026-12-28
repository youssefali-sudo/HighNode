/**
 * SUPY's optional OpenAI helper.
 *
 * The SUPY native model remains the primary assistant. This route is a
 * separate, inference-only helper and is disabled until authenticated access
 * and billing safeguards are configured.
 */
const WINDOW_MS = 60_000;
const MAX_REQUESTS_PER_WINDOW = 5;
const MAX_BODY_CHARS = 24_000;
const MAX_MESSAGES = 24;
const MAX_MESSAGE_CHARS = 6_000;
const buckets = new Map();

function send(res, status, payload) {
  res.statusCode = status;
  res.setHeader("Content-Type", "application/json; charset=utf-8");
  res.setHeader("Cache-Control", "no-store");
  res.end(JSON.stringify(payload));
}

function originAllowed(req) {
  const origin = req.headers.origin;
  if (!origin) return false;
  const allowed = new Set(["https://supy-ai.vercel.app"]);
  if (process.env.VERCEL_URL) allowed.add("https://" + process.env.VERCEL_URL);
  return allowed.has(origin);
}

function rateAllowed(req) {
  const forwarded = req.headers["x-forwarded-for"];
  const ip = typeof forwarded === "string" ? forwarded.split(",")[0].trim() : "unknown";
  const now = Date.now();
  const entry = buckets.get(ip);
  if (!entry || now - entry.start >= WINDOW_MS) {
    buckets.set(ip, { start: now, count: 1 });
    return true;
  }
  if (entry.count >= MAX_REQUESTS_PER_WINDOW) return false;
  entry.count += 1;
  return true;
}

module.exports = async function handler(req, res) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return send(res, 405, { error: "method_not_allowed" });
  }

  // Fail closed: the public site must not spend the owner's API balance
  // until real user authentication and durable rate limiting are in place.
  if (process.env.SUPY_OPENAI_AUX_ENABLED !== "true") {
    return send(res, 503, { error: "openai_helper_disabled_until_access_controls_are_configured" });
  }
  if (!originAllowed(req)) return send(res, 403, { error: "origin_not_allowed" });
  if (!rateAllowed(req)) return send(res, 429, { error: "rate_limit_exceeded" });

  let body = req.body;
  if (typeof body === "string") {
    if (body.length > MAX_BODY_CHARS) return send(res, 413, { error: "request_too_large" });
    try { body = JSON.parse(body); } catch { return send(res, 400, { error: "invalid_json" }); }
  }
  if (!body || typeof body !== "object" || !Array.isArray(body.messages)) {
    return send(res, 400, { error: "invalid_request" });
  }
  if (JSON.stringify(body).length > MAX_BODY_CHARS || body.messages.length < 1 || body.messages.length > MAX_MESSAGES) {
    return send(res, 413, { error: "request_too_large" });
  }
  const messages = [];
  for (const item of body.messages) {
    if (!item || !["user", "assistant"].includes(item.role) ||
        typeof item.content !== "string" || !item.content.trim() ||
        item.content.length > MAX_MESSAGE_CHARS) {
      return send(res, 400, { error: "invalid_message" });
    }
    messages.push({ role: item.role, content: item.content });
  }

  const apiKey = process.env.OPENAI_API_KEY;
  const model = process.env.OPENAI_MODEL || "gpt-4.1-mini";
  if (!apiKey) return send(res, 503, { error: "openai_key_not_configured" });

  try {
    const upstream = await fetch("https://api.openai.com/v1/chat/completions", {
      method: "POST",
      headers: {
        "Authorization": "Bearer " + apiKey,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        model,
        messages: [
          {
            role: "system",
            content: "You are SUPY's optional auxiliary assistant. SUPY's independently developed native model is the primary system and must not be represented as you. Help with a bounded supplementary answer. Do not claim to control devices, run security scans, or access external accounts unless a connected and authorized tool actually did so."
          },
          ...messages
        ],
        max_tokens: 700,
        temperature: 0.5
      }),
      signal: AbortSignal.timeout(35_000)
    });
    const data = await upstream.json().catch(() => ({}));
    if (!upstream.ok) {
      return send(res, upstream.status === 429 ? 429 : 502, {
        error: upstream.status === 429 ? "openai_rate_limited" : "openai_upstream_error"
      });
    }
    const answer = data?.choices?.[0]?.message?.content;
    if (typeof answer !== "string" || !answer.trim()) {
      return send(res, 502, { error: "invalid_upstream_response" });
    }
    return send(res, 200, {
      provider: "openai-auxiliary",
      model,
      choices: [{ index: 0, message: { role: "assistant", content: answer.trim() }, finish_reason: "stop" }]
    });
  } catch {
    return send(res, 502, { error: "openai_unavailable" });
  }
};
