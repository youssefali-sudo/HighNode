import test from "node:test";
import assert from "node:assert/strict";
import { HighNodeApiError, HighNodeClient } from "../src/client.js";
import type { ChatRequest } from "../src/protocol.js";

const request: ChatRequest = {
  model: "highnode-n1",
  messages: [{ role: "user", content: "مرحبا" }],
};

test("sends a validated request to the compatible endpoint", async () => {
  let capturedUrl = "";
  let capturedInit: RequestInit | undefined;
  const client = new HighNodeClient({
    baseUrl: "https://api.example.test/",
    apiKey: "test-token",
    fetchImpl: async (input, init) => {
      capturedUrl = String(input);
      capturedInit = init;
      return new Response(JSON.stringify({ id: "reply-1" }), { status: 200 });
    },
  });

  const result = await client.createChatCompletion<{ id: string }>(request);
  assert.equal(capturedUrl, "https://api.example.test/v1/chat/completions");
  assert.equal((capturedInit?.headers as Record<string, string>).authorization, "Bearer test-token");
  assert.deepEqual(result, { id: "reply-1" });
});

test("rejects invalid input before making a request", async () => {
  let called = false;
  const client = new HighNodeClient({
    baseUrl: "https://api.example.test",
    fetchImpl: async () => {
      called = true;
      return new Response("{}", { status: 200 });
    },
  });
  await assert.rejects(
    client.createChatCompletion({ model: "", messages: [] }),
    /invalid_chat_request/,
  );
  assert.equal(called, false);
});

test("surfaces bounded HTTP error details", async () => {
  const client = new HighNodeClient({
    baseUrl: "https://api.example.test",
    fetchImpl: async () => new Response("bad request", { status: 400 }),
  });
  await assert.rejects(client.createChatCompletion(request), (error: unknown) => {
    assert.ok(error instanceof HighNodeApiError);
    assert.equal(error.status, 400);
    assert.equal(error.responseBody, "bad request");
    return true;
  });
});

test("rejects invalid base URLs and timeout settings", () => {
  assert.throws(() => new HighNodeClient({ baseUrl: "file:///tmp" }), /base_url_must_be_http_or_https/);
  assert.throws(() => new HighNodeClient({ baseUrl: "https://api.example.test", timeoutMs: 0 }), /timeout_ms_out_of_range/);
});
