# Assistant-target coverage gate

When `--assistant-only-loss` is enabled, SUPY masks system and user tokens
from the loss and trains only on assistant response spans. Every tokenized
training and validation example must contain at least one supervised token.
The training manifest records per-split token counts and the supervised-token
ratio so a run cannot silently proceed with empty targets.

This is a data-pipeline integrity check, not a quality score. A high target
ratio does not prove that answers are correct, useful, safe, or diverse.
Held-out evaluation and human review remain required before release.
