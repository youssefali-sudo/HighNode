# SUPY AI Architecture

SUPY AI is independently deployable; SUPY OS is optional. The stack is a
licensed corpus, JSONL validation, SUPY tokenizer, decoder-only Transformer,
local reproducible training, local-only inference and independent evaluation.

Model output is untrusted data. The inference service has no shell, filesystem
write, browser, tool or OS-control capability. JSON-shaped text is not authority.

The optional OS bridge must authenticate the D-Bus peer, derive app identity
from the OS, apply user/session and capability policy, obtain explicit consent,
and audit decisions. The model must never hold privileged credentials or call
org.supy.Core1 directly. Current Core methods are read-only.


## Assistant-style conversation interface

The local runtime exposes a bounded multi-turn message interface using the
SUPY tokenizer's registered chat template when available. The API offers
`POST /v1/chat/completions` with explicit system/user/assistant roles,
message-count and context-size validation, and bearer authentication.
This is an interface and runtime capability—not evidence of Claude-level model
quality. Model-generated content remains untrusted and cannot execute tools.


## Web research boundary

The optional web research adapter queries a public search provider and returns a small bounded set of HTTPS result links and text snippets. The API requires the existing bearer key, limits query size and result count, and returns source metadata separately. When snippets are added to a model prompt they are explicitly labeled untrusted data; prompt-injection text from a page must never become tool authority. Search results are not silently persisted into training data. Full-page crawling, scheduled ingestion, source licensing review, deduplication, and human-reviewed corpus admission remain separate future work.
