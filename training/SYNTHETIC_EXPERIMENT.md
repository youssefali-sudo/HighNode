# SUPY synthetic arithmetic experiment

This experiment creates its own deterministic bilingual arithmetic examples (addition, non-negative subtraction, and multiplication) from integer rules in `scripts/generate_synthetic_arithmetic.py`. It does not download third-party text or pretrained weights. The generated data is marked CC0-1.0.

The extended workflow initializes a fresh approximately 3M-parameter Llama-family model, trains it for 8 epochs on the training split, monitors a separate validation split, and reports exact-match accuracy on a held-out test split. The tokenizer is trained only on the training split.

This is a narrow research experiment. It may learn arithmetic patterns, but it is not general Arabic/English pretraining, not a conversational assistant, and not comparable to large foundation models. The checkpoint must not be marketed as a general-purpose model. See the generation manifest and training/evaluation reports for the exact data counts and metrics.
