# HighNode — Local-First Architecture

**Status: architecture proposal / migration plan. Not yet implemented in the Android or Windows clients.**

## Product decision

HighNode is moving toward a local-first product. The user's device should be able to open the app, search its own knowledge library, protect local data, and run a compatible HighNode model without depending on a vendor-operated inference server.

A server is not required for the target offline workflow. Network features are optional and must be clearly separated from core functionality.

## Target runtime

```text
Native Android / Windows / Linux client
  ├── SUPY Shell (UI, settings, accessibility)
  ├── SUPY Runtime (embedded inference adapter)
  │     ├── CPU backend (first target)
  │     ├── optional accelerator backend
  │     └── model/quantization compatibility checks
  ├── SUSU666 (local knowledge and retrieval)
  │     ├── format readers
  │     ├── hierarchical catalog
  │     ├── lexical index
  │     ├── optional compact semantic index
  │     └── evidence and source locations
  ├── SESU444 (local security boundary)
  │     ├── OS-backed key storage
  │     ├── authenticated encryption
  │     ├── integrity and signed updates
  │     └── permissions and audit events
  └── Local data store (SQLite + files)
```

## Operating modes

1. **Offline mode (default):** local model, local files, local indexes, local history. No network request is made for chat or retrieval.
2. **Optional sync:** user-initiated or explicitly enabled encrypted backup/sync. The sync provider is replaceable; no mandatory SUPY server.
3. **Optional web research:** visibly enabled by the user. Search results are untrusted evidence and are not automatically added to the trusted knowledge base.
4. **Local network mode:** an advanced user may connect to their own device or machine. This is not required for normal use and must be opt-in.

## Runtime strategy

- Start with CPU-compatible inference and benchmark real supported devices before promising performance.
- Use a portable inference interface so a backend can be replaced without changing the UI or knowledge format.
- Evaluate GGUF/llama.cpp, ONNX Runtime, and platform-native acceleration by target device. Do not bundle a heavyweight runtime until licensing, binary size, ABI, and benchmark checks pass.
- Quantization is a deployment option, not a guarantee of quality or speed.
- Ship model weights separately when licensing and device storage require it. Verify model provenance and checksums.
- Keep model output untrusted. Never allow model text to execute shell commands or access files without a separate, permission-checked user action.

## Migration from current code

The current Android and Windows clients call the authenticated HTTP API. The current API loads a local checkpoint on the machine running the API, but that still means the clients depend on a separate process/host. This is not yet embedded, device-local inference.

Migration stages:
1. Define a stable in-process runtime interface and capability report.
2. Add a CPU inference backend behind that interface and verify checkpoint compatibility.
3. Integrate SUSU666 local document indexing and retrieval.
4. Integrate SESU444 with Android Keystore / Windows Credential Manager or DPAPI-backed storage.
5. Move chat history and settings to encrypted local storage.
6. Add offline integration tests that block network access and still complete local chat/retrieval.
7. Make optional sync and web research separate, disabled-by-default modules.
8. Remove the mandatory API URL from normal onboarding only after native inference is proven on supported devices.

## Acceptance criteria

- First launch and core chat/retrieval work with network disabled, on a device that meets published model requirements.
- No telemetry or remote inference request occurs in offline mode.
- Local data encryption and key lifecycle tests pass.
- Model files are verified before loading.
- The app reports when a device cannot run a selected model rather than silently falling back to a server.
- Benchmarks publish device, runtime, model, quantization, memory use, and latency.
- No claim of universal device support or server-free operation until these tests pass.

## Current reality

This document records the target architecture. It does not claim that the current APK or Windows build already runs inference locally. Current clients still require the separately hosted/local-network SUPY API described in their platform guides.
