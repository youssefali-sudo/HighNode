# Optional HighNode OS bridge

This is a proposal contract only, not an implemented D-Bus client. The model may
propose typed intents but cannot execute them. The OS must authenticate peer
credentials, resolve package/user identity, enforce permissions at the resource
service, require explicit confirmation for sensitive operations and create
platform-owned audit records. Never give the model privileged credentials or
direct Core D-Bus access.
