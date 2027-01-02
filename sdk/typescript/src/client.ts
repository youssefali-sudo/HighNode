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

/** Minimal OpenAI-compatible transport. It never executes local tools or code. */
export class HighNodeClient {
  private readonly baseUrl: string;
  private readonly apiKey?: string;
  private readonly timeoutMs: number;
  private readonly fetchImpl: typeof fetch;

  constructor(options: HighNodeClientOptions) {
    const normalized = options.baseUrl.trim().replace(/\/+$/, "");
    if (!/^https?:\/\//i.test(normalized)) {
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
          ...(this.apiKey ? { authorization: `Bearer ${this.apiKey}` } : {}),
        },
        body: JSON.stringify(request),
        signal: controller.signal,
      });
      const body = await response.text();
      if (!response.ok) {
        throw new HighNodeApiError("highnode_api_request_failed", response.status, body.slice(0, 8_192));
      }
      try {
        return JSON.parse(body) as T;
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
