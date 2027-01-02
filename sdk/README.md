# HighNode language SDKs

These packages provide a small, dependency-light implementation of the shared HighNode chat-request validation contract. The canonical JSON Schema is `protocol/schema/chat-request.schema.json`.

## Supported language implementations

| Language | Runtime | Location | Contract tests |
|---|---|---|---|
| Python | 3.12+ | `sdk/python` | `PYTHONPATH=sdk/python python -m unittest discover -s sdk/python/tests -v` |
| C++ | C++17 | `runtime/cpp` | CTest |
| Rust | Stable | `security/rust` | Cargo test |
| Go | 1.22+ | `sdk/go` | `go test ./...` |
| TypeScript / JavaScript | Node.js 22+ | `sdk/typescript` | `npm test` and `npm run typecheck` |
| Java | 17+ | `sdk/java` | `javac` contract test |
| C# | .NET 8 | `sdk/csharp` | `dotnet run` contract test |
| Ruby | 3.3+ | `sdk/ruby` | `ruby sdk/ruby/test/protocol_test.rb` |
| Swift | 5.10+ | `sdk/swift` | `swift test` |

## Request contract

A request contains a non-empty model identifier and between 1 and 256 messages. Each message has a role of `system`, `user`, or `assistant` and non-empty text content. Temperature is finite and in the inclusive range 0–2. `max_tokens` is in the inclusive range 0–8192; zero means that the caller leaves the limit to the server/runtime configuration.

Validators return stable error identifiers rather than sending requests or executing tools. They are suitable for client-side preflight checks, not a replacement for server-side validation, authentication, authorization, rate limiting, or safety policy.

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

These are protocol validators, not full HTTP clients, inference engines, or claims that model weights can run on every listed runtime. Transport clients and native inference bindings will be added only with parity tests against the canonical API contract.
