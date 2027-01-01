# Security Policy

Report suspected vulnerabilities privately through GitHub private vulnerability
reporting when available. Do not publish credentials, personal data, private
datasets or exploitable details in public issues.

Model output is untrusted. The runtime exposes no shell, host tools or privileged
OS methods. Checkpoint loading is local-only. Never commit secrets, personal
data, raw scraped corpora or model weights. Dataset licenses and provenance
must be reviewed before training.


The optional HTTP generation API requires \`HighNode_AI_API_KEY\` and constant-time
bearer-key comparison. If the key is absent, generation is disabled. Bind the
development server to localhost; public deployments need TLS and an authenticated
gateway. Never commit the key.
