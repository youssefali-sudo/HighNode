# HighNode for Android

This is a native Android client for the **HighNode engine API**. It does not bundle model weights or run the 10B architecture on the phone. Inference happens on the HighNode engine server configured by the user.

## Build

The repository workflow builds a debug APK on pushes that change `android/**`. The browser UI has been retired; Android is a native client and connects directly to the first-party HighNode engine API.

For a local build with JDK 17 and Android SDK installed:

```bash
cd android
gradle assembleDebug
```

Output: `app/build/outputs/apk/debug/app-debug.apk`.

## Connect to the engine

1. Deploy the HighNode API on a machine that has a compatible local checkpoint loaded.
2. Put it behind HTTPS with a trusted TLS certificate and a suitable authenticated gateway.
3. Open the app, choose **الإعدادات**, enter the HTTPS base URL (without a trailing slash) and a personal API key.
4. Save and test. The app checks `GET /health`; chat uses `POST /v1/chat/completions`.
5. Choose Local, Auto, or Online in the chat controls. Auto tries local first. Online sending requires the explicit remote-data consent checkbox; local SUSU666 excerpts have a separate remote-sharing checkbox.
6. Keep the server API key private. Do not embed a shared privileged key in this APK or publish it in source code.

The API currently expects `HighNode_AI_API_KEY` on the server and the request contract in `api/app.py`. The app stores the user's token encrypted with AES-GCM backed by Android Keystore. Chat history stays in memory and is cleared when the app process ends; it is not silently uploaded to a third-party chat service.

## Current limitations

- Requires an internet connection to reach the configured engine.
- Does not include model weights, offline inference, voice, file uploads or push notifications. The current client can select API routing modes, but local inference still runs on the configured API host rather than inside Android.
- The engine must have a compatible trained checkpoint. The documented 10.093B configuration is an architecture blueprint, not a trained model.
- The app requires HTTPS. It intentionally rejects cleartext HTTP endpoints.
- The generated APK is a debug-signed preview build, not a Play Store release. A production release requires a separately managed signing key and release review.
