# HighNode — Unified Product Architecture

**Status: partial implementation. The hybrid router, initial SUSU666/SESU444 libraries, read-only Developer Studio API, web preview, and native-client routing/consent controls exist; embedded offline inference and the complete product interfaces are not yet implemented.**

## Product definition

HighNode is one AI ecosystem with two first-class experiences sharing a common intelligence platform:

1. **HighNode for Everyone** — a simple web and native-app assistant for everyday users.
2. **HighNode Developer Studio** — an advanced workspace and toolkit for programmers, engineers, and AI builders.

These are product surfaces, not two unrelated models. Both use the same capability registry, policy layer, identity model, and routing architecture, while exposing different controls and workflows.

## Product surfaces

### A. Everyday assistant

- Web application with responsive Arabic RTL and English UI.
- Android and Windows native clients first; additional platforms as feasible.
- Chat history, search across conversations, projects/workspaces, file understanding, images, voice, and supported media workflows.
- Web research with visible source links and uncertainty.
- Writing, learning, explanation, summarization, planning, and general knowledge tasks.
- Simple mode selection: Local, Online, or Automatic (routing selector and per-request consent controls added to Android and Windows clients).
- Clear privacy indicator before any content leaves the device.
- Accessible onboarding and controls; no developer configuration required for normal use.

### B. Developer Studio

- Code-focused chat and project workspaces.
- Repository-aware context and file navigation (initial read-only local workspace indexer implemented).
- Code explanation, generation, refactoring, test planning, and debugging assistance.
- A controlled tool interface for Git providers and developer services, only after explicit user authorization.
- API playground, model/runtime configuration, prompt and evaluation workspaces.
- Local SDK and documented HTTP API for integrations.
- Tool execution must be isolated, permission-scoped, and confirmed for consequential actions. Model text is never executed as shell input automatically.
- Usage, latency, token, retrieval, and evaluation diagnostics where available.

Developer Studio is an assistant for building software; it is not an unrestricted autonomous shell or a promise that generated code is correct.

## Shared intelligence core

```text
                 HighNode PLATFORM
                         |
              IDENTITY + POLICY LAYER
                         |
                HYBRID INTELLIGENCE
                  /             \
           LOCAL RUNTIME      ONLINE ROUTER
                |                  |
          HIGHNODE MODEL         CONFIGURED REMOTE
                |             CAPABILITIES
                |                  |
             SUSU666  <---->  WEB / CONNECTORS
                |
             SESU444
                |
        SHARED CHAT + PROJECT DATA
             /             \
       EVERYDAY APP     DEVELOPER STUDIO
```

### Routing modes

- **Local:** keep prompts, files, and inference on the device when a compatible local model is installed.
- **Online:** use explicitly configured online capabilities. A provider or self-hosted endpoint is replaceable; no single HighNode-operated server is mandatory.
- **Automatic (router implemented):** try local first; use a configured online provider only when the individual request explicitly sets remote-data consent. The current router does not yet perform advanced task-capability or cost-based selection.

Online features may require a provider, user's own endpoint, or hosted service. Offline capability depends on model size, hardware, memory, and runtime support.

## SUSU666 integration

SUSU666 is the common knowledge and retrieval layer for both product surfaces:
- Everyday users search personal documents and supported knowledge sources.
- Developers search project files, documentation, APIs, code symbols, and repository context.
- All retrieval returns source provenance and exact locations where available.
- Local indexes stay local unless the user explicitly chooses sync.

## SESU444 integration

SESU444 protects local data, credentials, and communication boundaries:
- Platform-backed secret storage.
- Authenticated encryption for local sensitive data.
- Secure transport for optional online features.
- Scoped permissions, audit events, and explicit consent.
- No claim of unbreakable security; established cryptographic libraries only.

## Open-source strategy

The core runtime, SUSU666, SESU444, SDKs, API contracts, and developer tooling should be open source under clearly documented licenses. Model weights, datasets, trademarks, and hosted services may have separate terms; every artifact must state its license and provenance. The current repository declares GPL-3.0-or-later for source code; preserve that unless a deliberate license review changes it.

## Delivery roadmap

1. Publish stable product/API contracts and capability registry.
2. Continue refactoring Android and Windows clients around shared chat/session and engine interfaces; initial mode and privacy controls are now present.
3. Build a responsive web app for the everyday assistant.
4. Build Developer Studio as a separate workspace using the same core.
5. Implement local CPU runtime and offline acceptance tests.
6. Implement SUSU666 local indexing and source-aware retrieval.
7. Integrate SESU444 platform keystores and encrypted local storage.
8. Extend the initial consent-gated local/online router with capability-aware routing, additional providers, and web research.
9. Add developer connectors/SDK/API playground behind explicit permissions.
10. Run security, accessibility, reliability, and performance tests before production claims.

## Product acceptance criteria

- Everyday users can use the web and supported native apps without developer setup.
- Developers can use a dedicated workspace and documented APIs without changing the general assistant experience.
- Local mode works without network on supported devices and does not emit remote requests.
- Online mode works only with a configured endpoint/provider and clear privacy disclosure.
- Automatic mode respects user privacy policy and never silently uploads files.
- Both surfaces share conversation/project primitives and source-aware retrieval.
- A failed local model or remote endpoint is reported honestly with a usable fallback choice.
- No tool action or generated code executes without explicit, scoped authorization.
