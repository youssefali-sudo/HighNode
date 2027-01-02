# HighNode language SDKs

These packages provide a small, dependency-light implementation of the shared HighNode chat-request validation contract. The canonical JSON Schema is `protocol/schema/chat-request.schema.json`.

## Supported language implementations

| Language | Runtime | Location | Contract tests |
|---|---|---|---|
| Python | 3.12+ | `sdk/python` | `PYTHONPATH=sdk/python python -m unittest discover -s sdk/python/tests -v` |
| C++ | C++17 | `runtime/cpp` | CTest |
| Rust | Stable | `security/rust` | Cargo test |
| Go | 1.22+ | `sdk/go` | `go test ./...` |
| TypeScript / JavaScript | Node.js 22+ | `sdk/typescript` | `npm test` and `npm run typecheck`; includes HTTP transport client |
| Java | 17+ | `sdk/java` | `javac` contract test |
| C# | .NET 8 | `sdk/csharp` | `dotnet run` contract test |
| Ruby | 3.3+ | `sdk/ruby` | `ruby sdk/ruby/test/protocol_test.rb` |
| Swift | 5.10+ | `sdk/swift` | `swift test` |

## Request contract

A request contains a non-empty model identifier and between 1 and 256 messages. Each message has a role of `system`, `user`, or `assistant` and non-empty text content. Temperature is finite and in the inclusive range 0–2. `max_tokens` is in the inclusive range 0–8192; zero means that the caller leaves the limit to the server/runtime configuration.

Validators return stable error identifiers. The Python, TypeScript, and Go packages include minimal HTTP transports for the OpenAI-compatible `/v1/chat/completions` route. They validate requests before sending, support optional bearer tokens, bound error bodies, and decode JSON responses. Go additionally accepts context cancellation and deadlines; Python uses only the standard library. They do not execute local tools or code. Client-side validation is not a replacement for server-side validation, authentication, authorization, rate limiting, or safety policy.

## TypeScript transport example

```ts
import { HighNodeClient } from "@highnode/protocol";

const client = new HighNodeClient({
  baseUrl: "https://YOUR-HIGHNODE-ENDPOINT",
  apiKey: process.env.HIGHNODE_API_KEY,
  timeoutMs: 30_000,
});

const result = await client.createChatCompletion({
  model: "highnode-n1",
  messages: [{ role: "user", content: "مرحبا" }],
});
```

Keep API keys on trusted server-side environments; do not embed secrets in public browser applications.

## Go HTTP client example

```go
client, err := protocol.NewClient("https://YOUR-HIGHNODE-ENDPOINT", os.Getenv("HIGHNODE_API_KEY"), 30*time.Second)
if err != nil {
    log.Fatal(err)
}
response, err := client.CreateChatCompletion(ctx, protocol.ChatRequest{
    Model: "highnode-n1",
    Messages: []protocol.Message{{Role: "user", Content: "مرحبا"}},
})
if err != nil {
    log.Fatal(err)
}
fmt.Println(string(response))
```

Keep API keys on trusted server-side environments; do not embed secrets in public browser applications.\n\n## Python HTTP client example

```python
import os
from highnode_protocol import HighNodeClient

client = HighNodeClient(
    "https://YOUR-HIGHNODE-ENDPOINT",
    api_key=os.environ.get("HIGHNODE_API_KEY"),
    timeout=30,
)
response = client.create_chat_completion({
    "model": "highnode-n1",
    "messages": [{"role": "user", "content": "مرحبا"}],
})
print(response)
```

Python transport errors are exposed as `HighNodeAPIError` for non-2xx HTTP responses. Keep API keys in trusted server-side environments.

## Run tests

```bash
PYTHONPATH=sdk/python python -m unittest discover -s sdk/python/tests -v
(cd sdk/go && go test ./...)
(cd sdk/typescript && npm install && npm run typecheck && npm test)
javac -d /tmp/highnode-java sdk/java/src/main/java/ai/highnode/protocol/ChatRequest.java sdk/java/src/test/java/ai/highnode/protocol/ChatRequestContractTest.java
java -cp /tmp/highnode-java ai.highnode.protocol.ChatRequestContractTest
dotnet run --project sdk/csharp/HighNode.Protocol.Tests/HighNode.Protocol.Tests.csproj
ruby sdk/ruby/test/protocol_test.rb
(cd sdk/swift && swift test)
```

The same checks are automated by [polyglot.yml](../.github/workflows/polyglot.yml).

## Scope

Most language packages currently provide protocol validation only. Python, Go, and TypeScript also provide minimal HTTP transport clients; none of these SDKs is an inference engine or means model weights can run on every listed runtime. Additional transports and native inference bindings require parity tests against the canonical API contract.
