import test from "node:test";
import assert from "node:assert/strict";
import { validateChatRequest } from "../src/protocol.js";

test("accepts a valid Arabic request", () => {
  assert.deepEqual(validateChatRequest({model:"highnode-n1", messages:[{role:"user", content:"مرحبا"}]}), []);
});

test("rejects an unsupported role", () => {
  const errors = validateChatRequest({model:"highnode-n1", messages:[{role:"tool" as "user", content:"output"}]});
  assert.ok(errors.includes("messages[0].role_invalid"));
});

test("rejects invalid generation bounds", () => {
  const errors = validateChatRequest({model:"highnode-n1", messages:[{role:"user", content:"hello"}], temperature:3});
  assert.ok(errors.includes("temperature_out_of_range"));
});
