import { ChatRequest, validateChatRequest } from "./protocol.js";

export interface HighNodeClientOptions {
  baseUrl: string;
  apiKey?: string;
  timeoutMs?: number;
  fetchImpl?: typeof fetch;
}

export class HighNodeApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly responseBody: string,
  ) {
    super(message);
    this.name = "HighNodeApiError";
  }
}

const MAX_ERROR_BODY_BYTES = 8_192;
const MAX_RESPONSE_BODY_BYTES = 16 * 1024 * 1024;

async function readBoundedBody(response: Response, limit: number): Promise<{ text: string; truncated: boolean }> {
  if (!response.body) return { text: "", truncated: false };
  const reader = response.body.getReader();
  const chunks: Uint8Array[] = [];
  let total = 0;
  let truncated = false;
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      const remaining = limit + 1 - total;
      if (value.byteLength > remaining) {
        chunks.push(value.subarray(0, Math.max(remaining, 0)));
        total += Math.max(remaining, 0);
        truncated = true;
        await reader.cancel();
        break;
      }
      chunks.push(value);
      total += value.byteLength;
      if (total > limit) {
        truncated = true;
        await reader.cancel();
        break;
      }
    }
  } finally {
    reader.releaseLock();
  }
  const joined = new Uint8Array(Math.min(total, limit));
  let offset = 0;
  for (const chunk of chunks) {
    const count = Math.min(chunk.byteLength, joined.byteLength - offset);
    if (count <= 0) break;
    joined.set(chunk.subarray(0, count), offset);
    offset += count;
  }
  return { text: new TextDecoder().decode(joined), truncated };
}

/** Minimal OpenAI-compatible transport. It never executes local tools or code. */
export class HighNodeClient {
  private readonly baseUrl: string;
  private readonly apiKey?: string;
  private readonly timeoutMs: number;
  private readonly fetchImpl: typeof fetch;

  constructor(options: HighNodeClientOptions) {
    const normalized = options.baseUrl.trim().replace(/\\/+$/, "");
    let parsed: URL;
    try {
      parsed = new URL(normalized);
    } catch {
      throw new Error("base_url_must_be_http_or_https");
    }
    if ((parsed.protocol !== "http:" && parsed.protocol !== "https:") || !parsed.hostname || parsed.search || parsed.hash) {
      throw new Error("base_url_must_be_http_or_https");
    }
    this.baseUrl = normalized;
    this.apiKey = options.apiKey;
    this.timeoutMs = options.timeoutMs ?? 30_000;
    if (!Number.isInteger(this.timeoutMs) || this.timeoutMs < 1 || this.timeoutMs > 300_000) {
      throw new Error("timeout_ms_out_of_range");
    }
    this.fetchImpl = options.fetchImpl ?? fetch;
  }

  async createChatCompletion<T = unknown>(request: ChatRequest): Promise<T> {
    const validationErrors = validateChatRequest(request);
    if (validationErrors.length) {
      throw new Error(`invalid_chat_request:${validationErrors.join(",")}`);
    }

    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeoutMs);
    try {
      const response = await this.fetchImpl(`${this.baseUrl}/v1/chat/completions`, {
        method: "POST",
        headers: {
          "content-type": "application/json",
          accept: "application/json",
          ...(this.apiKey ? { authorization: `Bearer ${this.apiKey}` } : {}),
        },
        body: JSON.stringify(request),
        signal: controller.signal,
      });
      if (!response.ok) {
        const body = await readBoundedBody(response, MAX_ERROR_BODY_BYTES);
        throw new HighNodeApiError("highnode_api_request_failed", response.status, body.text);
      }
      const body = await readBoundedBody(response, MAX_RESPONSE_BODY_BYTES);
      if (body.truncated) throw new Error("highnode_api_response_too_large");
      try {
        return JSON.parse(body.text) as T;
      } catch {
        throw new Error("highnode_api_invalid_json_response");
      }
    } catch (error) {
      if (controller.signal.aborted) throw new Error("highnode_api_timeout");
      throw error;
    } finally {
      clearTimeout(timer);
    }
  }
}
