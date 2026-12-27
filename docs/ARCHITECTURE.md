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
