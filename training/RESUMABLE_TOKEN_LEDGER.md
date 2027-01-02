# Resumable token ledger

Each Trainer checkpoint can carry `highnode_token_ledger.json`. When resuming
from a checkpoint that contains a valid ledger, the next invocation adds its
actual microbatch counts to the checkpoint totals. The ledger is atomically
replaced and includes the Trainer global step.

A checkpoint created before this feature has no ledger. In that case HighNode
reports the prior total as unavailable rather than inventing a historical count;
the new invocation begins a separately verified ledger.

The final output directory also receives a ledger. Keep checkpoint directories
and their ledgers together when archiving or moving training state. The ledger
is an accounting record, not a cryptographic attestation; protect it alongside
the checkpoint and verify artifact hashes independently.

Counts are based on non-padding attention-mask positions and non-ignored
labels. Repeated examples and epochs count repeatedly, as they should for
optimizer-exposed tokens. Evaluation tokens are not included.
